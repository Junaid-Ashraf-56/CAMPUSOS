# CampusOS — AI-Powered Smart Campus & Paperless University Management System

**CampusOS** eliminates physical paperwork, fragmented approvals, and reactive campus operations by connecting **Students**, **Faculty**, **Department Staff**, and **Administrators** in one unified AI-powered platform.

---

## Architecture

- **Backend (`backend/`):** FastAPI + SQLAlchemy 2.0 + Alembic + Pydantic + Celery/Redis + `uv`
  - Strict layered flow: `routes/ → interactors/ → repositories/ + services/ + workers/ → PostgreSQL (pgvector) / Gemini API`
- **Database:** PostgreSQL 16 + `pgvector` (768-dim policy embeddings) + Redis
- **AI & Credentials:** Gemini API (`google-genai`, with smart domain-grounded fallback if `GEMINI_API_KEY` is unset), ReportLab + `qrcode` + SHA-256 verifiable PDF certificates, scikit-learn Ridge time-series workload forecaster
- **Frontend (`frontend/`):** Next.js 15 (App Router, TypeScript), Tailwind CSS, Recharts, TanStack Query, instant **Role Switcher** (`Student` / `Faculty` / `Admin`)

---

## Quick Start

### 1. Start PostgreSQL (`pgvector`) & Redis
```bash
docker compose up -d
```

### 2. Run Migrations, Seed Demo Data & Start FastAPI Backend
```bash
cd backend
uv sync
uv run alembic upgrade head
uv run python scripts/seed_database.py
uv run uvicorn main:app --reload --port 8000
```
*(Optional)* Add your Gemini API key in `backend/.env` (`GEMINI_API_KEY=...`). CampusOS also works out-of-the-box without a key using its domain-grounded fallback.

### 3. Start Next.js Frontend
```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:3000**!

---

## 3-Minute Hackathon Demo Script

1. **Instant Role Switcher & Overview (`/`)**
   - Show the live executive KPI strip and the persistent top-right **Student / Faculty / Admin** switcher (no login friction).
2. **Module 1 — Paperless Character Certificate & Public QR Verification (`/student/requests` → `/admin/approvals` → `/verify/[certId]`)**
   - In **Student** view, click **Request Character Certificate** — point out the live automated **Fee Cleared** & **Disciplinary Clear** badges and two-stage pipeline.
   - Switch to **Admin → Approvals Queue**, approve **Department Coordinator** and **Registrar** stages.
   - Click **Download Verifiable PDF** (contains embedded QR code + SHA-256 hash) and click **Verify Online** to show the green **Verified Authentic** badge and immutable audit trail.
3. **Module 2 — At-Risk Student AI Plans & Conflict-Free Booking (`/faculty/analytics` & `/faculty/resources`)**
   - Switch to **Faculty → At-Risk Monitor**, click **AI Support Plan** on a high-risk student to generate a tailored intervention roadmap.
   - Open **Resource Booking**, click **Check Availability & Book** on the pre-filled occupied lab slot to trigger a live **409 Conflict**, then click **Accept Suggested Alternative Slot** (or book the free alternative room in 1 click).
4. **Module 3 & 4 — Predictive Workload Forecast, Policy RAG & Bottleneck AI (`/admin/forecast`, `/student/assistant`, `/admin/intelligence`)**
   - Open **Workload Forecast** to show 14-day predicted demand vs. daily capacity (red overcrowding spikes) and AI staffing recommendations.
   - Open **Policy AI Assistant**, click a policy prompt to show pgvector retrieval + inline verified citations.
   - Open **Bottleneck AI** to show overdue departmental SLA requests and the executive performance report.
