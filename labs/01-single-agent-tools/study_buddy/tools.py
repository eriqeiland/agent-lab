"""Tools for the Professional Agentic Architect (PAA) study buddy.

Plain Python functions: typed, documented, testable offline (no API key needed).
Tool design rules (see docs/adr/001-tool-design.md):
- One job per tool, narrow inputs, structured output with a "status" field.
- Never raise to the model: return a status it can act on.
- Data comes from files you control, so answers are consistent and checkable.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

_DATA = Path(__file__).resolve().parent / "services.json"


@lru_cache(maxsize=None)
def _services() -> dict[str, dict[str, str]]:
    return json.loads(_DATA.read_text(encoding="utf-8"))


def lookup_topic(name: str) -> dict:
    """Explain a Professional Agentic Architect (PAA) exam topic or Google Cloud tool.

    Args:
        name: Topic or service name, for example "ADK", "MCP", "Model Armor", or "Cloud Run".

    Returns:
        status "found" plus name, section, what, use_when and exam_note; or status
        "not_found" plus the list of known topics.
    """
    key = name.strip().lower().strip("?.!`\'\"")
    services = _services()
    if key in services:
        return {"status": "found", **services[key]}
    norm = key.replace(" ", "").replace("-", "")
    for k, v in services.items():
        if key in v["name"].lower() or norm == k.replace(" ", "").replace("-", ""):
            return {"status": "found", **v}
    return {"status": "not_found", "query": name, "known": sorted(v["name"] for v in services.values())}


# --- Your turn (Lab 1 exercises) -------------------------------------------------
# 1. quiz_me(section: str) -> dict
#    Return one scenario-based multiple-choice question from a questions.json you write,
#    tagged with PAA Sections 1-5.
#    Output: {"status", "section", "question", "options", "answer_index", "explanation"}.
# 2. compare_runtimes(requirements: str) -> dict
#    Recommend Agent Engine (Agent Runtime), Cloud Run, or GKE based on constraints
#    (managed sessions, scale-to-zero HTTP, untrusted code sandbox, GPU).
#    Output: {"status", "recommended", "why", "tradeoffs"}.
# Write tests first in tests/test_tools.py, then register each tool in agent.py.
