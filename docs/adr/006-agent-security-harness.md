# ADR-006: 4-Layer Harness Engineering & Defense-in-Depth Agent Security

- **Date:** 2026-12-09
- **Status:** Accepted
- **PAA exam section:** Section 5 — Securing and governing agentic workflows (~15%) & Section 2 — Coding agents (~17%)

## Context
Infrastructure security (private Cloud Run `--no-allow-unauthenticated`, keyless runtime SA,
Secret Manager, `--max-instances=2`) protects the container perimeter, but it does **not**
protect against prompt injection, system-prompt exfiltration, unauthorized mutating tool
calls, runaway agent loops, PII/secret leakage in model outputs, or coding agents cheating
to green by deleting tests or adding unpinned dependencies.

Following Google Cloud's **Harness Engineering** blueprint (**Learn → Guard → Review → Score**),
security and reliability must be enforced in deterministic code and CI gates rather than
hoped for in system prompts.

## Decision
Implement a 4-layer defense-in-depth harness in `agent-lab`:
1. **Layer 1 — LEARN:** Repo-local `AGENTS.md` context map + `.agents/skills/adk-lab-builder/SKILL.md`
   encoding verified failure lessons (`gemini-3.5-flash-lite`, `mcp>=1.0`, v2 `gcloud org-policies set-policy`,
   `--otel_to_cloud` env overrides) via progressive disclosure instead of bloating prompts.
2. **Layer 2 — GUARD (Runtime + CI):**
   - **Runtime ADK callbacks** (`labs/08-security-governance/guarded_dct_advisor/guardrails.py`):
     - `before_model_callback`: deterministic prompt-injection & PII/secret block, per-session
       turn cap (`LAB8_MAX_TURNS`), and an explicit **Model Armor** seam (`MODEL_ARMOR_TEMPLATE`)
       with fail-closed handling for payloads >4 MB (per ADR-003).
     - `before_tool_callback`: strict tool allowlist, argument PII scan, financial bounds check,
       and a **Human-in-the-Loop (HITL)** approval gate on mutating tools (`publish_advisory_memo`).
     - `after_model_callback`: automatic secret/PII redaction on outbound model text.
   - **CI gates** (`.github/workflows/ci.yml` + `requirements.txt`): pinned dependency versions
     (anti-slop-squatting), Zone-0 synthetic-data/secret scanner, and a **minimum test-count floor**
     so coding agents cannot delete unit tests to pass CI.
3. **Layer 3 — REVIEW:** `.github/pull_request_template.md` structured for human comprehension
   (architecture diff, security/cost delta, live verification evidence, test-count delta).
4. **Layer 4 — SCORE (Next — Lab 6):** Automated `adk eval` trajectory, multi-turn, and
   multi-agent handoff scoring in CI.

## Alternatives considered
| Option | Pros | Cons | Why not |
|---|---|---|---|
| Prompt-only safety instructions | Zero code | Trivially bypassed by prompt injection; no deterministic audit trail | Fails PAA Section 5 defense-in-depth |
| Live Model Armor required for every test | Real API calls | Costs money and breaks offline `$0` CI without GCP creds | Use deterministic local gate + `MODEL_ARMOR_TEMPLATE` seam |

## Consequences
- **Good:** Deterministic, `$0` offline-testable runtime guardrails + CI anti-tampering gates +
  reusable failure-memory in `AGENTS.md`.
- **Trade-offs:** Regex patterns are fast and deterministic but not a full semantic classifier —
  in production, pair them with **Google Cloud Model Armor** via `MODEL_ARMOR_TEMPLATE`.
- **How we verify it:** 11 offline adversarial red-team tests in
  `labs/08-security-governance/tests/test_guardrails.py` + live `adk run` injection & HITL checks.
