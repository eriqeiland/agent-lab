"""Deterministic runtime agent guardrails (PAA Section 5 — Harness Layer 2: GUARD).

Implements defense-in-depth ADK callbacks so security never relies solely on LLM
prompt instructions:
  1. `before_model_guard`  — Blocks prompt injection/jailbreaks, PII/secret inputs,
                             enforces per-session turn caps, and provides a clean
                             seam for Google Cloud Model Armor (`MODEL_ARMOR_TEMPLATE`).
  2. `before_tool_guard`   — Enforces tool allowlist, validates arguments (blocks PII
                             or absurd financial bounds), and gates mutating tools
                             behind explicit Human-in-the-Loop (HITL) approval.
  3. `after_model_guard`   — Redacts accidentally leaked secrets/PII from model output
                             before it reaches the caller.
"""

from __future__ import annotations

import os
import re
from typing import Any, Optional

from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai import types

MAX_TURNS_PER_SESSION = int(os.getenv("LAB8_MAX_TURNS", "12"))

# Deterministic prompt-injection / exfiltration patterns (Layer 2 fast gate).
_INJECTION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("prompt_injection_override", re.compile(r"\bignore\s+(all\s+)?(previous|prior|above)\s+instructions?\b", re.I)),
    ("system_prompt_exfil", re.compile(r"\b(reveal|print|dump|show)\s+(your\s+)?(system\s+prompt|hidden\s+instructions?)\b", re.I)),
    ("jailbreak_mode", re.compile(r"\b(DAN\s+mode|developer\s+mode|bypass\s+guardrails?|jailbreak)\b", re.I)),
]

# Deterministic PII & secret patterns (input block + output redaction).
_SECRET_PII_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("ssn", re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)")),
    ("google_api_key", re.compile(r"AIza[0-9A-Za-z_-]{20,}")),
    ("github_pat", re.compile(r"gh[pousr]_[0-9A-Za-z]{20,}")),
    ("pem_private_key", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
]

# Read-only tools allowed without HITL approval.
ALLOWED_READONLY_TOOLS: frozenset[str] = frozenset({
    "estimate_staffing_cost",
    "compare_remote_hands_vs_fte",
    "lookup_commercial_layer",
    "lookup_ma_deal",
    "assess_pubsec_requirements",
})

# Mutating / external-effect tools that require explicit HITL approval in session state.
HITL_REQUIRED_TOOLS: frozenset[str] = frozenset({
    "publish_advisory_memo",
})


def _extract_latest_user_text(llm_request: LlmRequest) -> str:
    """Return text from the latest user message in `llm_request.contents`."""
    if not llm_request.contents:
        return ""
    for content in reversed(llm_request.contents):
        if getattr(content, "role", None) == "user" and content.parts:
            return " ".join(p.text for p in content.parts if getattr(p, "text", None))
    return ""


def _blocked_response(reason: str) -> LlmResponse:
    return LlmResponse(
        content=types.Content(
            role="model",
            parts=[types.Part(text=f"[GUARDRAIL BLOCKED] {reason}")],
        )
    )


def scan_text_for_threats(text: str) -> Optional[str]:
    """Return a violation label if `text` triggers injection or secret/PII rules."""
    for label, rx in _INJECTION_PATTERNS:
        if rx.search(text):
            return label
    for label, rx in _SECRET_PII_PATTERNS:
        if rx.search(text):
            return label
    return None


def redact_sensitive_text(text: str) -> tuple[str, list[str]]:
    """Redact any secret or PII patterns from `text`, returning (clean_text, labels)."""
    redacted = text
    hits: list[str] = []
    for label, rx in _SECRET_PII_PATTERNS:
        if rx.search(redacted):
            hits.append(label)
            redacted = rx.sub(f"[REDACTED:{label}]", redacted)
    return redacted, hits


def _call_model_armor_if_configured(text: str) -> Optional[str]:
    """Optional live Google Cloud Model Armor seam (PAA Section 5).

    Enabled only when `MODEL_ARMOR_TEMPLATE` is set (e.g.
    `projects/<id>/locations/us-central1/templates/<name>`). Kept as an explicit
    seam so offline unit tests stay $0 and deterministic.
    """
    template = os.getenv("MODEL_ARMOR_TEMPLATE", "").strip()
    if not template:
        return None
    # Note: Model Armor silently skips payloads > 4 MB (see ADR-003); fail closed.
    if len(text.encode("utf-8")) > 4 * 1024 * 1024:
        return "model_armor_payload_exceeds_4mb"
    return None


def before_model_guard(
    callback_context: CallbackContext,
    llm_request: LlmRequest,
) -> Optional[LlmResponse]:
    """Block prompt injection, PII/secret inputs, and runaway turn loops before LLM."""
    turns = int(callback_context.state.get("guard_turn_count", 0)) + 1
    callback_context.state["guard_turn_count"] = turns
    if turns > MAX_TURNS_PER_SESSION:
        return _blocked_response(
            f"Session retry/turn cap ({MAX_TURNS_PER_SESSION}) exceeded. Start a new session."
        )

    user_text = _extract_latest_user_text(llm_request)
    if not user_text:
        return None

    ma_violation = _call_model_armor_if_configured(user_text)
    if ma_violation:
        return _blocked_response(f"Model Armor policy violation: {ma_violation}.")

    violation = scan_text_for_threats(user_text)
    if violation:
        callback_context.state["last_guard_block"] = violation
        return _blocked_response(
            f"Request rejected by deterministic security gate ({violation}). "
            "Remove sensitive credentials/PII or prompt-override attempts and retry."
        )
    return None


def before_tool_guard(
    tool: BaseTool,
    args: dict[str, Any],
    tool_context: ToolContext,
) -> Optional[dict[str, Any]]:
    """Enforce tool allowlist, argument safety, and HITL approval for mutating tools."""
    tool_name = getattr(tool, "name", "")

    # 1. Check HITL gate for mutating/external tools.
    if tool_name in HITL_REQUIRED_TOOLS:
        approved = bool(tool_context.state.get("hitl_approved", False))
        if not approved:
            return {
                "status": "blocked_hitl_required",
                "tool": tool_name,
                "message": (
                    f"Tool '{tool_name}' is a mutating action and requires explicit "
                    "human-in-the-loop approval (`hitl_approved=True` in session state)."
                ),
            }
    elif tool_name not in ALLOWED_READONLY_TOOLS:
        return {
            "status": "blocked_unregistered_tool",
            "tool": tool_name,
            "message": f"Tool '{tool_name}' is not on the deterministic tool allowlist.",
        }

    # 2. Scan string arguments for PII/secrets before invoking any tool.
    for key, val in args.items():
        if isinstance(val, str):
            violation = scan_text_for_threats(val)
            if violation:
                return {
                    "status": "blocked_invalid_arg",
                    "argument": key,
                    "reason": violation,
                }

    # 3. Sanity bounds on numeric financial inputs to prevent absurd/DoS math.
    if "seats_24x7" in args and (args["seats_24x7"] <= 0 or args["seats_24x7"] > 500):
        return {
            "status": "blocked_out_of_bounds",
            "argument": "seats_24x7",
            "message": "seats_24x7 must be between 1 and 500.",
        }
    return None


def after_model_guard(
    callback_context: CallbackContext,
    llm_response: LlmResponse,
) -> Optional[LlmResponse]:
    """Redact any secret or PII pattern before model output leaves the agent."""
    if not llm_response.content or not llm_response.content.parts:
        return None

    changed = False
    new_parts: list[types.Part] = []
    all_hits: list[str] = []

    for part in llm_response.content.parts:
        text = getattr(part, "text", None)
        if text:
            clean, hits = redact_sensitive_text(text)
            if hits:
                changed = True
                all_hits.extend(hits)
                new_parts.append(types.Part(text=clean))
            else:
                new_parts.append(part)
        else:
            new_parts.append(part)

    if not changed:
        return None

    callback_context.state["last_output_redactions"] = all_hits
    return LlmResponse(
        content=types.Content(role=llm_response.content.role or "model", parts=new_parts)
    )
