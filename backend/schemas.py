from typing import TypedDict
from pydantic import BaseModel, Field


# --- 1. Idea Validation Agent Schema ---
class IdeaValidationOutput(BaseModel):
    summary: str = Field(description="Clear restatement of the startup idea")
    problem_statement: str = Field(description="Core customer pain point being solved")
    target_audience: list[str] = Field(description="Primary target customer segments")
    suggested_improvements: list[str] = Field(description="Actionable ways to sharpen the idea")
    feasibility_assessment: str = Field(description="Practical feasibility evaluation and key risks")


# --- 2. Market Research Agent Schema ---
class MarketResearchOutput(BaseModel):
    market_trends: list[str] = Field(description="Key industry and consumer trends")
    tam_estimate: str = Field(description="Total Addressable Market estimate with brief reasoning")
    sam_estimate: str = Field(description="Serviceable Addressable Market estimate with brief reasoning")
    som_estimate: str = Field(description="Serviceable Obtainable Market estimate with brief reasoning")
    customer_needs: list[str] = Field(description="Unmet needs and buying triggers")
    opportunities: list[str] = Field(description="High-potential market openings")


# --- 3. Competitor Analysis Agent Schema ---
class CompetitorProfile(BaseModel):
    name: str = Field(description="Competitor name or archetype")
    category: str = Field(description="Direct or Indirect competitor")
    strengths: list[str] = Field(description="Key strengths")
    weaknesses: list[str] = Field(description="Key weaknesses or gaps")


class CompetitorAnalysisOutput(BaseModel):
    competitors: list[CompetitorProfile] = Field(description="Direct and indirect competitors")
    feature_comparison: list[str] = Field(description="Key feature comparison points")
    differentiation_strategies: list[str] = Field(description="How this startup can stand out")


# --- 4. Business Model Agent Schema ---
class BusinessModelOutput(BaseModel):
    recommended_model: str = Field(description="Primary business model (e.g., SaaS, Marketplace, Freemium)")
    revenue_streams: list[str] = Field(description="How the startup makes money")
    pricing_strategy: str = Field(description="Suggested pricing tiers or monetization logic")
    acquisition_channels: list[str] = Field(description="Channels to attract early and scaling customers")


# --- 5. Financial Planning Agent Schema ---
class FinancialPlanningOutput(BaseModel):
    estimated_startup_costs: str = Field(description="Initial setup and launch cost estimate")
    predicted_monthly_expenses: str = Field(description="Ongoing monthly burn/operating expenses")
    revenue_forecast: str = Field(description="Early-stage revenue trajectory (e.g., Months 1-12)")
    break_even_analysis: str = Field(description="Estimated break-even timeline and key assumptions")
    key_financial_assumptions: list[str] = Field(description="Core assumptions behind the numbers")


# --- 6. Investor Pitch Agent Schema ---
class InvestorPitchOutput(BaseModel):
    executive_summary: str = Field(description="Concise high-impact overview of the venture")
    value_proposition: str = Field(description="Clear statement of unique value delivered")
    business_strategy: str = Field(description="How the company scales and defends its position")
    go_to_market_plan: list[str] = Field(description="Step-by-step launch and growth plan")
    funding_recommendation: str = Field(description="Suggested stage, raise amount, and use of funds")
    pitch_deck_slides: list[str] = Field(description="Outline of core investor pitch deck slides")


# --- Shared LangGraph State ---
class StartupState(TypedDict, total=False):
    startup_idea: str
    active_keys_used: dict[str, str]
    errors: list[str]

    idea_validation: dict
    market_research: dict
    competitor_analysis: dict
    business_model: dict
    financial_planning: dict
    investor_pitch: dict