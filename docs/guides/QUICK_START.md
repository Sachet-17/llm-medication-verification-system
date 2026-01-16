# 🚀 QUICK START - Get It Running Now!

## Step 1: Install Dependencies (One Time)

Open Terminal and run:

```bash
cd /Users/sachet_17/Desktop/Cursor_DEMO/LLM-MEDICATION-VERIFICATION-SYSTEM/backend_fastapi
pip3 install fastapi uvicorn python-dotenv pydantic pydantic-settings boto3 langchain langchain-google-genai langchain-community httpx structlog aiofiles
```

## Step 2: Start FastAPI Server

```bash
cd /Users/sachet_17/Desktop/Cursor_DEMO/LLM-MEDICATION-VERIFICATION-SYSTEM/backend_fastapi
python3 -m app.main
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

## Step 3: Test It!

Open your browser to: **http://localhost:8000/docs**

Or test with curl:
```bash
curl -X POST http://localhost:8000/api/verify \
  -H "Content-Type: application/json" \
  -d '{"text": "Aspirin 81mg once daily", "input_type": "typed"}'
```

## Troubleshooting

### Error: "No module named X"
→ Run: `pip3 install X` (replace X with the module name)

### Error: "GOOGLE_API_KEY not found"
→ Make sure `.env` file exists in project root with your keys

### Port 8000 already in use
→ Change port in `.env` or kill the process: `lsof -ti:8000 | xargs kill`

### Import errors
→ Make sure you're in the `backend_fastapi` directory when running

## That's It!

Once FastAPI is running, you can:
- Test the API at http://localhost:8000/docs
- Add Django and React later if needed
- The core functionality works with just FastAPI!

