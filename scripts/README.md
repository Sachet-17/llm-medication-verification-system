# Scripts Directory

This directory contains utility scripts for common development and deployment tasks.

## Available Scripts

### Service Management

- **`start_fastapi.sh`** - Start the FastAPI backend server
  ```bash
  ./scripts/start_fastapi.sh
  ```
  
- **`start_django.sh`** - Start the Django REST backend server
  ```bash
  ./scripts/start_django.sh
  ```
  
- **`start_frontend.sh`** - Start the React frontend development server
  ```bash
  ./scripts/start_frontend.sh
  ```
  
- **`stop_all.sh`** - Stop all running services (FastAPI, Django, React)
  ```bash
  ./scripts/stop_all.sh
  ```

### Alternative Launchers

- **`run_fastapi.py`** - Python-based FastAPI launcher
  ```bash
  python scripts/run_fastapi.py
  ```
  
- **`simple_start.sh`** - Simple FastAPI startup with dependency installation
  ```bash
  ./scripts/simple_start.sh
  ```

## Usage

All scripts should be run from the **project root** directory.

The scripts automatically:
- Navigate to the correct directories
- Handle virtual environment setup
- Install dependencies if needed
- Start services on the correct ports

## Ports

- **FastAPI**: Port 8000
- **Django**: Port 8001
- **React**: Port 3000

## Troubleshooting

### Scripts not executable
```bash
chmod +x scripts/*.sh
```

### Scripts can't find directories
Make sure you're running scripts from the project root directory.

### Port already in use
Use `stop_all.sh` or manually kill processes:
```bash
lsof -ti:8000 | xargs kill  # FastAPI
lsof -ti:8001 | xargs kill  # Django
lsof -ti:3000 | xargs kill  # React
```

## Adding New Scripts

When adding new scripts:
1. Place them in this `scripts/` directory
2. Make them executable: `chmod +x scripts/your_script.sh`
3. Ensure they handle paths correctly (use `SCRIPT_DIR` pattern)
4. Update this README with documentation

