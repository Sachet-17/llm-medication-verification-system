"""
Shared data schemas for medication verification system
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class MedicationStatus(str, Enum):
    """Medication verification status"""
    PENDING = "pending"
    VERIFIED = "verified"
    CONFLICT = "conflict"
    INVALID = "invalid"


class InputType(str, Enum):
    """Input type for processing"""
    HANDWRITTEN = "handwritten"
    TYPED = "typed"
    AUDIO = "audio"
    PDF = "pdf"


class Medication(BaseModel):
    """Medication data model"""
    name: str = Field(..., description="Medication name")
    dosage: Optional[str] = Field(None, description="Dosage information")
    frequency: Optional[str] = Field(None, description="Frequency of administration")
    route: Optional[str] = Field(None, description="Route of administration")
    duration: Optional[str] = Field(None, description="Duration of treatment")
    instructions: Optional[str] = Field(None, description="Additional instructions")
    status: MedicationStatus = Field(default=MedicationStatus.PENDING)
    confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="Extraction confidence")
    extracted_from: Optional[str] = Field(None, description="Source text/image")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class VerificationRequest(BaseModel):
    """Request for medication verification"""
    text: Optional[str] = Field(None, description="Text to extract medications from")
    input_type: InputType = Field(..., description="Type of input")
    file_url: Optional[str] = Field(None, description="URL to uploaded file")
    patient_id: Optional[str] = Field(None, description="Patient identifier")
    context: Optional[Dict[str, Any]] = Field(default_factory=dict)


class VerificationResponse(BaseModel):
    """Response from medication verification"""
    medications: List[Medication] = Field(default_factory=list)
    extracted_text: Optional[str] = Field(None, description="Extracted text from input")
    processing_time: float = Field(..., description="Processing time in seconds")
    accuracy_score: Optional[float] = Field(None, ge=0.0, le=1.0)
    request_id: str = Field(..., description="Unique request identifier")
    timestamp: datetime = Field(default_factory=datetime.now)


class ReconciliationRequest(BaseModel):
    """Request for medication reconciliation"""
    current_medications: List[Medication] = Field(..., description="Current medication list")
    new_medications: List[Medication] = Field(..., description="New medication list")
    patient_id: Optional[str] = Field(None, description="Patient identifier")


class ReconciliationResult(BaseModel):
    """Medication reconciliation result"""
    added: List[Medication] = Field(default_factory=list)
    removed: List[Medication] = Field(default_factory=list)
    modified: List[Dict[str, Any]] = Field(default_factory=list)
    conflicts: List[Dict[str, Any]] = Field(default_factory=list)
    processing_time: float = Field(..., description="Processing time in seconds")


class PerformanceMetrics(BaseModel):
    """Performance metrics for monitoring"""
    endpoint: str
    method: str
    response_time: float
    status_code: int
    timestamp: datetime = Field(default_factory=datetime.now)
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)

