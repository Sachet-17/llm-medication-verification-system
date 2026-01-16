#!/usr/bin/env python3
"""
Quick test script to verify the system can start
"""
import sys
import os
from pathlib import Path

# Add backend_fastapi to path
sys.path.insert(0, str(Path(__file__).parent / "backend_fastapi"))

def test_imports():
    """Test if all imports work"""
    print("Testing imports...")
    try:
        from app.config import settings
        print(f"✓ Config loaded - Host: {settings.fastapi_host}, Port: {settings.fastapi_port}")
        
        if not settings.google_api_key:
            print("⚠ WARNING: GOOGLE_API_KEY not found in .env")
        else:
            print("✓ Google API key found")
            
        if not settings.aws_access_key_id:
            print("⚠ WARNING: AWS_ACCESS_KEY_ID not found in .env")
        else:
            print("✓ AWS credentials found")
        
        from app.main import app
        print("✓ FastAPI app created successfully")
        
        print("\n✅ All imports successful! You can now run the server.")
        return True
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)

