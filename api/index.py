from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl
from backend.scanner import scan_website

app = FastAPI(title="SecuLens API", version="1.0.0")

# Same-origin deployment is preferred. Restrict CORS if you deploy the frontend separately.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

class ScanRequest(BaseModel):
    url: str

@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "SecuLens API"}

@app.post("/api/scan")
async def scan(request: ScanRequest):
    try:
        return await scan_website(request.url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception:
        raise HTTPException(status_code=502, detail="The target could not be scanned. Check the URL and try again.")
