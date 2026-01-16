"""
OCR Service using AWS Textract for handwritten and typed text extraction
"""
import boto3
import json
from typing import Optional, Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from app.services.llm_service import LLMService
    from app.services.correction_dictionary import CorrectionDictionary
from botocore.exceptions import ClientError
from app.utils.logger import logger, log_performance
import time


class OCRService:
    """Service for extracting text from documents using AWS Textract"""
    
    def __init__(self, aws_access_key_id: str, aws_secret_access_key: str, region_name: str = "us-east-1", llm_service: Optional[Any] = None, correction_dict: Optional[Any] = None):
        """Initialize AWS Textract client"""
        self.textract = boto3.client(
            'textract',
            aws_access_key_id=aws_access_key_id,
            aws_secret_access_key=aws_secret_access_key,
            region_name=region_name
        )
        self.region = region_name
        self.llm_service = llm_service  # Optional LLM service for OCR error correction
        self.correction_dict = correction_dict  # Learned correction dictionary
        self.correction_threshold = 0.85  # Apply correction if confidence below this
    
    @log_performance
    async def extract_text_from_image(self, image_bytes: bytes) -> Dict[str, Any]:
        """
        Extract text from an image using AWS Textract
        
        Args:
            image_bytes: Image file bytes
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            start_time = time.time()
            
            # Use detect_document_text for general text extraction
            response = self.textract.detect_document_text(
                Document={'Bytes': image_bytes}
            )
            
            # Extract text blocks
            text_blocks = []
            full_text = []
            
            for block in response.get('Blocks', []):
                if block['BlockType'] == 'LINE':
                    text = block.get('Text', '')
                    if text:
                        text_blocks.append({
                            'text': text,
                            'confidence': block.get('Confidence', 0) / 100.0,
                            'geometry': block.get('Geometry', {})
                        })
                        full_text.append(text)
            
            extracted_text = ' '.join(full_text)
            processing_time = time.time() - start_time
            
            # Calculate average confidence
            avg_confidence = (
                sum(block['confidence'] for block in text_blocks) / len(text_blocks)
                if text_blocks else 0.0
            )
            
            is_handwritten = self._detect_handwriting(response)
            
            # Apply learned corrections first (fast, dictionary-based)
            corrected_text = extracted_text
            dictionary_corrections = []
            if self.correction_dict:
                try:
                    corrected_text, dictionary_corrections = self.correction_dict.apply_corrections(extracted_text)
                    if dictionary_corrections:
                        logger.info(
                            "dictionary_corrections_applied",
                            count=len(dictionary_corrections),
                            corrections=dictionary_corrections
                        )
                except Exception as e:
                    logger.warning("dictionary_correction_failed", error=str(e))
            
            # Apply LLM correction if confidence is low or text is handwritten
            llm_correction_applied = False
            if self.llm_service and (avg_confidence < self.correction_threshold or is_handwritten):
                try:
                    llm_corrected = await self.llm_service.correct_ocr_errors(corrected_text, is_handwritten)
                    llm_correction_applied = llm_corrected != corrected_text
                    if llm_correction_applied:
                        corrected_text = llm_corrected
                        logger.info(
                            "llm_correction_applied",
                            original_length=len(extracted_text),
                            corrected_length=len(corrected_text),
                            confidence=avg_confidence
                        )
                except Exception as e:
                    logger.warning("llm_correction_failed", error=str(e))
                    # Continue with dictionary-corrected text if LLM fails
            
            correction_applied = len(dictionary_corrections) > 0 or llm_correction_applied
            
            result = {
                'extracted_text': corrected_text,
                'original_text': extracted_text,  # Keep original for comparison
                'text_blocks': text_blocks,
                'confidence_score': avg_confidence,
                'processing_time': processing_time,
                'block_count': len(text_blocks),
                'is_handwritten': is_handwritten,
                'correction_applied': correction_applied,
                'dictionary_corrections': dictionary_corrections,
                'llm_correction_applied': llm_correction_applied
            }
            
            logger.info(
                "ocr_extraction",
                text_length=len(corrected_text),
                confidence=avg_confidence,
                processing_time=processing_time,
                is_handwritten=is_handwritten,
                correction_applied=correction_applied
            )
            
            return result
            
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            logger.error(
                "ocr_error",
                error_code=error_code,
                error_message=str(e)
            )
            raise Exception(f"AWS Textract error: {error_code} - {str(e)}")
        except Exception as e:
            logger.error("ocr_unexpected_error", error=str(e))
            raise
    
    @log_performance
    async def extract_form_data(self, image_bytes: bytes) -> Dict[str, Any]:
        """
        Extract form data (key-value pairs) from documents
        
        Args:
            image_bytes: Image file bytes
            
        Returns:
            Dictionary with form fields and values
        """
        try:
            start_time = time.time()
            
            # Use analyze_document for form extraction
            response = self.textract.analyze_document(
                Document={'Bytes': image_bytes},
                FeatureTypes=['FORMS']
            )
            
            # Extract key-value pairs
            form_data = {}
            key_map = {}
            value_map = {}
            
            for block in response.get('Blocks', []):
                if block['BlockType'] == 'KEY_VALUE_SET':
                    entity_type = block.get('EntityTypes', [])
                    if 'KEY' in entity_type:
                        key_map[block['Id']] = block
                    elif 'VALUE' in entity_type:
                        value_map[block['Id']] = block
            
            # Match keys with values
            for key_id, key_block in key_map.items():
                key_text = self._get_text_from_block(key_block, response['Blocks'])
                value_ids = key_block.get('Relationships', [{}])[0].get('Ids', [])
                
                if value_ids:
                    value_text = self._get_text_from_block(
                        value_map.get(value_ids[0], {}),
                        response['Blocks']
                    )
                    form_data[key_text] = value_text
            
            processing_time = time.time() - start_time
            
            result = {
                'form_data': form_data,
                'processing_time': processing_time,
                'field_count': len(form_data)
            }
            
            logger.info(
                "form_extraction",
                field_count=len(form_data),
                processing_time=processing_time
            )
            
            return result
            
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            logger.error("form_extraction_error", error_code=error_code, error_message=str(e))
            raise Exception(f"AWS Textract form extraction error: {error_code} - {str(e)}")
    
    def _get_text_from_block(self, block: Dict, all_blocks: list) -> str:
        """Extract text from a block by following relationships"""
        if not block:
            return ""
        
        text_parts = []
        relationships = block.get('Relationships', [])
        
        for relationship in relationships:
            if relationship['Type'] == 'CHILD':
                for child_id in relationship.get('Ids', []):
                    child_block = next((b for b in all_blocks if b['Id'] == child_id), None)
                    if child_block and child_block.get('Text'):
                        text_parts.append(child_block['Text'])
        
        return ' '.join(text_parts)
    
    def _detect_handwriting(self, response: Dict) -> bool:
        """Detect if text is handwritten based on block characteristics"""
        blocks = response.get('Blocks', [])
        handwritten_count = 0
        total_count = 0
        
        for block in blocks:
            if block['BlockType'] in ['WORD', 'LINE']:
                total_count += 1
                # Textract doesn't directly indicate handwriting, but we can infer
                # from confidence scores (handwritten text typically has lower confidence)
                confidence = block.get('Confidence', 100)
                if confidence < 85:  # Lower confidence might indicate handwriting
                    handwritten_count += 1
        
        # If significant portion has low confidence, likely handwritten
        return (handwritten_count / total_count > 0.3) if total_count > 0 else False

