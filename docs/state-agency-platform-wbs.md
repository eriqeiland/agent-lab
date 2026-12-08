# State-Agency Agentic Platform (FedRAMP Moderate Baseline): Task-Level Project Scope

> **Objective:** Stand up a production, Terraform-managed **Gemini Enterprise Agent Platform** for a state agency using only **GA, FedRAMP High–inherited** GCP services inside an **Assured Workloads** boundary — with clean architectural seams to adopt Preview services (Agent Gateway, Agent Identity, Agent Engine sub-features) once GA.
>
> **Delivery model:** 7 workstreams, 36 tasks, 4 phased milestones (Read-only → Custom ADK + Evals → Governed Integrations → Sandbox/Multi-Agent).

---

## Critical Path

```mermaid
flowchart LR
    W0["W0: Governance &<br/>Data Overlay (Wk 1)"] --> W1["W1: Assured Workloads<br/>Landing Zone (Wk 2–3)"]
    W1 --> W2["W2: Safety, Apigee &<br/>Identity Plane (Wk 3–4)"]
    W1 --> W3["W3: Data, RAG &<br/>Gemini Enterprise (Wk 4–5)"]
    W2 --> W4["W4: ADK Runtime &<br/>Sandbox Plane (Wk 4–6)"]
    W2 --> W5["W5: Cloud Workstations &<br/>CI/CD Eval Gates (Wk 5–6)"]
    W3 --> W6["W6: Pilot, Red-Team &<br/>Production Handoff (Wk 7–8)"]
    W4 --> W6
    W5 --> W6
```

---

## Workstream 0 — Governance, Data Classification & Guardrails (Week 1)

| ID | Task | Owner | Depends On | Deliverable / Exit Criteria | Est. |
|---|---|---|---|---|---|
| **T-0.1** | Confirm compliance overlay with State CISO (GovRAMP/StateRAMP Moderate, HIPAA, CJIS, IRS Pub 1075/FTI) | Security Lead / PM | — | Signed 1-page compliance matrix naming the exact Assured Workloads control package | 0.5d |
| **T-0.2** | Define Two-Zone coding-agent policy (Zone 0 public/synthetic Antigravity vs. Zone 1 Cloud Workstations) | Platform Lead / CISO | T-0.1 | Written policy banning agency data/repos from Antigravity; PR promotion checklist | 0.5d |
| **T-0.3** | Lock project naming, folder hierarchy (`dev`, `stage`, `prod`), and monthly budget thresholds + escalation triggers | Platform Lead / FinOps | T-0.1 | Approved folder/project design + budget alert thresholds (50/90/100%) | 0.5d |
| **T-0.4** | Select Phase 1 pilot workload (read-only internal policy Q&A) and Phase 2 workload (custom ADK + HITL) | Product Owner / Agency Lead | T-0.1 | Two scoped use cases with success metrics and golden test-set owners | 1d |

---

## Workstream 1 — Landing Zone & Compliance Boundary (Terraform, Weeks 2–3)

| ID | Task | Owner | Depends On | Deliverable / Exit Criteria | Est. |
|---|---|---|---|---|---|
| **T-1.1** | Provision Assured Workloads folder (*Data Boundary for FedRAMP High* or state-required overlay) and `dev`/`stage`/`prod` projects via Terraform | Platform Eng | T-0.3 | Terraform applied cleanly; Assured Workloads compliance monitoring shows 0 violations | 1.5d |
| **T-1.2** | Enforce baseline Org Policies at folder level (`gcp.resourceLocations` = US only, `iam.disableServiceAccountKeyCreation = true`, `vertexai.disableGenAIGoogleSearchGrounding = true`, uniform bucket access) | Platform Eng | T-1.1 | Org policies active; dry-run test confirms non-US deploy, SA key creation, and Search grounding are blocked | 1d |
| **T-1.3** | Provision Cloud KMS keyrings and **CMEK** keys in target US regions (and `us` multi-region for Gemini Enterprise/GCS/BQ) with rotation schedules | Security Eng | T-1.1 | KMS keys created with 90-day rotation; Cloud KMS CryptoKey Encrypter/Decrypter IAM bound to service agents | 1d |
| **T-1.4** | Build Shared VPC, private subnets, Private Google Access (`restricted.googleapis.com`), Cloud DNS private zones, Cloud NAT, and **Secure Web Proxy** (default-deny egress + URL allowlist) | Network Eng | T-1.1 | Zero external IPs on workloads; test VM/container reaches Google APIs privately and fails closed on non-allowlisted domains | 2.5d |
| **T-1.5** | Configure **VPC Service Controls** perimeter covering `aiplatform`, `discoveryengine`, `run`, `bigquery`, `storage`, `secretmanager`, `sqladmin`, `alloydb`, `kms` (dry-run mode first, then enforced) | Security Eng | T-1.4 | Dry-run audit logs reviewed (0 unexpected denials); perimeter switched to enforced mode | 2d |
| **T-1.6** | Set up centralized WORM-locked **Cloud Logging** bucket + **BigQuery** audit sink (CMEK), enable **Data Access Audit Logs** across all APIs, VPC Flow Logs, DNS Logs, and Billing Budget Alerts | Platform Eng | T-1.3, T-1.4 | All 4 log streams verified in central log project; budget alerts delivered to FinOps/Platform email | 1.5d |

---

## Workstream 2 — Safety, Traffic Governance & Identity Plane (Weeks 3–4)

| ID | Task | Owner | Depends On | Deliverable / Exit Criteria | Est. |
|---|---|---|---|---|---|
| **T-2.1** | Configure **Model Armor** templates (prompt injection, jailbreak, harmful content, URL/malware filtering) in target US region | Security Eng | T-1.1 | Model Armor templates live; automated test confirms injection payload is blocked | 1d |
| **T-2.2** | Configure **Cloud DLP (Sensitive Data Protection)** inspection & de-identification templates for state PII/FTI/HIPAA infoTypes | Security Eng | T-1.1 | DLP templates verified against synthetic SSN/MRN/tax-ID test corpus | 1d |
| **T-2.3** | Stand up **Apigee** (internal/VPC-peered) as the GA governance gateway for all agent endpoints and MCP servers (OAuth 2.0 validation, quotas, spike arrest, audit logging) | Platform Eng | T-1.4, T-1.5 | Apigee proxy template deployed; unauthenticated or over-quota calls rejected with 401/429 and logged | 3d |
| **T-2.4** | Build fail-closed **Model Armor + DLP** middleware (Apigee shared flow + reusable ADK callback) | Platform Eng | T-2.1, T-2.2, T-2.3 | Fault-injection test proves requests are rejected (fail-closed) when Model Armor/DLP returns 5xx or times out | 2d |
| **T-2.5** | Implement IAM identity baseline: per-agent dedicated Service Accounts, folder-level **IAM Deny policies** (blast-radius cap), and **Workforce Identity Federation / IAP + 3-legged OAuth** for staff delegation | Security Eng | T-1.1 | Proof-of-concept test confirms Agent A cannot read Agent B's dataset, and 3-legged OAuth scopes access to the signed-in user | 2d |
| **T-2.6** | Design reusable **HITL approval gate** pattern (Cloud Workflows wait-for-callback + audit record) for any write, benefit, or financial tool call | Platform Eng | T-2.5 | Working demo: tool pauses for human approval, logs approver ID + timestamp, executes only on explicit approve | 2d |

---

## Workstream 3 — Curated Data, Grounding & Gemini Enterprise (Weeks 4–5)

| ID | Task | Owner | Depends On | Deliverable / Exit Criteria | Est. |
|---|---|---|---|---|---|
| **T-3.1** | Provision CMEK-encrypted **Cloud Storage** buckets and **BigQuery** datasets inside the Assured Workloads folder with partition TTL retention | Data Eng | T-1.3, T-1.5 | Buckets/datasets live inside VPC-SC; CMEK verified; retention TTL configured | 1d |
| **T-3.2** | Deploy **Gemini Enterprise** app in **US multi-region** with CMEK and **Agent Designer** enabled | Platform Eng | T-1.3, T-1.5 | App created in `us` multi-region; console/API confirms CMEK active | 1.5d |
| **T-3.3** | Manually disable out-of-scope features: `mapsgrounding.googleapis.com`, `notebook-lm` (Feature Management + revoke `roles/discoveryengine.notebookLm*`), Personalization/Memory, and User Events | Security Eng | T-3.2 | Verification script confirms all 4 features/APIs disabled; documented in agency config baseline | 1d |
| **T-3.4** | Build curated ingestion pipeline (Cloud Run Job / Dataflow) pushing approved agency policy docs into GCS/BQ and connecting **Agent Search / Vertex AI RAG** | Data Eng | T-3.1, T-3.2 | Pilot corpus indexed; search queries return grounded citations with zero out-of-perimeter calls | 2d |
| **T-3.5** | Build reference read-only **MCP server** on Cloud Run behind **Apigee** querying Cloud SQL / AlloyDB via Private Service Connect with parameterized queries + row-level security | Platform Eng | T-2.3, T-2.5 | MCP tool returns scoped rows for test user; raw SQL injection / cross-tenant query blocked | 2.5d |

---

## Workstream 4 — Custom Agent Runtime & Sandbox Plane (Weeks 4–6)

| ID | Task | Owner | Depends On | Deliverable / Exit Criteria | Est. |
|---|---|---|---|---|---|
| **T-4.1** | Create agency **ADK starter template** with clean L9 seams: pluggable `AuthProvider`, `BaseSessionService`, `BaseMemoryService`, fail-closed Model Armor callback, and OpenTelemetry → Cloud Trace export | Platform Eng | T-2.4, T-2.5 | Template repo passes offline `pytest`; zero hardcoded credentials or endpoints | 2d |
| **T-4.2** | Provision **Cloud Run** internal deployment module (Terraform) for ADK agents (`--no-allow-unauthenticated`, `--ingress=internal-and-cloud-load-balancing`, `--vpc-egress=all-traffic`, CMEK Artifact Registry, Binary Authorization, Secret Manager) | Platform Eng | T-1.4, T-1.5 | Sample ADK agent deploys cleanly via Terraform/CI; unreachable from public internet | 2d |
| **T-4.3** | Provision **AlloyDB / Cloud SQL** (PSC, CMEK) for ADK `DatabaseSessionService` and **BigQuery** table for long-term memory + eval results | Data / Platform Eng | T-1.3, T-1.4 | Multi-turn session survives container restart; encryption and VPC-SC verified | 1.5d |
| **T-4.4** | *(Optional — only if agents execute code)* Provision **GKE Autopilot** cluster with **gVisor** (`gke-sandbox`), Workload Identity, default-deny NetworkPolicies, Binary Auth, and Secure Web Proxy egress | Platform / K8s Eng | T-1.4, T-1.5, T-1.6 | Pod cannot reach `169.254.169.254` or non-allowlisted domains; egress logged in SWP + Flow Logs | 3d |
| **T-4.5** | *(Optional — pairs with T-4.4)* Wrap GKE gVisor sandbox as a narrow **MCP tool** (`execute_python`) behind Apigee | Platform Eng | T-2.3, T-4.4 | ADK agent invokes `execute_python` via MCP; timeout, CPU/mem cap, and egress blocks verified | 2d |
| **T-4.6** | Register custom ADK agent into **Gemini Enterprise** (A2A) and verify **GA Gemini US multi-regional** (or Google-managed partner model) inference | Platform Eng | T-3.2, T-4.2 | Staff member invokes custom ADK agent from Gemini Enterprise UI with end-to-end Cloud Trace | 1.5d |

---

## Workstream 5 — Developer Experience & CI/CD Eval Gates (Weeks 5–6)

| ID | Task | Owner | Depends On | Deliverable / Exit Criteria | Est. |
|---|---|---|---|---|---|
| **T-5.1** | Provision **Cloud Workstations** inside the VPC-SC perimeter (private IP, CMEK disks, Artifact Registry Python/PyPI mirror, no direct internet) for agency developers | Platform Eng | T-1.4, T-1.5 | Dev can clone repo, run `pytest`, and test ADK locally inside Cloud Workstations with zero public egress | 2d |
| **T-5.2** | Build **Cloud Build** CI/CD pipeline: `pytest` (offline) → `shellcheck` / `terraform validate` → **Artifact Analysis** CVE scan → Binary Auth attestation → deploy to `dev` | Platform Eng | T-4.2 | Pipeline blocks PRs on test failure or Critical/High CVEs | 2d |
| **T-5.3** | Implement **ADK `evalset` CI gate** (golden prompts + expected tool-call trajectories + latency/cost assertions) and log results to BigQuery | AI / Platform Eng | T-4.1, T-5.2 | Deliberate prompt regression fails CI on trajectory mismatch; eval dashboard visible in BigQuery | 2d |
| **T-5.4** | Configure production **Observability & Online Monitors** (Cloud Trace, Cloud Monitoring dashboards for latency, token spend, Model Armor block rate, tool error rate, and PagerDuty/email alerts) | SRE / Platform Eng | T-1.6, T-4.6 | Dashboard live; synthetic error triggers alert within SLA | 1.5d |

---

## Workstream 6 — Pilot Delivery, Security Validation & Handoff (Weeks 7–8)

| ID | Task | Owner | Depends On | Deliverable / Exit Criteria | Est. |
|---|---|---|---|---|---|
| **T-6.1** | Deliver **Phase 1 Pilot** (read-only internal policy agent via Gemini Enterprise + Agent Designer) to pilot group (10–20 staff) | Product / AI Eng | T-3.4, T-3.3 | Pilot staff run real queries; feedback + accuracy logged; zero PII leaks | 2d |
| **T-6.2** | Deliver **Phase 2 Pilot** (custom ADK agent on Cloud Run + MCP tool + HITL gate + Model Armor) | AI / Platform Eng | T-2.6, T-3.5, T-4.6, T-5.3 | End-to-end workflow completes with HITL approval, full audit trail, and passing `evalset` | 3d |
| **T-6.3** | Run **Security & Compliance Verification** (prompt-injection red-team against Model Armor, VPC-SC exfiltration test, 3-legged OAuth privilege-escalation test, org-policy drift check) | Security Eng / CISO Rep | T-6.1, T-6.2 | Signed test report; all Critical/High findings remediated | 2.5d |
| **T-6.4** | Write **Operational Runbooks** (incident response for prompt injection/data leak, CMEK key rotation, model version upgrades, cost-spike kill switch, GA migration checklist for Agent Gateway/Identity) | SRE / Platform Eng | T-5.4, T-6.3 | Runbooks reviewed and tabletop-tested with ops team | 1.5d |
| **T-6.5** | Conduct **CISO / Agency Sign-Off & Production Cutover** (`stage` → `prod` via Terraform + CI/CD, no ClickOps) | Platform Lead / CISO | T-6.3, T-6.4 | Written agency approval to operate in prod; `prod` deployed cleanly from Git | 1d |

---

## Effort & Staffing Summary

| Workstream | Tasks | Est. Effort (Person-Days) | Primary Roles |
|---|---|---|---|
| **W0 — Governance & Scope** | 4 | 2.5d | Security Lead, Platform Lead, Product Owner |
| **W1 — Landing Zone (Terraform)** | 6 | 9.5d | Platform Eng, Network Eng, Security Eng |
| **W2 — Safety, Apigee & Identity** | 6 | 11.0d | Security Eng, Platform Eng |
| **W3 — Data, RAG & Gemini Enterprise** | 5 | 8.0d | Data Eng, Platform Eng, Security Eng |
| **W4 — Custom Runtime & Sandbox** | 6 | 12.0d *(7.0d without GKE sandbox)* | Platform Eng, K8s Eng, Data Eng |
| **W5 — DevEx & CI/CD Eval Gates** | 4 | 7.5d | Platform Eng, AI Eng, SRE |
| **W6 — Pilot, Red-Team & Cutover** | 5 | 10.0d | AI Eng, Security Eng, SRE, CISO Rep |
| **Total** | **36** | **~60.5 person-days** *(~55.5d without code sandbox)* | **3–4 engineers over 8 calendar weeks** (parallelized) |

---

## Open Decisions to Finalize Before Kickoff
1. **Data overlay:** Is this strictly GovRAMP/FedRAMP Moderate, or does it also touch **HIPAA**, **CJIS**, or **IRS Pub 1075 (FTI)**?
2. **Code-execution sandbox (T-4.4 / T-4.5):** Do Phase 1–2 agents need to run generated code, or can we defer GKE gVisor to Phase 3 (saves 5 person-days)?
3. **Runtime preference for Phase 2:** Start straight on **Cloud Run** (100% GA, lowest CISO friction) or pilot **single-region Vertex AI Agent Engine** with CMEK?
