"""
RAG Service for medication knowledge base retrieval
"""
import json
import os
from typing import List, Dict, Any, Optional
from pathlib import Path
from app.utils.logger import logger, log_performance


class RAGService:
    """Retrieval-Augmented Generation service for medication knowledge base"""
    
    def __init__(self, knowledge_base_path: Optional[str] = None):
        """Initialize RAG service with medication knowledge base"""
        if knowledge_base_path is None:
            # Default to knowledge_base directory
            base_dir = Path(__file__).parent.parent.parent.parent
            knowledge_base_path = str(base_dir / "knowledge_base" / "medication_db.json")
        
        self.knowledge_base_path = knowledge_base_path
        self.medication_db = self._load_knowledge_base()
        logger.info("rag_service_initialized", medication_count=len(self.medication_db.get("medications", [])))
    
    def _load_knowledge_base(self) -> Dict[str, Any]:
        """Load medication knowledge base from JSON file"""
        try:
            with open(self.knowledge_base_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.warning("knowledge_base_not_found", path=self.knowledge_base_path)
            return {"medications": []}
        except json.JSONDecodeError as e:
            logger.error("knowledge_base_parse_error", error=str(e))
            return {"medications": []}
    
    @log_performance
    def retrieve_medication_info(self, medication_name: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve medication information from knowledge base
        
        Args:
            medication_name: Name of the medication to look up
            
        Returns:
            Medication information dictionary or None if not found
        """
        medication_name_lower = medication_name.lower().strip()
        
        for med in self.medication_db.get("medications", []):
            # Check exact name match
            if med["name"].lower() == medication_name_lower:
                logger.info("medication_found", medication=medication_name, match_type="exact")
                return med
            
            # Check generic name match
            if med.get("generic_name", "").lower() == medication_name_lower:
                logger.info("medication_found", medication=medication_name, match_type="generic")
                return med
            
            # Check partial match
            if medication_name_lower in med["name"].lower() or med["name"].lower() in medication_name_lower:
                logger.info("medication_found", medication=medication_name, match_type="partial")
                return med
        
        logger.warning("medication_not_found", medication=medication_name)
        return None
    
    @log_performance
    def search_medications(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Search medications by query string
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of matching medications
        """
        query_lower = query.lower()
        matches = []
        
        for med in self.medication_db.get("medications", []):
            score = 0
            
            # Check name match
            if query_lower in med["name"].lower():
                score += 10
            
            # Check generic name match
            if query_lower in med.get("generic_name", "").lower():
                score += 8
            
            # Check indications
            for indication in med.get("indications", []):
                if query_lower in indication.lower():
                    score += 3
            
            # Check side effects
            for side_effect in med.get("side_effects", []):
                if query_lower in side_effect.lower():
                    score += 2
            
            if score > 0:
                matches.append((score, med))
        
        # Sort by score and return top results
        matches.sort(key=lambda x: x[0], reverse=True)
        results = [med for _, med in matches[:limit]]
        
        logger.info("medication_search", query=query, result_count=len(results))
        return results
    
    @log_performance
    def check_drug_interactions(self, medication_names: List[str]) -> List[Dict[str, Any]]:
        """
        Check for drug interactions between medications
        
        Args:
            medication_names: List of medication names to check
            
        Returns:
            List of interaction warnings
        """
        interactions = []
        medication_info = {}
        
        # Get information for all medications
        for med_name in medication_names:
            med_info = self.retrieve_medication_info(med_name)
            if med_info:
                medication_info[med_name] = med_info
        
        # Check interactions
        for i, med1_name in enumerate(medication_names):
            if med1_name not in medication_info:
                continue
            
            med1_info = medication_info[med1_name]
            med1_interactions = med1_info.get("drug_interactions", [])
            
            for med2_name in medication_names[i+1:]:
                if med2_name not in medication_info:
                    continue
                
                med2_info = medication_info[med2_name]
                
                # Check if med2 is in med1's interaction list
                if med2_info["name"] in med1_interactions or med1_name in med2_info.get("drug_interactions", []):
                    interactions.append({
                        "medication1": med1_name,
                        "medication2": med2_name,
                        "severity": "moderate",  # Could be enhanced with severity levels
                        "note": f"Potential interaction between {med1_name} and {med2_name}"
                    })
        
        if interactions:
            logger.warning("drug_interactions_found", interaction_count=len(interactions))
        else:
            logger.info("no_drug_interactions")
        
        return interactions
    
    def get_medication_context(self, medication_name: str) -> str:
        """
        Get formatted context string for a medication (for LLM prompts)
        
        Args:
            medication_name: Name of the medication
            
        Returns:
            Formatted context string
        """
        med_info = self.retrieve_medication_info(medication_name)
        
        if not med_info:
            return f"No information found for {medication_name}"
        
        context_parts = [
            f"Medication: {med_info['name']}",
            f"Generic Name: {med_info.get('generic_name', 'N/A')}",
            f"Common Dosages: {', '.join(med_info.get('common_dosages', []))}",
            f"Common Frequencies: {', '.join(med_info.get('common_frequencies', []))}",
            f"Indications: {', '.join(med_info.get('indications', []))}",
            f"Contraindications: {', '.join(med_info.get('contraindications', []))}",
            f"Drug Interactions: {', '.join(med_info.get('drug_interactions', []))}",
            f"Side Effects: {', '.join(med_info.get('side_effects', []))}"
        ]
        
        return "\n".join(context_parts)

