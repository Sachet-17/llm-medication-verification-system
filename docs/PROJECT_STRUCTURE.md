# Project Structure Guide

This document explains the organization of the LLM Medication Verification System codebase.

## Overview

The project follows a clean, modular architecture with clear separation between:
- **Frontend** (React)
- **Backend Services** (FastAPI + Django)
- **Documentation** (organized guides)
- **Scripts** (utility scripts)
- **Tests** (test files)

## Directory Structure

```
LLM-MEDICATION-VERIFICATION-SYSTEM/
├── README.md                    # Main project README
├── .env                         # Environment variables (create from .env.example)
│
├── frontend/                    # React Frontend Application
│   ├── src/
│   │   ├── components/          # React components
│   │   │   ├── UploadForm.jsx   # File upload component
│   │   │   ├── VerificationResults.jsx  # Results display
│   │   │   └── MetricsDashboard.jsx     # Performance metrics
│   │   ├── services/
│   │   │   └── api.js           # API client for backend
│   │   ├── App.jsx              # Main app component
│   │   └── index.js             # Entry point
│   ├── public/                  # Static assets
│   ├── package.json             # Node.js dependencies
│   └── README.md                # Frontend-specific docs
│
├── backend_fastapi/             # FastAPI Backend (Async Ingestion)
│   ├── app/
│   │   ├── api/                 # API Routes
│   │   │   └── routes.py        # API endpoint definitions
│   │   ├── agents/              # LangChain Agents
│   │   │   ├── medication_agent.py    # Main agent with routing
│   │   │   └── routing_prompts.py     # Prompt templates
│   │   ├── services/            # Business Logic Services
│   │   │   ├── ocr_service.py         # AWS Textract integration
│   │   │   ├── transcription_service.py # AWS Transcribe integration
│   │   │   ├── llm_service.py         # Google Gemini via LangChain
│   │   │   ├── rag_service.py         # Knowledge base retrieval
│   │   │   ├── performance_monitor.py  # Metrics tracking
│   │   │   └── correction_dictionary.py # Text correction utilities
│   │   ├── tasks/               # Background tasks (optional)
│   │   ├── utils/               # Utility modules
│   │   │   └── logger.py        # Logging configuration
│   │   ├── config.py            # Configuration management
│   │   └── main.py              # FastAPI application entry point
│   └── requirements.txt         # Python dependencies
│
├── backend_django/              # Django REST Backend (Structured Exchange)
│   ├── medication_verification/ # Django app
│   │   ├── api/                 # REST API endpoints
│   │   │   ├── views.py         # View controllers
│   │   │   ├── serializers.py   # Data serializers
│   │   │   └── urls.py          # URL routing
│   │   ├── services/            # Business logic
│   │   │   ├── reconciliation_service.py  # Medication reconciliation
│   │   │   └── fastapi_client.py          # FastAPI integration
│   │   ├── models.py            # Database models
│   │   ├── settings.py          # Django settings
│   │   └── urls.py              # Root URL configuration
│   ├── manage.py                # Django management script
│   └── requirements.txt         # Python dependencies
│
├── docs/                        # Documentation
│   ├── ARCHITECTURE.md          # System architecture details
│   ├── AWS_SETUP.md             # AWS configuration guide
│   ├── PROJECT_STRUCTURE.md     # This file
│   └── guides/                  # User guides
│       ├── START_HERE.md        # Getting started guide
│       ├── QUICK_START.md       # Quick start instructions
│       ├── QUICK_REFERENCE.md   # Command reference
│       ├── SETUP.md             # Setup instructions
│       ├── FIX_AND_RUN.md       # Troubleshooting guide
│       ├── TRY_THIS.md          # Testing guide
│       └── START_FRONTEND.md    # Frontend setup guide
│
├── scripts/                     # Utility Scripts
│   ├── start_fastapi.sh         # Start FastAPI server
│   ├── start_django.sh          # Start Django server
│   ├── start_frontend.sh        # Start React frontend
│   ├── stop_all.sh              # Stop all services
│   ├── run_fastapi.py           # Alternative FastAPI launcher
│   └── simple_start.sh          # Simple FastAPI startup
│
├── tests/                       # Test Files
│   ├── test_run.py              # Main test runner
│   ├── debug_test.py            # Debugging utilities
│   └── test_simple.py           # Simple FastAPI test
│
├── knowledge_base/              # Medication Knowledge Base
│   └── medication_db.json       # Medication database
│
├── shared/                      # Shared Code
│   └── schemas.py               # Shared Pydantic models
│
├── test_data/                   # Test Data
│   ├── batch_process_images.py  # Batch image processor
│   ├── create_test_image.py     # Test image generator
│   ├── upload_images.sh         # Image upload script
│   ├── train_from_images.py     # Training script
│   ├── sample_test_cases.txt    # Test cases
│   └── README.md                # Test data documentation
│
└── test_images/                 # Test Images
    ├── handwritten_prescriptions/ # Handwritten samples
    ├── ground_truth/            # Ground truth data
    ├── results/                 # Processing results
    └── README.md                # Test images documentation
```

## Component Breakdown

### Frontend (`frontend/`)
- **Purpose**: User interface for medication verification
- **Technology**: React
- **Key Features**: File upload, results display, metrics dashboard

### FastAPI Backend (`backend_fastapi/`)
- **Purpose**: Async ingestion and processing
- **Technology**: FastAPI, LangChain, AWS Services
- **Key Responsibilities**:
  - OCR processing (AWS Textract)
  - Audio transcription (AWS Transcribe)
  - LLM-powered extraction (Google Gemini)
  - RAG pipeline (knowledge base retrieval)
  - Performance monitoring

### Django Backend (`backend_django/`)
- **Purpose**: Structured data exchange and persistence
- **Technology**: Django REST Framework
- **Key Responsibilities**:
  - Data models and database
  - REST API endpoints
  - Medication reconciliation
  - Integration with FastAPI

### Documentation (`docs/`)
- **Purpose**: All project documentation
- **Organization**:
  - Root: Architecture and setup guides
  - `guides/`: User-facing guides and tutorials

### Scripts (`scripts/`)
- **Purpose**: Utility scripts for common tasks
- **Usage**: Run from project root with `./scripts/script_name.sh`

### Tests (`tests/`)
- **Purpose**: Test files and debugging utilities
- **Organization**: All test-related files in one place

## Data Flow

1. **User Input** → Frontend
2. **Frontend** → FastAPI (API request)
3. **FastAPI** → AWS Services (OCR/Transcription) + LLM (Extraction)
4. **FastAPI** → Django (Store results)
5. **Django** → FastAPI (Return stored data)
6. **FastAPI** → Frontend (Return results)
7. **Frontend** → Display to user

## Key Files to Know

### Configuration
- `.env` - Environment variables (AWS keys, API keys, etc.)
- `backend_fastapi/app/config.py` - FastAPI configuration
- `backend_django/medication_verification/settings.py` - Django settings

### Entry Points
- `backend_fastapi/app/main.py` - FastAPI application
- `backend_django/manage.py` - Django management
- `frontend/src/index.js` - React entry point

### Core Logic
- `backend_fastapi/app/agents/medication_agent.py` - LangChain agent
- `backend_fastapi/app/services/llm_service.py` - LLM integration
- `backend_django/medication_verification/services/reconciliation_service.py` - Reconciliation logic

## How to Navigate

1. **Starting the system**: See `docs/guides/START_HERE.md`
2. **Understanding architecture**: See `docs/ARCHITECTURE.md`
3. **Troubleshooting**: See `docs/guides/FIX_AND_RUN.md`
4. **API endpoints**: See `backend_fastapi/app/api/routes.py` and `backend_django/medication_verification/api/urls.py`
5. **Frontend components**: See `frontend/src/components/`

## Adding New Features

### Adding a New API Endpoint
1. Add route in `backend_fastapi/app/api/routes.py`
2. Add service logic in `backend_fastapi/app/services/`
3. Update documentation in `docs/`

### Adding a New Frontend Component
1. Create component in `frontend/src/components/`
2. Update `frontend/src/App.jsx` to include it
3. Update API client in `frontend/src/services/api.js` if needed

### Adding a New Django Model
1. Define model in `backend_django/medication_verification/models.py`
2. Create migration: `python manage.py makemigrations`
3. Apply migration: `python manage.py migrate`
4. Add serializer in `backend_django/medication_verification/api/serializers.py`
5. Add view in `backend_django/medication_verification/api/views.py`

## Best Practices

1. **Environment Variables**: Never commit `.env` files. Use `.env.example` as template.
2. **Dependencies**: Keep `requirements.txt` files updated
3. **Documentation**: Update docs when adding features
4. **Testing**: Add tests for new features in `tests/`
5. **Code Organization**: Follow the existing structure and naming conventions

## Quick Commands

```bash
# Start all services
./scripts/start_fastapi.sh    # Terminal 1
./scripts/start_django.sh     # Terminal 2
./scripts/start_frontend.sh   # Terminal 3

# Stop all services
./scripts/stop_all.sh

# Run tests
cd tests && python test_run.py

# Check project structure
cat docs/PROJECT_STRUCTURE.md
```

