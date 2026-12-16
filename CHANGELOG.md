# Project Change Log (`eriqeiland/agent-lab`)

All notable milestones shipped to `main` via pull request, in reverse chronological order.

## [Hardening] 2026-12-16 - Review fixes
- Shadow-mode NDJSON no longer writes raw prompts by default (SHA-256 + length); opt-in `include_prompt`.
- Added Content-Security-Policy and cache headers to `firebase.json`; removed hard-coded test count from the site.
- Pinned GitHub Actions to commit SHAs; added CodeQL and Dependabot; added ADR-009 (static site on Firebase Hosting).

## [PR #15] 2026-12-15 - Portfolio site (`site/`) + Firebase Hosting config
- Single-file, WCAG 2.1 AA, dark chocolate and mint site; mobile-reactive nav; deployed to Firebase Hosting.

## [PR #14] 2026-12-15 - Shadow mode recorder, CODEOWNERS, 5-phase GCP delivery workflow
- Added `labs/06-evals-and-ci/shadow_mode.py`, `.github/CODEOWNERS`, `docs/gcp-5-phase-delivery-workflow.md`.

## [PR #13] 2026-12-15 — Cloud Workstations Module, ADR-008 & Project Change Log
- Added `terraform/cloud-workstation/` Zone-0 module (Lean default + Regulated opt-in, Shielded VM, `disable_public_ip_addresses = true`, 30-min `idle_timeout`, least-privilege `ws-agent-dev-sa`, group-based `roles/workstations.user` onboarding).
- Added `docs/adr/008-cloud-workstations-agentic-dev.md` (ADR-008) and extended `scripts/agentic_security_scan.py` (`SEC-005`) + CI `terraform validate` to cover `terraform/cloud-workstation`.
- Added this `CHANGELOG.md` documenting every shipped milestone.

## [PR #12] 2026-12-15 — Enterprise Security Remediation & Automated CI Scanner (`1af2170`)
- Remediated all audit findings: zero-tool Quarantined Reader (`quarantined_reader.py`), Lab 2 bounded Pydantic intake (`ArchitectureBrief`), Two-Stage ACL Trimming (`acl.py`), one-time argument-bound HITL tokens (`issue_hitl_token`), `session_tainted` tracking, `after_tool_guard` screening, narrow Lab 4 MCP read-only scope + OBO seam + 15s timeout, Terraform `cloud-run-adk/iam.tf`, and shared UI guardrails across `app/agents/`.
- Added `scripts/agentic_security_scan.py` (`SEC-001`..`SEC-008`) and `docs/agent-spec-template.md` wired into GitHub Actions CI (`62` offline tests).

## [PR #11] 2026-12-10 — Pre-Public Release Prep (`099277c`)
- Sanitized all private GCP/org identifiers to generic placeholders (`<PROJECT_ID>`, `<ORG_DOMAIN>`), added MIT `LICENSE`, polished `README.md` with CI/License badges, and made `eriqeiland/agent-lab` public.

## [PR #10] 2026-12-10 — 5-Day FDE Starter Pack (`d546663`)
- Added `docs/fde-starter-pack.md` (5-day engagement sprint, executive narrative, 4 KPIs, 3-min demo script, Day-5 STR handoff) and mirrored it to Google Drive `Agentic Platform Delivery Navigator / 00_Executive_Briefing`.

## [PR #9] 2026-12-10 — Lab 6: 4-Pattern ADK Eval Harness & LLM-as-a-Judge (`d46c86e`)
- Added `labs/06-evals-and-ci/` (`dct_evalset.evalset.json`, `eval_config.json`, `tests/test_evalset_schema.py`) and `docs/adr/007-agent-eval-harness.md`.
- Verified `4/4 PASSED (1.0 / 1.0)` live across Tool Use, Non-Determinism, Multi-Turn Memory, and Multi-Agent Handoffs; pinned `google-adk[eval]==2.16.0`.

## [PR #8] 2026-12-10 — Skill Update: Private ADK Web UI + Cloud Run IAP (`da43279`)
- Encoded multi-agent `AgentLoader` layout, hardened `Dockerfile`, least-privilege Owner IAP handoff, and STR checks into `.agents/skills/adk-lab-builder/SKILL.md`.

## [PR #7] 2026-12-09 — Unified Private ADK Web UI on Cloud Run (`e10ab6f`)
- Added hardened non-root `Dockerfile`, `app/agents/` wrappers (`lab1_study_buddy`, `lab3_dct_market_advisor`, `lab8_guarded_dct_advisor`), `AgentLoader` discovery tests, and mandatory STR rule in `AGENTS.md` + PR template. Deployed privately to Cloud Run (`agent-lab-ui`).

## [PR #6] 2026-12-09 — Lab 8 Runtime Guardrails & Harness Layers 1 to 3 (`d730d67`)
- Added `labs/08-security-governance/guarded_dct_advisor/` (`before_model`, `before_tool`, `after_model`), 11 red-team tests, `docs/adr/006-agent-security-harness.md`, `AGENTS.md`, pinned `requirements.txt`, CI test-tampering floor, and PR comprehension template.

## [PR #5] 2026-12-09 — Lab 3: Multi-Agent Coordinator (`39294d8`)
- Added `labs/03-multi-agent-coordinator/dct_market_advisor/` (zero-tool coordinator + 3 disjoint specialists for 2026 DCT Market economics, commercial M&A, and DoD IL5/IL6 compliance) + `docs/adr/005-multi-agent-coordinator.md`. Deployed privately to Cloud Run (`dct-market-advisor`).

## [PR #4] 2026-12-09 — Lab 4: Google Developer Knowledge MCP (`docs_architect`)
- Added `labs/04-mcp-tools/docs_architect/` wired to `https://developerknowledge.googleapis.com/mcp` via ADC + `X-goog-user-project`, offline tests, and `docs/adr/004-mcp-tool-integration.md`.

## [PR #3] 2026-12-09 — Zone-0 Terraform Modules & Drive Blueprint
- Added Lean-default / Regulated-opt-in Terraform modules (`terraform/landing-zone`, `terraform/kms`, `terraform/cloud-run-adk`), `docs/drive-artifact-blueprint.md`, and CI Terraform `fmt`/`validate` job.

## [PR #2] 2026-12-08 — State-Agency Architecture, WBS, Delivery Navigator & Zone-0 Guard
- Added `docs/adr/003-state-agency-fedramp-architecture.md`, `docs/state-agency-platform-wbs.md`, `docs/delivery-navigator-template.md`, `docs/synthetic-test-pack.md`, fixed v2 org-policy script, and added CI Zone-0 synthetic-data/secret guard.

## [PR #1] 2026-12-08 — Lab 1 (`study_buddy`) & Lab 2 (`arch_review_pipeline`)
- Initialized ADK Labs 1 and 2 with offline tests, `docs/adr/001` and `002`, dry-run GCP bootstrap scripts, and private Cloud Run deploy (`study-buddy`).
