# Documentation Index

Welcome to the LLM Medication Verification System documentation!

## Quick Navigation

### 🚀 Getting Started
- **[START_HERE.md](guides/START_HERE.md)** - First time setup guide
- **[QUICK_START.md](guides/QUICK_START.md)** - Quick start instructions
- **[SETUP.md](guides/SETUP.md)** - Detailed setup guide

### 📚 Understanding the System
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture and design
- **[PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md)** - Codebase organization guide
- **[AWS_SETUP.md](AWS_SETUP.md)** - AWS configuration guide

### 🔧 Guides & References
- **[QUICK_REFERENCE.md](guides/QUICK_REFERENCE.md)** - Quick command reference
- **[START_FRONTEND.md](guides/START_FRONTEND.md)** - Frontend setup guide
- **[FIX_AND_RUN.md](guides/FIX_AND_RUN.md)** - Troubleshooting guide
- **[TRY_THIS.md](guides/TRY_THIS.md)** - Testing guide

## Documentation Structure

```
docs/
├── README.md (this file)        # Documentation index
├── ARCHITECTURE.md              # System architecture
├── AWS_SETUP.md                 # AWS setup guide
├── PROJECT_STRUCTURE.md         # Project organization
└── guides/                      # User guides
    ├── START_HERE.md            # Getting started
    ├── QUICK_START.md           # Quick start
    ├── SETUP.md                 # Setup instructions
    ├── QUICK_REFERENCE.md       # Command reference
    ├── START_FRONTEND.md        # Frontend guide
    ├── FIX_AND_RUN.md           # Troubleshooting
    └── TRY_THIS.md              # Testing guide
```

## Quick Links

### For New Users
1. Start with [START_HERE.md](guides/START_HERE.md)
2. Follow [SETUP.md](guides/SETUP.md) for installation
3. Check [QUICK_REFERENCE.md](guides/QUICK_REFERENCE.md) for commands

### For Developers
1. Read [ARCHITECTURE.md](ARCHITECTURE.md) to understand the system
2. Review [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) for code organization
3. Check [AWS_SETUP.md](AWS_SETUP.md) for AWS configuration

### For Troubleshooting
1. See [FIX_AND_RUN.md](guides/FIX_AND_RUN.md) for common issues
2. Check [TRY_THIS.md](guides/TRY_THIS.md) for debugging steps

## System Components

### Frontend
- React application for user interface
- Location: `frontend/`
- Guide: [START_FRONTEND.md](guides/START_FRONTEND.md)

### Backend Services
- **FastAPI**: Async ingestion and processing
  - Location: `backend_fastapi/`
  - Docs: See [ARCHITECTURE.md](ARCHITECTURE.md)
  
- **Django**: Structured data exchange
  - Location: `backend_django/`
  - Docs: See [ARCHITECTURE.md](ARCHITECTURE.md)

### Utilities
- Scripts: `scripts/` directory
- Tests: `tests/` directory
- Knowledge Base: `knowledge_base/`

## Contributing

When adding new documentation:
1. Place user-facing guides in `docs/guides/`
2. Place technical documentation in `docs/`
3. Update this README with links to new docs
4. Follow the existing documentation style

