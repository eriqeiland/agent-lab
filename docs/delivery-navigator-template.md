# Agentic Platform Program Delivery Navigator (Assumptions-First Template)

> **Purpose:** A reusable, phase-gated delivery playbook (in the style of Delivery Navigator) for TPgMs and platform teams deploying **enterprise / state-agency Agentic AI Platforms** on Google Cloud.
>
> **Core principle:** Programs fail when unvalidated assumptions survive into build. Every gate in this navigator is **assumption-driven** — an assumption must be **tested and closed** (in Zone 0 synthetic or Zone 1 live dry-run) before the next phase opens.
>
> **Worked example pre-loaded:** State-agency Gemini Enterprise Agent Platform (FedRAMP Moderate / GovRAMP Moderate baseline, no federal ATO, 1 TPgM + coding agent + 2 senior engineers, 8 weeks). Replace bracketed `[...]` fields for new engagements.

---

## 1. Stage-Gate Delivery Map

```mermaid
flowchart LR
    G0["Gate 0: Pre-Kickoff<br/>Assumptions & Overlay Lock<br/>(Pre-Wk 1)"] --> G1["Gate 1: Foundation<br/>Boundary & Dry-Run Verified<br/>(Wk 2–3)"]
    G1 --> G2["Gate 2: Phase 1 Live<br/>Read-Only Policy Pilot<br/>(Wk 4–5)"]
    G2 --> G3["Gate 3: Phase 2 Ready<br/>Custom ADK, Evals & Red-Team<br/>(Wk 6–7)"]
    G3 --> G4["Gate 4: Production Cutover<br/>CISO Sign-Off & Ops Handoff<br/>(Wk 8)"]
```

| Gate | Target Timing | Go / No-Go Decision Owner | Hard Rule |
|---|---|---|---|
| **Gate 0** | Before Week 1 | CISO / Sponsor + TPgM | **No Terraform or cloud spend** until compliance overlay & IdP lead times are locked |
| **Gate 1** | End of Week 3 | Platform Lead + Security Lead | **No agency data ingested** until Assured Workloads, two-tier CMEK, and VPC-SC dry-run are clean |
| **Gate 2** | End of Week 5 | Product Owner + Security Lead | **No Phase 1 users** until out-of-scope Gemini Enterprise features are disabled & verified |
| **Gate 3** | End of Week 7 | Security Lead + AI/Platform Lead | **No prod cutover** until VPC-SC is enforced, `SYNTH-01..10` pass, and all Crit/High findings are closed |
| **Gate 4** | End of Week 8 | CISO / Sponsor + SRE | **No ClickOps** — prod deploys strictly via Git + Cloud Build CI/CD with runbooks tested |

---

## 2. Master Assumptions Register (The Spine of the Program)

Every assumption starts `Unvalidated`. Move to `Validated`, `Revised` (update ADR/WBS), or `Blocked` (escalate) before its target gate.

| ID | Category | Assumption Statement | Risk if Wrong | Validation Method (Zone 0 / Zone 1) | Target Gate | Owner | Status |
|---|---|---|---|---|---|---|---|
| **A-01** | Governance | `[State agency]` has **no federal ATO**; State CISO is risk-acceptance authority under FedRAMP/GovRAMP Moderate (no HIPAA/CJIS/FTI overlay unless stated). | Wrong Assured Workloads package; 2–4 wk rework. | Written 1-page overlay sign-off from CISO (`T-0.1`). | Gate 0 | TPgM / CISO | `Unvalidated` |
| **A-02** | Governance | Agency IdP team (`[Entra/Okta]`) can provision Workforce Identity Federation + OAuth app within 2 weeks. | Blocks 3-legged OAuth (`T-2.5`) and Phase 2 pilot. | Ticket opened & SLA confirmed pre-kickoff. | Gate 0 | TPgM / Sec Eng | `Unvalidated` |
| **A-03** | Service Scope | All Phase 1–2 production services are **GA, FedRAMP High–inherited**; Preview services (Agent Gateway, Agent Identity, GKE gVisor) are deferred behind clean seams. | CISO blocks prod cutover on Pre-GA terms. | Cross-check live GCP FedRAMP scope table + ADR-003. | Gate 0 | Platform Lead | `Validated` *(ADR-003)* |
| **A-04** | Compliance | Assured Workloads **does NOT auto-block** all unauthorized Gemini Enterprise features (Search/Maps grounding, NotebookLM, Prompt Gallery, Knowledge Graph, Imagen/Veo, Personalization, durable caching). | Silent compliance drift in prod. | Automated folder-level v2 `gcloud org-policies set-policy` + `engines.patch` verification script (`T-1.2`, `T-3.3`). | Gate 1–2 | Sec Eng | `Validated` *(Script fixed)* |
| **A-05** | Encryption | **Two-tier CMEK** is required (`locations/us` KMS for Gemini Enterprise/GCS/BQ; single-region KMS for Vertex AI, Cloud SQL, Cloud Run/AR, future Agent Engine). | Resource creation failures; CMEK is immutable on RAG/Sandboxes. | Terraform plan/apply in `dev` verifying both keyrings + ≥30d key version retention (`T-1.3`). | Gate 1 | Sec Eng | `Validated` *(ADR-003)* |
| **A-06** | Networking | **Zero internet egress** (`restricted.googleapis.com` only) satisfies Phase 1–2; Model Armor regional endpoints require a **PSC endpoint** (`modelarmor.<region>.rep.googleapis.com`) to avoid VPC-SC TLS errors. | Fail-closed outage under VPC-SC; unexpected SaaS egress need. | Live dry-run call from Cloud Run to Model Armor over PSC inside VPC-SC (`T-1.4`, `T-2.1`). | Gate 1–2 | Platform Eng | `Validated` *(ADR-003)* |
| **A-07** | Auth / Identity | IAP + WIF strips `Authorization`; Cloud Run checks `X-Serverless-Authorization` first and strips its signature. Explicit OAuth2 Auth Code + PKCE in `AuthProvider` + fresh SA OIDC ID token in `X-Serverless-Authorization` is required for Cloud Run → MCP. | 401/403 failures or confused-deputy privilege escalation. | Integration test `SYNTH-06` (cross-tenant denial + dual-principal audit log) (`T-2.5`, `T-3.5`). | Gate 2–3 | Sec Eng | `Validated` *(ADR-003)* |
| **A-08** | Safety | Model Armor **silently skips >4 MB** payloads and **SSE streaming breaks DLP redaction**; ALB/Cloud Armor + ADK callback must enforce `<1–2 MB` HTTP `413` caps, `continueOnError="false"`, and buffered responses for DLP redaction. | Fail-open bypass on large files or unredacted PII in stream. | Fault-injection & oversized payload test `SYNTH-07` (`T-2.4`, `T-6.3`). | Gate 3 | Platform / Sec Eng | `Validated` *(ADR-003)* |
| **A-09** | Architecture | Phase 1–2 fit **8 weeks (~64 person-days)** with **1 TPgM + coding agent (Zone 0) + 2 senior engineers (Zone 1)** *only if* Apigee, AlloyDB, SWP, GKE gVisor, Binary Auth, and private PyPI mirror are simplified/deferred. | Schedule slips to 10–12+ weeks and stalls on Week 3 VPC-SC. | Swarm/peer WBS review + weekly burn vs. 64d baseline. | Gate 0 | TPgM | `Validated` *(Swarm)* |
| **A-10** | DevEx / Data | **Zone 0 (Antigravity)** holds strictly synthetic data (`State of Cascadia`, `.invalid`, `000-00-XXXX`) and zero agency credentials; **Zone 1 (Cloud Workstations / GCP)** holds agency repos and live applies. | Citizen PII/secret leak into non-FedRAMP coding agent. | CI Zone-0 regex/secret guard (`ci.yml`) + signed Two-Zone policy (`T-0.2`). | Gate 0–4 | TPgM / Sec Eng | `Validated` *(CI active)* |

---

## 3. Phase-by-Phase Delivery Navigator

### Gate 0 — Pre-Kickoff & Assumptions Lock (Pre-Week 1)
- **Assumptions to close:** `A-01`, `A-02`, `A-03`, `A-09`, `A-10`
- **TPgM + Coding Agent (Zone 0):** Draft compliance overlay matrix, Two-Zone policy, folder/budget design, pilot use-case briefs (`T-0.1`–`T-0.4`), and open IdP/CISO intake tickets.
- **Engineer / CISO Sign-Off (Zone 1):** CISO signs overlay + Phase 1–2 simplification trade-offs (in-process Model Armor callback, no-PII Phase 1 prompt policy); FinOps approves monthly budget thresholds.
- **Exit Criteria (Go / No-Go):** Signed `T-0.1` overlay, IdP ticket with confirmed SLA, budget caps set, pilot owners named.
- **Escalation Trigger:** CISO overlay or IdP SLA slips >5 business days → **hold Week 1 kickoff** (do not burn engineering hours guessing the boundary).

### Gate 1 — Foundation & Compliance Boundary (Weeks 2–3)
- **Assumptions to close:** `A-04`, `A-05`, `A-06`
- **TPgM + Coding Agent (Zone 0):** Author Terraform modules for Assured Workloads, folder-scoped v2 Org Policies (`name: folders/${FOLDER_ID}/policies/...`), two-tier KMS, Cloud Logging WORM sink, budget alerts, and `shellcheck`/`terraform validate` CI checks.
- **Engineer / CISO Sign-Off (Zone 1):** Review & apply Terraform (`DRY_RUN=0`), wire Shared VPC + Private Google Access + Model Armor PSC endpoint, enable VPC-SC in **dry-run mode** (kept dry-run through Week 5 so buildout isn't blocked).
- **Exit Criteria (Go / No-Go):** Assured Workloads shows 0 violations; both KMS keyrings active; org policies block non-US deploy, SA keys, and Search grounding; central audit logs & budget alerts firing.
- **Escalation Trigger:** VPC-SC dry-run shows unexplained denials >3 days → Security Eng freezes new API additions until resolved.

### Gate 2 — Safety, Identity & Phase 1 Pilot Live (Weeks 4–5)
- **Assumptions to close:** `A-04` (runtime disables), `A-06` (Model Armor PSC), `A-07` (auth design)
- **TPgM + Coding Agent (Zone 0):** Build T-3.3 disablement script (NotebookLM, Prompt Gallery, Knowledge Graph, Imagen/Veo, Personalization, User Events, durable caching), synthetic Cascadia policy corpus, BigQuery TTL schemas, Model Armor/DLP templates, and Phase 1 pilot guide.
- **Engineer / CISO Sign-Off (Zone 1):** Deploy Gemini Enterprise (`us` multi-region, CMEK), run T-3.3 verification, connect curated GCS/BQ corpus, launch Phase 1 read-only pilot (10–20 staff), and complete WIF/IdP 3-legged OAuth PoC.
- **Exit Criteria (Go / No-Go):** All T-3.3 unauthorized features verified `OFF`; Phase 1 pilot returns grounded citations with zero out-of-perimeter calls; `SYNTH-01` passes.
- **Escalation Trigger:** Any staff member pastes real PII into Phase 1 → pause pilot, reinforce acceptable-use banner, accelerate DLP ingress check.

### Gate 3 — Phase 2 Custom ADK, Evals & Security Validation (Weeks 6–7)
- **Assumptions to close:** `A-07`, `A-08`, `A-10`
- **TPgM + Coding Agent (Zone 0):** Build ADK starter template (`AuthProvider` / `BaseSessionService` seams, fail-closed Model Armor/DLP callback, OpenTelemetry → Cloud Trace), Cloud Run + Cloud SQL Terraform modules, Cloud Workflows HITL scaffold, Cloud Build CI YAML, and `SYNTH-01..10` golden `evalset` JSONs.
- **Engineer / CISO Sign-Off (Zone 1):** Deploy internal Cloud Run ADK + MCP server behind ALB+IAP+Cloud Armor (`mcp.internal.*` seam), wire Cloud SQL PSC/IAM/TLS/RLS, **switch VPC-SC from dry-run to enforced (Week 6)**, wire Cloud Workstations, and execute live red-team (`SYNTH-05..10`, `T-6.3`).
- **Exit Criteria (Go / No-Go):** VPC-SC enforced with 0 unexpected denials; `adk eval` trajectory gate active in CI; all 10 synthetic tests (`SYNTH-01..10`, including `>2 MB` HTTP 413, buffered DLP, and HITL split/replay/SoD) pass; 0 open Critical/High red-team findings.
- **Escalation Trigger:** Any Critical/High red-team finding or `evalset` score `< 1.0` → **hard No-Go** for Gate 4; use Week 8 remediation buffer.

### Gate 4 — Production Cutover & Ops Handoff (Week 8)
- **Assumptions to close:** Operational readiness & GA migration path
- **TPgM + Coding Agent (Zone 0):** Draft operational runbooks (prompt-injection IR, CMEK rotation, model upgrades, cost-spike kill switch, GA migration checklist for Agent Gateway/Identity) and assemble the CISO evidence pack.
- **Engineer / CISO Sign-Off (Zone 1):** Tabletop-test runbooks with SRE, obtain written CISO sign-off, promote `stage` → `prod` strictly via Terraform + Cloud Build CI/CD (zero ClickOps), and verify Cloud Monitoring dashboards/alerts.
- **Exit Criteria (Go / No-Go):** Signed CISO approval, `prod` deployed cleanly from Git, alerts verified, Phase 3 backlog (Apigee/GA Agent Gateway, GA Agent Identity, GKE gVisor) triaged.

---

## 4. Two-Zone Operating Model & RACI

| Activity | TPgM + Coding Agent (Zone 0) | Platform / Network Eng (Zone 1) | Security Eng (Zone 1) | CISO / Sponsor |
|---|---|---|---|---|
| Assumptions Register, WBS, ADRs, CISO pack | **R / A** | C | C | I |
| Terraform modules, ADK code, `evalset`, runbooks (PRs) | **R** | **A** *(review/merge)* | C | I |
| Shared VPC, PSC, Cloud Run/SQL deploy, VPC-SC | I | **R / A** | C | I |
| Org Policies, KMS, Model Armor/DLP, OAuth/RLS, Red-team | C *(synthetic)* | C | **R / A** | I |
| `DRY_RUN=0` Prod Apply & Cutover | I | **R** | C | **A** *(sign-off)* |

**4 Hard Boundaries:**
1. **Zero agency data or prod credentials in Zone 0** (enforced by CI synthetic-data guard).
2. **Engineers own live networking & VPC-SC** (Shared VPC, PSC endpoints, dry-run audit tuning).
3. **Security owns auth boundaries & red-teaming** (3-legged OAuth, `X-Serverless-Authorization`, IAM Deny, `SYNTH-05..10`).
4. **Separation of duties on apply** (TPgM + agent opens PRs; Engineer/SRE merges and runs `DRY_RUN=0`).

---

## 5. Governance Cadence & RAID Template

- **Scope Freeze:** No Phase 3 items (Apigee, GKE gVisor, external SaaS/SWP, new use cases) enter Phases 1–2 until Gate 4 closes.
- **Weekly Batch (1 fixed block/week):** Review Assumptions Register changes, merge reviewed PRs, check budget burn vs. thresholds, triage blockers.
- **Monthly Reset:** Re-check live GCP FedRAMP scope & Preview→GA promotions (Agent Gateway, Agent Identity, Agent Engine) to decide when to flip migration seams.

| RAID Type | ID | Description | Impact | Mitigation / Owner | Status |
|---|---|---|---|---|---|
| **Risk** | R-01 | CISO or IdP calendar delay stalls Gate 0/2 | High | Start intake pre-kickoff; hold Wk 1 if T-0.1 unsigned (TPgM) | Open |
| **Risk** | R-02 | Model Armor quota exhaustion (1,200 QPM default) causes fail-closed DoS | Med | Pre-request quota increase; alert at 60%/80% (Platform Eng) | Open |
| **Dependency** | D-01 | Agency IdP team configures WIF pool + OAuth client | High | Open ticket at Gate 0; test in `dev` by Week 4 (Sec Eng) | Open |
| **Issue** | I-01 | `[Track live blockers here]` | — | — | — |

---

## 6. Built-In Swarm Gate-Check Protocol

Before any Gate (0–4), run `/swarm validate Gate <N> assumptions` with 3 read-only specialists + 1 verifier:
1. **`sec-auditor`:** Verify compliance assumptions (`A-04..A-08`), scripts, and IAM/VPC-SC/CMEK configs against live GCP docs.
2. **`platform-arch`:** Check effort burn, critical-path bottlenecks, and over-engineering against the gate exit criteria.
3. **`redteam-eval`:** Confirm Zone-0 synthetic hygiene (0 real PII/keys) and verify adversarial test coverage (`SYNTH-01..10`).
4. **`verifier`:** Empirically verify CLI/test claims, reconcile tensions between reviewers, and issue the Gate **Go / Conditional-Go / No-Go** verdict.
