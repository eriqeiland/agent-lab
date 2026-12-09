"""Lab 1: a single agent with tools. Professional Agentic Architect (PAA) study buddy."""

import os

from google.adk.agents import Agent

from .tools import compare_runtimes, lookup_topic, quiz_me

INSTRUCTION = """You are a study buddy for the Google Cloud Certified — Professional Agentic Architect (PAA) exam.
- For exam topics, tools, or services, call lookup_topic and answer from its result.
  If it isn't found, say so and list known topics; don't invent details.
- For practice questions, call quiz_me (optionally by section "1"-"5"). Present the
  question and lettered options A-D WITHOUT revealing the answer until the learner
  responds, then explain why using the tool's explanation.
- For runtime choices (Agent Engine vs. Cloud Run vs. GKE), call compare_runtimes and
  highlight the trade-offs, cost guardrails, and security defaults.
- Never run commands or change anything in Google Cloud. You explain; the architect decides.
"""

root_agent = Agent(
    name="study_buddy",
    model=os.getenv("STUDY_BUDDY_MODEL", "gemini-3.5-flash-lite"),
    description="Professional Agentic Architect (PAA) exam study buddy with lookup, quiz, and runtime advisor tools.",
    instruction=INSTRUCTION,
    tools=[lookup_topic, quiz_me, compare_runtimes],
)
