import logging
import os
import uuid
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from starlette.concurrency import run_in_threadpool
from google.genai.errors import APIError
from pydantic import ValidationError
from pathlib import Path
import zipfile
from fastapi.responses import FileResponse
from services.ai_service import run_application
from services.latex_generator import generate_latex
from services.cv_generator import generate_cv_docx

router = APIRouter()
logger = logging.getLogger(__name__)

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
    paragraphs = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        paragraphs.extend(" | ".join(cell.text for cell in row.cells) for row in table.rows)
    return "\n".join(paragraphs)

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

MAX_UPLOAD = 10 * 1024 * 1024


async def process(file, job_description, api_key, analysis_only=False):
    if len(job_description) > 30000 or len(api_key) > 512:
        raise HTTPException(400, '职位描述或 API Key 过长。')
    ext = os.path.splitext(file.filename or '')[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, '请上传 TXT、DOCX 或 PDF。')
    file_id = uuid.uuid4().hex
    file_path = os.path.join(UPLOAD_DIR, file_id + ext)
    try:
        content = await file.read(MAX_UPLOAD + 1)
        if len(content) > MAX_UPLOAD:
            raise HTTPException(413, '文件不能超过 10 MB。')
        with open(file_path, 'wb') as output:
            output.write(content)
        try:
            cv_text = await run_in_threadpool(extract_text, file_path)
        except Exception:
            raise HTTPException(400, '无法读取文件，请检查文件格式或上传可提取文本的 PDF。')
        if not cv_text.strip() or len(cv_text) > 60000:
            raise HTTPException(400, '简历文本为空或超过 60,000 字符。扫描 PDF 请先识别文字。')
        try:
            result = await run_in_threadpool(run_application, cv_text, job_description, api_key, analysis_only)
        except APIError as error:
            code = getattr(error, 'code', None)
            if code in (401, 403):
                raise HTTPException(400, 'Gemini API Key 无效或没有访问权限。')
            if code == 429:
                raise HTTPException(429, 'Gemini 配额不足或请求过于频繁，请稍后重试。')
            logger.exception('Gemini API error (code=%s)', code)
            raise HTTPException(502, f'Gemini 请求失败（{code or "unknown"}），请检查模型/配额/网络后重试。')
        except ValidationError:
            logger.exception('Gemini response validation failed')
            raise HTTPException(502, 'Gemini 返回格式不完整，请重试。')
        except ValueError as error:
            if not api_key.strip() and not os.getenv('GOOGLE_API_KEY'):
                raise HTTPException(400, str(error))
            logger.exception('Application processing failed')
            raise HTTPException(502, '匹配评估不完整，请重试。')
        except Exception:
            logger.exception('Unhandled CV processing error')
            raise HTTPException(502, 'AI 服务暂时不可用，请稍后重试。')
        if analysis_only:
            return result
        result['downloads'] = await run_in_threadpool(create_outputs, result, file_id)
        result['download_url'] = result['downloads']['cv_docx']
        return result
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)
        await file.close()


def create_outputs(result, file_id):
    directory = Path(OUTPUT_DIR) / file_id
    directory.mkdir()
    for name, field in [('optimized_cv', 'optimized_text'), ('cover_letter', 'cover_letter')]:
        text = result[field]
        generate_cv_docx(text, str(directory / (name + '.docx')))
        (directory / (name + '.txt')).write_text(text, encoding='utf-8')
        latex = generate_latex(text, resume=result.get('resume_layout'),
                               document_type='cv' if name == 'optimized_cv' else 'letter')
        (directory / (name + '.tex')).write_text(latex, encoding='utf-8')
        result['latex' if name == 'optimized_cv' else 'cover_letter_latex'] = latex
    with zipfile.ZipFile(directory / 'overleaf.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
        archive.write(directory / 'optimized_cv.tex', 'main.tex')
        archive.write(directory / 'cover_letter.tex', 'cover_letter.tex')
        archive.writestr('README.txt', 'Upload this ZIP to Overleaf. Select XeLaTeX as compiler. '
                         'Compile main.tex for CV; set cover_letter.tex as main document for the letter.')
    return {key: f'/api/cv/download/{file_id}/{filename}' for key, filename in {
        'cv_docx': 'optimized_cv.docx', 'cv_tex': 'optimized_cv.tex',
        'cover_letter_docx': 'cover_letter.docx', 'cover_letter_txt': 'cover_letter.txt',
        'cover_letter_tex': 'cover_letter.tex', 'overleaf_zip': 'overleaf.zip'}.items()}


@router.post('/analyze')
async def analyze(file: UploadFile = File(...), job_description: str = Form(''), api_key: str = Form('')):
    return await process(file, job_description, api_key, True)


@router.post('/optimize')
@router.post('/full')
async def full_analysis(file: UploadFile = File(...), job_description: str = Form(''), api_key: str = Form('')):
    return await process(file, job_description, api_key)


@router.get('/download/{file_id}/{filename}')
async def download(file_id: str, filename: str):
    allowed = {'optimized_cv.docx', 'optimized_cv.tex', 'cover_letter.docx',
               'cover_letter.txt', 'cover_letter.tex', 'overleaf.zip'}
    if len(file_id) != 32 or any(c not in '0123456789abcdef' for c in file_id) or filename not in allowed:
        raise HTTPException(404, 'File not found')
    file_path = Path(OUTPUT_DIR) / file_id / filename
    if not file_path.is_file():
        raise HTTPException(404, 'File not found')
    media_type = {'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                  'zip': 'application/zip', 'tex': 'application/x-tex', 'txt': 'text/plain'}
    return FileResponse(file_path, media_type=media_type[filename.rsplit('.', 1)[1]], filename=filename)
