"""Tools for Lab 2: deterministic workflow stop condition and rubric helper."""

from __future__ import annotations

from google.adk.tools.tool_context import ToolContext

PAA_RUBRIC = (
    "runtime choice (Agent Engine vs. Cloud Run vs. GKE)",
    "auth & identity (Agent Identity, 2-legged vs. 3-legged OAuth, least privilege)",
    "safety & governance (Agent Gateway, Model Armor, DLP, HITL gate for risky actions)",
    "evaluation plan (ADK evalset trajectories + online monitors)",
    "cost guardrail (budget alert, scale-to-zero / max-instances)",
)


def approve_design(summary: str, tool_context: ToolContext) -> dict:
    """Exit the critique-and-revise loop once the architecture meets every PAA rubric item.

    Setting tool_context.actions.escalate = True tells ADK's LoopAgent to stop early
    instead of running remaining iterations.

    Args:
        summary: One-sentence confirmation of why the draft passes all rubric checks.
        tool_context: ADK-injected context used to signal loop termination.

    Returns:
        status "approved" plus the summary.
    """
    tool_context.actions.escalate = True
    return {"status": "approved", "summary": summary.strip()}
