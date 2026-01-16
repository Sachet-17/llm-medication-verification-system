# Test Images Directory

This directory contains test images for evaluating and improving OCR accuracy.

## Directory Structure

- `handwritten_prescriptions/` - Upload your handwritten prescription images here
- `ground_truth/` - Store ground truth text files (optional, for evaluation)
- `results/` - Processed results and analysis will be saved here

## Quick Start

### Option 1: Train the System (Recommended)
Learn from your images to improve OCR accuracy:
```bash
cd test_data
python train_from_images.py
```
See `QUICK_START_TRAINING.md` for details.

### Option 2: Batch Process Images
Process all images and extract medications:
```bash
cd test_data
python batch_process_images.py
```

## Usage

1. Upload handwritten prescription images to `handwritten_prescriptions/`
2. **Train the system** (learns from your images):
   ```bash
   python test_data/train_from_images.py
   ```
3. **OR** just process images:
   ```bash
   python test_data/batch_process_images.py
   ```
4. Results will be saved in `results/` directory

## Supported Formats

- Images: JPG, JPEG, PNG
- PDFs: PDF files

## Ground Truth Format

If you want to evaluate accuracy, create a text file with the same name as the image (e.g., `prescription1.jpg` → `prescription1.txt`) in the `ground_truth/` folder with the actual text content.

