# GitGenome AI — Repository Intelligence Platform

GitGenome AI analyzes a GitHub portfolio using a locally-hosted LLM (Qwen 2.5 32B via vLLM) and generates deep portfolio intelligence: role fit scores, resume rankings, domain coverage, semantic search, and more.

> Built for engineers who want an AI-powered second opinion on their own GitHub portfolio.

---

## Features

- **Multi-profile support** — analyze and compare multiple GitHub users from a single dashboard
- **One-click profile setup** — enter a username, the platform fetches, clones, and analyzes all repos automatically
- **AI-powered analysis** — Qwen 2.5 32B scores every repo across 12 engineering roles, complexity, resume worthiness, and portfolio uniqueness
- **Semantic search** — FAISS + sentence-transformers (BAAI/bge-large-en-v1.5) for natural language repo discovery
- **Role fit analysis** — radar chart + score matrix showing best projects per target role
- **Portfolio dashboard** — domain distribution, tech stack trends, complexity histogram, top ranked projects
- **Resume picker** — AI-ranked shortlist of highest-value resume projects
- **Background jobs** — long-running analysis runs as a tracked background job with live step progress
- **Terminal dashboard** — Rich-powered CLI dashboard for headless environments

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| LLM Inference | Qwen 2.5 32B Instruct via vLLM (OpenAI-compatible API) |
| Backend | FastAPI + SQLModel + SQLite |
| Embeddings | BAAI/bge-large-en-v1.5 (sentence-transformers) |
| Vector Index | FAISS IndexFlatIP (cosine similarity) |
| Frontend | React 18 + Vite + TypeScript + Tailwind CSS + Recharts |
| State | TanStack Query v5 + React Router v6 |

---

## Architecture

```
github_repo_analyzer/
├── app/
│   ├── api/v1/
│   │   ├── profiles.py      # POST /profiles/setup  — automated fetch+clone+analyze
│   │   ├── jobs.py          # POST /jobs/start, GET /jobs/{id}
│   │   ├── portfolio.py     # summary, roles, domains, resume picks
│   │   ├── analysis.py      # per-repo results
│   │   ├── search.py        # semantic FAISS search
│   │   └── users.py         # list analyzed profiles
│   ├── services/
│   │   ├── llm_service.py          # vLLM client with tenacity retry
│   │   ├── batch_analysis_service.py  # bounded async concurrency (Semaphore)
│   │   ├── github_service.py       # PyGitHub + GitPython clone
│   │   ├── faiss_service.py        # IndexFlatIP + L2-normalized vectors
│   │   ├── embedding_service.py    # sentence-transformers lazy loader
│   │   └── portfolio_service.py    # aggregation & ranking
│   ├── models/
│   │   ├── analysis.py      # AnalysisResult SQLModel table
│   │   └── job.py           # AnalysisJob SQLModel table
│   └── core/config.py       # Pydantic settings
├── frontend/
│   └── src/
│       ├── pages/           # Dashboard, Repositories, Roles, Search, Jobs
│       ├── components/      # Layout (profile switcher), MetricCard, ScoreBar, Badge
│       └── context/         # UserContext — active profile + localStorage persistence
├── data/                    # gitignored — repos/<username>/, cache/, faiss/, DB
├── dashboard.py             # Rich terminal dashboard
└── fetch_and_clone.py       # CLI: fetch + clone + start job
```

---

## Prerequisites

- Python 3.11+
- Node.js 18+
- A GPU with enough VRAM to run Qwen 2.5 32B (tested on RTX PRO 6000 Blackwell, 96 GB)
- vLLM installed and serving the model

---

## Setup

### 1. Clone and install

```bash
git clone https://github.com/Sreecharan03/gitgenome-ai.git
cd gitgenome-ai

pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env — set GITHUB_TOKEN, BASE_PATH, VLLM_BASE_URL
```

### 3. Start vLLM

```bash
bash start_vllm.sh
# Serves Qwen 2.5 32B on http://localhost:8001/v1
```

### 4. Start the API server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. Start the frontend

```bash
cd frontend
npm install
npm run dev
# Open http://localhost:5173
```

---

## Adding a GitHub Profile

### Via the UI (recommended)

1. Click the profile switcher in the sidebar
2. Click **Add profile…**
3. Enter a GitHub username (and optionally a GitHub token for private repos)
4. Click **Analyze Profile** — the platform will automatically:
   - Fetch the repo list from GitHub API
   - Clone all repos to `data/repos/<username>/`
   - Run LLM analysis on every repo
   - Index results into FAISS for semantic search
5. Live step progress is shown in the modal; close it and the job continues in the background

### Via CLI

```bash
python3 fetch_and_clone.py --username <github_username> [--token ghp_xxx] [--force]
```

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/profiles/setup` | Full automated pipeline: fetch → clone → analyze |
| `GET` | `/api/v1/users` | List all analyzed GitHub profiles |
| `GET` | `/api/v1/portfolio/summary?username=X` | Portfolio-level statistics |
| `GET` | `/api/v1/portfolio/roles?username=X` | Best project per target role |
| `GET` | `/api/v1/portfolio/top-projects?username=X` | Top ranked projects |
| `GET` | `/api/v1/portfolio/domains?username=X` | Domain distribution |
| `GET` | `/api/v1/portfolio/resume?username=X` | Resume-recommended projects |
| `GET` | `/api/v1/analysis?username=X` | All analysis results |
| `POST` | `/api/v1/search` | Semantic search via FAISS |
| `POST` | `/api/v1/jobs/start` | Start analysis job (repos must already be cloned) |
| `GET` | `/api/v1/jobs/{job_id}` | Poll job status + current step |

All portfolio/analysis endpoints accept `?username=<github_username>` to scope results per profile.

---

## Terminal Dashboard

```bash
python3 dashboard.py
```

Displays portfolio overview, ranked project table, domain/skills distribution, tech stack, and role score matrix using the Rich library.

---

## Data Storage

All runtime data lives under `data/` (gitignored):

```
data/
├── repos/
│   ├── Sreecharan03/    # cloned repos per user
│   └── <other-user>/
├── cache/               # versioned JSON LLM response cache
├── faiss/               # FAISS index + metadata
└── gitgenome.db         # SQLite — AnalysisResult + AnalysisJob tables
```

---

## LLM Prompt

Each repository is analyzed with a structured JSON prompt asking the model to score:

- `complexity_score` (1–10)
- `resume_worthiness_score` (0–100)
- `portfolio_uniqueness_score` (0–100)
- `resume_priority` (High / Medium / Low)
- `uniqueness_level` (Common → Exceptional)
- `role_scores` — 12 engineering roles scored 0–10
- `domains`, `tech_stack`, `skills`
- `executive_summary`, `business_impact`, `problem_statement`

Results are cached by repo name + cache version to avoid redundant LLM calls.

---

## License

MIT
