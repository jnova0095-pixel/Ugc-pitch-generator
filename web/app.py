"""
Web UI for the Phase 1 outreach tool.

Thin FastAPI wrapper around src/generate.py: same generation, style-check,
and repetition-check pipeline the CLI uses, just reachable from a browser
instead of a terminal. No new pipeline logic lives here.

Run locally:
    pip install -r requirements.txt
    export ANTHROPIC_API_KEY=sk-ant-...
    uvicorn web.app:app --reload
    # open http://127.0.0.1:8000

Without ANTHROPIC_API_KEY set, the app still runs and serves the UI, but
every generate request runs in mock mode (same placeholder behavior as the
CLI's --mock flag) so the wiring can be checked without spending credits.
"""

import csv
import io
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from generate import generate_for_rows
from prompts import load_niche_mapping

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="Supernova Outreach Tool")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

REQUIRED_FIELDS = ["company_name", "contact_first_name", "niche_category", "brand_specific_observation"]


class Company(BaseModel):
    company_name: str
    contact_first_name: str
    contact_email: str = ""
    niche_category: str
    brand_specific_observation: str


class GenerateRequest(BaseModel):
    companies: list[Company]
    mock: bool = False


def _has_api_key() -> bool:
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


def _run_pipeline(rows: list[dict], mock_requested: bool) -> dict:
    use_mock = mock_requested or not _has_api_key()
    try:
        results, warnings = generate_for_rows(rows, mock=use_mock)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Generation failed: {e}")
    return {"results": results, "repetition_warnings": warnings, "mock": use_mock}


@app.get("/", response_class=HTMLResponse)
def index():
    return (STATIC_DIR / "index.html").read_text()


@app.get("/api/status")
def status():
    return {"has_api_key": _has_api_key()}


@app.get("/api/niches")
def niches():
    mapping = load_niche_mapping()
    return {key: value["label"] for key, value in mapping.items()}


@app.post("/api/generate")
def generate(req: GenerateRequest):
    if not req.companies:
        raise HTTPException(status_code=400, detail="Add at least one company.")
    rows = [c.model_dump() for c in req.companies]
    return _run_pipeline(rows, req.mock)


@app.post("/api/generate-csv")
async def generate_csv(file: UploadFile = File(...), mock: bool = False):
    raw = (await file.read()).decode("utf-8-sig")
    rows = list(csv.DictReader(io.StringIO(raw)))
    if not rows:
        raise HTTPException(status_code=400, detail="CSV has no rows.")
    missing = [f for f in REQUIRED_FIELDS if f not in rows[0]]
    if missing:
        raise HTTPException(status_code=400, detail=f"CSV is missing required column(s): {', '.join(missing)}")
    return _run_pipeline(rows, mock)
