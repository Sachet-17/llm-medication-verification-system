# Deployment Guide

This guide explains how to deploy your LLM Medication Verification System.

## Deployment Architecture

Your application has three components that need deployment:

1. **React Frontend** - Can deploy to GitHub Pages ✅
2. **FastAPI Backend** - Needs server hosting (Render, Railway, Heroku, etc.)
3. **Django Backend** - Needs server hosting (Render, Railway, Heroku, etc.)

## Option 1: Deploy Frontend to GitHub Pages (Free)

### Prerequisites
- Repository already on GitHub (✅ Done!)
- GitHub Actions enabled (default)

### Step 1: Build Frontend for Production

First, update the API URLs in your frontend to use environment variables:

```bash
# Build the frontend
cd frontend
npm run build
```

### Step 2: Set Up GitHub Pages

#### Method A: Using GitHub Actions (Recommended)

Create `.github/workflows/deploy-pages.yml`:

```yaml
name: Deploy to GitHub Pages

on:
  push:
    branches:
      - main
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
          cache: 'npm'
          cache-dependency-path: frontend/package-lock.json
      
      - name: Install dependencies
        working-directory: ./frontend
        run: npm ci
      
      - name: Build
        working-directory: ./frontend
        env:
          REACT_APP_FASTAPI_URL: ${{ secrets.REACT_APP_FASTAPI_URL || 'https://your-fastapi-app.onrender.com' }}
          REACT_APP_DJANGO_URL: ${{ secrets.REACT_APP_DJANGO_URL || 'https://your-django-app.onrender.com' }}
        run: npm run build
      
      - name: Setup Pages
        uses: actions/configure-pages@v3
      
      - name: Upload artifact
        uses: actions/upload-pages-artifact@v2
        with:
          path: './frontend/build'
      
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v2
```

#### Method B: Manual Setup

1. Go to your repository: https://github.com/Sachet-17/llm-medication-verification-system
2. Click **Settings** → **Pages**
3. Source: **Deploy from a branch**
4. Branch: **main** or **gh-pages** (create this branch)
5. Folder: **/ (root)** or **/frontend/build**
6. Click **Save**

### Step 3: Update API URLs

Before building, set environment variables for production API URLs:

```bash
# In frontend/.env.production
REACT_APP_FASTAPI_URL=https://your-fastapi-app.onrender.com
REACT_APP_DJANGO_URL=https://your-django-app.onrender.com
```

Or set them in GitHub Secrets:
1. Go to repository **Settings** → **Secrets and variables** → **Actions**
2. Add secrets:
   - `REACT_APP_FASTAPI_URL`
   - `REACT_APP_DJANGO_URL`

### Step 4: Enable GitHub Pages

1. Go to repository **Settings** → **Pages**
2. Enable GitHub Pages
3. Your site will be at: `https://sachet-17.github.io/llm-medication-verification-system`

## Option 2: Deploy Backends

### Recommended Platforms

#### For FastAPI Backend:

**Render (Free tier available):**
1. Go to: https://render.com
2. New → Web Service
3. Connect your GitHub repository
4. Settings:
   - Build Command: `cd backend_fastapi && pip install -r requirements.txt`
   - Start Command: `cd backend_fastapi && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables from your `.env` file
6. Deploy

**Railway (Free tier available):**
1. Go to: https://railway.app
2. New Project → Deploy from GitHub
3. Select your repository
4. Add environment variables
5. Deploy

#### For Django Backend:

**Render:**
1. New → Web Service
2. Build Command: `cd backend_django && pip install -r requirements.txt && python manage.py migrate`
3. Start Command: `cd backend_django && gunicorn medication_verification.wsgi:application`
4. Add environment variables
5. Deploy

**Note:** You'll need to update `ALLOWED_HOSTS` in Django settings to include your Render/Railway URL.

## Option 3: Full Stack Deployment (All-in-One)

### Render (Recommended for Full Stack)

1. **Deploy FastAPI:**
   - Create Web Service
   - Root: `backend_fastapi`
   - Build: `pip install -r requirements.txt`
   - Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

2. **Deploy Django:**
   - Create Web Service
   - Root: `backend_django`
   - Build: `pip install -r requirements.txt && python manage.py migrate`
   - Start: `gunicorn medication_verification.wsgi:application --bind 0.0.0.0:$PORT`

3. **Deploy Frontend:**
   - Create Static Site
   - Root: `frontend`
   - Build: `npm install && npm run build`
   - Publish: `build`

### Environment Variables Needed

For each backend service, add these environment variables:

**FastAPI:**
```env
AWS_ACCESS_KEY_ID=your_aws_key
AWS_SECRET_ACCESS_KEY=your_aws_secret
AWS_REGION=us-east-1
GOOGLE_API_KEY=your_gemini_key
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=$PORT
FASTAPI_BASE_URL=https://your-fastapi-app.onrender.com
DJANGO_BASE_URL=https://your-django-app.onrender.com
```

**Django:**
```env
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=your-django-app.onrender.com
FASTAPI_BASE_URL=https://your-fastapi-app.onrender.com
```

## Quick Start: Deploy Frontend to GitHub Pages

1. **Create deployment workflow:**
   ```bash
   mkdir -p .github/workflows
   # Create the workflow file (see above)
   ```

2. **Add environment variables:**
   - Repository Settings → Secrets → Actions
   - Add `REACT_APP_FASTAPI_URL` and `REACT_APP_DJANGO_URL`

3. **Push to main branch:**
   ```bash
   git add .github/workflows/deploy-pages.yml
   git commit -m "Add GitHub Pages deployment"
   git push
   ```

4. **Enable GitHub Pages:**
   - Repository Settings → Pages
   - Source: GitHub Actions
   - Your site will be live in ~2 minutes

## Post-Deployment Checklist

- [ ] Update `ALLOWED_HOSTS` in Django settings
- [ ] Update CORS settings in FastAPI
- [ ] Set environment variables on hosting platform
- [ ] Test API endpoints
- [ ] Test frontend → backend connectivity
- [ ] Set up custom domain (optional)
- [ ] Enable HTTPS (usually automatic)

## Troubleshooting

### CORS Errors
Update CORS in FastAPI `app/main.py`:
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://sachet-17.github.io", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### API Not Connecting
- Check environment variables are set correctly
- Verify CORS settings
- Check network tab in browser dev tools
- Verify backend URLs are correct

### Build Failures
- Check Node.js version (18+)
- Verify all dependencies are in package.json
- Check for build errors in Actions logs

## Cost Estimates

- **GitHub Pages**: Free
- **Render Free Tier**: Free (with limitations)
- **Railway Free Tier**: Free (with usage limits)
- **Heroku**: Free tier discontinued, paid from $7/month

## Next Steps

1. Deploy frontend to GitHub Pages
2. Deploy backends to Render/Railway
3. Update frontend API URLs
4. Test everything works end-to-end
5. Share your live application! 🚀

