# Resume Matcher

Open [frontend/index.html](frontend/index.html) directly in a modern browser.
No installation or server is required.

Select or drop a PDF, continue, paste a job description, and click **Analyze Resume**.
The demo always returns **85%** after a short delay. It does not parse or transmit
the resume. Back preserves inputs. Start Again or a page refresh clears them.

- `frontend/index.html` defines the three steps.
- `frontend/style.css` provides the responsive layout and interaction styles.
- `frontend/script.js` manages in-memory state, validation, and the mock response.

For future integration, replace the body of `analyzeResume` with a multipart
`POST /match` using FormData fields `pdf` and `jd`. The expected response is
`{"score": 85}` with an integer from 0 through 100. The backend directory is empty.
