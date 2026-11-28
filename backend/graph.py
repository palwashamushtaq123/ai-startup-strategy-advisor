from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from backend.agents import (
    business_model_agent,
    competitor_analysis_agent,
    financial_planning_agent,
    idea_validation_agent,
    investor_pitch_agent,
    market_research_agent,
)
from backend.schemas import StartupState


def build_strategy_graph():
    """Constructs and compiles the 6-agent AI Startup Strategy Advisor workflow."""
    workflow = StateGraph(StartupState)

    # Register each agent as a graph node
    workflow.add_node("idea_validation", idea_validation_agent)
    workflow.add_node("market_research", market_research_agent)
    workflow.add_node("competitor_analysis", competitor_analysis_agent)
    workflow.add_node("business_model", business_model_agent)
    workflow.add_node("financial_planning", financial_planning_agent)
    workflow.add_node("investor_pitch", investor_pitch_agent)

    # Connect nodes in sequential strategy order
    workflow.add_edge(START, "idea_validation")
    workflow.add_edge("idea_validation", "market_research")
    workflow.add_edge("market_research", "competitor_analysis")
    workflow.add_edge("competitor_analysis", "business_model")
    workflow.add_edge("business_model", "financial_planning")
    workflow.add_edge("financial_planning", "investor_pitch")
    workflow.add_edge("investor_pitch", END)

    # InMemorySaver enables session-based checkpoints using thread_id
    checkpointer = InMemorySaver()
    return workflow.compile(checkpointer=checkpointer)


strategy_graph = build_strategy_graph()