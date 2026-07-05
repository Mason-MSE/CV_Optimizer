# CV Optimizer

AI-powered CV analysis and optimization tool.

## Features

- Upload CV in TXT, DOCX, or PDF format
- AI-powered analysis with constructive feedback
- CV content optimization using Google Gemini
- Download optimized CV as DOCX

## Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: Vue 3 + Vite
- **AI**: Google Gemini Pro

## Quick Start

### Backend

```bash
cd backend
pip install -r requirements.txt
# Ensure GOOGLE_API_KEY is set in .env or environment
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173
