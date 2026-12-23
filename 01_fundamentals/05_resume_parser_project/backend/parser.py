from pypdf import PdfReader
from io import BytesIO


def parse_pdf(pdf_bytes: bytes) -> str:
    reader = PdfReader(BytesIO(pdf_bytes))

    text = []

    for page in reader.pages:
        text.append(page.extract_text() or "")

    return "\n".join(text)