"""Lab 2: Workflow agents (SequentialAgent + LoopAgent).

Demonstrates deterministic control flow (PAA Section 3):
  1. researcher (Agent)      -> writes state["architecture_brief"]
  2. review_loop (LoopAgent, max_iterations=3):
       a. drafter (Agent)    -> writes/revises state["architecture_draft"]
       b. critic (Agent)     -> writes state["review_feedback"] OR calls approve_design
                                (which sets escalate=True to exit the loop early).
"""

import os

from google.adk.agents import Agent, LoopAgent, SequentialAgent
from pydantic import BaseModel, Field

from .tools import PAA_RUBRIC, approve_design

MODEL = os.getenv("LAB2_MODEL", "gemini-3.5-flash-lite")

_RUBRIC_BULLETS = "\n".join(f"- {item}" for item in PAA_RUBRIC)


class ArchitectureBrief(BaseModel):
    """Bounded intake schema isolating untrusted user text before drafting (Audit F1.2)."""

    goal_and_users: str = Field(..., max_length=200)
    tools_and_sources: str = Field(..., max_length=200)
    sensitive_actions: str = Field(..., max_length=200)
    traffic_and_latency: str = Field(..., max_length=150)
    budget_and_constraints: str = Field(..., max_length=150)


researcher = Agent(
    name="requirements_researcher",
    model=MODEL,
    description="Extracts requirements, constraints, and risks into a structured brief.",
    instruction="""You are a Google Cloud Professional Agentic Architect doing intake.
Turn the user's request into a crisp structured architecture brief covering:
- Goal & users
- Tools / data sources (MCP, RAG, or APIs)
- Sensitive actions or data (PII, money, external writes)
- Traffic & latency profile
- Budget & operational constraints

Keep each field concise. Do not propose a full design yet.
""",
    tools=[],
    output_schema=ArchitectureBrief,
    output_key="architecture_brief",
)

drafter = Agent(
    name="architecture_drafter",
    model=MODEL,
    description="Drafts or revises a concise Google Cloud agentic architecture proposal.",
    instruction=f"""You are a Google Cloud Professional Agentic Architect.
Write (or revise) a concise 1-page architecture proposal based on:
- Brief: {{architecture_brief}}
- Previous critic feedback (may be empty on pass 1): {{review_feedback?}}

Your proposal MUST explicitly cover all five PAA rubric items:
{_RUBRIC_BULLETS}

If feedback is present, fix every single gap it raised. Keep the proposal under 250 words.
""",
    output_key="architecture_draft",
)

critic = Agent(
    name="architecture_critic",
    model=MODEL,
    description="Audits the draft against the PAA rubric and either requests fixes or approves.",
    instruction=f"""You are a strict Google Cloud Professional Agentic Architect reviewer.
Audit this draft:
{{architecture_draft}}

Check EVERY item on the PAA rubric:
{_RUBRIC_BULLETS}

Rules:
- If ANY item is missing, vague, or unsafe (e.g. shared key instead of 3-legged OAuth,
  no HITL gate for risky actions, no trajectory eval, no budget/scaling limit), do NOT
  call approve_design. Reply with a short numbered list of the exact fixes needed.
- ONLY when all five items are concrete and sound, call approve_design with a 1-sentence
  summary, then state that the architecture is approved.
""",
    tools=[approve_design],
    output_key="review_feedback",
)

review_loop = LoopAgent(
    name="critique_revise_loop",
    description="Iteratively drafts and critiques the architecture up to 3 passes.",
    sub_agents=[drafter, critic],
    max_iterations=3,
)

root_agent = SequentialAgent(
    name="arch_review_pipeline",
    description="Deterministic PAA architecture pipeline: intake -> critique/revise loop.",
    sub_agents=[researcher, review_loop],
)
