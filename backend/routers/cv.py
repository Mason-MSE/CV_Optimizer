import os
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from services.ai_service import analyze_cv, optimize_cv
from services.cv_generator import generate_cv_docx

router = APIRouter()

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {".txt", ".docx", ".pdf"}

def extract_text_from_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

def extract_text_from_docx(path: str) -> str:
    from docx import Document
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs)

def extract_text_from_pdf(path: str) -> str:
    from PyPDF2 import PdfReader
    reader = PdfReader(path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)

def extract_text(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".txt":
        return extract_text_from_txt(file_path)
    elif ext == ".docx":
        return extract_text_from_docx(file_path)
    elif ext == ".pdf":
        return extract_text_from_pdf(file_path)
    raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext}")

@router.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    file_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}{ext}")
    with open(file_path, "wb") as f:
        f.write(await file.read())

    try:
        cv_text = extract_text(file_path)
        if not cv_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from the file.")
        feedback = analyze_cv(cv_text)
        return {"feedback": feedback}
    finally:
        os.remove(file_path)

@router.post("/optimize")
async def optimize(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    file_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}{ext}")
    with open(file_path, "wb") as f:
        f.write(await file.read())

    try:
        cv_text = extract_text(file_path)
        if not cv_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from the file.")
        optimized_text = optimize_cv(cv_text)

        output_filename = f"optimized_cv_{file_id}.docx"
        output_path = os.path.join(OUTPUT_DIR, output_filename)
        generate_cv_docx(optimized_text, output_path)

        return FileResponse(
            output_path,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename="optimized_cv.docx",
            headers={"X-Optimized-Text": optimized_text.replace("\n", "\\n")[:500]}
        )
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)

@router.post("/full")
async def full_analysis(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    file_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}{ext}")
    with open(file_path, "wb") as f:
        f.write(await file.read())

    try:
        cv_text = extract_text(file_path)
        if not cv_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from the file.")

        feedback = analyze_cv(cv_text)
        optimized_text = optimize_cv(cv_text)

        output_filename = f"optimized_cv_{file_id}.docx"
        output_path = os.path.join(OUTPUT_DIR, output_filename)
        generate_cv_docx(optimized_text, output_path)

        return {
            "feedback": feedback,
            "optimized_text": optimized_text,
            "download_url": f"/api/cv/download/{output_filename}"
        }
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)

@router.get("/download/{filename}")
async def download(filename: str):
    file_path = os.path.join(OUTPUT_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(
        file_path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename="optimized_cv.docx"
    )
