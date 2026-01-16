#!/usr/bin/env python3
"""
Simple script to run FastAPI server
"""
import sys
import os
from pathlib import Path

# Get project root (parent of scripts directory)
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parent

# Change to backend_fastapi directory
os.chdir(PROJECT_ROOT / "backend_fastapi")

# Add to Python path
sys.path.insert(0, str(PROJECT_ROOT / "backend_fastapi"))
sys.path.insert(0, str(PROJECT_ROOT))

if __name__ == "__main__":
    import uvicorn
    from app.config import settings
    
    print(f"Starting FastAPI server on {settings.fastapi_host}:{settings.fastapi_port}")
    print(f"API docs will be available at http://localhost:{settings.fastapi_port}/docs")
    
    uvicorn.run(
        "app.main:app",
        host=settings.fastapi_host,
        port=settings.fastapi_port,
        reload=settings.fastapi_reload
    )

