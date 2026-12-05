# AI Startup Strategy Advisor

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Web%20App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![LangGraph](https://img.shields.io/badge/LangGraph-6--Agent%20Workflow-1C3C3C?style=for-the-badge)](https://github.com/langchain-ai/langgraph)
[![Groq](https://img.shields.io/badge/Groq-openai%2Fgpt--oss--20b-F55036?style=for-the-badge)](https://groq.com/)

An end-to-end **6-agent AI Startup Strategy Advisor** engineered with **Python**, **Streamlit**, **LangGraph**, **Groq (`openai/gpt-oss-20b`)**, and custom **HTML/CSS** templates (`templates/index.html` & `static/style.css`). Given a raw startup concept, the system orchestrates six specialized agents to produce a structured strategy blueprint—covering validation, market sizing, competitor positioning, business model, financial projections, and investor pitch—complete with per-agent LLM key attribution, session run history, and downloadable **Markdown (`.md`)** and **Print / PDF** strategy reports.

> **Live Demo (Streamlit):** [https://ai-startup-strategy-advisor.streamlit.app](https://ai-startup-strategy-advisor.streamlit.app) *(replace with your exact Streamlit Cloud URL once deployed)*  
> **GitHub Repository:** [https://github.com/palwashamushtaq123/ai-startup-strategy-advisor](https://github.com/palwashamushtaq123/ai-startup-strategy-advisor)

---

## Table of Contents

- [Visual Walkthrough](#visual-walkthrough)
- [System Architecture & Resilience](#system-architecture--resilience)
- [6-Agent LangGraph Pipeline](#6-agent-langgraph-pipeline)
- [Key Engineering Highlights](#key-engineering-highlights)
- [Project Structure](#project-structure)
- [Local Setup & Installation](#local-setup--installation)
- [Environment Variables & Streamlit Secrets](#environment-variables--streamlit-secrets)
- [Streamlit Community Cloud Deployment](#streamlit-community-cloud-deployment)
- [Future Improvements](#future-improvements)

---

## Visual Walkthrough

### 1. Startup Brief & 6-Agent Pipeline Dashboard
Clean dark-slate header with live Groq key status (`API Online · 2 Groq Keys`), startup idea input with a one-click **Sample Idea** preset, and live pipeline tracking across all six agents.

![Dashboard View](./outcome%20screenshot/dashboard.png)

### 2. Multi-Agent Strategy Blueprint & Per-Agent Key Attribution
Displays generated strategy outputs across tabs or full-section view (`Tab View` / `All Sections`), highlights which Groq API key (`GROQ_API_KEY_1` or `GROQ_API_KEY_2`) served each agent, summarizes recommended model, target segments, and break-even outlook, records runs under **Recent Session Runs**, and provides **Download .MD** and **Print / PDF** export options.

![Working Strategy Blueprint UI](./outcome%20screenshot/working%20UI.png)

---

## System Architecture & Resilience

```text
+-------------------------------------------------------------------+
|             Streamlit UI + Custom HTML/CSS (app.py)               |
|  - templates/index.html & static/style.css Rendering              |
|  - Startup Brief Input & Sample Idea Trigger                      |
|  - Tab View / All Sections Toggle & 01-06 Agent Section Tabs      |
|  - Per-Agent Key Attribution Badges & Recent Session Runs         |
|  - One-Click Markdown (.md) Download & Print / PDF Export         |
+---------------------------------+---------------------------------+
                                  | Direct Python Invocation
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
- **Typed Contracts & Modular Architecture:** Separated configuration (`backend/config.py`), Pydantic schemas (`backend/schemas.py`), prompt templates (`backend/prompts.py`), LLM fallback logic (`backend/llm_manager.py`), agent nodes (`backend/agents.py`), graph assembly (`backend/graph.py`), and presentation layer (`app.py`, `templates/index.html`, `static/style.css`).
- **Dual-Key Groq Fallback with Observability:** Automatic failover between `GROQ_API_KEY_1` and `GROQ_API_KEY_2` while surfacing which key executed each agent step.
- **Interactive Strategy Blueprint & Export:** Responsive dark-slate + teal interface with sample prompt testing, `Tab View` / `All Sections` toggle, session run history switcher, downloadable **`.md`** strategy reports, and browser **Print / PDF** export.

---

## Project Structure

```text
AI-Startup-Strategy-Advisor/
├── backend/
│   ├── __pycache__/            # Python bytecode cache
│   ├── __init__.py             # Backend package initializer
│   ├── agents.py               # 6 specialized strategy agent implementations
│   ├── config.py               # Environment & application settings loader
│   ├── graph.py                # LangGraph workflow definition & state execution
│   ├── llm_manager.py          # Groq client management & dual-key fallback logic
│   ├── prompts.py              # Structured system & task prompts for all 6 agents
│   └── schemas.py              # Pydantic agent output & shared state models
├── outcome screenshot/
│   ├── dashboard.png           # Initial dashboard & 6-agent pipeline view
│   └── working UI.png          # Generated multi-agent blueprint & key attribution view
├── static/
│   └── style.css               # Dark slate header, teal accents, cards & responsive layout
├── templates/
│   └── index.html              # HTML template rendered inside the Streamlit layout
├── venv/                       # Local Python virtual environment (ignored in Git)
├── .env                        # Local secret keys (ignored in Git)
├── .env.example                # Template of required environment variables
├── .gitignore                  # Git ignore rules for venv, .env, cache, etc.
├── app.py                      # Main Streamlit application, state management & report export
├── README.md                   # Project documentation
└── requirements.txt            # Python dependencies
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
streamlit run app.py
```
Open your browser at `http://localhost:8501` to test the 6-agent workflow and download `.md` or PDF strategy reports.

---

## Environment Variables & Streamlit Secrets

| Variable | Required | Example / Default | Description |
| :--- | :---: | :--- | :--- |
| `GROQ_API_KEY_1` | Yes | `gsk_...` | Primary Groq API key used by the LLM manager. |
| `GROQ_API_KEY_2` | Recommended | `gsk_...` | Secondary/fallback Groq API key for rate-limit and failover resilience. |
| `GROQ_MODEL` | Yes | `openai/gpt-oss-20b` | Groq model identifier used across strategy agents. |
| `LLM_TEMPERATURE` | Yes | `0.4` | Sampling temperature controlling creativity vs. analytical consistency. |

---

## Streamlit Community Cloud Deployment

1. Push the repository (`app.py`, `backend/`, `templates/`, `static/`, `requirements.txt`) to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io/), select your repository, and set **Main file path** to `app.py`.
3. Open **App Settings -> Secrets** and add:
   ```toml
   GROQ_API_KEY_1 = "gsk_your_primary_key"
   GROQ_API_KEY_2 = "gsk_your_secondary_key"
   GROQ_MODEL = "openai/gpt-oss-20b"
   LLM_TEMPERATURE = "0.4"
   ```
4. Click **Deploy** and update the **Live Demo (Streamlit)** link at the top of this `README.md` with your deployed app URL.

---

## Future Improvements

- **Persistent Cloud Storage:** Add optional database/storage persistence across browser sessions alongside `.md` and Print/PDF exports.
- **Live Step-by-Step Progress Updates:** Display real-time progress indicators as each of the 6 LangGraph agents completes execution.
- **Automated Evaluation Suite:** Add unit and integration tests for schema validation, fallback key switching, and end-to-end graph execution.
- **Stage-Specific Strategy Presets:** Introduce stage-specific presets (Idea, Pre-Seed, Seed) and downloadable pitch deck slide templates.