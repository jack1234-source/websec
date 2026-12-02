# SecuLens — Website Security Analyzer

A learning-focused website security analyzer built with plain HTML, CSS, JavaScript, and FastAPI.

## Features
- HTTPS check
- HTTP security header checks
- Cookie attribute review for observed `Set-Cookie` headers
- Security score and grade
- Actionable recommendations
- Manual redirect handling and basic SSRF destination validation

## Run locally

Requires Python 3.10+.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
uvicorn api.index:app --reload
```

Open the frontend at `http://127.0.0.1:8000/frontend/` only if you add a static mount. For a simple local setup, serve the frontend directory in a second terminal:

```bash
python -m http.server 5500 --directory frontend
```

The frontend's `/api/scan` fetch expects same-origin routing. For local development, use a small reverse proxy or change the fetch URL in `frontend/script.js` to `http://127.0.0.1:8000/api/scan` and enable a narrowly scoped CORS origin in `api/index.py`.

## Deploy to Vercel
1. Push this repository to GitHub.
2. Import the repository in Vercel.
3. Set the project root to the repository root.
4. Deploy; Vercel detects `requirements.txt` for the Python function.

## Important security limitations
This is an educational baseline, not a production-grade vulnerability scanner. The backend performs DNS/IP checks and validates redirect destinations, but DNS rebinding and network-layer edge cases require stronger egress controls in production. For a public deployment, add strict rate limiting, request quotas, abuse monitoring, and ideally an outbound proxy that blocks private/reserved address ranges at connection time. Do not use this tool to scan websites without authorization.

The score is a simple configuration checklist, not a standardized security rating. Some sites intentionally omit certain headers or set cookies only on authenticated routes.
