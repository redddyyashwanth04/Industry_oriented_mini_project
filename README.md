# MarketMinds AI 🚀
**AI-Powered Sales & Marketing Intelligence Platform**

Built with FastAPI · LangChain · Groq (Llama 3.3 70B) · Google Gemini Embeddings · ChromaDB · SQLite

---

## Project Structure

```
marketminds/
├── .env                        ← API keys (fill this in first!)
├── requirements.txt
├── seed_data.py                ← Creates demo DB + leads CSV
│
├── backend/
│   ├── app.py                  ← FastAPI server (run this)
│   └── src/
│       ├── campaigns/
│       │   ├── crawler.py      ← Web scraper (BeautifulSoup)
│       │   ├── ingestion.py    ← URL → ChromaDB vector store
│       │   ├── retriever.py    ← Semantic search over user's DB
│       │   ├── generator.py    ← Email + LinkedIn campaign RAG
│       │   ├── market_analysis.py ← SWOT analysis RAG
│       │   └── sales_pitch.py  ← Personalised pitch RAG
│       ├── analytics/
│       │   └── lead_scoring.py ← CSV → propensity scoring
│       ├── insights/
│       │   └── sql_insights.py ← NL → SQL agent
│       └── utils/
│           └── llm_client.py   ← Groq LLM initialiser
│
└── frontend/
    └── index.html              ← Full SaaS UI (open in browser)
```

---

## Setup Instructions

### 1. Get API Keys

| Key | Where to get |
|-----|-------------|
| `GROQ_API_KEY` | https://console.groq.com/keys (free) |
| `GOOGLE_API_KEY` | https://aistudio.google.com/app/apikey (free) |

### 2. Fill in .env

Open `.env` and replace the placeholder values:
```
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxx
GOOGLE_API_KEY=AIzaxxxxxxxxxxxxxxxx
```

### 3. Create & activate virtual environment

```bash
cd marketminds
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Seed demo data (SQLite DB + sample leads CSV)

```bash
python seed_data.py
```

This creates:
- `backend/data/test_user_123/database.db` — sales data for SQL Insights
- `backend/data/test_user_123/leads.csv`   — 10 sample leads for scoring

### 6. Start the backend

```bash
uvicorn backend.app:app --reload
```

You should see:
```
INFO: Uvicorn running on http://127.0.0.1:8000
```

### 7. Open the frontend

Open `frontend/index.html` in your browser.
Click **Check Backend** — it should say "Backend connected ✓"

---

## Using the Platform

### Dashboard
- Paste any product URL → click **Ingest** to build the knowledge base
- All stats update live as you use features

### Campaign Generator
1. Ingest a product URL (top strip)
2. Choose tab: Email / LinkedIn / Pitch
3. Fill in the form → Generate

### Market Analysis
1. Enter product topic
2. Optionally paste URL to ingest fresh data
3. Click Run SWOT Analysis

### Lead Scoring
1. Click **Score Leads** — uses the seeded `leads.csv`
   OR upload your own CSV (columns: `name`, `engagement_score`, `company_size_score`)
2. View ranked leads with Hot / Warm / Cold badges

### SQL Insights
- Click example queries or type your own
- Works on the seeded `database.db` (products, customers, orders tables)

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/api/v1/onboard` | Ingest URL → ChromaDB |
| POST | `/api/v1/upload/leads/{user_id}` | Upload leads CSV |
| GET | `/api/v1/analyze/leads/{user_id}` | Get scored leads |
| POST | `/api/v1/generate/campaign` | Email + LinkedIn generation |
| POST | `/api/v1/generate/pitch` | Personalised sales pitch |
| POST | `/api/v1/analyze/market` | SWOT analysis |
| POST | `/api/v1/insights/sql` | NL → SQL query |

Interactive docs: http://127.0.0.1:8000/docs

---

## Tech Stack

- **LLM**: Llama 3.3 70B via Groq (ultra-fast inference)
- **Embeddings**: Google Gemini `gemini-embedding-001`
- **Vector DB**: ChromaDB (local, per-user isolated)
- **Framework**: FastAPI + LangChain
- **Frontend**: Vanilla HTML/CSS/JS (zero dependencies)
