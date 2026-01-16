#!/bin/bash
# Simple startup script
# This script should be run from the project root
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( cd "$SCRIPT_DIR/.." && pwd )"
cd "$PROJECT_ROOT/backend_fastapi"

echo "Installing dependencies..."
pip3 install fastapi uvicorn python-dotenv pydantic pydantic-settings boto3 langchain langchain-google-genai langchain-community httpx structlog aiofiles --quiet

echo "Starting FastAPI server..."
python3 -m app.main

