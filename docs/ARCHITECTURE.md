# Architecture Documentation

## System Overview

The LLM Medication Verification System is a multi-modal RAG pipeline that processes medication information from various input sources (handwritten documents, typed text, PDFs, and audio recordings) and verifies them using LLM-powered extraction and validation.

## Component Architecture

### 1. Frontend (React)

**Location**: `frontend/`

**Components**:
- `UploadForm.jsx`: File upload with drag-and-drop support
- `VerificationResults.jsx`: Display extracted medications and results
- `MetricsDashboard.jsx`: Real-time performance metrics

**Features**:
- Multi-file upload support
- Real-time status updates
- Performance visualization

### 2. FastAPI Backend (Async Ingestion)

**Location**: `backend_fastapi/`

**Key Components**:

#### Services
- `ocr_service.py`: AWS Textract integration for document OCR
- `transcription_service.py`: AWS Transcribe for audio-to-text
- `llm_service.py`: Google Gemini integration via LangChain
- `rag_service.py`: Medication knowledge base retrieval
- `performance_monitor.py`: Metrics collection and tracking

#### Agents
- `medication_agent.py`: LangChain agent with memory and routing
- `routing_prompts.py`: Prompt templates for task routing

#### API Routes
- `POST /api/verify`: Text-based verification
- `POST /api/verify/upload`: File upload verification
- `POST /api/reconcile`: Medication reconciliation
- `GET /api/metrics`: Performance metrics

**Features**:
- Async file processing
- Background task execution
- Performance monitoring
- Integration with Django for data storage

### 3. Django REST Backend (Structured Exchange)

**Location**: `backend_django/`

**Key Components**:

#### Models
- `Patient`: Patient information
- `Medication`: Medication records
- `Verification`: Verification history
- `Reconciliation`: Medication reconciliation records

#### Services
- `reconciliation_service.py`: Medication list comparison logic
- `fastapi_client.py`: Async client for FastAPI communication

#### API Endpoints
- `GET /api/patients/`: List patients
- `GET /api/medications/`: List medications
- `GET /api/verifications/`: List verifications
- `POST /api/verifications/`: Create verification (from FastAPI)
- `GET /api/reconciliations/`: List reconciliations

**Features**:
- Structured data models
- RESTful API
- Data persistence
- Integration with FastAPI

### 4. RAG Pipeline

**Location**: `knowledge_base/` and `backend_fastapi/app/services/rag_service.py`

**Components**:
- Medication knowledge base (JSON)
- Retrieval service for medication information
- Context enrichment for LLM prompts

**Flow**:
1. Extract medication names from input
2. Query knowledge base
3. Retrieve relevant medication information
4. Enrich LLM context
5. Generate accurate responses

### 5. LangChain Agent

**Location**: `backend_fastapi/app/agents/`

**Features**:
- **Prompt-driven routing**: Analyzes input to determine task type
- **Memory management**: ConversationBufferMemory for context retention
- **Tool calling**: Multiple tools for different tasks
- **Task types**:
  - EXTRACT: Extract medications from text
  - VALIDATE: Validate medication information
  - RECONCILE: Compare medication lists
  - QUERY: Answer medication questions
  - INTERACTION_CHECK: Check for drug interactions

## Data Flow

```
1. User Upload (Frontend)
   ↓
2. FastAPI (Async Ingestion)
   ├──→ OCR Service (AWS Textract) [if image/PDF]
   ├──→ Transcription Service (AWS Transcribe) [if audio]
   └──→ Text Extraction
   ↓
3. LangChain Agent
   ├──→ Route Task (Prompt Analysis)
   ├──→ RAG Service (Knowledge Base Retrieval)
   └──→ LLM Service (Gemini)
   ↓
4. Medication Extraction/Validation
   ↓
5. Django REST (Structured Storage)
   ├──→ Store Verification
   ├──→ Store Medications
   └──→ Update Patient Records
   ↓
6. Results → Frontend
```

## Integration Points

### FastAPI → Django

- FastAPI sends verification results to Django via HTTP POST
- Background tasks ensure non-blocking communication
- Structured data exchange using Pydantic models

### Django → FastAPI

- Django can call FastAPI for processing via `FastAPIClient`
- Async HTTP client for non-blocking requests
- Used for reconciliation workflows

## Performance Optimizations

1. **Async Processing**: FastAPI uses async/await for non-blocking I/O
2. **Background Tasks**: File processing happens in background
3. **Parallel Processing**: OCR and transcription can run concurrently
4. **Caching**: RAG service caches knowledge base in memory
5. **Performance Monitoring**: Real-time metrics tracking

## Security Considerations

1. **API Keys**: Stored in environment variables
2. **CORS**: Configured for frontend access
3. **Input Validation**: Pydantic models for data validation
4. **Error Handling**: Comprehensive error handling and logging

## Scalability

- FastAPI: Can handle high concurrent requests
- Django: Database connection pooling
- Frontend: Stateless React application
- Services: Can be containerized and scaled independently

## Monitoring

- Performance metrics tracked in real-time
- Logging with structured logs
- Error tracking and reporting
- API response time monitoring

