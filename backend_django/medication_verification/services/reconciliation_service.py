"""
Medication reconciliation service
"""
from typing import List, Dict, Any
from medication_verification.models import Medication
import logging
import time

logger = logging.getLogger(__name__)


class ReconciliationService:
    """Service for medication reconciliation"""
    
    @staticmethod
    def reconcile_medications(
        current_medications: List[Medication],
        new_medications: List[Medication]
    ) -> Dict[str, Any]:
        """
        Reconcile two medication lists
        
        Args:
            current_medications: List of current medications
            new_medications: List of new medications
            
        Returns:
            Reconciliation result dictionary
        """
        start_time = time.time()
        
        # Convert to comparable format
        current_dicts = [
            {
                'name': m.name.lower(),
                'dosage': m.dosage.lower() if m.dosage else '',
                'frequency': m.frequency.lower() if m.frequency else ''
            }
            for m in current_medications
        ]
        
        new_dicts = [
            {
                'name': m.name.lower(),
                'dosage': m.dosage.lower() if m.dosage else '',
                'frequency': m.frequency.lower() if m.frequency else ''
            }
            for m in new_medications
        ]
        
        # Find added medications
        added = []
        for new_med in new_medications:
            new_dict = {
                'name': new_med.name.lower(),
                'dosage': new_med.dosage.lower() if new_med.dosage else '',
                'frequency': new_med.frequency.lower() if new_med.frequency else ''
            }
            if new_dict not in current_dicts:
                added.append(new_med)
        
        # Find removed medications
        removed = []
        for current_med in current_medications:
            current_dict = {
                'name': current_med.name.lower(),
                'dosage': current_med.dosage.lower() if current_med.dosage else '',
                'frequency': current_med.frequency.lower() if current_med.frequency else ''
            }
            if current_dict not in new_dicts:
                removed.append(current_med)
        
        # Find modified medications (same name, different details)
        modified = []
        for current_med in current_medications:
            for new_med in new_medications:
                if current_med.name.lower() == new_med.name.lower():
                    if (current_med.dosage != new_med.dosage or
                        current_med.frequency != new_med.frequency or
                        current_med.route != new_med.route):
                        modified.append({
                            'medication': current_med.name,
                            'current': {
                                'dosage': current_med.dosage,
                                'frequency': current_med.frequency,
                                'route': current_med.route
                            },
                            'new': {
                                'dosage': new_med.dosage,
                                'frequency': new_med.frequency,
                                'route': new_med.route
                            }
                        })
        
        # Find conflicts
        conflicts = []
        # Check for duplicate medications in new list
        new_names = [m.name.lower() for m in new_medications]
        duplicates = [name for name in new_names if new_names.count(name) > 1]
        if duplicates:
            conflicts.append({
                'type': 'duplicate',
                'medications': list(set(duplicates)),
                'message': 'Duplicate medications found in new list'
            })
        
        processing_time = time.time() - start_time
        
        logger.info(
            "reconciliation_complete",
            added_count=len(added),
            removed_count=len(removed),
            modified_count=len(modified),
            conflict_count=len(conflicts),
            processing_time=processing_time
        )
        
        return {
            'added': added,
            'removed': removed,
            'modified': modified,
            'conflicts': conflicts,
            'processing_time': processing_time
        }

