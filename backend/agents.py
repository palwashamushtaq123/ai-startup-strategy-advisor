import json
import logging
from pydantic import BaseModel

from backend.llm_manager import llm_manager
from backend.prompts import (
    BUSINESS_MODEL_PROMPT,
    COMPETITOR_ANALYSIS_PROMPT,
    FINANCIAL_PLANNING_PROMPT,
    IDEA_VALIDATION_PROMPT,
    INVESTOR_PITCH_PROMPT,
    MARKET_RESEARCH_PROMPT,
)
from backend.schemas import (
    BusinessModelOutput,
    CompetitorAnalysisOutput,
    FinancialPlanningOutput,
    IdeaValidationOutput,
    InvestorPitchOutput,
    MarketResearchOutput,
    StartupState,
)

logger = logging.getLogger(__name__)


def _run_agent_step(
    state: StartupState,
    step_name: str,
    system_prompt: str,
    user_context: str,
    schema: type[BaseModel],
    state_key: str,
) -> dict:
    """Shared helper so all 6 agents handle keys, errors, and state updates consistently."""
    keys_used = dict(state.get("active_keys_used", {}))
    errors = list(state.get("errors", []))

    try:
        parsed_obj, key_label = llm_manager.invoke_structured(
            system_prompt=system_prompt,
            user_prompt=user_context,
            output_schema=schema,
        )
        keys_used[step_name] = key_label
        return {
            state_key: parsed_obj.model_dump(),
            "active_keys_used": keys_used,
            "errors": errors,
        }
    except Exception as exc:
        logger.error("Agent '%s' failed: %s", step_name, exc)
        errors.append(f"{step_name}: {exc}")
        return {
            state_key: {"error": str(exc)},
            "active_keys_used": keys_used,
            "errors": errors,
        }


def idea_validation_agent(state: StartupState) -> dict:
    context = f"Startup Idea:\n{state['startup_idea']}"
    return _run_agent_step(
        state=state,
        step_name="idea_validation",
        system_prompt=IDEA_VALIDATION_PROMPT,
        user_context=context,
        schema=IdeaValidationOutput,
        state_key="idea_validation",
    )


def market_research_agent(state: StartupState) -> dict:
    context = (
        f"Startup Idea:\n{state['startup_idea']}\n\n"
        f"Idea Validation:\n{json.dumps(state.get('idea_validation', {}), indent=2)}"
    )
    return _run_agent_step(
        state=state,
        step_name="market_research",
        system_prompt=MARKET_RESEARCH_PROMPT,
        user_context=context,
        schema=MarketResearchOutput,
        state_key="market_research",
    )


def competitor_analysis_agent(state: StartupState) -> dict:
    context = (
        f"Startup Idea:\n{state['startup_idea']}\n\n"
        f"Idea Validation:\n{json.dumps(state.get('idea_validation', {}), indent=2)}\n\n"
        f"Market Research:\n{json.dumps(state.get('market_research', {}), indent=2)}"
    )
    return _run_agent_step(
        state=state,
        step_name="competitor_analysis",
        system_prompt=COMPETITOR_ANALYSIS_PROMPT,
        user_context=context,
        schema=CompetitorAnalysisOutput,
        state_key="competitor_analysis",
    )


def business_model_agent(state: StartupState) -> dict:
    context = (
        f"Startup Idea:\n{state['startup_idea']}\n\n"
        f"Idea Validation:\n{json.dumps(state.get('idea_validation', {}), indent=2)}\n\n"
        f"Market Research:\n{json.dumps(state.get('market_research', {}), indent=2)}\n\n"
        f"Competitor Analysis:\n{json.dumps(state.get('competitor_analysis', {}), indent=2)}"
    )
    return _run_agent_step(
        state=state,
        step_name="business_model",
        system_prompt=BUSINESS_MODEL_PROMPT,
        user_context=context,
        schema=BusinessModelOutput,
        state_key="business_model",
    )


def financial_planning_agent(state: StartupState) -> dict:
    context = (
        f"Startup Idea:\n{state['startup_idea']}\n\n"
        f"Idea Validation:\n{json.dumps(state.get('idea_validation', {}), indent=2)}\n\n"
        f"Market Research:\n{json.dumps(state.get('market_research', {}), indent=2)}\n\n"
        f"Business Model:\n{json.dumps(state.get('business_model', {}), indent=2)}"
    )
    return _run_agent_step(
        state=state,
        step_name="financial_planning",
        system_prompt=FINANCIAL_PLANNING_PROMPT,
        user_context=context,
        schema=FinancialPlanningOutput,
        state_key="financial_planning",
    )


def investor_pitch_agent(state: StartupState) -> dict:
    full_context = {
        "startup_idea": state["startup_idea"],
        "idea_validation": state.get("idea_validation", {}),
        "market_research": state.get("market_research", {}),
        "competitor_analysis": state.get("competitor_analysis", {}),
        "business_model": state.get("business_model", {}),
        "financial_planning": state.get("financial_planning", {}),
    }
    return _run_agent_step(
        state=state,
        step_name="investor_pitch",
        system_prompt=INVESTOR_PITCH_PROMPT,
        user_context=f"Full Strategy Context:\n{json.dumps(full_context, indent=2)}",
        schema=InvestorPitchOutput,
        state_key="investor_pitch",
    )