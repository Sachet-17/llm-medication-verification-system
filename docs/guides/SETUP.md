# Quick Setup Guide

Follow these steps to get the system running:

## Step 1: Setup FastAPI Backend

```bash
cd backend_fastapi
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Step 2: Setup Django Backend

```bash
cd ../backend_django
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
```

## Step 3: Setup React Frontend

```bash
cd ../frontend
npm install
```

## Step 4: Run the Services

You'll need **3 terminal windows**:

### Terminal 1 - FastAPI (Port 8000)
```bash
cd backend_fastapi
source venv/bin/activate  # On Windows: venv\Scripts\activate
python -m app.main
# Or: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 2 - Django (Port 8001)
```bash
cd backend_django
source venv/bin/activate  # On Windows: venv\Scripts\activate
python manage.py runserver 8001
```

### Terminal 3 - React Frontend (Port 3000)
```bash
cd frontend
npm start
```

## Step 5: Access the Application

- **Frontend**: http://localhost:3000
- **FastAPI Docs**: http://localhost:8000/docs
- **Django Admin**: http://localhost:8001/admin (create superuser first)

## Troubleshooting

### If you get import errors:
- Make sure you're in the virtual environment
- Check that all dependencies are installed
- Verify your `.env` file has all the keys

### If ports are already in use:
- Change ports in `.env` file or command line
- Kill processes using those ports

### To create Django superuser:
```bash
cd backend_django
source venv/bin/activate
python manage.py createsuperuser
```

