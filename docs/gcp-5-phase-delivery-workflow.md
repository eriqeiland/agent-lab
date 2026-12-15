# 5-Phase GCP Agentic Delivery Workflow

An operational blueprint for taking enterprise AI agents from idea to sustained production
on Google Cloud, built directly on `eriqeiland/agent-lab`.

## Phase 1: Prioritize & Start Readiness (Day 1)
1. **10-Point Triage:** Keep fixed calculations and policy rules in deterministic Python/Cloud Run code; reserve ADK agents for ambiguous, multi-system judgment calls (`docs/adr/002-workflow-vs-model-control.md`).
2. **Start Critical-Path Access Early:** Open source-system IAM tickets, name two co-owners (Tech Lead + SME Lead), and onboard builders into Zone-0 **Cloud Workstations** (`terraform/cloud-workstation/`) with synthetic fixtures (`docs/synthetic-test-pack.md`).

## Phase 2: Design & Lock Acceptance Criteria (Days 2 to 3)
1. Complete `docs/agent-spec-template.md` and pass the automated spec gate before coding:
   ```bash
   python3 scripts/agentic_security_scan.py --spec path/to/your-spec.md
   ```
2. Lock numeric accuracy bars (`tool_trajectory_avg_score >= 0.8`, `final_response_match_v2 >= 0.8`), critical-error lists, and read-before-write entitlements (Quarantined Reader + Two-Stage ACL + one-time scoped HITL).
3. Stand up task-shaped MCP servers per source system with narrow OAuth 2.1 OBO scopes.

## Phase 3: Prototype, Hillclimb & Cloud Run Shadow Mode (Days 4 to 10)
1. **Golden Evals from Real Snapshots:** De-identify 30 to 50 real cases with Cloud DLP and load them into `labs/06-evals-and-ci/dct_evalset.evalset.json`.
2. **Hillclimb Loop:** Run `adk eval ... --num_runs 3 --eval_storage_uri gs://<PROJECT_ID>-agent-evals`, inspect traces in Cloud Trace, cluster root causes, fix the most frequent failure mode first, and rerun.
3. **Shadow Mode on Cloud Run:** Deploy a read-only shadow revision (`--tag=shadow --no-traffic`) fed by mirrored requests. Log comparisons to BigQuery NDJSON via `labs/06-evals-and-ci/shadow_mode.py`, compute Go/No-Go readiness with `evaluate_shadow_readiness()`, and feed every miss back into the golden eval set via `export_misses_to_eval_stubs()`.

## Phase 4: Mechanical Go/No-Go & Phased Cutover
1. Verify `evaluate_shadow_readiness()["go_live"] == True`, Cloud Trace p95 latency/token cost, and green CI (`pytest`, `SEC-001`..`SEC-008`, `terraform validate`).
2. Shift Cloud Run traffic gradually behind Cloud Run IAP and `MODEL_ARMOR_FAIL_CLOSED=true`:
   ```bash
   gcloud run services update-traffic <SERVICE> --region=us-central1 \
     --to-revisions=<NEW_REV>=10,<OLD_REV>=90
   ```

## Phase 5: Sustain & Routine Model Upgrades
1. **Independent Review:** Enforce `.github/CODEOWNERS` on skills, eval sets, guardrails, and Terraform so authors and SMEs review changes together.
2. **Regression & Rollback:** Run `adk eval` in Cloud Build (keyless WIF) before promoting new Gemini models, alert on drift and cost-per-case in Cloud Monitoring, and keep a one-command rollback trigger (`--to-revisions=<PREV_REV>=100`) on call.
