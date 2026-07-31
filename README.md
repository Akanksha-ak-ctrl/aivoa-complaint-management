# AI-Powered Customer Complaint Management System

A pharmaceutical **Quality Management System (QMS)** module for logging customer
complaints on **API** and **Finished Dosage Form (FDF)** products. A quality
reviewer pastes a complaint email (or uploads a PDF/DOCX/TXT/EML), and a
**LangGraph + Groq** agent reads it, extracts the structured intake fields,
classifies the **risk to patient safety**, and auto-populates the *Log Customer
Complaint* form — the reviewer just verifies and saves.

> Built for the AIVOA.AI AI Product Engineer assignment. The UI follows the
> reference two-panel layout: complaint form on the left, AI Intake Assistant on
> the right.

---

## Why this exists (the QMS context)

In pharma manufacturing, a **customer complaint** is any expression of
dissatisfaction about the quality, identity, safety, purity, or efficacy of a
marketed product (particulate matter in a vial, an out-of-specification API
assay, a suspected adverse event, damaged packaging, etc.). Under GMP, every
complaint must be **logged, risk-assessed, investigated, and — where required —
reported to regulators**, often feeding into a CAPA. The tedious first step is
transcribing an unstructured email/phone note into a structured record. This
project automates that intake step and adds an AI risk classification to help
triage.

---

## Tech stack (as mandated)

| Layer            | Choice                                             |
| ---------------- | -------------------------------------------------- |
| Frontend         | **React 18** + **Redux Toolkit** (Vite)            |
| Backend          | **Python** + **FastAPI**                           |
| AI orchestration | **LangGraph** (explicit state-machine workflow)    |
| LLM              | **Groq** — `gemma2-9b-it` (primary), `llama-3.3-70b-versatile` available |
| Database         | **PostgreSQL** (SQLite fallback for zero-setup run) |
| Font             | **Google Inter**                                   |

---

## Architecture

```
┌────────────────────────────┐         ┌─────────────────────────────────────┐
│   React + Redux frontend    │  HTTP   │            FastAPI backend           │
│                             │ ─────▶  │                                     │
│  ComplaintForm  AIAssistant │         │  /api/ai/analyze        (text)      │
│      ▲              │        │         │  /api/ai/analyze-document (upload)  │
│      │ populateFromAI       │         │  /api/ai/chat                       │
│      └──── Redux store ◀─────┼─ JSON ──│  /api/complaints        (CRUD)      │
└────────────────────────────┘         │             │                       │
                                        │             ▼                       │
                                        │      LangGraph agent                │
                                        │  ingest → extract → risk → finalize │
                                        │             │                       │
                                        │        Groq (gemma2-9b-it)          │
                                        │             │                       │
                                        │        PostgreSQL / SQLite          │
                                        └─────────────────────────────────────┘
```

### The LangGraph workflow (`backend/app/agent/`)

The agent is a compiled `StateGraph` with a shared `IntakeState` that flows
through four nodes (see `graph.py`, `nodes.py`, `state.py`):

1. **ingest** — normalizes the incoming complaint text and starts a trace.
2. **extract_fields** — calls Groq `gemma2-9b-it` with a strict JSON prompt
   (`prompts.py`) to pull the 13 form fields; the output is validated against a
   Pydantic schema so junk keys are dropped and missing fields become blanks.
3. **assess_risk** *(bonus: AI Risk Classification)* — calls Groq again with the
   extracted fields and returns `risk_level` (Critical/Major/Minor),
   patient-safety impact, regulatory-reportable flag, recommended priority,
   rationale, and key factors.
4. **finalize** — seeds the form's severity/priority from the risk result if the
   text didn't state them, then returns the assembled response.

Every LLM node **falls back to a deterministic offline extractor**
(`fallback.py`) if no `GROQ_API_KEY` is set or a call fails, so the end-to-end
demo never breaks. The `engine` field in the response tells you which path ran
(`groq:gemma2-9b-it` vs `offline-fallback`).

### End-to-end request flow

1. Reviewer pastes text / drops a file in **AIAssistant.jsx**.
2. A Redux thunk (`store/thunks.js`) calls the API client (`api/client.js`).
3. FastAPI (`routers/ai.py`) parses any document (`utils/document.py`) and calls
   `run_intake_agent()`.
4. LangGraph runs `ingest → extract → risk → finalize` and returns JSON.
5. The thunk dispatches `populateFromAI` → the **complaintSlice** fills the form,
   and `analyzeSuccess` → the **aiSlice** shows the risk card + chat message.
6. Reviewer verifies and clicks **Save Complaint** → `POST /api/complaints`
   persists it.

---

## Getting started

### 1. Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env and paste your Groq key:  GROQ_API_KEY=gsk_...
# (Get one at https://console.groq.com/keys)

uvicorn app.main:app --reload --port 8000
```

API docs: <http://localhost:8000/docs> · Health: <http://localhost:8000/api/health>

**Using PostgreSQL (assignment target):**

```bash
docker compose up -d db     # from repo root
# then in backend/.env:
# DATABASE_URL=postgresql+psycopg2://complaint:complaint@localhost:5432/complaints
```

If you don't set `DATABASE_URL`, it uses a local `complaints.db` SQLite file so
you can run instantly.

### 2. Frontend

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173  (proxies /api to :8000)
```

### 3. Try it

Paste one of the sample complaints from `backend/sample_complaints/` (or upload
the `.eml`) and watch the form populate + the risk card appear. Generate a PDF
sample with `python backend/make_sample_pdf.py` (needs `pip install reportlab`).

---

## API reference

| Method | Endpoint                     | Purpose                                    |
| ------ | ---------------------------- | ------------------------------------------ |
| POST   | `/api/ai/analyze`            | Analyze pasted complaint text              |
| POST   | `/api/ai/analyze-document`   | Upload PDF/DOCX/TXT/EML → analyze          |
| POST   | `/api/ai/chat`               | Ask the assistant about the complaint      |
| POST   | `/api/complaints`            | Save a complaint                           |
| GET    | `/api/complaints`            | List complaints                            |
| GET    | `/api/complaints/{id}`       | Fetch one complaint                        |
| GET    | `/api/health`               | Health + which LLM engine is active        |

---

## Project structure

```
complaint-management-system/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app + CORS + startup
│   │   ├── config.py          # env settings (Groq, DB, CORS)
│   │   ├── database.py        # SQLAlchemy engine/session
│   │   ├── models.py          # Complaint ORM model
│   │   ├── schemas.py         # Pydantic API contract
│   │   ├── crud.py            # DB operations
│   │   ├── routers/           # ai.py, complaints.py
│   │   ├── agent/             # LangGraph: state, prompts, llm, nodes, graph, fallback
│   │   └── utils/document.py  # PDF/DOCX/TXT/EML text extraction
│   ├── sample_complaints/     # realistic pharma complaints (eml/txt)
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── store/             # Redux: complaintSlice, aiSlice, thunks
│       ├── api/client.js
│       └── components/        # ComplaintForm, AIAssistant, RiskAssessment
└── docker-compose.yml         # Postgres
```

---

## Notes & assumptions

- Production-grade OCR/parsing is out of scope (per the brief); document parsing
  reads the text layer only.
- The offline fallback exists purely so the app is demoable without a key — the
  intended path is the Groq LLM.
- Sample complaints are fictional and created for demonstration.
```
