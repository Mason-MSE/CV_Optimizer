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
# Optional: set GOOGLE_API_KEY in .env, or enter it in the UI
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Job-targeted application materials

- Enter a Gemini API Key in the interface (kept in page memory only). Alternatively set `GOOGLE_API_KEY` on the server. Startup does not require a key.
- Upload a TXT, DOCX or text-based PDF CV (up to 10 MB) and paste a job description (up to 30,000 characters).
- Generate a tailored CV and cover letter, with Word, LaTeX and cover-letter TXT downloads. Without a job description, generation is generic and no match score is shown.
- Download the Overleaf ZIP, upload it as a new Overleaf project and select **XeLaTeX**. `main.tex` is the CV; select `cover_letter.tex` as the main document to compile the letter. Chinese and English are supported.
- Matching targets **98%**, with at most two rewrite attempts. Requirements are extracted once and each is equally weighted: met = 1, partial = 0.5, missing = 0. The score is earned points divided by requirement count. Evidence quotes must exist in both the original CV and evaluated draft; unverifiable quotes count as missing. The best-scoring draft is retained.
- Scores are AI estimates, not a guarantee of employer ATS results. Unsupported qualifications remain gaps; the app does not promise 98% for every candidate or invent experience to reach it. Review generated materials before using them.
- The backend sends CV text and job descriptions to Gemini. Uploaded source files are removed after processing; generated documents remain in `backend/outputs` (or the Docker outputs volume) until manually deleted. Download links use unguessable IDs but require no login; deploy behind access control for shared use.

`POST /api/cv/analyze`, `/api/cv/optimize`, and `/api/cv/full` accept multipart `file`, `job_description`, and `api_key`. Optimize/full now return JSON with previews, scores and download links (instead of a binary Word response). The UI uses these links for binary downloads.

Docker: run `docker compose up --build`; no `.env` file is required when entering a key in the UI. Shell environment variables `GOOGLE_API_KEY` and `GEMINI_MODEL` configure the container. Local backend startup still reads `backend/.env` optionally.

### Validation

```bash
cd backend
pip install -r requirements.txt httpx==0.28.1
python -m unittest discover -s tests -v
cd ../frontend
npm ci
npm run build
```

The tests mock Gemini and cover scoring, missing evidence, bounded optimization, key configuration, uploads and exports. A live generation requires a valid Gemini key and model access.
