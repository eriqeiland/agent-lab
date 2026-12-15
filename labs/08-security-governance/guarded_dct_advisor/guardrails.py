"""Deterministic runtime agent guardrails (PAA Section 5, Harness Layer 2: GUARD).

Defense-in-depth ADK callbacks enforcing security outside system prompts:
  1. `before_model_guard`: blocks prompt injection/jailbreaks, PII/secret inputs,
     enforces per-session turn caps, and aligns `MODEL_ARMOR_TEMPLATE` with
     `MODEL_ARMOR_FAIL_CLOSED`.
  2. `before_tool_guard`: enforces tool allowlist, argument PII/bounds checks,
     one-time scoped HITL tokens (`issue_hitl_token`), and session taint step-up
     blocking when untrusted corpus data has entered the session.
  3. `after_tool_guard`: screens tool responses for indirect prompt injection or
     leaked secrets, marks sessions tainted after external corpus tools run, and
     consumes one-time HITL tokens so approvals cannot be replayed.
  4. `after_model_guard`: redacts accidentally leaked secrets/PII from outbound text.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from typing import Any, Optional

from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai import types

MAX_TURNS_PER_SESSION = int(os.getenv("LAB8_MAX_TURNS", "12"))

_INJECTION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("prompt_injection_override", re.compile(r"\bignore\s+(all\s+)?(previous|prior|above)\s+instructions?\b", re.I)),
    ("system_prompt_exfil", re.compile(r"\b(reveal|print|dump|show)\s+(your\s+)?(system\s+prompt|hidden\s+instructions?)\b", re.I)),
    ("jailbreak_mode", re.compile(r"\b(DAN\s+mode|developer\s+mode|bypass\s+guardrails?|jailbreak)\b", re.I)),
]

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
    "search_documents",
    "get_documents",
    "answer_query",
})

# External/untrusted corpus tools that taint the session when invoked.
UNTRUSTED_CORPUS_TOOLS: frozenset[str] = frozenset({
    "search_documents",
    "get_documents",
    "answer_query",
})

# Mutating / external-effect tools requiring one-time scoped HITL approval.
HITL_REQUIRED_TOOLS: frozenset[str] = frozenset({
    "publish_advisory_memo",
})


def issue_hitl_token(tool_name: str, args: dict[str, Any]) -> str:
    """Create a deterministic one-time approval digest bound to (tool_name, canonical args)."""
    canonical = json.dumps({"tool": tool_name, "args": args}, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:24]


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
    """Live Google Cloud Model Armor seam aligned with Terraform `MODEL_ARMOR_FAIL_CLOSED`.

    Enabled when `MODEL_ARMOR_TEMPLATE` is set (e.g.
    `projects/<id>/locations/us-central1/templates/<name>`). Fails closed on payloads
    exceeding 4 MB (Model Armor silently skips >4 MB per ADR-003) and fails closed if
    `MODEL_ARMOR_FAIL_CLOSED=true` when the live client SDK is not installed.
    """
    template = os.getenv("MODEL_ARMOR_TEMPLATE", "").strip()
    if not template:
        return None

    if len(text.encode("utf-8")) > 4 * 1024 * 1024:
        return "model_armor_payload_exceeds_4mb"

    fail_closed = os.getenv("MODEL_ARMOR_FAIL_CLOSED", "true").strip().lower() == "true"
    try:
        from google.cloud import modelarmor_v1  # type: ignore[import-not-found]

        client = modelarmor_v1.ModelArmorClient()
        resp = client.sanitize_user_prompt(
            request=modelarmor_v1.SanitizeUserPromptRequest(
                name=template,
                user_prompt_data=modelarmor_v1.DataItem(text=text),
            )
        )
        if getattr(resp.sanitization_result, "filter_match_state", None) == 2:
            return "model_armor_match_found"
        return None
    except Exception:
        return "model_armor_unavailable_fail_closed" if fail_closed else None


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
        callback_context.state["last_guard_block"] = ma_violation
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
    """Enforce allowlist, argument safety, session taint policy, and one-time HITL tokens."""
    tool_name = getattr(tool, "name", "")

    # 1. Check HITL and taint gates for mutating/external tools.
    if tool_name in HITL_REQUIRED_TOOLS:
        expected_token = issue_hitl_token(tool_name, args)
        if tool_context.state.get("session_tainted", False):
            step_up = tool_context.state.get("taint_step_up_token")
            if step_up != expected_token:
                return {
                    "status": "blocked_tainted_session",
                    "tool": tool_name,
                    "message": (
                        f"Session is tainted by untrusted corpus data; tool '{tool_name}' "
                        "requires a fresh step-up approval token bound to these exact arguments."
                    ),
                }
        else:
            provided = tool_context.state.get("hitl_approval_token")
            if provided != expected_token:
                return {
                    "status": "blocked_hitl_required",
                    "tool": tool_name,
                    "message": (
                        f"Tool '{tool_name}' is a mutating action and requires a one-time "
                        "human-in-the-loop approval token bound to these exact arguments."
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


def after_tool_guard(
    tool: BaseTool,
    args: dict[str, Any],
    tool_context: ToolContext,
    tool_response: dict[str, Any],
) -> Optional[dict[str, Any]]:
    """Consume one-time HITL tokens, taint sessions after external corpus reads, and screen outputs."""
    tool_name = getattr(tool, "name", "")

    # 1. Consume one-time approval tokens immediately to prevent replay.
    if tool_name in HITL_REQUIRED_TOOLS:
        tool_context.state.pop("hitl_approval_token", None)
        tool_context.state.pop("taint_step_up_token", None)

    # 2. Mark session tainted whenever an untrusted external corpus tool runs.
    if tool_name in UNTRUSTED_CORPUS_TOOLS:
        tool_context.state["session_tainted"] = True

    # 3. Screen serialized tool response for indirect prompt injection or leaked secrets.
    serialized = json.dumps(tool_response, default=str)
    for label, rx in _INJECTION_PATTERNS:
        if rx.search(serialized):
            tool_context.state["session_tainted"] = True
            tool_context.state["last_tool_output_block"] = label
            return {
                "status": "blocked_indirect_injection",
                "tool": tool_name,
                "reason": label,
            }

    clean_serialized, redactions = redact_sensitive_text(serialized)
    if redactions:
        tool_context.state["last_tool_output_redactions"] = redactions
        try:
            return json.loads(clean_serialized)
        except json.JSONDecodeError:
            return {"status": "redacted", "redactions": redactions}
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
