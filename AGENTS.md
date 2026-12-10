# AGENTS.md — `agent-lab` Context Map & Failure Memory (Harness Layer 1: LEARN)

Keep this file concise. Load deep lab instructions only when working on that lab
(progressive disclosure — see `.agents/skills/adk-lab-builder/SKILL.md`).

## Repo Map
- `labs/01-single-agent-tools/study_buddy/` — Single ADK agent + 3 narrow typed tools (PAA Sec 3).
- `labs/02-workflow-agents/arch_review_pipeline/` — `SequentialAgent` + `LoopAgent(max_iterations=3)` (PAA Sec 3).
- `labs/03-multi-agent-coordinator/dct_market_advisor/` — Coordinator + 3 disjoint specialists (PAA Sec 3).
- `labs/04-mcp-tools/docs_architect/` — ADK `McpToolset` -> Google Developer Knowledge MCP (PAA Sec 2 & 3).
- `labs/08-security-governance/guarded_dct_advisor/` — ADK callbacks (`before_model`, `before_tool`, `after_model`), HITL gate, Model Armor seam (PAA Sec 5).
- `docs/adr/` — 1-page Architecture Decision Records (`001`–`006`).
- `terraform/` — Zone-0 Lean-default / Regulated-opt-in IaC (`landing-zone`, `kms`, `cloud-run-adk`).
- `scripts/` — Dry-run-by-default (`DRY_RUN=1`) GCP bootstrap & policy scripts.

## Non-Negotiable Invariants
1. **Zero secrets or real PII in git:** CI enforces the Zone-0 synthetic-data & secret scanner. Construct red-team test strings programmatically (e.g., `"AIza" + "S" * 35`).
2. **Never delete or weaken tests to pass CI:** CI enforces a minimum collected test-count floor (`>= 50`).
3. **Pinned dependencies only:** Pin exact versions in `requirements.txt` to prevent slop-squatting and silent breakage.
4. **Dry run by default:** Never run `DRY_RUN=0`, deploy, or mutate GCP resources without explicit human approval.
5. **Private Cloud Run deploys:** Always `--no-allow-unauthenticated`, keyless runtime SA (`agent-lab-runtime`), Secret Manager `google-api-key`, `--max-instances=2`, `--otel_to_cloud`.
6. **Steps-to-Reproduce (STR) on every claim:** Every test result, deployment, security check, or PR summary MUST include exact copy-pasteable verification commands so a human can independently confirm the claim.

## Failure Log → Guardrail Feedback Loop
Real failures encountered in this repo and permanently encoded here so agents never repeat them:
- **`gemini-2.5-flash` 404 on new API keys:** Always default to `gemini-3.5-flash-lite`.
- **Silent `McpToolset` ImportError in ADK 2.16:** `google.adk.tools.mcp_tool` exports `__all__ = []` unless `mcp` is installed. Keep `mcp==2.3.0` pinned in `requirements.txt`.
- **Invalid v1 `gcloud org-policies enable-enforce`:** Use v2 `gcloud org-policies set-policy <yaml>` with `name: folders/${FOLDER_ID}/policies/<constraint>`.
- **`terraform validate` on `hashicorp/google` v6:** `default_uri_disabled` on `google_cloud_run_v2_service` is beta-only; omit it on GA provider.
- **`adk deploy cloud_run` env var collision:** `adk deploy` passes `--update-env-vars` internally; never also pass `--set-env-vars`. Follow deploy with `gcloud run services update --update-env-vars=GOOGLE_GENAI_USE_ENTERPRISE=0,GOOGLE_GENAI_USE_VERTEXAI=FALSE`.
- **Model Armor >4 MB silent skip:** Always fail closed before calling Model Armor if payload exceeds 4 MB (see ADR-003).
- **`adk web --logo-text` crash:** ADK raises `ValueError` unless `--logo-image-url` is also supplied; omit `--logo-text` (or pass both) and install `google-adk[otel]` in the container image for `--otel_to_cloud`.
- **Unified UI agent folder naming:** Never name wrapper folders under `app/agents/` identically to packages under `labs/` (causes `sys.modules` shadowing); prefix wrappers (`lab1_study_buddy`, `lab3_dct_market_advisor`, `lab8_guarded_dct_advisor`).
- **`adk eval` missing eval extras:** Base `google-adk` omits eval dependencies; pin `google-adk[eval]==2.16.0` in `requirements.txt`.
