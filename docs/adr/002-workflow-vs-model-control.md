# ADR-002: Deterministic workflow agents vs. LLM-driven routing

- **Date:** 2026-12-08
- **Status:** Accepted
- **PAA exam section:** Section 3 — Developing custom agents (~33%)

## Context
Multi-step agentic pipelines (like intake → draft → critique → revise) can be orchestrated
either by asking one LLM to follow a long prompt, or by composing ADK workflow agents
(`SequentialAgent`, `ParallelAgent`, `LoopAgent`). Relying on an LLM for fixed control
flow causes skipped steps, infinite reasoning loops, and unpredictable token costs.

## Decision
Use **ADK workflow agents** whenever execution order or retry caps are known upfront:
1. **`SequentialAgent`** guarantees intake (`requirements_researcher`) runs before
   drafting and passes its output deterministically via `output_key="architecture_brief"`.
2. **`LoopAgent(max_iterations=3)`** caps critique-and-revise cost and prevents infinite
   reasoning loops (a key PAA Section 4 troubleshooting failure mode).
3. **Explicit stop tool (`approve_design`)** sets `tool_context.actions.escalate = True`
   so the loop exits early once all 5 PAA rubric checks pass.
4. Reserve LLM-driven delegation (coordinator + sub-agents) for open-ended routing where
   the right specialist depends on the user's request (Lab 3).

## Alternatives considered
| Option | Pros | Cons | Why not (for now) |
|---|---|---|---|
| Single LLM with a long prompt | Simplest code | Skips rubric items, self-grading bias, unbounded retries | Unreliable for governance checks |
| LLM coordinator routing between drafter & critic | Flexible | Extra routing tokens, non-deterministic loop counts | Unnecessary when the order is fixed |

## Consequences
- **Good:** Predictable latency and token ceiling (`max_iterations`), clean state handoffs,
  trivial to unit-test topology offline.
- **Trade-offs / risks:** Fixed graph; adding dynamic branching requires a coordinator
  agent (Lab 3) or custom `BaseAgent`.
- **How we verify it:** Offline topology & escalation tests in `labs/02-workflow-agents/tests/test_workflow.py` + live run via `adk run arch_review_pipeline`.
