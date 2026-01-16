#!/usr/bin/env python3
"""
Training script that learns from all uploaded images
Processes images, collects OCR errors, and builds correction dictionary
"""
import os
import sys
import json
import asyncio
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "backend_fastapi"))

from backend_fastapi.app.services.ocr_service import OCRService
from backend_fastapi.app.services.llm_service import LLMService
from backend_fastapi.app.services.rag_service import RAGService
from backend_fastapi.app.services.correction_dictionary import CorrectionDictionary
from backend_fastapi.app.agents.medication_agent import MedicationAgent
from backend_fastapi.app.config import settings
from dotenv import load_dotenv

# Load environment variables
load_dotenv(project_root / ".env")


async def train_on_image(
    image_path: Path,
    ocr_service: OCRService,
    llm_service: LLMService,
    correction_dict: CorrectionDictionary,
    agent: MedicationAgent
) -> Dict[str, Any]:
    """Process an image and learn from OCR corrections"""
    print(f"\nTraining on: {image_path.name}")
    
    try:
        # Read image
        with open(image_path, 'rb') as f:
            image_bytes = f.read()
        
        # Run OCR
        print(f"  Running OCR...")
        ocr_result = await ocr_service.extract_text_from_image(image_bytes)
        
        original_text = ocr_result.get('original_text', '')
        corrected_text = ocr_result.get('extracted_text', '')
        confidence = ocr_result.get('confidence_score', 0)
        correction_applied = ocr_result.get('correction_applied', False)
        
        print(f"  OCR Confidence: {confidence:.2%}")
        print(f"  Correction Applied: {correction_applied}")
        
        # Learn from correction if LLM corrected it
        if correction_applied and original_text != corrected_text:
            print(f"  Learning from correction...")
            correction_dict.learn_correction(
                original_text,
                corrected_text,
                context="prescription"
            )
            
            # Also learn medication-specific corrections
            medications = await agent.route_and_process(corrected_text)
            for med in medications:
                if med.get('name'):
                    # Try to find the medication name in original text
                    med_name = med['name']
                    # Look for similar text in original (fuzzy matching)
                    if med_name.lower() not in original_text.lower():
                        # This might be a medication name correction
                        correction_dict.learn_correction(
                            original_text,
                            corrected_text,
                            context="medication"
                        )
        
        # Extract medications for validation
        medications = await agent.route_and_process(corrected_text)
        
        return {
            'image': image_path.name,
            'status': 'success',
            'original_text': original_text,
            'corrected_text': corrected_text,
            'confidence': confidence,
            'correction_applied': correction_applied,
            'medications_found': len(medications),
            'learned_corrections': correction_applied
        }
        
    except Exception as e:
        print(f"  ERROR: {str(e)}")
        return {
            'image': image_path.name,
            'status': 'error',
            'error': str(e)
        }


async def train_from_ground_truth(
    image_path: Path,
    ground_truth_path: Path,
    ocr_service: OCRService,
    correction_dict: CorrectionDictionary
) -> Dict[str, Any]:
    """Learn from ground truth if available"""
    try:
        # Read ground truth
        with open(ground_truth_path, 'r', encoding='utf-8') as f:
            ground_truth = f.read().strip()
        
        # Read image and run OCR
        with open(image_path, 'rb') as f:
            image_bytes = f.read()
        
        ocr_result = await ocr_service.extract_text_from_image(image_bytes)
        ocr_text = ocr_result.get('extracted_text', '')
        original_ocr = ocr_result.get('original_text', ocr_text)
        
        # Learn correction from ground truth
        if ground_truth != ocr_text:
            print(f"  Learning from ground truth...")
            correction_dict.learn_correction(
                ocr_text,
                ground_truth,
                context="ground_truth"
            )
            
            # Also learn from original OCR if different
            if original_ocr != ocr_text:
                correction_dict.learn_correction(
                    original_ocr,
                    ground_truth,
                    context="ground_truth"
                )
        
        return {
            'image': image_path.name,
            'ground_truth_used': True,
            'ocr_text': ocr_text,
            'ground_truth': ground_truth
        }
        
    except Exception as e:
        return {
            'image': image_path.name,
            'ground_truth_error': str(e)
        }


async def main():
    """Main training function"""
    # Setup paths
    test_images_dir = project_root / "test_images" / "handwritten_prescriptions"
    ground_truth_dir = project_root / "test_images" / "ground_truth"
    results_dir = project_root / "test_images" / "results"
    
    # Create results directory
    results_dir.mkdir(parents=True, exist_ok=True)
    
    # Find all image files
    image_extensions = {'.jpg', '.jpeg', '.png', '.pdf'}
    image_files = [
        f for f in test_images_dir.iterdir()
        if f.suffix.lower() in image_extensions and f.is_file()
    ]
    
    if not image_files:
        print(f"No images found in {test_images_dir}")
        print(f"Please add images to: {test_images_dir}")
        return
    
    print(f"Found {len(image_files)} image(s) for training")
    print("="*60)
    
    # Initialize services
    print("\nInitializing services...")
    rag_service = RAGService()
    llm_service = LLMService(
        google_api_key=settings.google_api_key,
        rag_service=rag_service
    )
    ocr_service = OCRService(
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key,
        region_name=settings.aws_region,
        llm_service=llm_service
    )
    correction_dict = CorrectionDictionary()
    agent = MedicationAgent(llm_service=llm_service, rag_service=rag_service)
    
    # Process all images for training
    training_results = []
    for i, image_path in enumerate(image_files, 1):
        print(f"\n[{i}/{len(image_files)}] Training on {image_path.name}...")
        
        # Train from image (OCR + LLM corrections)
        result = await train_on_image(
            image_path,
            ocr_service,
            llm_service,
            correction_dict,
            agent
        )
        training_results.append(result)
        
        # Also train from ground truth if available
        ground_truth_path = ground_truth_dir / f"{image_path.stem}.txt"
        if ground_truth_path.exists():
            gt_result = await train_from_ground_truth(
                image_path,
                ground_truth_path,
                ocr_service,
                correction_dict
            )
            training_results.append(gt_result)
    
    # Save learned corrections
    print("\n" + "="*60)
    print("Saving learned corrections...")
    correction_dict.save_dictionary()
    
    # Get statistics
    stats = correction_dict.get_statistics()
    
    # Save training results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    training_file = results_dir / f"training_results_{timestamp}.json"
    
    summary = {
        'timestamp': datetime.now().isoformat(),
        'total_images': len(image_files),
        'correction_dictionary_stats': stats,
        'training_results': training_results
    }
    
    with open(training_file, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    
    # Print summary
    print("\n" + "="*60)
    print("TRAINING SUMMARY")
    print("="*60)
    print(f"Total Images Processed: {len(image_files)}")
    print(f"Total Corrections Learned: {stats['total_corrections_learned']}")
    print(f"Word Corrections: {stats['total_entries']}")
    print(f"Medication Corrections: {stats['medication_entries']}")
    print(f"\nTop 10 Common Errors:")
    for error, count in stats['top_errors'].items():
        print(f"  {error}: {count} times")
    
    print(f"\nTraining results saved to: {training_file}")
    print(f"Correction dictionary saved to: {correction_dict.dictionary_path}")
    print("\n✓ Training complete! The system will now use learned corrections.")


if __name__ == "__main__":
    asyncio.run(main())

