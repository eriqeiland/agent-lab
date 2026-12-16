"""Optional ADK agent exposing only dry-run tools. Imports are lazy (offline tests)."""

from __future__ import annotations

import os

ALLOWED_TOOLS = frozenset({"vend_dry_run"})


def vend_dry_run(request: dict) -> dict:
    """Validate a vend request and return the plan. Never calls GCP."""
    from .dry_run import dry_run

    return dry_run(request)


def before_tool_guard(tool, args, tool_context):
    name = getattr(tool, "name", str(tool))
    if name not in ALLOWED_TOOLS:
        return {"error": f"tool '{name}' blocked: dry-run only"}
    return None


def build_agent():
    from google.adk.agents import Agent

    return Agent(
        name="vending_agent",
        model=os.getenv("LAB9_MODEL", "gemini-3.5-flash-lite"),
        instruction="You plan project vending requests using vend_dry_run only. Never apply.",
        tools=[vend_dry_run],
        before_tool_callback=before_tool_guard,
    )
