# ADR-007: Trajectory-First Agent Evaluation Harness (`adk eval`)

- **Date:** 2026-12-10
- **Status:** Accepted
- **PAA exam section:** Section 4 — Evaluating and deploying agentic workflows (~22%)

## Context
Unit tests verify that individual tools return valid Python dicts, and manual `adk run` checks
confirm a single prompt worked once — neither catches regressions when a prompt edit or model
upgrade silently breaks coordinator routing (`transfer_to_agent`), drops a required tool argument,
or loses context on Turn 2 of a multi-turn conversation.

## Decision
Implement **Harness Layer 4 (SCORE)** using ADK's native `adk eval` (`EvalSet` + `EvalConfig`)
in `labs/06-evals-and-ci/`:
1. **Grade actions first (`tool_trajectory_avg_score >= 0.8`, `IN_ORDER`):** Verifies the exact
   specialist handoff (`transfer_to_agent`) and deterministic tool invocation rather than relying
   only on brittle string matching.
2. **Cover all 4 evaluation patterns:** Tool use (`p1`), non-deterministic outcomes (`p2` with
   `--num_runs`), multi-turn session memory (`p3`), and multi-agent handoffs (`p4`).
3. **Two-tier execution:**
   - **Tier 1 (Every PR, `$0` offline):** `pytest` validates `EvalSet` and `EvalConfig` schemas,
     tool names, multi-turn coverage, and trajectory threshold floors with zero API spend.
   - **Tier 2 (On-demand / pre-release / GCP):** `adk eval ... --eval_storage_uri gs://<bucket>`
     executes live against Gemini and persists scored trajectories in Google Cloud Storage for
     regression tracking.

## Consequences
- **Good:** Completes all 4 Harness Engineering layers (**Learn → Guard → Review → Score**)
  and directly covers PAA Section 4's core evaluation mechanics.
- **Trade-offs:** Live `adk eval` consumes Gemini tokens. On our initial run, ROUGE
  `response_match_score` scored a factually complete DoD IL6 answer at `0.16` simply because it
  was more detailed than the 2-sentence reference — confirming why PAA Section 4 pairs
  `tool_trajectory_avg_score` (`0.8`, `IN_ORDER`) with semantic LLM-as-a-Judge
  (`final_response_match_v2`, `0.8`, `gemini-3.5-flash-lite`) instead of ROUGE string overlap.
- **How we verify it:** Offline schema tests in `labs/06-evals-and-ci/tests/test_evalset_schema.py`
  + live `adk eval --print_detailed_results` against `dct_market_advisor`.
