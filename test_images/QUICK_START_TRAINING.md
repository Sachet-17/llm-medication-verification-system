# Quick Start: Training on Your Images

## 3 Simple Steps

### 1. Upload Images
```bash
# Copy your handwritten prescription images to:
test_images/handwritten_prescriptions/
```

### 2. Run Training
```bash
cd test_data
python train_from_images.py
```

### 3. Done!
The system now automatically uses learned corrections for all future OCR operations.

## Optional: Add Ground Truth (Recommended)

For better training, create text files with the correct text:

```bash
# Example:
# Image: test_images/handwritten_prescriptions/prescription1.jpg
# Ground truth: test_images/ground_truth/prescription1.txt
```

The ground truth file should contain the actual text from the prescription.

## What Happens During Training?

1. ✅ Processes all images in `handwritten_prescriptions/`
2. ✅ Learns from OCR errors and LLM corrections
3. ✅ Learns from ground truth (if provided)
4. ✅ Builds correction dictionary
5. ✅ Saves learned patterns to `knowledge_base/ocr_corrections.json`

## After Training

- All future OCR operations automatically use learned corrections
- Dictionary corrections are fast (no LLM call needed)
- LLM corrections still apply for new/unseen errors
- System gets better as you add more images

## View Results

Training results saved to:
```
test_images/results/training_results_*.json
```

Correction dictionary saved to:
```
knowledge_base/ocr_corrections.json
```

## Need Help?

See `TRAINING_GUIDE.md` for detailed documentation.

