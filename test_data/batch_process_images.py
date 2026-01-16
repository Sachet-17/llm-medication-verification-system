#!/usr/bin/env python3
"""
Batch process handwritten prescription images for OCR and medication extraction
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
from backend_fastapi.app.agents.medication_agent import MedicationAgent
from backend_fastapi.app.config import settings
from dotenv import load_dotenv

# Load environment variables
load_dotenv(project_root / ".env")


async def process_image(image_path: Path, ocr_service: OCRService, agent: MedicationAgent) -> Dict[str, Any]:
    """Process a single image and extract medications"""
    print(f"\nProcessing: {image_path.name}")
    
    try:
        # Read image
        with open(image_path, 'rb') as f:
            image_bytes = f.read()
        
        # Run OCR
        print(f"  Running OCR...")
        ocr_result = await ocr_service.extract_text_from_image(image_bytes)
        
        extracted_text = ocr_result.get('extracted_text', '')
        confidence = ocr_result.get('confidence_score', 0)
        is_handwritten = ocr_result.get('is_handwritten', False)
        correction_applied = ocr_result.get('correction_applied', False)
        
        print(f"  OCR Confidence: {confidence:.2%}")
        print(f"  Handwritten: {is_handwritten}")
        print(f"  Correction Applied: {correction_applied}")
        print(f"  Extracted Text Length: {len(extracted_text)} chars")
        
        if not extracted_text.strip():
            return {
                'image': image_path.name,
                'status': 'error',
                'error': 'No text extracted',
                'ocr_result': ocr_result
            }
        
        # Extract medications
        print(f"  Extracting medications...")
        agent_result = await agent.route_and_process(extracted_text)
        medications = agent_result.get('medications', [])
        
        print(f"  Found {len(medications)} medications")
        
        return {
            'image': image_path.name,
            'status': 'success',
            'ocr_result': {
                'extracted_text': extracted_text,
                'original_text': ocr_result.get('original_text', extracted_text),
                'confidence_score': confidence,
                'is_handwritten': is_handwritten,
                'correction_applied': correction_applied,
                'processing_time': ocr_result.get('processing_time', 0)
            },
            'medications': medications,
            'medication_count': len(medications),
            'timestamp': datetime.now().isoformat()
        }
        
    except Exception as e:
        print(f"  ERROR: {str(e)}")
        return {
            'image': image_path.name,
            'status': 'error',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }


async def compare_with_ground_truth(result: Dict, ground_truth_path: Path) -> Dict[str, Any]:
    """Compare OCR result with ground truth if available"""
    if not ground_truth_path.exists():
        return {}
    
    try:
        with open(ground_truth_path, 'r', encoding='utf-8') as f:
            ground_truth = f.read().strip()
        
        extracted = result.get('ocr_result', {}).get('extracted_text', '').strip()
        corrected = result.get('ocr_result', {}).get('original_text', extracted).strip()
        
        # Simple character-level accuracy
        def calculate_accuracy(predicted: str, actual: str) -> float:
            if not actual:
                return 0.0
            # Simple character matching (can be improved with Levenshtein distance)
            matches = sum(1 for a, b in zip(predicted, actual) if a == b)
            return matches / max(len(predicted), len(actual))
        
        original_accuracy = calculate_accuracy(extracted, ground_truth)
        corrected_accuracy = calculate_accuracy(corrected, ground_truth) if corrected != extracted else original_accuracy
        
        return {
            'ground_truth_available': True,
            'original_accuracy': original_accuracy,
            'corrected_accuracy': corrected_accuracy,
            'improvement': corrected_accuracy - original_accuracy if corrected != extracted else 0.0
        }
    except Exception as e:
        return {'ground_truth_error': str(e)}


async def main():
    """Main batch processing function"""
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
    
    print(f"Found {len(image_files)} image(s) to process")
    print(f"Results will be saved to: {results_dir}")
    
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
    agent = MedicationAgent(llm_service=llm_service, rag_service=rag_service)
    
    # Process all images
    results = []
    for i, image_path in enumerate(image_files, 1):
        print(f"\n[{i}/{len(image_files)}] Processing {image_path.name}...")
        result = await process_image(image_path, ocr_service, agent)
        
        # Compare with ground truth if available
        ground_truth_path = ground_truth_dir / f"{image_path.stem}.txt"
        if ground_truth_path.exists():
            comparison = await compare_with_ground_truth(result, ground_truth_path)
            result['ground_truth_comparison'] = comparison
        
        results.append(result)
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_file = results_dir / f"batch_results_{timestamp}.json"
    
    summary = {
        'timestamp': datetime.now().isoformat(),
        'total_images': len(image_files),
        'successful': sum(1 for r in results if r.get('status') == 'success'),
        'failed': sum(1 for r in results if r.get('status') == 'error'),
        'total_medications_found': sum(r.get('medication_count', 0) for r in results),
        'results': results
    }
    
    with open(results_file, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    
    # Print summary
    print("\n" + "="*60)
    print("BATCH PROCESSING SUMMARY")
    print("="*60)
    print(f"Total Images: {summary['total_images']}")
    print(f"Successful: {summary['successful']}")
    print(f"Failed: {summary['failed']}")
    print(f"Total Medications Found: {summary['total_medications_found']}")
    print(f"\nResults saved to: {results_file}")
    
    # Print per-image summary
    print("\nPer-Image Results:")
    for result in results:
        status_icon = "✓" if result.get('status') == 'success' else "✗"
        med_count = result.get('medication_count', 0)
        confidence = result.get('ocr_result', {}).get('confidence_score', 0)
        print(f"  {status_icon} {result['image']}: {med_count} meds, {confidence:.1%} confidence")


if __name__ == "__main__":
    asyncio.run(main())

