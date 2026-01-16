"""
FastAPI main application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="LLM Medication Verification API",
    description="Multi-modal RAG pipeline for medication verification using OCR, transcription, and LLM",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Try to include routers, but don't fail if there are import errors
try:
    from app.api import routes
    app.include_router(routes.router, prefix="/api", tags=["verification"])
    print("✓ API routes loaded")
except Exception as e:
    print(f"⚠ Warning: Could not load API routes: {e}")
    print("  Server will start but API endpoints may not work")

# Simple health check that always works
@app.get("/")
def root():
    return {"message": "LLM Medication Verification API", "status": "running"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.on_event("startup")
async def startup_event():
    """Startup event handler"""
    try:
        from app.config import settings
        from app.utils.logger import logger
        logger.info("fastapi_startup", host=settings.fastapi_host, port=settings.fastapi_port)
    except:
        print("FastAPI server starting on http://0.0.0.0:8000")

@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler"""
    try:
        from app.utils.logger import logger
        logger.info("fastapi_shutdown")
    except:
        pass


if __name__ == "__main__":
    import uvicorn
    try:
        from app.config import settings
        host = settings.fastapi_host
        port = settings.fastapi_port
        reload = settings.fastapi_reload
    except:
        host = "0.0.0.0"
        port = 8000
        reload = True
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=reload
    )

