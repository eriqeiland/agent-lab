# ADR-001: Narrow, typed, offline-testable tools for custom agents

- **Date:** 2026-12-08
- **Status:** Accepted
- **PAA exam section:** Section 3 — Developing custom agents (~33%)

## Context
Custom ADK agents rely on Python functions (and later MCP servers) to look up facts
and act on external systems. Broad or unvalidated tools cause hallucinations, brittle
error handling, and slow, expensive tests that require live API keys.

## Decision
Every tool in this lab follows four rules:
1. **One job per tool** with narrow, typed parameters and clear docstrings (ADK exposes
   docstrings and type hints directly as the tool schema to the model).
2. **Structured return dict with a `"status"` field** (`"found"`, `"not_found"`,
   `"unavailable"`). Tools never throw raw exceptions to the model.
3. **Deterministic data sources** (versioned JSON/Markdown or typed API clients) so
   answers are grounded and verifiable.
4. **Offline unit tests first** (`pytest -q` runs with zero network calls or API keys).

## Alternatives considered
| Option | Pros | Cons | Why not (for now) |
|---|---|---|---|
| Prompt-only knowledge (no tools) | Fastest to start | Drifts, hallucinates, uncheckable | Fails reliability and grounding goals |
| Live API calls inside unit tests | Tests real integration | Flaky, slow, burns quota, needs secrets in CI | Keep integration/evals separate (Lab 6) |

## Consequences
- **Good:** Fast CI, predictable tool trajectories for `adk eval`, clear security boundaries.
- **Trade-offs / risks:** Static JSON needs maintenance as exam guides or APIs evolve;
  Lab 4 (MCP) and Lab 5 (RAG / Memory) address live data sources.
- **How we verify it:** `pytest -q` in GitHub Actions + trajectory checks in Lab 6.
