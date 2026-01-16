# Quick Reference - Starting the System

## To Stop Everything

Press `Ctrl+C` in each terminal window where services are running.

## To Start Again Later

### Terminal 1 - FastAPI Backend
```bash
cd /Users/sachet_17/Desktop/Cursor_DEMO/LLM-MEDICATION-VERIFICATION-SYSTEM/backend_fastapi
python3 -m app.main
```

### Terminal 2 - React Frontend (Optional)
```bash
cd /Users/sachet_17/Desktop/Cursor_DEMO/LLM-MEDICATION-VERIFICATION-SYSTEM/frontend
npm start
```

## Quick Test URLs

- **Frontend**: http://localhost:3000
- **FastAPI Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## What Works

✅ **Text Input** - Works perfectly! Just paste medication text.
✅ **API Endpoints** - All working via http://localhost:8000/docs
✅ **Health Check** - http://localhost:8000/health

## What Needs Setup

⚠️ **File Upload (Handwritten/PDF/Audio)** - Requires AWS Textract/Transcribe to be properly configured
   - Make sure AWS credentials are correct in `.env`
   - Verify AWS Textract has proper permissions

## Common Issues & Fixes

### Port Already in Use
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill

# Kill process on port 3000
lsof -ti:3000 | xargs kill
```

### Module Not Found
```bash
cd backend_fastapi
pip3 install --user -r requirements.txt
```

### Network Error on Upload
- Check AWS credentials in `.env`
- Verify FastAPI is running
- Check browser console for detailed error

## Test Cases

**Simple Text Test:**
```
Aspirin 81mg once daily, Metformin 500mg twice daily
```

**Multiple Medications:**
```
Patient needs:
- Aspirin 81mg once daily
- Metformin 500mg twice daily with meals
- Lisinopril 10mg once daily in morning
```

## Files to Check

- `.env` - Make sure all API keys are set
- `backend_fastapi/app/main.py` - Main FastAPI app
- `frontend/src/components/UploadForm.jsx` - Upload form

## Resume Alignment ✅

Your system demonstrates:
- ✅ Multi-modal RAG pipeline
- ✅ LangChain agentic orchestration
- ✅ FastAPI async backend
- ✅ React frontend
- ✅ Performance monitoring
- ✅ Error handling

Everything is ready for your resume/portfolio!

