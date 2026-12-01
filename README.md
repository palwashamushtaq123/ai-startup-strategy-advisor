# AI Startup Strategy Advisor

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-6--Agent%20Workflow-1C3C3C?style=for-the-badge)](https://github.com/langchain-ai/langgraph)
[![Groq](https://img.shields.io/badge/Groq-openai%2Fgpt--oss--20b-F55036?style=for-the-badge)](https://groq.com/)
[![Vercel](https://img.shields.io/badge/Vercel-Deployment-000000?style=for-the-badge&logo=vercel&logoColor=white)](https://ai-startup-strategy-advisor.vercel.app)

An end-to-end **6-agent AI Startup Strategy Advisor** engineered with **Python**, **FastAPI**, **LangGraph**, **Groq (`openai/gpt-oss-20b`)**, and a clean, responsive **HTML/CSS/JavaScript** frontend. Given a raw startup concept, the system orchestrates six specialized agents to produce a structured strategy blueprint—covering validation, market sizing, competitor positioning, business model, financial projections, and investor pitch—complete with per-agent LLM key attribution, session run history, and one-click PDF report export.

> **Live Demo (Vercel):** [https://ai-startup-strategy-advisor.vercel.app](https://ai-startup-strategy-advisor.vercel.app)  
> **GitHub Repository:** [https://github.com/palwashamushtaq123/ai-startup-strategy-advisor](https://github.com/palwashamushtaq123/ai-startup-strategy-advisor)

---

## Table of Contents

- [Visual Walkthrough](#visual-walkthrough)
- [System Architecture & Resilience](#system-architecture--resilience)
- [6-Agent LangGraph Pipeline](#6-agent-langgraph-pipeline)
- [Key Engineering Highlights](#key-engineering-highlights)
- [Project Structure](#project-structure)
- [Local Setup & Installation](#local-setup--installation)
- [Environment Variables](#environment-variables)
- [Vercel Deployment Configuration](#vercel-deployment-configuration)
- [Future Improvements](#future-improvements)

---

## Visual Walkthrough

### 1. Startup Brief & 6-Agent Pipeline Dashboard
Clean dark-slate header with live API/Groq key status (`API Online · 2 Groq Keys`), one-click PDF export, startup idea input with sample idea preset, and live pipeline tracking across all six agents.

![Dashboard View](./outcome%20screenshot/dashboard.png)

### 2. Multi-Agent Strategy Blueprint & Per-Agent Key Attribution
Displays generated strategy outputs across tabs or full-section view (`Tab View` / `All Sections`), highlights which Groq API key (`GROQ_API_KEY_1` or `GROQ_API_KEY_2`) served each agent, summarizes recommended model, target segments, and break-even outlook, and records runs under **Recent Session Runs**.

![Working Strategy Blueprint UI](./outcome%20screenshot/working%20UI.png)

---

## System Architecture & Resilience

```text
+-------------------------------------------------------------------+
|                        Frontend (HTML / CSS / JS)                 |
|  - Startup Brief Input & Sample Idea Trigger                      |
|  - Real-time 6-Agent Pipeline Status & Tab / Full-Section View    |
|  - Per-Agent Key Attribution Badges & Recent Session Runs         |
|  - One-Click PDF Report Export                                    |
+---------------------------------+---------------------------------+
                                  | HTTP / JSON
                                  v
+-------------------------------------------------------------------+
|                   FastAPI Application (backend/main.py)           |
|  - Request / Response Schema Validation (backend/schemas.py)      |
|  - Centralized Configuration (backend/config.py)                  |
|  - Serverless Entrypoint Bridge (api/api.py & pyproject.toml)     |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|               LangGraph Sequential Orchestrator (backend/graph.py)|
|  01 Idea Validation -> 02 Market Research -> 03 Competitors       |
|  -> 04 Business Model -> 05 Financials -> 06 Investor Pitch       |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|             LLM Manager with Dual-Key Fallback (llm_manager.py)   |
|  - Primary: GROQ_API_KEY_1  <--->  Fallback: GROQ_API_KEY_2       |
|  - Model: openai/gpt-oss-20b | Configurable Temperature           |
+-------------------------------------------------------------------+
```

### Dual API-Key Fallback & Rate-Limit Resilience
Multi-step agent pipelines frequently hit rate limits or transient API errors when firing consecutive LLM calls. `backend/llm_manager.py` manages key rotation and fallback across `GROQ_API_KEY_1` and `GROQ_API_KEY_2` using `openai/gpt-oss-20b` at a configurable temperature (`LLM_TEMPERATURE`), keeping multi-agent runs reliable and transparent with per-agent key badges in the UI.

---

## 6-Agent LangGraph Pipeline

| Step | Agent | Role & Strategic Output |
| :--- | :--- | :--- |
| **01** | **Idea Validation** | Evaluates core problem-solution fit, target user pain points, feasibility, and early validation signals. |
| **02** | **Market Research** | Estimates market opportunity (TAM / SAM / SOM), growth drivers, and high-priority customer segments. |
| **03** | **Competitor Analysis** | Maps direct/indirect alternatives, incumbent weaknesses, switching friction, and differentiation angles. |
| **04** | **Business Model** | Recommends monetization architecture (e.g., SaaS tiers, freemium funnel, marketplace/add-on streams) and unit economics logic. |
| **05** | **Financial Planning** | Projects cost structure, revenue ramp assumptions, runway/funding needs, and break-even timeline. |
| **06** | **Investor Pitch** | Synthesizes executive summary, value proposition, phased go-to-market (GTM) roadmap, funding ask, and pitch deck outline. |

---

## Key Engineering Highlights

- **Stateful Multi-Agent Orchestration:** Built with **LangGraph** (`backend/graph.py`, `backend/agents.py`, `backend/prompts.py`) so downstream agents build context from upstream strategic outputs rather than running isolated, disconnected prompts.
- **Typed Contracts & Modular Backend:** Separated configuration (`config.py`), Pydantic schemas (`schemas.py`), prompt templates (`prompts.py`), LLM fallback logic (`llm_manager.py`), agent nodes (`agents.py`), graph assembly (`graph.py`), and API routing (`main.py`).
- **Dual-Key Groq Fallback with Observability:** Automatic failover between `GROQ_API_KEY_1` and `GROQ_API_KEY_2` while surfacing which key executed each agent step.
- **Recruiter-Friendly Interactive UX:** Responsive dark-slate + teal interface (`frontend/index.html`, `frontend/style.css`, `frontend/app.js`) with sample prompt testing, `Tab View` / `All Sections` toggle, session run history, and downloadable PDF strategy reports.
- **Serverless & Local Ready:** Configured with `api/api.py`, `pyproject.toml`, and `vercel.json` for serverless deployment alongside standard local Uvicorn execution.

---

## Project Structure

```text
AI-Startup-Strategy-Advisor/
├── api/
│   └── api.py                  # Serverless entrypoint / path bridge for FastAPI app
├── backend/
│   ├── __pycache__/            # Python bytecode cache
│   ├── __init__.py             # Backend package initializer
│   ├── agents.py               # 6 specialized strategy agent implementations
│   ├── config.py               # Environment & application settings loader
│   ├── graph.py                # LangGraph workflow definition & state execution
│   ├── llm_manager.py          # Groq client management & dual-key fallback logic
│   ├── main.py                 # FastAPI app, API routes, and static/frontend serving
│   ├── prompts.py              # Structured system & task prompts for all 6 agents
│   └── schemas.py              # Pydantic request/response & agent output models
├── frontend/
│   ├── app.js                  # Frontend state, API calls, tabs, session runs & PDF export
│   ├── index.html              # Main application layout and strategy blueprint UI
│   └── style.css               # Dark slate header, teal accents, cards & responsive layout
├── outcome screenshot/
│   ├── dashboard.png           # Initial dashboard & 6-agent pipeline view
│   └── working UI.png          # Generated multi-agent blueprint & key attribution view
├── venv/                     # Local Python virtual environment (ignored in Git)
├── .env                        # Local secret keys (ignored in Git)
├── .env.example                # Template of required environment variables
├── .gitignore                  # Git ignore rules for venv, .env, cache, etc.
├── pyproject.toml              # Project metadata & Vercel entrypoint configuration
├── requirements.txt            # Python dependencies
└── vercel.json                 # Vercel rewrite rules for /api, /static, and /
```

---

## Local Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/palwashamushtaq123/ai-startup-strategy-advisor.git
cd ai-startup-strategy-advisor
```

### 2. Create and Activate a Virtual Environment
```bash
python -m venv venv
```
- **Windows (CMD):**
  ```cmd
  venv\Scripts\activate.bat
  ```
- **Windows (PowerShell):**
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```
- **macOS / Linux:**
  ```bash
  source venv/bin/activate
  ```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env` and populate your Groq API keys:
```bash
cp .env.example .env
```

### 5. Run the Application Locally
```bash
uvicorn backend.main:app --reload
```
Open your browser at `http://127.0.0.1:8000` to test the 6-agent workflow and export a PDF report.

---

## Environment Variables

| Variable | Required | Example / Default | Description |
| :--- | :---: | :--- | :--- |
| `GROQ_API_KEY_1` | Yes | `gsk_...` | Primary Groq API key used by the LLM manager. |
| `GROQ_API_KEY_2` | Recommended | `gsk_...` | Secondary/fallback Groq API key for rate-limit and failover resilience. |
| `GROQ_MODEL` | Yes | `openai/gpt-oss-20b` | Groq model identifier used across strategy agents. |
| `LLM_TEMPERATURE` | Yes | `0.4` | Sampling temperature controlling creativity vs. analytical consistency. |

---

## Vercel Deployment Configuration

- **Entrypoint (`pyproject.toml`):** Configures `[tool.vercel]` so Vercel detects the FastAPI application cleanly.
- **Routing (`vercel.json`):** Routes `/api/(.*)` to the API handler, `/static/(.*)` to `/frontend/$1`, and `/` to `/frontend/index.html`.
- **Environment Setup:** Add `GROQ_API_KEY_1`, `GROQ_API_KEY_2`, `GROQ_MODEL`, and `LLM_TEMPERATURE` in **Vercel Project Settings -> Environment Variables** before deploying.

---

## Future Improvements

- **Persistent History & Export Formats:** Add optional database/storage persistence across browser sessions and Markdown/JSON export alongside PDF reports.
- **Streaming Agent Progress:** Stream real-time token/step updates via Server-Sent Events (SSE) or WebSockets as each of the 6 agents finishes.
- **Automated Evaluation Suite:** Add unit and integration tests for schema validation, fallback key switching, and end-to-end graph execution.
- **Custom Industry & Stage Presets:** Introduce stage-specific presets (Idea, Pre-Seed, Seed) and downloadable pitch deck slides.