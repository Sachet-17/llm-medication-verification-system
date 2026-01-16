"""
Correction Dictionary Service - Learns from OCR errors and corrections
"""
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from collections import defaultdict
from app.utils.logger import logger
import difflib


class CorrectionDictionary:
    """Dictionary that learns OCR error patterns and corrections"""
    
    def __init__(self, dictionary_path: Optional[str] = None):
        """Initialize correction dictionary"""
        if dictionary_path is None:
            base_dir = Path(__file__).parent.parent.parent.parent
            dictionary_path = str(base_dir / "knowledge_base" / "ocr_corrections.json")
        
        self.dictionary_path = Path(dictionary_path)
        self.dictionary_path.parent.mkdir(parents=True, exist_ok=True)
        self.corrections = self._load_dictionary()
        logger.info("correction_dictionary_initialized", entry_count=len(self.corrections))
    
    def _load_dictionary(self) -> Dict[str, Dict]:
        """Load correction dictionary from file"""
        if not self.dictionary_path.exists():
            return {
                "word_corrections": {},  # Direct word mappings
                "pattern_corrections": {},  # Pattern-based corrections
                "medication_corrections": {},  # Medication-specific corrections
                "statistics": {
                    "total_corrections": 0,
                    "medication_corrections": 0,
                    "common_errors": {}
                }
            }
        
        try:
            with open(self.dictionary_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError) as e:
            logger.warning("correction_dictionary_load_error", error=str(e))
            return {
                "word_corrections": {},
                "pattern_corrections": {},
                "medication_corrections": {},
                "statistics": {
                    "total_corrections": 0,
                    "medication_corrections": 0,
                    "common_errors": {}
                }
            }
    
    def save_dictionary(self):
        """Save correction dictionary to file"""
        try:
            with open(self.dictionary_path, 'w', encoding='utf-8') as f:
                json.dump(self.corrections, f, indent=2, ensure_ascii=False)
            logger.info("correction_dictionary_saved", path=str(self.dictionary_path))
        except Exception as e:
            logger.error("correction_dictionary_save_error", error=str(e))
    
    def learn_correction(self, original: str, corrected: str, context: Optional[str] = None):
        """
        Learn a correction pattern from original and corrected text
        
        Args:
            original: Original OCR text (with error)
            corrected: Corrected text
            context: Optional context (e.g., "medication", "dosage")
        """
        if original == corrected or not original.strip() or not corrected.strip():
            return
        
        # Extract word-level corrections
        original_words = original.lower().split()
        corrected_words = corrected.lower().split()
        
        # Find differences
        diff = list(difflib.unified_diff(original_words, corrected_words, lineterm=''))
        
        # Store word-level corrections
        for i, (orig_word, corr_word) in enumerate(zip(original_words, corrected_words)):
            if orig_word != corr_word and len(orig_word) > 2:  # Ignore very short words
                if orig_word not in self.corrections["word_corrections"]:
                    self.corrections["word_corrections"][orig_word] = {
                        "corrections": {},
                        "count": 0
                    }
                
                if corr_word not in self.corrections["word_corrections"][orig_word]["corrections"]:
                    self.corrections["word_corrections"][orig_word]["corrections"][corr_word] = 0
                
                self.corrections["word_corrections"][orig_word]["corrections"][corr_word] += 1
                self.corrections["word_corrections"][orig_word]["count"] += 1
        
        # Store medication-specific corrections if context indicates
        if context and "medication" in context.lower():
            if original not in self.corrections["medication_corrections"]:
                self.corrections["medication_corrections"][original] = {
                    "corrected": corrected,
                    "count": 0
                }
            self.corrections["medication_corrections"][original]["count"] += 1
        
        # Update statistics
        self.corrections["statistics"]["total_corrections"] += 1
        if context and "medication" in context.lower():
            self.corrections["statistics"]["medication_corrections"] += 1
        
        # Track common errors
        error_key = f"{original} -> {corrected}"
        if error_key not in self.corrections["statistics"]["common_errors"]:
            self.corrections["statistics"]["common_errors"][error_key] = 0
        self.corrections["statistics"]["common_errors"][error_key] += 1
    
    def apply_corrections(self, text: str) -> Tuple[str, List[str]]:
        """
        Apply learned corrections to text
        
        Returns:
            Tuple of (corrected_text, applied_corrections_list)
        """
        words = text.split()
        corrected_words = []
        applied = []
        
        for word in words:
            word_lower = word.lower()
            
            # Check medication corrections first (most specific)
            if word_lower in self.corrections["medication_corrections"]:
                correction = self.corrections["medication_corrections"][word_lower]["corrected"]
                if correction != word_lower:
                    corrected_words.append(correction)
                    applied.append(f"{word} -> {correction} (medication)")
                    continue
            
            # Check word corrections
            if word_lower in self.corrections["word_corrections"]:
                corrections = self.corrections["word_corrections"][word_lower]["corrections"]
                if corrections:
                    # Get most common correction
                    most_common = max(corrections.items(), key=lambda x: x[1])
                    if most_common[1] >= 2:  # Require at least 2 occurrences
                        corrected_words.append(most_common[0])
                        applied.append(f"{word} -> {most_common[0]}")
                        continue
            
            # No correction found, keep original
            corrected_words.append(word)
        
        corrected_text = ' '.join(corrected_words)
        return corrected_text, applied
    
    def get_statistics(self) -> Dict:
        """Get correction dictionary statistics"""
        return {
            "total_entries": len(self.corrections["word_corrections"]),
            "medication_entries": len(self.corrections["medication_corrections"]),
            "total_corrections_learned": self.corrections["statistics"]["total_corrections"],
            "top_errors": dict(sorted(
                self.corrections["statistics"]["common_errors"].items(),
                key=lambda x: x[1],
                reverse=True
            )[:10])
        }
    
    def clear_dictionary(self):
        """Clear all learned corrections (for testing/reset)"""
        self.corrections = {
            "word_corrections": {},
            "pattern_corrections": {},
            "medication_corrections": {},
            "statistics": {
                "total_corrections": 0,
                "medication_corrections": 0,
                "common_errors": {}
            }
        }
        self.save_dictionary()
        logger.info("correction_dictionary_cleared")

