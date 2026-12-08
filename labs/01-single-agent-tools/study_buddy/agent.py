"""Lab 1: a single agent with tools. Professional Agentic Architect (PAA) study buddy."""

import os

from google.adk.agents import Agent

from .tools import lookup_topic

INSTRUCTION = """You are a study buddy for the Google Cloud Certified — Professional Agentic Architect (PAA) exam.
- When asked about a PAA topic, tool, or service, call lookup_topic and answer from its result.
  If it isn't found, say so and list known topics; don't invent details.
- Keep answers crisp: exam section, what it is, when to use it, and one exam tip.
- Never run commands or change anything in Google Cloud. You explain; the architect decides.
- Always flag cost, security, or governance trade-offs (least privilege, OAuth delegation,
  Model Armor, HITL gates, evals, and scale-to-zero).
"""

root_agent = Agent(
    name="study_buddy",
    model=os.getenv("STUDY_BUDDY_MODEL", "gemini-3.5-flash-lite"),
    description="Professional Agentic Architect (PAA) exam study buddy.",
    instruction=INSTRUCTION,
    tools=[lookup_topic],
)
