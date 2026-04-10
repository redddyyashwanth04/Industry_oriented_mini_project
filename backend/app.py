import os
import sys
import shutil
import logging

import pandas as pd
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("marketminds")

# ── Path setup — point Python at backend/src ─────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))   # .../backend
SRC_DIR  = os.path.join(BASE_DIR, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

# ── Internal imports ──────────────────────────────────────────────────────────
from campaigns.ingestion     import build_user_knowledge_base
from campaigns.generator     import generate_smart_campaign
from campaigns.market_analysis import perform_saas_market_analysis
from campaigns.sales_pitch   import generate_personalized_pitch
from analytics.lead_scoring  import calculate_saas_lead_propensity
from insights.sql_insights   import get_saas_business_insights

# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI(title="MarketMinds AI", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

# ── Pydantic models ───────────────────────────────────────────────────────────
class OnboardRequest(BaseModel):
    user_id: str
    url: Optional[str] = None
    product_name: Optional[str] = "The Product"

class PitchRequest(BaseModel):
    user_id: str
    product_name: str
    prospect_profile: Optional[str] = ""

class InsightRequest(BaseModel):
    user_id: str
    query: str

class MarketRequest(BaseModel):
    user_id: str
    product_name: str

# ── Helper ────────────────────────────────────────────────────────────────────
def user_dir(user_id: str) -> str:
    path = os.path.join(BASE_DIR, "data", user_id)
    os.makedirs(path, exist_ok=True)
    return path

# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"status": "MarketMinds AI is running 🚀"}

@app.get("/health")
def health():
    return {"status": "ok"}

# Ingest a URL into the user's vector DB
@app.post("/api/v1/onboard")
def onboard(data: OnboardRequest):
    if not data.url:
        raise HTTPException(400, "url is required")
    user_dir(data.user_id)
    result = build_user_knowledge_base(data.user_id, [data.url])
    logger.info(f"Onboard [{data.user_id}]: {result}")
    return {"message": "Knowledge base synchronised", "detail": result}

# Upload leads CSV
@app.post("/api/v1/upload/leads/{user_id}")
async def upload_leads(user_id: str, file: UploadFile = File(...)):
    dest = os.path.join(user_dir(user_id), "leads.csv")
    with open(dest, "wb") as f:
        shutil.copyfileobj(file.file, f)
    logger.info(f"Leads uploaded for {user_id}")
    return {"message": f"Leads uploaded for {user_id}"}

# Score leads
@app.get("/api/v1/analyze/leads/{user_id}")
def score_leads(user_id: str):
    result = calculate_saas_lead_propensity(user_id)
    if isinstance(result, str):
        return {"data": [], "message": result}
    return {"data": result.to_dict(orient="records"), "message": "ok"}

# Generate campaign (email + LinkedIn)
@app.post("/api/v1/generate/campaign")
def gen_campaign(data: OnboardRequest):
    query = f"Create a marketing campaign for {data.product_name}"
    result = generate_smart_campaign(data.user_id, query)
    return {"result": result}

# Generate personalised sales pitch
@app.post("/api/v1/generate/pitch")
def gen_pitch(data: PitchRequest):
    result = generate_personalized_pitch(
        data.user_id, data.prospect_profile, data.product_name
    )
    return {"result": result}

# Market / SWOT analysis
@app.post("/api/v1/analyze/market")
def market_analysis(data: MarketRequest):
    result = perform_saas_market_analysis(data.user_id, data.product_name)
    return {"result": result}

# Natural-language SQL insights
@app.post("/api/v1/insights/sql")
def sql_insights(data: InsightRequest):
    result = get_saas_business_insights(data.user_id, data.query)
    return {"answer": result}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
