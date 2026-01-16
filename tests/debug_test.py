#!/usr/bin/env python3
"""Debug script to find what's wrong"""
import sys
import os

print("=" * 50)
print("DEBUGGING SYSTEM SETUP")
print("=" * 50)

# Test 1: Check Python version
print("\n1. Python version:")
print(f"   {sys.version}")

# Test 2: Check .env file
print("\n2. Checking .env file:")
env_path = os.path.join(os.path.dirname(__file__), ".env")
if os.path.exists(env_path):
    print(f"   ✓ .env file exists at: {env_path}")
    with open(env_path, 'r') as f:
        lines = f.readlines()
        has_aws = any('AWS_ACCESS_KEY_ID' in line for line in lines)
        has_gemini = any('GOOGLE_API_KEY' in line for line in lines)
        print(f"   - AWS key: {'✓' if has_aws else '✗'}")
        print(f"   - Gemini key: {'✓' if has_gemini else '✗'}")
else:
    print(f"   ✗ .env file NOT found at: {env_path}")

# Test 3: Try importing basic modules
print("\n3. Testing imports:")
modules_to_test = [
    "fastapi",
    "uvicorn", 
    "pydantic",
    "pydantic_settings",
    "dotenv",
    "boto3",
    "langchain",
    "langchain_google_genai"
]

for module in modules_to_test:
    try:
        __import__(module)
        print(f"   ✓ {module}")
    except ImportError as e:
        print(f"   ✗ {module} - {e}")

# Test 4: Try importing app modules
print("\n4. Testing app imports:")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend_fastapi"))

try:
    from app.config import settings
    print("   ✓ app.config")
    print(f"   - Host: {settings.fastapi_host}")
    print(f"   - Port: {settings.fastapi_port}")
    print(f"   - Has AWS key: {'✓' if settings.aws_access_key_id else '✗'}")
    print(f"   - Has Gemini key: {'✓' if settings.google_api_key else '✗'}")
except Exception as e:
    print(f"   ✗ app.config - {e}")
    import traceback
    traceback.print_exc()

try:
    from app.main import app
    print("   ✓ app.main")
except Exception as e:
    print(f"   ✗ app.main - {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 50)
print("If you see ✗ marks, install missing modules with:")
print("pip3 install <module_name>")
print("=" * 50)

