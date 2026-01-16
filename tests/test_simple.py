#!/usr/bin/env python3
"""
Ultra-simple test to see if FastAPI works at all
"""
from fastapi import FastAPI
import uvicorn

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "FastAPI is working!", "status": "ok"}

@app.get("/health")
def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    print("Starting simple FastAPI server...")
    print("If this works, go to: http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)

