"""
LLM Service using Google Gemini via LangChain
"""
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain.schema import HumanMessage, SystemMessage
from typing import List, Dict, Any, Optional
from app.utils.logger import logger, log_performance
from app.services.rag_service import RAGService
import json
import re


class LLMService:
    """Service for LLM interactions using Google Gemini"""
    
    def __init__(self, google_api_key: str, rag_service: Optional[RAGService] = None):
        """Initialize LLM service with Gemini"""
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=google_api_key,
            temperature=0.3  # Lower temperature for more consistent, factual responses
        )
        self.rag_service = rag_service or RAGService()
        logger.info("llm_service_initialized", model="gemini-pro")
    
    @log_performance
    async def extract_medications(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract medications from text using LLM
        
        Args:
            text: Input text containing medication information
            
        Returns:
            List of extracted medications with details
        """
        # Enhance with RAG context if medications are mentioned
        enhanced_text = self._enhance_with_rag_context(text)
        
        prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(
                """You are a medical information extraction system. Extract medication information from clinical text.
                
                Extract the following information for each medication:
                - name: Medication name
                - dosage: Dosage amount and unit
                - frequency: How often to take (e.g., "twice daily", "once daily")
                - route: Route of administration (e.g., "oral", "IV", "topical")
                - duration: Duration of treatment if mentioned
                - instructions: Any additional instructions
                
                Return a JSON array of medications. Be accurate and extract only confirmed medication information.
                If information is unclear or missing, use null for that field.
                
                Format: [{{"name": "...", "dosage": "...", "frequency": "...", "route": "...", "duration": "...", "instructions": "..."}}]
                """
            ),
            HumanMessagePromptTemplate.from_template("Extract medications from this text:\n\n{text}")
        ])
        
        try:
            messages = prompt.format_messages(text=enhanced_text)
            response = await self.llm.ainvoke(messages)
            
            # Parse JSON response
            response_text = response.content.strip()
            
            # Extract JSON from response (handle markdown code blocks)
            json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
            if json_match:
                medications = json.loads(json_match.group())
            else:
                # Try to parse entire response
                medications = json.loads(response_text)
            
            # Validate and enhance with RAG
            enhanced_medications = []
            for med in medications:
                if isinstance(med, dict) and med.get("name"):
                    # Enhance with knowledge base information
                    rag_info = self.rag_service.retrieve_medication_info(med["name"])
                    if rag_info:
                        med["rag_enhanced"] = True
                        med["knowledge_base_info"] = {
                            "generic_name": rag_info.get("generic_name"),
                            "common_dosages": rag_info.get("common_dosages", []),
                            "indications": rag_info.get("indications", [])
                        }
                    enhanced_medications.append(med)
            
            logger.info("medications_extracted", count=len(enhanced_medications))
            return enhanced_medications
            
        except json.JSONDecodeError as e:
            logger.error("llm_json_parse_error", error=str(e), response=response_text if 'response_text' in locals() else None)
            # Fallback: try to extract medications manually
            return self._fallback_extraction(text)
        except Exception as e:
            logger.error("llm_extraction_error", error=str(e))
            raise
    
    @log_performance
    async def validate_medication(self, medication: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate medication information against knowledge base
        
        Args:
            medication: Medication dictionary to validate
            
        Returns:
            Validation result with confidence and warnings
        """
        med_name = medication.get("name", "")
        rag_info = self.rag_service.retrieve_medication_info(med_name)
        
        if not rag_info:
            return {
                "is_valid": False,
                "confidence": 0.3,
                "warnings": [f"Medication '{med_name}' not found in knowledge base"],
                "suggestions": []
            }
        
        warnings = []
        suggestions = []
        
        # Validate dosage
        dosage = medication.get("dosage", "").lower()
        if dosage:
            common_dosages = [d.lower() for d in rag_info.get("common_dosages", [])]
            if dosage not in common_dosages:
                warnings.append(f"Dosage '{medication.get('dosage')}' may be unusual. Common dosages: {', '.join(rag_info.get('common_dosages', []))}")
        
        # Validate frequency
        frequency = medication.get("frequency", "").lower()
        if frequency:
            common_frequencies = [f.lower() for f in rag_info.get("common_frequencies", [])]
            if not any(cf in frequency for cf in common_frequencies):
                suggestions.append(f"Common frequencies: {', '.join(rag_info.get('common_frequencies', []))}")
        
        # Check contraindications
        contraindications = rag_info.get("contraindications", [])
        if contraindications:
            warnings.append(f"Contraindications: {', '.join(contraindications)}")
        
        confidence = 0.9 if not warnings else 0.7
        
        return {
            "is_valid": True,
            "confidence": confidence,
            "warnings": warnings,
            "suggestions": suggestions,
            "knowledge_base_match": rag_info
        }
    
    @log_performance
    async def answer_medication_query(self, query: str, context: Optional[str] = None) -> str:
        """
        Answer questions about medications using LLM and RAG
        
        Args:
            query: User question about medications
            context: Optional context text
            
        Returns:
            Answer string
        """
        # Retrieve relevant medication information
        relevant_meds = self.rag_service.search_medications(query, limit=3)
        rag_context = "\n\n".join([
            self.rag_service.get_medication_context(med["name"])
            for med in relevant_meds
        ])
        
        prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(
                """You are a medical assistant helping with medication information.
                Use the provided medication knowledge base information to answer questions accurately.
                If you don't know something, say so. Always prioritize safety and accuracy.
                """
            ),
            HumanMessagePromptTemplate.from_template(
                """Context from knowledge base:
{rag_context}

{context_text}

User question: {query}

Provide a helpful and accurate answer."""
            )
        ])
        
        context_text = f"\nAdditional context: {context}" if context else ""
        
        messages = prompt.format_messages(
            rag_context=rag_context,
            context_text=context_text,
            query=query
        )
        
        response = await self.llm.ainvoke(messages)
        return response.content
    
    def _enhance_with_rag_context(self, text: str) -> str:
        """Enhance input text with RAG context from knowledge base"""
        # Extract potential medication names (simple heuristic)
        words = text.lower().split()
        potential_meds = []
        
        for med in self.rag_service.medication_db.get("medications", []):
            med_name_lower = med["name"].lower()
            if med_name_lower in text.lower():
                potential_meds.append(med["name"])
        
        if potential_meds:
            rag_context = "\n\nRelevant medication information:\n"
            for med_name in potential_meds[:3]:  # Limit to 3 to avoid token limits
                rag_context += self.rag_service.get_medication_context(med_name) + "\n\n"
            
            return f"{text}\n\n{rag_context}"
        
        return text
    
    @log_performance
    async def correct_ocr_errors(self, ocr_text: str, is_handwritten: bool = True) -> str:
        """
        Correct OCR errors in extracted text using LLM with medical context
        
        Args:
            ocr_text: Text extracted from OCR (may contain errors)
            is_handwritten: Whether the text is from handwritten source
            
        Returns:
            Corrected text string
        """
        prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(
                """You are a medical text correction system. Your task is to correct OCR errors in prescription text.
                
                Common OCR errors in handwritten prescriptions:
                - Character confusion (e.g., '0' vs 'O', '1' vs 'l', 'rn' vs 'm')
                - Spacing issues (missing or extra spaces)
                - Medication name misspellings
                - Dosage unit errors (mg, ml, etc.)
                
                Rules:
                1. Preserve medical terminology and medication names accurately
                2. Fix obvious OCR character recognition errors
                3. Correct spacing while preserving meaning
                4. Keep dosage numbers and units accurate
                5. Maintain prescription format and structure
                6. Do NOT add information that wasn't in the original text
                7. If text is unclear, preserve it as-is rather than guessing
                
                Return ONLY the corrected text, no explanations or additional text.
                """
            ),
            HumanMessagePromptTemplate.from_template(
                """Correct the OCR errors in this {source_type} prescription text:

{ocr_text}

Provide the corrected text:"""
            )
        ])
        
        source_type = "handwritten" if is_handwritten else "typed"
        
        try:
            messages = prompt.format_messages(ocr_text=ocr_text, source_type=source_type)
            response = await self.llm.ainvoke(messages)
            corrected_text = response.content.strip()
            
            logger.info(
                "ocr_correction_complete",
                original_length=len(ocr_text),
                corrected_length=len(corrected_text),
                is_handwritten=is_handwritten
            )
            
            return corrected_text
            
        except Exception as e:
            logger.error("ocr_correction_error", error=str(e))
            # Return original text if correction fails
            return ocr_text
    
    def _fallback_extraction(self, text: str) -> List[Dict[str, Any]]:
        """Fallback extraction method if LLM JSON parsing fails"""
        # Simple regex-based extraction as fallback
        medications = []
        
        # Look for medication names in knowledge base
        for med in self.rag_service.medication_db.get("medications", []):
            if med["name"].lower() in text.lower():
                medications.append({
                    "name": med["name"],
                    "dosage": None,
                    "frequency": None,
                    "route": None,
                    "duration": None,
                    "instructions": None,
                    "extraction_method": "fallback"
                })
        
        return medications

