# 🚀 Quick Start Guide

## Run the System (3 Terminal Windows)

### Terminal 1 - FastAPI Backend
```bash
./start_fastapi.sh
```
Or manually:
```bash
cd backend_fastapi
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m app.main
```

### Terminal 2 - Django Backend  
```bash
./start_django.sh
```
Or manually:
```bash
cd backend_django
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8001
```

### Terminal 3 - React Frontend
```bash
./start_frontend.sh
```
Or manually:
```bash
cd frontend
npm install
npm start
```

## Access the Application

- **Frontend**: http://localhost:3000
- **FastAPI Docs**: http://localhost:8000/docs
- **Django API**: http://localhost:8001/api/

## Quick Test

1. Open http://localhost:3000
2. Select "Typed Document"
3. Paste: `Aspirin 81mg once daily, Metformin 500mg twice daily`
4. Click "Verify Medications"
5. See results!

## Troubleshooting

- **Port already in use**: Kill the process or change ports in `.env`
- **Import errors**: Make sure virtual environments are activated
- **Module not found**: Run `pip install -r requirements.txt` again
- **npm errors**: Delete `node_modules` and run `npm install` again

