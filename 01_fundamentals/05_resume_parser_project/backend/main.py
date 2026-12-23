import logging

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from groq import GroqError

from extractor import extract_details
from parser import parse_pdf
from schemas import MatchScore
from scorer import calculate_score

# Parser diagnostics can include fragments of malformed uploaded documents.
pdf_logger = logging.getLogger("pypdf")
pdf_logger.addHandler(logging.NullHandler())
pdf_logger.propagate = False

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500"],
    allow_methods=["POST"],
)


@app.post("/match", response_model=MatchScore)
async def match_resume(
    pdf: UploadFile = File(...),
    jd: str = Form(...)
):
    jd = jd.strip()
    if not jd:
        raise HTTPException(422, "Enter a job description.")
    if pdf.content_type != "application/pdf":
        raise HTTPException(415, "Upload a PDF file.")

    pdf_bytes = await pdf.read()
    if not pdf_bytes:
        raise HTTPException(400, "The uploaded file is empty.")
    if not pdf_bytes.startswith(b"%PDF-"):
        raise HTTPException(400, "The file is not a valid PDF.")

    try:
        resume_text = await run_in_threadpool(parse_pdf, pdf_bytes)
    except Exception:
        raise HTTPException(
            400, "Cannot read this PDF. Check for corruption or password protection."
        ) from None

    if not resume_text.strip():
        raise HTTPException(422, "The PDF contains no extractable text.")

    try:
        stage = "resume extraction"
        resume_details = await run_in_threadpool(extract_details, resume_text, "resume")
        stage = "job description extraction"
        jd_details = await run_in_threadpool(extract_details, jd, "jd")
        stage = "scoring"
        score = await run_in_threadpool(calculate_score, resume_details, jd_details)
    except GroqError:
        raise HTTPException(502, "The matching service failed. Please try again.") from None
    except ValueError:
        raise HTTPException(
            502, f"The model returned invalid data during {stage}. Please try again."
        ) from None

    return {"score": score}
