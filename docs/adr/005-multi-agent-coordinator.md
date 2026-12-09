# ADR-005: Multi-Agent Coordinator + Narrow Specialists vs. Deterministic Workflows

- **Date:** 2026-12-09
- **Status:** Accepted
- **PAA exam section:** Section 3 — Developing custom agents (~33%) & Section 4 — Tracing (~22%)

## Context
Lab 2 used deterministic `SequentialAgent` + `LoopAgent` because the review pipeline's
step order was fixed. By contrast, an executive market advisor (2026 Data Center Technician
market across economics, commercial M&A, and public-sector compliance) receives open-ended
questions whose required domain is only known at runtime. Putting all 5 tools and 3 domain
prompts into a single monolithic agent degrades tool selection accuracy and inflates
per-turn context tokens.

## Decision
Use ADK's **Coordinator + Specialist `sub_agents` pattern** (`dct_coordinator` routing to
`economics_analyst`, `commercial_strategist`, and `pubsec_advisor`):
1. **Zero tools on the coordinator:** Forces clean delegation instead of letting the
   coordinator answer from memory or mix domains.
2. **Disjoint tool ownership:** Each specialist sees only its 1–2 narrow tools and concise
   domain instructions, keeping prompts small and `adk eval` trajectories unambiguous.
3. **Explicit `description` fields:** ADK exposes each sub-agent's `description` to the
   coordinator for `transfer_to_agent` routing — verified in offline unit tests.
4. **Cloud Trace readiness:** When deployed with `adk deploy cloud_run --otel_to_cloud`,
   each `transfer_to_agent` hop and tool invocation emits a child span in Cloud Trace.

## Alternatives considered
| Option | Pros | Cons | Why not (for now) |
|---|---|---|---|
| Single monolithic agent with all 5 tools | Fewer objects | Larger prompt, cross-domain confusion, harder to evaluate per domain | Breaks PAA small-context-per-agent best practice |
| `SequentialAgent` running all 3 specialists | Deterministic | Wastes 3x LLM calls when user only asks about one domain | Wrong pattern for dynamic routing |

## Consequences
- **Good:** Clean separation of concerns, smaller per-agent context, easy to add a 4th
  specialist (e.g. `live_docs_researcher` via Lab 4 MCP) without touching existing ones.
- **Trade-offs / risks:** Extra routing LLM turn adds ~0.5–1s latency; requires strong
  sub-agent descriptions and trajectory evals (Lab 6) to prevent misrouting.
- **How we verify it:** Offline topology & tool-isolation tests in
  `labs/03-multi-agent-coordinator/tests/test_coordinator.py` + live `adk run` test.
