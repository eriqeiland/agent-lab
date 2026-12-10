# Lab 6 — Agent Evals & CI Regression Gate (PAA Section 4 — Harness Layer 4: SCORE)

Scores **actions and handoffs, not just text** across all 4 Harness Engineering
evaluation patterns on Lab 3 (`dct_market_advisor`):

| Eval Case ID | Harness Pattern | What It Grades |
|---|---|---|
| `p1_tool_use_economics` | **1. Tool Use** | Coordinator routes to `economics_analyst` and passes exact args (`60`, `250`, `90000`) to `compare_remote_hands_vs_fte`. |
| `p2_nondeterministic_ma_deal` | **2. Non-Determinism** | Coordinator routes to `commercial_strategist` → `lookup_ma_deal(query="Motivair")` across `--num_runs` runs. |
| `p3_multi_turn_memory` | **3. Multi-Turn Memory** | Turn 1 computes 1 seat at `$100k`; Turn 2 says *"double that to 2 seats"* without repeating salary — verifies session memory. |
| `p4_multi_agent_handoff_pubsec` | **4. Multi-Agent Handoffs** | Coordinator delegates via `transfer_to_agent` to `pubsec_advisor` → `assess_pubsec_requirements(impact_level="dod_il6_scif")`. |

## 1. Run offline schema & contract tests ($0, runs in CI)
```bash
pytest labs/06-evals-and-ci -q
```

## 2. Run live `adk eval` locally (requires `GOOGLE_API_KEY`)
```bash
adk eval labs/03-multi-agent-coordinator/dct_market_advisor \
  labs/06-evals-and-ci/dct_evalset.evalset.json \
  --config_file_path labs/06-evals-and-ci/eval_config.json \
  --print_detailed_results
```

### Test non-determinism stability (2 runs per case)
```bash
adk eval labs/03-multi-agent-coordinator/dct_market_advisor \
  labs/06-evals-and-ci/dct_evalset.evalset.json \
  --config_file_path labs/06-evals-and-ci/eval_config.json \
  --num_runs 2 --print_detailed_results
```

## 3. Persist eval results to GCP (Cloud Storage on `antigrav-homelab`)
```bash
# Store ADK eval history directly in a GCS bucket on your GCP project:
adk eval labs/03-multi-agent-coordinator/dct_market_advisor \
  labs/06-evals-and-ci/dct_evalset.evalset.json \
  --config_file_path labs/06-evals-and-ci/eval_config.json \
  --eval_storage_uri gs://antigrav-homelab-agent-evals \
  --print_detailed_results
```
