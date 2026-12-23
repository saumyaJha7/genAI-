from fastapi import FastAPI, UploadFile, File, Form
from parser import parse_pdf

app = FastAPI()


@app.post("/match")
async def match_resume(
    pdf: UploadFile = File(...),
    jd: str = Form(...)
):
    pdf_bytes = await pdf.read()

    resume_text = parse_pdf(pdf_bytes)

    return {
        "resume_text": resume_text,
        "jd": jd
    }