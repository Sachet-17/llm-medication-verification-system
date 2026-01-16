# 🔧 FIX AND RUN - Step by Step

## What's Wrong?
The system needs dependencies installed and proper setup. Follow these steps:

## Step 1: Check What's Missing

Run this in your terminal:
```bash
cd /Users/sachet_17/Desktop/Cursor_DEMO/LLM-MEDICATION-VERIFICATION-SYSTEM
python3 debug_test.py
```

This will show you exactly what's missing.

## Step 2: Install ALL Dependencies

Run this ONE command (it installs everything):
```bash
cd /Users/sachet_17/Desktop/Cursor_DEMO/LLM-MEDICATION-VERIFICATION-SYSTEM/backend_fastapi
pip3 install fastapi uvicorn python-dotenv pydantic pydantic-settings boto3 langchain langchain-google-genai langchain-community httpx structlog aiofiles python-multipart
```

**If you get permission errors**, use:
```bash
pip3 install --user fastapi uvicorn python-dotenv pydantic pydantic-settings boto3 langchain langchain-google-genai langchain-community httpx structlog aiofiles python-multipart
```

## Step 3: Verify .env File

Make sure your `.env` file in the project root has:
```
AWS_ACCESS_KEY_ID=your_key_here
AWS_SECRET_ACCESS_KEY=your_secret_here
GOOGLE_API_KEY=your_gemini_key_here
```

## Step 4: Start the Server

```bash
cd /Users/sachet_17/Desktop/Cursor_DEMO/LLM-MEDICATION-VERIFICATION-SYSTEM/backend_fastapi
python3 -m app.main
```

**You should see:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

## Step 5: Test It

Open browser: **http://localhost:8000/docs**

Or test with:
```bash
curl http://localhost:8000/api/health
```

## Common Errors & Fixes

### Error: "ModuleNotFoundError: No module named 'X'"
**Fix:** `pip3 install X` (or use --user flag)

### Error: "GOOGLE_API_KEY not found"
**Fix:** Check your `.env` file has the key

### Error: "Port 8000 already in use"
**Fix:** 
```bash
lsof -ti:8000 | xargs kill
```
Or change port in `.env` file

### Error: "Permission denied"
**Fix:** Use `pip3 install --user` instead

## Still Not Working?

1. Run `python3 debug_test.py` to see what's wrong
2. Share the error message you get
3. Make sure you're in the right directory when running commands

## Success Looks Like:

When it works, you'll see:
- Server running on port 8000
- No error messages
- Can access http://localhost:8000/docs
- API responds to requests

