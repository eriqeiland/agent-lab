# ADR-003: State-agency Gemini Agent Platform architecture (FedRAMP Moderate baseline)

- **Date:** 2026-12-08
- **Status:** Accepted
- **PAA exam section:** Section 5 — Securing and governing agentic workflows (~15%) & Section 4 — Deploying (~22%)

## Context
A US state agency operating under a FedRAMP Moderate / GovRAMP Moderate security
baseline (no federal ATO) wants to deploy low-code and custom agentic workloads on
Google Cloud's Gemini Enterprise Agent Platform. While core services inherit Google
Cloud's FedRAMP High P-ATO inside Assured Workloads, several agentic capabilities are
either excluded (Antigravity, AlphaEvolve, Google Search/Maps grounding, vendor-managed
partner models) or still in Preview / conditional (Agent Gateway modes, Agent Identity
on runtime, Agent Engine multi-region CMEK & sandbox audit logging).

## Decision
Deploy exclusively on **GA, FedRAMP High–inherited** GCP services inside an **Assured
Workloads** folder (*Data Boundary for FedRAMP High*, or the state-required CJIS/HIPAA
overlay), with clean architectural seams so Preview control planes can be swapped in
once GA without rewriting agent code:

1. **Boundary & Org Policies:** US regions / `us` multi-region only (never `global`),
   VPC Service Controls perimeter (`restricted.googleapis.com`), CMEK everywhere,
   `iam.disableServiceAccountKeyCreation = true`,
   `vertexai.disableGenAIGoogleSearchGrounding = true`, `mapsgrounding.googleapis.com`
   disabled, and Data Access Audit Logs enabled.
2. **Low-code tier:** **Gemini Enterprise** (US multi-region) + **Agent Designer** over
   curated **GCS / BigQuery** corpora; manually disable NotebookLM, Personalization/Memory,
   and User Events.
3. **Custom agent runtime (seam = ADK):** Package ADK agents on **Cloud Run**
   (`--no-allow-unauthenticated`, `--ingress=internal-and-cloud-load-balancing`,
   `--vpc-egress=all-traffic`, dedicated runtime SA) with externalized state in
   **AlloyDB / Cloud SQL** (PSC, CMEK) and **BigQuery** (TTL retention). Swapping to
   single-region **Agent Engine** later requires zero business-logic changes.
4. **Governance & Safety (seam = Apigee-fronted MCP URLs):** **Apigee** (OAuth 2.0,
   quotas, audit logs) + **Model Armor** & **Cloud DLP** wired **fail-closed** +
   **Secure Web Proxy** for egress allowlisting.
5. **Identity & HITL (seam = `AuthProvider`):** Per-agent IAM service accounts +
   folder-level **IAM Deny policies** + **IAP / Workforce Identity Federation + 3-legged
   OAuth** + **Cloud Workflows** HITL approval gate for any write/financial action.
6. **Code Execution Sandbox (optional, seam = MCP tool):** **GKE Autopilot + gVisor**
   (`gke-sandbox`) with default-deny NetworkPolicies, Binary Auth, and SWP/Flow/DNS logs,
   exposed via a narrow `execute_python` MCP server.
7. **Coding Agents (Two-Zone Policy):** **Cloud Workstations** inside VPC-SC for all
   agency repos; **Antigravity** restricted strictly to Zone 0 (public/synthetic) work.

## Alternatives considered
| Option | Pros | Cons | Why not (for now) |
|---|---|---|---|
| Wait for all Preview features (Agent Gateway, Agent Identity) to reach GA | Less glue code | Delays delivery; no SLA/FedRAMP coverage today | Agency needs a compliant path now |
| Allow Search grounding & Antigravity inside agency projects | Faster developer & search experience | Breaks CMEK/VPC-SC/DRZ and lacks SOC/ISO/FedRAMP | Unacceptable for citizen PII/HIPAA/FTI |

## Consequences
- **Good:** 100% GA, FedRAMP High–inherited production posture today; clean Terraform
  repeatability; zero vendor lock-in on runtime or gateway seams.
- **Trade-offs / risks:** Slightly higher initial platform engineering effort (~55–60
  person-days; see [state-agency-platform-wbs.md](../state-agency-platform-wbs.md))
  compared to turnkey Preview services.
- **How we verify it:** Dry-run org-policy script (`scripts/03_fedramp_baseline_policies.sh`),
  CI `pytest` + `adk eval` trajectory gates, VPC-SC dry-run audit, and Phase 2 red-team.
