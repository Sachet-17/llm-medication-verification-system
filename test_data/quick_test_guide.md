# Quick Test Guide

## Easiest Way to Test (No Files Needed!)

### 1. Text Input Test (Easiest)
1. Go to http://localhost:3000
2. Select "Typed Document" as input type
3. Paste this text:
   ```
   Patient should take Aspirin 81mg once daily and Metformin 500mg twice daily
   ```
4. Click "Verify Medications"
5. You should see extracted medications!

### 2. Create a Simple Test Image

**Option A: Use the Python script**
```bash
cd test_data
python3 create_test_image.py
# This creates test_prescription.png
# Upload this image with "Handwritten Document" selected
```

**Option B: Create manually**
1. Open any text editor or Notes app
2. Type:
   ```
   PRESCRIPTION
   Patient: Test Patient
   Aspirin 81mg once daily
   Metformin 500mg twice daily
   ```
3. Take a screenshot or save as image
4. Upload to the system

### 3. Test Audio (Optional)

**Option A: Record yourself**
1. Use your phone's voice recorder
2. Say: "Patient needs Aspirin 81 milligrams once daily and Metformin 500 milligrams twice daily"
3. Save the audio file
4. Upload with "Audio Recording" selected

**Option B: Use text-to-speech**
- Use any text-to-speech tool
- Generate audio from medication text
- Save as .wav or .mp3
- Upload to test

## What to Expect

✅ **Success indicators:**
- Medications extracted (names, dosages, frequencies)
- Confidence scores shown
- Processing time displayed
- Results displayed in cards

❌ **If something fails:**
- Check that all services are running
- Verify .env file has correct keys
- Check terminal logs for errors
- Make sure ports 8000, 8001, 3000 are available

## Test Scenarios

### Scenario 1: Simple Extraction
**Input**: "Aspirin 81mg daily"
**Expected**: Extract Aspirin with 81mg dosage and daily frequency

### Scenario 2: Multiple Medications
**Input**: "Aspirin 81mg once daily, Metformin 500mg twice daily"
**Expected**: Extract both medications with correct details

### Scenario 3: Complex Prescription
**Input**: Full prescription text with patient info
**Expected**: Extract all medications, ignore non-medication text

### Scenario 4: Validation
**Input**: Medication list
**Expected**: Validate against knowledge base, show warnings if any

## Tips

1. **Start simple**: Test with text input first
2. **Check logs**: Watch terminal output for debugging
3. **Try different formats**: Test various input types
4. **Check metrics**: View performance dashboard
5. **Test reconciliation**: Try comparing medication lists

