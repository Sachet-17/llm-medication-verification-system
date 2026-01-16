"""
FastAPI routes for medication verification
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from typing import Optional
import sys
import os
from pathlib import Path

# Add parent directory to path for imports
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

try:
    from shared.schemas import (
        VerificationRequest, VerificationResponse, ReconciliationRequest,
        ReconciliationResult, InputType
    )
except ImportError:
    # Fallback: define schemas here if shared module not found
    from pydantic import BaseModel, Field
    from typing import List, Optional, Dict, Any
    from datetime import datetime
    from enum import Enum
    
    class MedicationStatus(str, Enum):
        PENDING = "pending"
        VERIFIED = "verified"
        CONFLICT = "conflict"
        INVALID = "invalid"
    
    class InputType(str, Enum):
        HANDWRITTEN = "handwritten"
        TYPED = "typed"
        AUDIO = "audio"
        PDF = "pdf"
    
    class Medication(BaseModel):
        name: str
        dosage: Optional[str] = None
        frequency: Optional[str] = None
        route: Optional[str] = None
        duration: Optional[str] = None
        instructions: Optional[str] = None
        status: MedicationStatus = MedicationStatus.PENDING
        confidence_score: Optional[float] = None
        extracted_from: Optional[str] = None
        metadata: Optional[Dict[str, Any]] = {}
    
    class VerificationRequest(BaseModel):
        text: Optional[str] = None
        input_type: InputType
        file_url: Optional[str] = None
        patient_id: Optional[str] = None
        context: Optional[Dict[str, Any]] = {}
    
    class VerificationResponse(BaseModel):
        medications: List[Medication] = []
        extracted_text: Optional[str] = None
        processing_time: float
        accuracy_score: Optional[float] = None
        request_id: str
        timestamp: datetime = Field(default_factory=datetime.now)
    
    class ReconciliationRequest(BaseModel):
        current_medications: List[Medication]
        new_medications: List[Medication]
        patient_id: Optional[str] = None
    
    class ReconciliationResult(BaseModel):
        added: List[Medication] = []
        removed: List[Medication] = []
        modified: List[Dict[str, Any]] = []
        conflicts: List[Dict[str, Any]] = []
        processing_time: float
from app.services.ocr_service import OCRService
from app.services.transcription_service import TranscriptionService
from app.services.llm_service import LLMService
from app.services.rag_service import RAGService
from app.services.correction_dictionary import CorrectionDictionary
from app.services.performance_monitor import performance_monitor
from app.agents.medication_agent import MedicationAgent
from app.config import settings
from app.utils.logger import logger
import time
import uuid
import httpx

router = APIRouter()

# Initialize services (lazy initialization to avoid errors at import time)
ocr_service = None
transcription_service = None
rag_service = None
llm_service = None
medication_agent = None
correction_dict = None

def get_services():
    """Lazy initialization of services"""
    global ocr_service, transcription_service, rag_service, llm_service, medication_agent, correction_dict
    
    if rag_service is None:
        rag_service = RAGService()
    
    if llm_service is None:
        llm_service = LLMService(google_api_key=settings.google_api_key, rag_service=rag_service)
    
    if correction_dict is None:
        correction_dict = CorrectionDictionary()
    
    if ocr_service is None:
        # Pass LLM service and correction dictionary to OCR for error correction
        ocr_service = OCRService(
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
            region_name=settings.aws_region,
            llm_service=llm_service,
            correction_dict=correction_dict
        )
    
    if transcription_service is None:
        transcription_service = TranscriptionService(
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
            region_name=settings.aws_region
        )
    
    if medication_agent is None:
        medication_agent = MedicationAgent(llm_service=llm_service, rag_service=rag_service)
    
    return ocr_service, transcription_service, rag_service, llm_service, medication_agent


@router.post("/verify", response_model=VerificationResponse)
async def verify_medication(
    request: VerificationRequest,
    background_tasks: BackgroundTasks
):
    """
    Verify medications from text, image, or audio input
    """
    ocr_svc, trans_svc, rag_svc, llm_svc, agent = get_services()
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    try:
        extracted_text = None
        medications = []
        
        # Process based on input type
        if request.input_type == InputType.HANDWRITTEN or request.input_type == InputType.PDF:
            if not request.file_url:
                raise HTTPException(status_code=400, detail="File URL required for image/PDF input")
            # In production, download file from URL
            # For demo, we'll use text if provided
            if request.text:
                extracted_text = request.text
            else:
                raise HTTPException(status_code=400, detail="Text or file required")
        
        elif request.input_type == InputType.AUDIO:
            if not request.file_url:
                raise HTTPException(status_code=400, detail="File URL required for audio input")
            # In production, download and transcribe audio
            # For demo, use text if provided
            if request.text:
                extracted_text = request.text
            else:
                raise HTTPException(status_code=400, detail="Text or file required")
        
        else:  # TYPED
            if not request.text:
                raise HTTPException(status_code=400, detail="Text required for typed input")
            extracted_text = request.text
        
        # Use agent to extract and verify medications
        agent_result = await agent.route_and_process(
            extracted_text,
            context=request.context
        )
        
        if agent_result.get("task_type") == "EXTRACT":
            medications = agent_result.get("medications", [])
        else:
            # If routing didn't result in extraction, extract directly
            medications = await llm_svc.extract_medications(extracted_text)
        
        processing_time = time.time() - start_time
        
        # Track performance
        performance_monitor.track_request(
            endpoint="/verify",
            method="POST",
            response_time=processing_time,
            status_code=200,
            metadata={"medication_count": len(medications), "input_type": request.input_type}
        )
        
        # Send to Django for storage (async)
        if settings.django_base_url:
            background_tasks.add_task(
                send_to_django,
                medications,
                request_id,
                request.patient_id
            )
        
        response = VerificationResponse(
            medications=medications,
            extracted_text=extracted_text,
            processing_time=processing_time,
            request_id=request_id
        )
        
        return response
        
    except Exception as e:
        processing_time = time.time() - start_time
        logger.error("verification_error", error=str(e), request_id=request_id)
        
        performance_monitor.track_request(
            endpoint="/verify",
            method="POST",
            response_time=processing_time,
            status_code=500,
            metadata={"error": str(e)}
        )
        
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/verify/upload")
async def verify_upload(
    file: UploadFile = File(...),
    input_type: str = "handwritten",
    patient_id: Optional[str] = None,
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """
    Upload file (image, PDF, or audio) for medication verification
    """
    ocr_svc, trans_svc, rag_svc, llm_svc, agent = get_services()
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    try:
        file_bytes = await file.read()
        extracted_text = None
        
        # Process based on file type
        if input_type in ["handwritten", "pdf", "typed"]:
            # Use OCR service
            try:
                ocr_result = await ocr_svc.extract_text_from_image(file_bytes)
                extracted_text = ocr_result.get("extracted_text", "")
                
                logger.info(
                    "ocr_complete",
                    request_id=request_id,
                    text_length=len(extracted_text),
                    confidence=ocr_result.get("confidence_score", 0)
                )
            except Exception as ocr_error:
                logger.error("ocr_error", error=str(ocr_error), request_id=request_id)
                # Return a helpful error message
                raise HTTPException(
                    status_code=500, 
                    detail=f"OCR processing failed: {str(ocr_error)}. Please check AWS credentials and Textract access."
                )
        
        elif input_type == "audio":
            # Use transcription service
            transcription_result = await trans_svc.transcribe_audio_file(file_bytes)
            extracted_text = transcription_result.get("transcribed_text", "")
            
            logger.info(
                "transcription_complete",
                request_id=request_id,
                text_length=len(extracted_text)
            )
        
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported input type: {input_type}")
        
        # Extract medications using agent
        agent_result = await agent.route_and_process(extracted_text)
        medications = agent_result.get("medications", [])
        
        if not medications:
            # Fallback: direct extraction
            medications = await llm_svc.extract_medications(extracted_text)
        
        processing_time = time.time() - start_time
        
        # Track performance
        performance_monitor.track_request(
            endpoint="/verify/upload",
            method="POST",
            response_time=processing_time,
            status_code=200,
            metadata={
                "medication_count": len(medications),
                "input_type": input_type,
                "file_size": len(file_bytes)
            }
        )
        
        # Send to Django for storage (async)
        if settings.django_base_url:
            background_tasks.add_task(
                send_to_django,
                medications,
                request_id,
                patient_id
            )
        
        response = VerificationResponse(
            medications=medications,
            extracted_text=extracted_text,
            processing_time=processing_time,
            request_id=request_id
        )
        
        return response
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        processing_time = time.time() - start_time
        error_msg = str(e)
        logger.error("upload_verification_error", error=error_msg, request_id=request_id, error_type=type(e).__name__)
        
        # Provide more helpful error messages
        if "AWS" in error_msg or "Textract" in error_msg or "boto3" in error_msg:
            error_detail = f"AWS Textract error: {error_msg}. Please verify AWS credentials in .env file."
        elif "GOOGLE_API_KEY" in error_msg or "Gemini" in error_msg:
            error_detail = f"LLM error: {error_msg}. Please verify Google API key in .env file."
        else:
            error_detail = f"Processing error: {error_msg}"
        
        performance_monitor.track_request(
            endpoint="/verify/upload",
            method="POST",
            response_time=processing_time,
            status_code=500,
            metadata={"error": error_msg}
        )
        
        raise HTTPException(status_code=500, detail=error_detail)


@router.post("/reconcile", response_model=ReconciliationResult)
async def reconcile_medications(request: ReconciliationRequest):
    """
    Reconcile medication lists
    """
    ocr_svc, trans_svc, rag_svc, llm_svc, agent = get_services()
    start_time = time.time()
    
    try:
        # Use agent for reconciliation
        context = {
            "current_medications": request.current_medications,
            "new_medications": request.new_medications
        }
        
        # Convert to dict for agent
        current_dicts = [med.dict() for med in request.current_medications]
        new_dicts = [med.dict() for med in request.new_medications]
        
        agent_result = await agent.route_and_process(
            f"Reconcile current medications: {current_dicts} with new medications: {new_dicts}",
            context={"current_medications": current_dicts, "new_medications": new_dicts}
        )
        
        processing_time = time.time() - start_time
        
        result = ReconciliationResult(
            added=agent_result.get("added", []),
            removed=agent_result.get("removed", []),
            processing_time=processing_time
        )
        
        return result
        
    except Exception as e:
        logger.error("reconciliation_error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics")
async def get_metrics():
    """Get performance metrics"""
    return performance_monitor.get_metrics_summary()


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "fastapi"}


@router.post("/verify/batch")
async def verify_batch_upload(
    files: list[UploadFile] = File(...),
    input_type: str = "handwritten",
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """
    Batch process multiple files for medication verification
    """
    ocr_svc, trans_svc, rag_svc, llm_svc, agent = get_services()
    start_time = time.time()
    batch_id = str(uuid.uuid4())
    
    results = []
    
    try:
        for idx, file in enumerate(files):
            file_id = f"{batch_id}_{idx}"
            try:
                file_bytes = await file.read()
                extracted_text = None
                
                # Process based on file type
                if input_type in ["handwritten", "pdf", "typed"]:
                    ocr_result = await ocr_svc.extract_text_from_image(file_bytes)
                    extracted_text = ocr_result.get("extracted_text", "")
                elif input_type == "audio":
                    transcription_result = await trans_svc.transcribe_audio_file(file_bytes)
                    extracted_text = transcription_result.get("transcribed_text", "")
                else:
                    results.append({
                        "filename": file.filename,
                        "status": "error",
                        "error": f"Unsupported input type: {input_type}"
                    })
                    continue
                
                # Extract medications
                agent_result = await agent.route_and_process(extracted_text)
                medications = agent_result.get("medications", [])
                
                if not medications:
                    medications = await llm_svc.extract_medications(extracted_text)
                
                results.append({
                    "filename": file.filename,
                    "status": "success",
                    "medications": medications,
                    "medication_count": len(medications),
                    "extracted_text_length": len(extracted_text),
                    "ocr_confidence": ocr_result.get("confidence_score") if input_type in ["handwritten", "pdf", "typed"] else None,
                    "correction_applied": ocr_result.get("correction_applied") if input_type in ["handwritten", "pdf", "typed"] else None
                })
                
            except Exception as e:
                logger.error("batch_item_error", error=str(e), filename=file.filename, batch_id=batch_id)
                results.append({
                    "filename": file.filename,
                    "status": "error",
                    "error": str(e)
                })
        
        processing_time = time.time() - start_time
        
        # Track performance
        performance_monitor.track_request(
            endpoint="/verify/batch",
            method="POST",
            response_time=processing_time,
            status_code=200,
            metadata={
                "file_count": len(files),
                "successful": sum(1 for r in results if r.get("status") == "success"),
                "failed": sum(1 for r in results if r.get("status") == "error")
            }
        )
        
        return {
            "batch_id": batch_id,
            "total_files": len(files),
            "successful": sum(1 for r in results if r.get("status") == "success"),
            "failed": sum(1 for r in results if r.get("status") == "error"),
            "processing_time": processing_time,
            "results": results
        }
        
    except Exception as e:
        processing_time = time.time() - start_time
        logger.error("batch_verification_error", error=str(e), batch_id=batch_id)
        raise HTTPException(status_code=500, detail=f"Batch processing error: {str(e)}")


async def send_to_django(medications: list, request_id: str, patient_id: Optional[str]):
    """Send verification results to Django backend for storage"""
    if not settings.django_base_url:
        return
    
    try:
        async with httpx.AsyncClient() as client:
            medication_dicts = [med.dict() if hasattr(med, 'dict') else med for med in medications]
            response = await client.post(
                f"{settings.django_base_url}/api/verifications/",
                json={
                    "request_id": request_id,
                    "patient_id": patient_id,
                    "medications": medication_dicts
                },
                timeout=10.0
            )
            response.raise_for_status()
            logger.info("django_sync_success", request_id=request_id)
    except Exception as e:
        logger.error("django_sync_error", error=str(e), request_id=request_id)

