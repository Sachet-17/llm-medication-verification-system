# Training Guide: Learning from Uploaded Images

## Overview

This system learns from uploaded handwritten prescription images to improve OCR accuracy. It builds a **correction dictionary** that automatically fixes common OCR errors based on patterns learned from your data.

## How Training Works

### 1. **Correction Dictionary**
   - Learns word-level corrections (e.g., "rn" → "m", "0" → "O")
   - Learns medication-specific corrections
   - Tracks common error patterns
   - Stores learned patterns in `knowledge_base/ocr_corrections.json`

### 2. **Two-Stage Correction**
   - **Stage 1**: Fast dictionary-based corrections (learned patterns)
   - **Stage 2**: LLM-based corrections (for new/unseen errors)

### 3. **Learning Sources**
   - LLM corrections (when OCR confidence is low)
   - Ground truth comparisons (if you provide ground truth files)
   - Medication extraction feedback

## Quick Start

### Step 1: Upload Images
Place your handwritten prescription images in:
```
test_images/handwritten_prescriptions/
```

### Step 2: (Optional) Add Ground Truth
For better training, add ground truth text files:
```
test_images/ground_truth/prescription1.txt
```
The text file should contain the actual/correct text from the image.

### Step 3: Run Training
```bash
cd test_data
python train_from_images.py
```

This will:
- Process all images
- Learn from OCR errors and corrections
- Build the correction dictionary
- Save learned patterns

### Step 4: Use Trained System
The system automatically uses learned corrections in all future OCR operations!

## Training Process Details

### What Gets Learned

1. **Word Corrections**
   - Common OCR character mistakes
   - Example: "rn" → "m", "cl" → "d"

2. **Medication Corrections**
   - Medication name misspellings
   - Dosage unit errors
   - Frequency abbreviations

3. **Pattern Corrections**
   - Common error patterns across multiple images
   - Context-aware corrections

### Training Statistics

After training, you'll see:
- Total corrections learned
- Number of word corrections
- Number of medication corrections
- Top 10 most common errors

## Advanced Usage

### View Correction Dictionary
The dictionary is saved at:
```
knowledge_base/ocr_corrections.json
```

You can view/edit this file to manually add corrections.

### Reset Dictionary
To start fresh:
```python
from backend_fastapi.app.services.correction_dictionary import CorrectionDictionary

correction_dict = CorrectionDictionary()
correction_dict.clear_dictionary()
```

### Training with Ground Truth

For best results:
1. Create text files with correct text for each image
2. Name them: `image_name.txt` (same as image, different extension)
3. Place in `test_images/ground_truth/`
4. Run training - it will learn from differences

Example:
- Image: `prescription1.jpg`
- Ground truth: `ground_truth/prescription1.txt`

## How Corrections Are Applied

When processing new images:

1. **OCR Extraction**: AWS Textract extracts text
2. **Dictionary Correction**: Learned patterns are applied (fast)
3. **LLM Correction**: If confidence is low, LLM corrects remaining errors
4. **Result**: Corrected text with higher accuracy

## Monitoring Training Progress

Check training results in:
```
test_images/results/training_results_YYYYMMDD_HHMMSS.json
```

This file contains:
- All processed images
- Corrections learned from each
- Statistics and metrics

## Tips for Better Training

1. **More Images = Better Learning**
   - Upload 20+ images for good coverage
   - Include various handwriting styles

2. **Ground Truth Helps**
   - Even 5-10 ground truth files significantly improve learning
   - Focus on images with low OCR confidence

3. **Diverse Data**
   - Include different prescription formats
   - Various image qualities
   - Different handwriting styles

4. **Iterative Training**
   - Run training multiple times as you add more images
   - The dictionary improves with each run

## Example Training Output

```
Found 15 image(s) for training
============================================================

[1/15] Training on prescription1.jpg...
  Running OCR...
  OCR Confidence: 72.50%
  Correction Applied: True
  Learning from correction...
  Found 3 medications

...

============================================================
TRAINING SUMMARY
============================================================
Total Images Processed: 15
Total Corrections Learned: 47
Word Corrections: 23
Medication Corrections: 8

Top 10 Common Errors:
  rn -> m: 12 times
  cl -> d: 8 times
  Asp1r1n -> Aspirin: 5 times
  ...

Training results saved to: test_images/results/training_results_20240101_120000.json
Correction dictionary saved to: knowledge_base/ocr_corrections.json

✓ Training complete! The system will now use learned corrections.
```

## Troubleshooting

### No Corrections Learned
- Check that images have low OCR confidence (<85%)
- Ensure LLM corrections are being applied
- Verify AWS and Google API keys are set

### Dictionary Not Updating
- Check file permissions on `knowledge_base/ocr_corrections.json`
- Verify the training script completed successfully
- Check logs for errors

### Low Accuracy After Training
- Add more training images
- Include ground truth files
- Check that corrections are being applied (look for "dictionary_corrections_applied" in logs)

