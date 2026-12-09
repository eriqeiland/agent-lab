"""Tools for the Professional Agentic Architect (PAA) study buddy.

Plain Python functions: typed, documented, testable offline (no API key needed).
Tool design rules (see docs/adr/001-tool-design.md):
- One job per tool, narrow inputs, structured output with a "status" field.
- Never raise to the model: return a status it can act on.
- Data comes from files you control, so answers are consistent and checkable.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

_DIR = Path(__file__).resolve().parent
_DATA = _DIR / "services.json"
_QUESTIONS = _DIR / "questions.json"


@lru_cache(maxsize=None)
def _services() -> dict[str, dict[str, str]]:
    return json.loads(_DATA.read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _questions() -> list[dict]:
    return json.loads(_QUESTIONS.read_text(encoding="utf-8"))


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


def quiz_me(section: str = "all", index: int = 0) -> dict:
    """Return one scenario-based multiple-choice question for PAA exam prep.

    Args:
        section: PAA exam section number ("1" through "5") or "all".
        index: Zero-based question index within the matching set (wraps around).

    Returns:
        status "ok" with id, section, section_name, question, options, answer_index,
        and explanation; or status "not_found" with valid section choices.
    """
    sec = section.strip().lower().removeprefix("section").strip()
    questions = _questions()
    if sec in ("", "all", "any"):
        pool = questions
    else:
        pool = [q for q in questions if q["section"] == sec]
    if not pool:
        return {
            "status": "not_found",
            "query": section,
            "valid_sections": ["1", "2", "3", "4", "5", "all"],
        }
    pick = pool[index % len(pool)]
    return {"status": "ok", "total_in_section": len(pool), **pick}


_RUNTIME_RULES: list[tuple[tuple[str, ...], str, str, list[str]]] = [
    (
        ("gpu", "sandbox", "untrusted", "kubernetes", "k8s", "custom network", "vpc", "pod"),
        "Google Kubernetes Engine (GKE)",
        "GKE (including GKE Agent Sandbox) gives you full cluster, GPU, network, and isolation control for untrusted code execution or heavy custom orchestration.",
        [
            "Higher operational overhead than serverless runtimes.",
            "Doesn't scale to zero as cheaply as Cloud Run unless configured with Autopilot/KEDA.",
        ],
    ),
    (
        ("managed session", "managed memory", "no docker", "no container", "agent engine", "agent runtime", "built-in tracing", "turnkey"),
        "Vertex AI Agent Engine (Agent Runtime)",
        "Agent Engine is Google Cloud's managed runtime for ADK agents: managed sessions, memory, tracing, and scaling without maintaining Dockerfiles or clusters.",
        [
            "Less low-level container/HTTP customization than Cloud Run.",
            "Tied to Vertex AI Agent Platform conventions.",
        ],
    ),
    (
        ("scale to zero", "stateless", "http", "container", "docker", "mcp server", "portable", "low cost", "spiky"),
        "Cloud Run",
        "Cloud Run runs any stateless HTTP agent or MCP server container, scales to zero when idle, and pairs cleanly with IAM, Secret Manager, and Cloud Trace.",
        [
            "You manage your own session/memory store (e.g., Firestore or BigQuery).",
            "Request timeouts and cold starts matter for long-running loops.",
        ],
    ),
]


def _has_word(text: str, phrase: str) -> bool:
    return re.search(rf"(?<![\w-]){re.escape(phrase)}(?:s|ed|ing)?(?![\w-])", text) is not None


def compare_runtimes(requirements: str) -> dict:
    """Recommend a Google Cloud runtime (Agent Engine, Cloud Run, or GKE) for an agentic workload.

    Args:
        requirements: Short description of workload needs, e.g. "stateless MCP server that
            scales to zero" or "run untrusted agent code in a sandbox".

    Returns:
        status "recommended" with runtime, why, tradeoffs, and comparison_summary;
        or status "clarify" when no clear constraint was given.
    """
    text = requirements.strip().lower()
    if not text:
        return {
            "status": "clarify",
            "message": "Describe your constraints (e.g. managed sessions, scale-to-zero HTTP, custom containers, GPU, or untrusted-code sandbox).",
        }
    for keywords, runtime, why, tradeoffs in _RUNTIME_RULES:
        if any(_has_word(text, kw) for kw in keywords):
            return {
                "status": "recommended",
                "recommended": runtime,
                "why": why,
                "tradeoffs": tradeoffs,
                "cost_and_security_check": "Set a budget alert, use a dedicated least-privilege runtime service account, and keep endpoints private (--no-allow-unauthenticated) unless public access is required.",
            }
    return {
        "status": "clarify",
        "query": requirements,
        "message": "Default rule of thumb: Vertex AI Agent Engine for managed ADK sessions/memory; Cloud Run for stateless HTTP/MCP containers that scale to zero; GKE (Agent Sandbox) for GPUs, custom networking, or untrusted code execution.",
    }
