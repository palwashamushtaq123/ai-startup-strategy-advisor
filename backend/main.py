import logging
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.config import settings
from backend.graph import strategy_graph

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Startup Strategy Advisor API",
    description="Multi-agent startup strategy workflow powered by LangGraph and Groq.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
def serve_home():
    """Serves the main frontend page."""
    index_file = FRONTEND_DIR / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {"message": "AI Startup Strategy Advisor API is running. Visit /docs."}


# Simple in-memory session history store for recent strategy runs
SESSION_HISTORY: dict[str, list[dict]] = {}


class AnalyzeRequest(BaseModel):
    startup_idea: str = Field(
        ...,
        min_length=10,
        max_length=2000,
        description="Describe the startup idea, problem, or target users.",
    )
    session_id: str | None = Field(
        default=None,
        description="Optional session ID to group strategy runs in history.",
    )


@app.get("/api/health")
def health_check() -> dict:
    """Confirms backend health and reports configured Groq key count."""
    return {
        "status": "ok",
        "model": settings.groq_model,
        "configured_keys": len(settings.get_available_keys()),
    }


@app.get("/api/history/{session_id}")
def get_history(session_id: str) -> dict:
    """Returns previous startup strategy runs stored for a given session_id."""
    return {
        "session_id": session_id,
        "runs": SESSION_HISTORY.get(session_id, []),
    }


@app.post("/api/analyze")
def analyze_startup(payload: AnalyzeRequest) -> dict:
    """Executes all 6 strategy agents sequentially and returns the structured report."""
    if not settings.get_available_keys():
        raise HTTPException(
            status_code=500,
            detail="No Groq API keys configured. Set GROQ_API_KEY_1 in environment variables.",
        )

    session_id = payload.session_id or str(uuid4())
    run_id = str(uuid4())
    thread_config = {"configurable": {"thread_id": run_id}}

    initial_state = {
        "startup_idea": payload.startup_idea.strip(),
        "active_keys_used": {},
        "errors": [],
    }

    try:
        logger.info("Starting strategy workflow | session=%s | run=%s", session_id, run_id)
        final_state = strategy_graph.invoke(initial_state, config=thread_config)
    except Exception as exc:
        logger.error("Workflow execution failed | run=%s | error=%s", run_id, exc)
        raise HTTPException(status_code=500, detail=f"Strategy workflow failed: {exc}") from exc

    record = {
        "run_id": run_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "startup_idea": initial_state["startup_idea"],
        "model": settings.groq_model,
        "active_keys_used": final_state.get("active_keys_used", {}),
        "errors": final_state.get("errors", []),
        "report": {
            "idea_validation": final_state.get("idea_validation", {}),
            "market_research": final_state.get("market_research", {}),
            "competitor_analysis": final_state.get("competitor_analysis", {}),
            "business_model": final_state.get("business_model", {}),
            "financial_planning": final_state.get("financial_planning", {}),
            "investor_pitch": final_state.get("investor_pitch", {}),
        },
    }

    SESSION_HISTORY.setdefault(session_id, []).append(record)
    return {"session_id": session_id, **record}