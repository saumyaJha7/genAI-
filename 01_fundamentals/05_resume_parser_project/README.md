# Resume Matcher — GenAI-Powered Resume Analysis

## Overview

Upload a text-based resume PDF and paste a job description (JD) to get an estimated
percentage match. The app extracts comparable information from both documents
before asking a language model to assess alignment. This educational project
demonstrates a three-call GenAI workflow. The score is not a hiring recommendation.

## Features

- Select or drop a PDF, enter a JD, and go back without losing either input.
- Extract text from the PDF and convert both documents into structured details.
- Compare skills, experience, and projects and display a percentage score.
- Validate inputs, prevent duplicate submissions, and show errors inline.
- Use **Start Again** to clear the form and analyze another pair.

## Tech Stack

| Technology | Responsibility |
| --- | --- |
| HTML, CSS, vanilla JavaScript | Three-step interface, in-memory state and multipart requests |
| Python, FastAPI, Uvicorn | Local API, request handling and response validation |
| python-multipart, pypdf | Read form uploads and extract PDF text |
| Groq Python SDK | Send prompts and JSON schemas to the configured model |
| Pydantic | Define and validate document details and scores |
| python-dotenv | Load local backend configuration |

## System Architecture

Blue nodes are Groq calls. The other processing steps run locally.

```mermaid
flowchart TD
    UI["Browser frontend"] -->|"multipart/form-data"| API["FastAPI POST /match"]
    API -->|"PDF bytes"| PDF["Python: parse_pdf"]
    PDF -->|"Resume text"| R["Groq 1: extract resume details"]
    R --> RD["Pydantic: resume Details"]
    RD -->|"Then"| J["Groq 2: extract JD details"]
    API -->|"JD text"| J
    J --> JD["Pydantic: JD Details"]
    RD --> S["Groq 3: compare both documents"]
    JD --> S
    S --> V["Pydantic: MatchScore"]
    V --> OUT["FastAPI JSON response: score"]
    OUT -->|"Percentage"| UI
    classDef model fill:#dbeafe,stroke:#2563eb,color:#17243d
    class R,J,S model
```

## How It Works

1. The user selects a PDF and enters a job description.
2. The browser posts `pdf` and `jd` as `multipart/form-data`.
3. FastAPI reads the upload and pypdf extracts text. Empty or unreadable inputs stop here.
4. Groq extracts resume details, which Pydantic validates as `Details`.
5. Groq extracts the JD requirements using the same schema.
6. The scorer sends both validated objects as JSON to Groq for comparison.
7. Pydantic validates the response as a strict integer score from 0 through 100.
8. FastAPI returns only the score and the browser displays it as a percentage.

FastAPI runs synchronous parsing and model calls in a thread pool, awaiting each
step before starting the next.

## GenAI Concepts Demonstrated

- **API integration and prompts.** A shared Groq client uses the model configured
  in the backend. System messages supply extraction or scoring instructions.
  User messages contain document data. Both prompts tell the model to ignore
  embedded instructions and avoid inventing qualifications.
- **Structured information extraction.** Pydantic generates JSON schemas for
  Groq's strict structured outputs. The extractor constrains the document type
  using the form field and validates the returned skills, experience and projects.
  Missing lists should be empty and missing experience should be an empty string.
- **Sequential chaining and evaluation.** The two extraction results feed a third
  call. The model applies the rubric below. Pydantic checks the result's shape
  and range but cannot verify factual accuracy or the model's arithmetic.

## Scoring Methodology

| Category | Weight | What the prompt evaluates |
| --- | ---: | --- |
| Skills | 50% | Equivalent terminology and partial credit for transferable skills |
| Experience | 30% | Relevance and duration |
| Projects and practical relevance | 20% | Similarity to requested work, independent of project count |

Mandatory requirements take priority over preferred ones. The prompt asks the
model to ignore unrelated personal characteristics and qualifications the JD
does not require. Missing resume evidence earns zero for an applicable criterion.

If a category is absent from the JD, its weight is redistributed proportionally.
For example, with only skills and experience, their weights become 62.5% and
37.5%. The prompt specifies zero if no criteria apply and rounds the final
weighted average once. This is a custom MVP rubric, not an industry standard.

## Folder Structure

Paths are relative to `01_fundamentals/05_resume_parser_project` in the course repository.

```text
05_resume_parser_project/
├── backend/
│   ├── .env.example       # Configuration template
│   ├── main.py            # API, CORS, validation and orchestration
│   ├── parser.py          # PDF text extraction
│   ├── llm.py             # Groq client and model settings
│   ├── schemas.py         # Details and MatchScore models
│   ├── extractor.py       # Shared extraction prompt and function
│   ├── scorer.py          # Comparison prompt and score validation
│   └── requirements.txt   # Direct Python dependencies
├── frontend/
│   ├── index.html         # Upload, JD and result screens
│   ├── style.css          # Responsive layout and interaction states
│   └── script.js          # State, validation and API requests
├── .gitignore
└── README.md
```

## Local Setup

Use Git, Python 3.13 (tested), a modern browser and a Groq account.

### 1. Clone the repository

```sh
git clone https://github.com/saumyaJha7/genAI-.git
cd genAI-/01_fundamentals/05_resume_parser_project
```

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
cd backend
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS or Linux**

```sh
cd backend
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies and configure Groq

With the environment active in `backend/`, run the following. Skip the copy
command if you already have a configured `.env`.

```sh
python -m pip install -r requirements.txt
cp .env.example .env
```

In PowerShell, `Copy-Item .env.example .env` also works. Sign in to the
[Groq console](https://console.groq.com/keys), create an API key and set
`GROQ_API_KEY` in `backend/.env`. Set `GROQ_MODEL` to a model supporting
[strict structured outputs](https://console.groq.com/docs/structured-outputs).
The project was tested with `openai/gpt-oss-20b`. Keep the key out of Git and frontend code.

### 4. Start FastAPI

```sh
python -m uvicorn main:app --reload
```

Open [Swagger UI](http://localhost:8000/docs) to test the endpoint directly.
For optional standalone checks, run `python -X utf8 llm.py`, `python -X utf8 extractor.py`
or `python -X utf8 scorer.py` from the activated backend environment. These use live
Groq calls. UTF-8 mode handles Unicode in model replies on Windows.

### 5. Start the frontend

In a second terminal at `05_resume_parser_project/`, run the following command.
Use `python3` if necessary on macOS or Linux.

```sh
python -m http.server 5500 --bind 127.0.0.1 --directory frontend
```

Open [Resume Matcher](http://localhost:5500). CORS allows this origin and
[127.0.0.1:5500](http://127.0.0.1:5500). Use one frontend server at a time.
Opening the HTML file directly or using another port will fail.

## API Reference

**POST** `http://127.0.0.1:8000/match` accepts `multipart/form-data`.

| Field | Type | Required content |
| --- | --- | --- |
| `pdf` | File | Nonempty `application/pdf` upload with extractable text |
| `jd` | String | Nonblank job description |

Replace the sample path with a local PDF. Use `curl.exe` in Windows PowerShell.

```sh
curl -F "pdf=@resume.pdf;type=application/pdf" -F "jd=Python developer with FastAPI experience" http://127.0.0.1:8000/match
```

Example **200 OK** response (illustrative score)

```json
{"score": 85}
```

| Status | Common cause |
| --- | --- |
| 400 | Empty, invalid or unreadable PDF |
| 415 | Unsupported upload media type |
| 422 | Missing field, blank JD or no extractable text |
| 502 | Groq request failure or invalid model output |

Application errors use a `detail` message. FastAPI may return a list of validation
errors in `detail` for missing or malformed fields.

## Screenshots

| Screen | Preview |
| --- | --- |
| Resume upload | Screenshot pending |
| Job description | Screenshot pending |
| Match result | Screenshot pending |

## Limitations

- Only text-based PDFs are supported. Image-only scans require OCR.
- Each successful analysis uses three sequential model calls. Latency, availability
  and rate limits depend on Groq.
- The simplified rubric and model outputs can vary or be inaccurate. Do not use
  the score for automated hiring decisions.
- The local demo has no authentication or database.

## Privacy

The browser sends the PDF and JD to the local backend. Groq receives the extracted
resume text, JD and structured details, which can include personal information.
The app does not permanently save uploaded PDFs. Temporary upload handling is
separate from [Groq's data handling policies](https://console.groq.com/docs/your-data).
Use fictional or redacted documents when experimenting.

## Future Improvements

Possible extensions include DOCX support, OCR for scanned PDFs, parallel extraction,
category-level scores, missing-skill identification and benchmarking against a
consistent set of examples.
