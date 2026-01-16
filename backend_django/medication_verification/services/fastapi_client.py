"""
FastAPI integration client for Django
"""
import httpx
from typing import Dict, Any, Optional
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class FastAPIClient:
    """Client for communicating with FastAPI service"""
    
    def __init__(self, base_url: Optional[str] = None):
        """Initialize FastAPI client"""
        self.base_url = base_url or getattr(settings, 'FASTAPI_BASE_URL', 'http://localhost:8000')
        self.timeout = 30.0
    
    async def verify_medication(
        self,
        text: str,
        input_type: str = "typed",
        patient_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send verification request to FastAPI
        
        Args:
            text: Text to verify
            input_type: Type of input
            patient_id: Optional patient ID
            
        Returns:
            Verification result
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/verify",
                    json={
                        "text": text,
                        "input_type": input_type,
                        "patient_id": patient_id
                    }
                )
                response.raise_for_status()
                return response.json()
        except httpx.RequestError as e:
            logger.error("fastapi_request_error", error=str(e))
            raise
        except httpx.HTTPStatusError as e:
            logger.error("fastapi_http_error", status_code=e.response.status_code, error=str(e))
            raise
    
    async def reconcile_medications(
        self,
        current_medications: list,
        new_medications: list
    ) -> Dict[str, Any]:
        """
        Send reconciliation request to FastAPI
        
        Args:
            current_medications: Current medication list
            new_medications: New medication list
            
        Returns:
            Reconciliation result
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/reconcile",
                    json={
                        "current_medications": current_medications,
                        "new_medications": new_medications
                    }
                )
                response.raise_for_status()
                return response.json()
        except httpx.RequestError as e:
            logger.error("fastapi_reconciliation_error", error=str(e))
            raise

