# How to Use the Test Images Folder

## Quick Start

1. **Upload Images**: Copy your handwritten prescription images to `handwritten_prescriptions/` folder
   - Supported formats: JPG, JPEG, PNG, PDF
   - You can drag and drop images directly into this folder

2. **Process Images**: Run the batch processing script
   ```bash
   cd test_data
   python batch_process_images.py
   ```

3. **View Results**: Check the `results/` folder for processed output

## Optional: Add Ground Truth

For accuracy evaluation, you can add ground truth text files:

1. Create a text file with the same name as your image (e.g., `prescription1.jpg` → `prescription1.txt`)
2. Place it in the `ground_truth/` folder
3. The batch processor will automatically compare OCR results with ground truth

Example:
- Image: `handwritten_prescriptions/prescription1.jpg`
- Ground truth: `ground_truth/prescription1.txt`

## Features

### Automatic OCR Error Correction
- The system automatically corrects OCR errors when confidence is low (<85%) or text is detected as handwritten
- Uses LLM (Gemini) with medical context to fix common OCR mistakes

### Batch Processing
- Process multiple images at once
- Get detailed statistics and accuracy metrics
- Results saved as JSON for further analysis

### API Endpoint
You can also use the API endpoint for batch processing:
```bash
curl -X POST http://localhost:8000/api/verify/batch \
  -F "files=@prescription1.jpg" \
  -F "files=@prescription2.jpg" \
  -F "input_type=handwritten"
```

## Understanding Results

The batch processor generates:
- **OCR Results**: Extracted text, confidence scores, correction status
- **Medications**: Extracted medication information
- **Accuracy Metrics**: If ground truth is provided
- **Processing Statistics**: Success/failure rates, timing

## Tips for Better Results

1. **Image Quality**: Use clear, well-lit images
2. **Resolution**: Higher resolution images work better
3. **Format**: JPG/PNG work well; PDFs are also supported
4. **Ground Truth**: Adding ground truth helps evaluate and improve the system

