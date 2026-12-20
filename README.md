# Poneglyph Intelligence

An autonomous multi-agent research system built with LangGraph, RAG, ChromaDB, SQLite, React, Groq and Gemini.

Type a topic and a LangGraph pipeline routes it (web, arXiv, hybrid or local knowledge base), gathers and scores sources, writes a cited report with images, and exports it as a styled PDF. Follow-up questions are answered against the report plus a fresh web search.

## Run locally

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # add GROQ_API_KEY and TAVILY_API_KEY
uvicorn api:app --reload      # http://127.0.0.1:8000

cd frontend && npm install && npm run dev
```

Only `GROQ_API_KEY` and `TAVILY_API_KEY` are needed (both have free tiers). `GEMINI_API_KEY` is optional: when set, Gemini is tried first and Groq is the fallback.

## Deploy

- **Backend:** any host that runs a `Procfile` (Railway, Render, etc.). Set the env vars from `.env.example`. On first start an empty database is seeded with the archived reports in `data/seed_reports.json`. To keep generated reports across deploys, attach a volume to the service (any mount path, e.g. `/data`); the app detects Railway's `RAILWAY_VOLUME_MOUNT_PATH` and stores the database there. `DB_PATH` overrides the location.
- **Frontend:** Vercel, root `frontend/`, with `VITE_API_URL` set to the backend URL.

The frontend also bundles the archived reports (`frontend/src/archive/archive.json`), so the archive stays browsable when the backend is asleep or offline.

## Public-demo safeguards

Report generation is rate-limited per IP and capped per day (`RESEARCH_PER_IP_PER_HOUR`, `MAX_REPORTS_PER_DAY`). Deleting reports is disabled unless `ADMIN_TOKEN` is set and sent as `X-Admin-Token`.
