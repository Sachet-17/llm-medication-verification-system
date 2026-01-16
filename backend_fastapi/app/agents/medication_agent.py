"""
LangChain Agent for medication verification with prompt-driven routing and memory
"""
from typing import Dict, Any, List, Optional
from app.services.llm_service import LLMService
from app.services.rag_service import RAGService
from app.agents.routing_prompts import (
    ROUTING_PROMPT, EXTRACTION_SYSTEM_PROMPT, VALIDATION_SYSTEM_PROMPT,
    RECONCILIATION_SYSTEM_PROMPT, QUERY_SYSTEM_PROMPT, INTERACTION_CHECK_PROMPT
)
from app.utils.logger import logger, log_performance
import json


class MedicationAgent:
    """LangChain agent for medication verification with memory and routing"""
    
    def __init__(self, llm_service: LLMService, rag_service: RAGService):
        """Initialize medication agent"""
        self.llm_service = llm_service
        self.rag_service = rag_service
        # Simple memory storage
        self.memory = []
        
        logger.info("medication_agent_initialized")
    
    @log_performance
    async def route_and_process(self, input_text: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Route input to appropriate handler and process
        
        Args:
            input_text: User input text
            context: Optional context dictionary
            
        Returns:
            Processing result
        """
        # Determine task type using routing prompt
        task_type = await self._determine_task_type(input_text)
        
        logger.info("task_routed", task_type=task_type, input_length=len(input_text))
        
        # Route to appropriate handler
        if task_type == "EXTRACT":
            return await self._handle_extraction(input_text, context)
        elif task_type == "VALIDATE":
            return await self._handle_validation(input_text, context)
        elif task_type == "RECONCILE":
            return await self._handle_reconciliation(input_text, context)
        elif task_type == "QUERY":
            return await self._handle_query(input_text, context)
        elif task_type == "INTERACTION_CHECK":
            return await self._handle_interaction_check(input_text, context)
        else:
            # Default to extraction
            return await self._handle_extraction(input_text, context)
    
    async def _determine_task_type(self, input_text: str) -> str:
        """Determine task type using prompt-based routing"""
        try:
            messages = ROUTING_PROMPT.format_messages(input=input_text)
            response = await self.llm_service.llm.ainvoke(messages)
            task_type = response.content.strip().upper()
            
            # Validate task type
            valid_types = ["EXTRACT", "VALIDATE", "RECONCILE", "QUERY", "INTERACTION_CHECK"]
            if task_type in valid_types:
                return task_type
            else:
                # Default to EXTRACT if unclear
                return "EXTRACT"
        except Exception as e:
            logger.error("routing_error", error=str(e))
            return "EXTRACT"  # Default fallback
    
    async def _handle_extraction(self, input_text: str, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Handle medication extraction task"""
        medications = await self.llm_service.extract_medications(input_text)
        return {
            "task_type": "EXTRACT",
            "medications": medications,
            "count": len(medications)
        }
    
    async def _handle_validation(self, input_text: str, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Handle medication validation task"""
        # Try to extract medication from input first
        medications = await self.llm_service.extract_medications(input_text)
        
        if not medications:
            return {
                "task_type": "VALIDATE",
                "error": "No medications found in input"
            }
        
        # Validate each medication
        validation_results = []
        for med in medications:
            result = await self.llm_service.validate_medication(med)
            validation_results.append({
                "medication": med,
                "validation": result
            })
        
        return {
            "task_type": "VALIDATE",
            "results": validation_results
        }
    
    async def _handle_reconciliation(self, input_text: str, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Handle medication reconciliation task"""
        # This would typically receive structured medication lists
        # For now, extract from text and compare
        if context and "current_medications" in context and "new_medications" in context:
            current = context["current_medications"]
            new = context["new_medications"]
        else:
            # Try to extract from text
            medications = await self.llm_service.extract_medications(input_text)
            return {
                "task_type": "RECONCILE",
                "error": "Reconciliation requires current and new medication lists",
                "extracted_medications": medications
            }
        
        # Perform reconciliation
        added = [m for m in new if m not in current]
        removed = [m for m in current if m not in new]
        
        return {
            "task_type": "RECONCILE",
            "added": added,
            "removed": removed,
            "current_count": len(current),
            "new_count": len(new)
        }
    
    async def _handle_query(self, input_text: str, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Handle medication query task"""
        answer = await self.llm_service.answer_medication_query(
            input_text,
            context.get("additional_context") if context else None
        )
        return {
            "task_type": "QUERY",
            "answer": answer,
            "query": input_text
        }
    
    async def _handle_interaction_check(self, input_text: str, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Handle drug interaction check task"""
        # Extract medication names
        medications = await self.llm_service.extract_medications(input_text)
        medication_names = [m.get("name") for m in medications if m.get("name")]
        
        if not medication_names:
            return {
                "task_type": "INTERACTION_CHECK",
                "error": "No medications found for interaction check"
            }
        
        # Check interactions
        interactions = self.rag_service.check_drug_interactions(medication_names)
        
        return {
            "task_type": "INTERACTION_CHECK",
            "medications": medication_names,
            "interactions": interactions,
            "interaction_count": len(interactions)
        }
    
    # Tool functions
    def _extract_medications_tool(self, text: str) -> str:
        """Tool for extracting medications"""
        import asyncio
        try:
            medications = asyncio.run(self.llm_service.extract_medications(text))
            return json.dumps(medications, indent=2)
        except Exception as e:
            return f"Error: {str(e)}"
    
    def _validate_medication_tool(self, medication_json: str) -> str:
        """Tool for validating medication"""
        import asyncio
        try:
            medication = json.loads(medication_json)
            result = asyncio.run(self.llm_service.validate_medication(medication))
            return json.dumps(result, indent=2)
        except Exception as e:
            return f"Error: {str(e)}"
    
    def _reconcile_medications_tool(self, reconciliation_json: str) -> str:
        """Tool for reconciling medications"""
        try:
            data = json.loads(reconciliation_json)
            current = data.get("current", [])
            new = data.get("new", [])
            
            added = [m for m in new if m not in current]
            removed = [m for m in current if m not in new]
            
            return json.dumps({
                "added": added,
                "removed": removed
            }, indent=2)
        except Exception as e:
            return f"Error: {str(e)}"
    
    def _query_knowledge_base_tool(self, query: str) -> str:
        """Tool for querying knowledge base"""
        import asyncio
        try:
            answer = asyncio.run(self.llm_service.answer_medication_query(query))
            return answer
        except Exception as e:
            return f"Error: {str(e)}"
    
    def _check_interactions_tool(self, medications_json: str) -> str:
        """Tool for checking drug interactions"""
        try:
            medication_names = json.loads(medications_json)
            interactions = self.rag_service.check_drug_interactions(medication_names)
            return json.dumps(interactions, indent=2)
        except Exception as e:
            return f"Error: {str(e)}"

