# 🚀 Start Frontend

## Step 1: Install Dependencies

```bash
cd /Users/sachet_17/Desktop/Cursor_DEMO/LLM-MEDICATION-VERIFICATION-SYSTEM/frontend
npm install
```

This will install React and all dependencies. It might take a minute.

## Step 2: Start Frontend

```bash
npm start
```

This will:
- Start the React development server
- Open http://localhost:3000 automatically
- Show you the medication verification interface

## Step 3: Make Sure FastAPI is Running

**Important:** Keep FastAPI running in another terminal!

The frontend needs FastAPI to be running on http://localhost:8000

## What You'll See

- Upload form for documents/audio
- Text input for quick testing
- Results display showing extracted medications
- Performance metrics dashboard

## Quick Test

1. Select "Typed Document" as input type
2. Paste: `Aspirin 81mg once daily, Metformin 500mg twice daily`
3. Click "Verify Medications"
4. See the results!

## Troubleshooting

### "npm: command not found"
→ Install Node.js from https://nodejs.org

### "Port 3000 already in use"
→ Kill it: `lsof -ti:3000 | xargs kill`

### "Cannot connect to API"
→ Make sure FastAPI is running on port 8000

### "Module not found"
→ Delete `node_modules` and run `npm install` again

