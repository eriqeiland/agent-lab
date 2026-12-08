# State-Agency Agentic Platform (FedRAMP Moderate Baseline): Task-Level Project Scope

> **Objective:** Stand up a production, Terraform-managed **Gemini Enterprise Agent Platform** for a state agency using only **GA, FedRAMP High–inherited** GCP services inside an **Assured Workloads** boundary — with validated Phase 1–2 scope simplifications and clean architectural seams (`mcp.internal.*`, Postgres/PSC, ADK `AuthProvider`) to adopt Apigee/GA Agent Gateway, Agent Identity, or GKE gVisor in Phase 3.
>
> **Delivery model:** 7 workstreams, 34 active Phase 1–2 tasks (+2 Phase 3 deferred sandbox tasks), **~64 person-days** (target envelope: ~60–68d), delivered by **1 TPgM + coding agent in Zone 0** and **2 senior engineers in Zone 1** over **8 calendar weeks** (CISO overlay & IdP approvals initiated pre-kickoff; Week 8 reserved for red-team remediation + cutover).

---

## Critical Path

```mermaid
flowchart LR
    W0["W0: Governance &<br/>Data Overlay<br/>(Pre-Kickoff / Wk 1)"] --> W1["W1: Assured Workloads<br/>Landing Zone<br/>(Wk 2–3; VPC-SC Enforce Wk 6)"]
    W1 --> W2["W2: Safety, ALB/IAP &<br/>Identity Plane<br/>(Wk 3–4)"]
    W1 --> W3["W3: Data, RAG &<br/>Gemini Enterprise<br/>(Wk 4–5)"]
    W2 --> W4["W4: ADK Runtime &<br/>Cloud SQL Plane<br/>(Wk 4–6; GKE Ph 3)"]
    W2 --> W5["W5: Cloud Workstations &<br/>CI/CD Eval Gates<br/>(Wk 5–6)"]
    W3 --> W6["W6: Pilot, Red-Team<br/>(SYNTH-01..10) &<br/>Cutover (Wk 7–8)"]
    W4 --> W6
    W5 --> W6
```

---

## Operating Model: 4 Hard Boundaries (Zone 0 vs. Zone 1)

To deliver ~64 person-days in 8 weeks with **1 TPgM + coding agent (Zone 0)** and **2 senior engineers (Zone 1)** without violating FedRAMP Moderate / GovRAMP Moderate security controls, all work enforces **four non-negotiable hard boundaries**:

1. **Zero Agency Data, Identifiers, or Secrets in Zone 0:** No citizen PII/PHI/FTI, agency policy documents, real GCP organization/folder/project IDs, IdP client secrets, service account emails, or production logs ever enter Zone 0 (Antigravity or any public coding agent). Zone 0 works strictly on 100% synthetic fixtures (*State of Cascadia*, `.invalid` domains, `000-00-XXXX` IDs), enforced automatically by CI synthetic-data/secret regex gates.
2. **Zero Direct Infrastructure Mutation from Zone 0:** The TPgM and Zone 0 coding agent never hold agency GCP IAM credentials, never run `terraform apply` or `gcloud` write commands against agency folders/projects, and never access Cloud Workstations or the VPC-SC perimeter. All Zone 0 outputs enter Zone 1 strictly as Pull Requests.
3. **Mandatory Senior Engineer Review & Security Sign-Off in Zone 1:** Every Terraform module, Org Policy YAML, VPC-SC rule, Model Armor/DLP template, `AuthProvider`/WIF/IAP flow, and CI/CD pipeline drafted in Zone 0 must be audited, parameterized with real agency values inside Cloud Workstations, tested, and explicitly signed off by a Zone 1 senior engineer before deployment.
4. **Strict Separation of Duties on Approvals & Production Cutover:** The TPgM/coding agent cannot self-approve PRs, waive CI `pytest`/`adk eval`/Artifact Analysis CVE failures, or authorize `stage` → `prod` cutover. Production promotion, CISO compliance sign-off, and any IAM Deny or HITL policy change require Zone 1 engineering + Agency CISO approval.

---

## Workstream 0 — Governance, Data Classification & Guardrails (Pre-Kickoff / Week 1)

| ID | Task | Owner | Depends On | Deliverable / Exit Criteria | TPgM + Agent (Zone 0) vs. Engineer Sign-Off (Zone 1) | Est. |
|---|---|---|---|---|---|---|
| **T-0.1** | Confirm compliance overlay with State CISO (GovRAMP/StateRAMP Moderate, HIPAA, CJIS, IRS Pub 1075/FTI) and start IdP/WIF approval pre-kickoff | Security Lead / TPgM | — | Signed 1-page compliance matrix naming the Assured Workloads control package + IdP federation ticket opened | **Zone 0:** Draft compliance matrix template & CISO questionnaire. **Zone 1:** Agency CISO + Security Eng sign off on exact overlay & IdP scope. | 1.0d |
| **T-0.2** | Define Two-Zone coding-agent policy (Zone 0 public/synthetic Antigravity vs. Zone 1 Cloud Workstations) and the 4 hard boundaries | Platform Lead / CISO | T-0.1 | Written policy banning agency data/repos from Zone 0; PR promotion checklist | **Zone 0:** Draft Two-Zone policy & PR checklist markdown. **Zone 1:** Platform Lead + CISO ratify policy and enforce repo branch protection. | 0.5d |
| **T-0.3** | Lock project naming, folder hierarchy (`dev`, `stage`, `prod`), and monthly budget thresholds + escalation triggers | Platform Lead / FinOps | T-0.1 | Approved folder/project design + budget alert thresholds (50/90/100%) | **Zone 0:** Draft folder/project naming spec & Terraform `variables.tf` skeleton. **Zone 1:** Platform Lead + FinOps bind real org/billing IDs and approve budgets. | 0.5d |
| **T-0.4** | Select Phase 1 pilot workload (read-only internal policy Q&A with no-PII prompt guardrail) and Phase 2 workload (custom ADK + HITL) | Product Owner / TPgM | T-0.1 | Two scoped use cases with success metrics, no-PII Phase 1 guardrail, and golden test-set owners | **Zone 0:** Draft use-case charters & synthetic `SYNTH-01..10` baseline. **Zone 1:** Agency Product Owner approves scope & assigns real SME golden-set owners. | 1.0d |

---

## Workstream 1 — Landing Zone & Compliance Boundary (Terraform, Weeks 2–3; VPC-SC Enforce Wk 6)

| ID | Task | Owner | Depends On | Deliverable / Exit Criteria | TPgM + Agent (Zone 0) vs. Engineer Sign-Off (Zone 1) | Est. |
|---|---|---|---|---|---|---|
| **T-1.1** | Provision Assured Workloads folder (*Data Boundary for FedRAMP High* or state-required overlay) and `dev`/`stage`/`prod` projects via Terraform | Platform Eng | T-0.3 | Terraform applied cleanly; Assured Workloads compliance monitoring shows 0 violations | **Zone 0:** Author parameterized Terraform modules + `terraform validate` CI. **Zone 1:** Senior Eng binds real org/billing IDs, runs `terraform apply`, verifies 0 AW violations. | 2.0d |
| **T-1.2** | Enforce folder-scoped baseline Org Policies via v2 `gcloud org-policies set-policy <yaml>` (targeting `name: folders/${FOLDER_ID}/policies/<constraint>`): `gcp.resourceLocations` = US only, `iam.disableServiceAccountKeyCreation`, `vertexai.disableGenAIGoogleSearchGrounding`, `constraints/gcp.restrictServiceUsage` denylisting `mapsgrounding.googleapis.com` (+ `services disable`), uniform bucket access | Platform Eng | T-1.1 | Folder-level v2 org policies active; dry-run & live verification confirm non-US deploy, SA key creation, Search grounding, and Maps grounding API enablement are blocked | **Zone 0:** Author v2 YAML policies, `scripts/03_fedramp_baseline_policies.sh` (`DRY_RUN=1`), and `shellcheck` tests. **Zone 1:** Senior Eng reviews YAMLs, executes against `folders/${FOLDER_ID}`, verifies enforcement. | 1.5d |
| **T-1.3** | Provision **two-tier Cloud KMS CMEK** layout in Terraform: `locations/us` multi-region keyring (Gemini Enterprise, `us` GCS/BQ) + single-region keyring (e.g., `us-central1` for Vertex AI, Cloud SQL, Artifact Registry, Secret Manager, future Agent Engine) with 90-day rotation and ≥30-day rotated key version retention | Security Eng | T-1.1 | Both KMS tiers created with 90-day rotation & ≥30d version retention; CryptoKey Encrypter/Decrypter IAM bound to service agents | **Zone 0:** Author two-tier KMS Terraform module + IAM binding templates. **Zone 1:** Senior Eng applies KMS module, verifies key immutability/rotation & service-agent bindings. | 1.5d |
| **T-1.4** | Build Shared VPC, private subnets, **zero internet egress** via Private Google Access (`restricted.googleapis.com` only), and Cloud DNS private zones *(Secure Web Proxy deferred to Phase 3 until an external SaaS tool is approved)* | Network Eng | T-1.1 | Zero external IPs and zero internet egress on workloads; test container reaches Google APIs privately via `restricted.googleapis.com` and fails closed on public domains | **Zone 0:** Author Shared VPC, PGA DNS (`restricted.googleapis.com`), and firewall deny-egress Terraform. **Zone 1:** Senior Eng applies networking, verifies 0-byte external egress test. | 2.0d |
| **T-1.5** | Configure **VPC Service Controls** perimeter covering `aiplatform`, `discoveryengine`, `run`, `bigquery`, `storage`, `secretmanager`, `sqladmin`, `kms`, and `modelarmor` — run in **dry-run mode Weeks 2–5**, then switch to **enforced mode Week 6** *(Cloud SQL VPC-SC is control-plane only; WIF pool config lives outside perimeter)* | Security Eng | T-1.4 | Dry-run audit logs reviewed Weeks 2–5 (0 unexpected denials); perimeter switched to enforced mode in Week 6 before red-team | **Zone 0:** Author VPC-SC Terraform (dry-run & enforce vars) + log-triage queries. **Zone 1:** Senior Eng reviews dry-run logs Wks 2–5 and executes Week-6 enforcement cutover. | 2.5d |
| **T-1.6** | Set up centralized WORM-locked **Cloud Logging** bucket + **BigQuery** audit sink (`locations/us` CMEK), enable **Data Access Audit Logs** across all APIs, VPC Flow Logs, DNS Logs, and Billing Budget Alerts | Platform Eng | T-1.3, T-1.4 | All 4 log streams verified in central log project; WORM lock verified; budget alerts delivered | **Zone 0:** Author logging sink, WORM retention, and budget alert Terraform. **Zone 1:** Senior Eng applies, locks WORM bucket, verifies live audit entries. | 2.0d |

---

## Workstream 2 — Safety, Traffic Governance & Identity Plane (Weeks 3–4)

| ID | Task | Owner | Depends On | Deliverable / Exit Criteria | TPgM + Agent (Zone 0) vs. Engineer Sign-Off (Zone 1) | Est. |
|---|---|---|---|---|---|---|
| **T-2.1** | Configure **Model Armor** templates (prompt injection, jailbreak, harmful content, URL/malware filtering) in target US region + deploy **PSC endpoint** (`modelarmor.<region>.rep.googleapis.com`) co-locating template & caller projects | Security Eng | T-1.1, T-1.4 | Model Armor templates live; PSC endpoint resolves inside VPC-SC (`restricted.googleapis.com`) with valid TLS; injection payload blocked | **Zone 0:** Draft Model Armor template JSON/Terraform + PSC endpoint module + synthetic injection tests. **Zone 1:** Senior Eng deploys PSC endpoint in agency VPC and verifies TLS + block response. | 1.5d |
| **T-2.2** | Configure **Cloud DLP (Sensitive Data Protection)** inspection & de-identification templates for state PII/FTI/HIPAA infoTypes | Security Eng | T-1.1 | DLP templates verified against synthetic SSN (`000-00-XXXX`), MRN, and tax-ID test corpus | **Zone 0:** Draft DLP inspect/de-identify templates + synthetic test fixtures. **Zone 1:** Senior Eng tunes infoTypes for agency overlay and signs off on false-positive/negative rates. | 1.5d |
| **T-2.3** | Stand up **Internal ALB + IAP + Cloud Armor** fronting Cloud Run services behind a stable `mcp.internal.*` internal DNS seam *(replaces Apigee in Phase 1–2; preserves clean swap to Apigee X or GA Agent Gateway in Phase 3)*; block direct `*.run.app` access and enforce `<2 MB` body cap (HTTP `413`) + rate limits | Platform Eng | T-1.4, T-1.5 | Internal ALB + IAP + Cloud Armor live; `mcp.internal.*` resolves privately; direct `*.run.app` blocked; `>2 MB` or over-quota requests rejected with `413`/`429` | **Zone 0:** Author Internal ALB, Cloud Armor WAF/size-limit rules, and `mcp.internal.*` Cloud DNS Terraform. **Zone 1:** Senior Eng binds agency IAP OAuth client/cert, applies LB, verifies `413`/`429` & `*.run.app` block. | 2.0d |
| **T-2.4** | Build fail-closed **Model Armor + Cloud DLP** ADK callback routing over the Model Armor PSC endpoint: enforce `<2 MB` payload cap (HTTP `413`) & token cap *before* Model Armor, set `continueOnError="false"`, and **buffer non-streaming responses** whenever DLP redaction is needed *(document in-process callback vs. out-of-band proxy trade-off for CISO)* | Platform Eng | T-2.1, T-2.2, T-2.3 | Fault-injection test proves 5xx/timeout returns sanitized `503` (zero pass-through); `>2 MB` rejected with `413`; buffered DLP redaction verified | **Zone 0:** Implement ADK callback middleware + offline mock unit tests (`SYNTH-07`) + CISO trade-off memo. **Zone 1:** Senior Eng reviews fail-closed logic, runs live PSC fault-injection test, obtains CISO sign-off. | 2.5d |
| **T-2.5** | Implement IAM identity baseline: per-agent dedicated SAs, folder-level **IAM Deny policies** (`principalSet://`), **WIF pool hosted outside runtime VPC-SC perimeter**, IAP JWT verification (`X-Goog-IAP-JWT-Assertion`) in ADK, explicit **OAuth2 Auth Code + PKCE** (or IdP OBO) in `AuthProvider` (KMS-encrypted short-TTL token keyed by WIF `sub`), and **fresh runtime-SA OIDC ID token** in `X-Serverless-Authorization` for Cloud Run → Cloud Run MCP calls (stripping inbound header) | Security Eng | T-1.1, T-2.3 | Agent A cannot read Agent B's data; 3LO token scopes MCP access to signed-in user; Cloud Run → Cloud Run MCP call succeeds with fresh `X-Serverless-Authorization` without header collision | **Zone 0:** Implement `AuthProvider` PKCE/OIDC token-minting code, IAM Deny JSON (`principalSet://`), and unit tests. **Zone 1:** Senior Eng configures agency IdP/WIF pool outside perimeter, binds KMS key, validates end-to-end 3LO delegation. | 3.0d |
| **T-2.6** | Design reusable **HITL approval gate** pattern (Cloud Workflows wait-for-callback + CMEK audit record) for any write, benefit, or financial tool call, enforcing cumulative threshold-splitting checks, separation of duties (`approver != requester`), and single-use callback tokens (`409`/`410` on replay) | Platform Eng | T-2.5 | Working demo: tool pauses for human approval, blocks split-threshold bypass, self-approval, and callback replay; logs approver ID + timestamp | **Zone 0:** Author Cloud Workflows YAML, ADK tool wrapper, and `SYNTH-10` unit tests. **Zone 1:** Senior Eng deploys workflow, binds approver IAM group, verifies SoD & replay protection. | 2.5d |

---

## Workstream 3 — Curated Data, Grounding & Gemini Enterprise (Weeks 4–5)

| ID | Task | Owner | Depends On | Deliverable / Exit Criteria | TPgM + Agent (Zone 0) vs. Engineer Sign-Off (Zone 1) | Est. |
|---|---|---|---|---|---|---|
| **T-3.1** | Provision CMEK-encrypted **Cloud Storage** buckets and **BigQuery** datasets (`locations/us` CMEK) inside the Assured Workloads folder with partition TTL retention | Data Eng | T-1.3, T-1.5 | Buckets/datasets live inside VPC-SC; CMEK verified; retention TTL configured | **Zone 0:** Author GCS/BQ Terraform modules with CMEK & TTL policies. **Zone 1:** Senior Eng applies modules and verifies CMEK + IAM least privilege. | 1.5d |
| **T-3.2** | Deploy **Gemini Enterprise** app in **US multi-region** with `locations/us` CMEK and **Agent Designer** enabled | Platform Eng | T-1.3, T-1.5 | App created in `us` multi-region; console/API confirms `locations/us` CMEK active | **Zone 0:** Author Terraform/API deployment scripts & config baseline doc. **Zone 1:** Senior Eng provisions app in agency project and verifies CMEK status. | 1.5d |
| **T-3.3** | Programmatically disable out-of-scope Gemini Enterprise features (`discoveryengine.googleapis.com` `engines.patch` + IAM revocation): `mapsgrounding.googleapis.com`, **NotebookLM** (`roles/discoveryengine.notebookLm*`), **Personalization/Memory**, **User Events**, **Prompt Gallery**, **Private/Cloud Knowledge Graph**, **Imagen & Veo**, and **durable caching** (ZDR); document Phase 1 no-PII prompt guardrail & risk acceptance for any non-disableable surfaces | Security Eng | T-3.2 | Verification script confirms all 8 feature/API groups disabled; Phase 1 no-PII acceptable-use guardrail signed | **Zone 0:** Author `engines.patch` disable/verify scripts + Phase 1 guardrail & risk-acceptance template. **Zone 1:** Senior Eng executes against agency app, archives verification output for CISO. | 1.5d |
| **T-3.4** | Build curated ingestion pipeline (Cloud Run Job) pushing approved agency policy docs into GCS/BQ and connecting **Agent Search / Vertex AI RAG** | Data Eng | T-3.1, T-3.2 | Pilot corpus indexed; search queries return grounded citations with zero out-of-perimeter calls | **Zone 0:** Build Cloud Run Job ingestion code tested against synthetic Cascadia policy docs. **Zone 1:** Senior Eng runs pipeline on real approved agency policy corpus inside Zone 1. | 2.5d |
| **T-3.5** | Build reference read-only **MCP server** on Cloud Run behind Internal ALB (`mcp.internal.*`) querying **Cloud SQL PostgreSQL** via Private Service Connect with IAM DB auth, parameterized queries, and row-level security (RLS) | Platform Eng | T-2.3, T-2.5, T-4.3 | MCP tool returns user-scoped rows via 3LO + RLS; SQL injection & cross-district query (`SYNTH-06`) blocked | **Zone 0:** Implement MCP server, parameterized SQL, RLS migration SQL, and offline `pytest` suite. **Zone 1:** Senior Eng deploys behind `mcp.internal.*`, binds Cloud SQL PSC + IAM auth, verifies RLS. | 2.5d |

---

## Workstream 4 — Custom Agent Runtime Plane (Weeks 4–6; Code Sandbox Deferred to Phase 3)

| ID | Task | Owner | Depends On | Deliverable / Exit Criteria | TPgM + Agent (Zone 0) vs. Engineer Sign-Off (Zone 1) | Est. |
|---|---|---|---|---|---|---|
| **T-4.1** | Create agency **ADK starter template** with clean L9 seams: pluggable `AuthProvider`, `BaseSessionService`, `BaseMemoryService`, fail-closed Model Armor/DLP callback, `mcp.internal.*` client, and OpenTelemetry → Cloud Trace export | Platform Eng | T-2.4, T-2.5 | Template repo passes offline `pytest`; zero hardcoded credentials or endpoints | **Zone 0:** Build ADK starter template, OTel wiring, and offline unit tests. **Zone 1:** Senior Eng reviews security seams, promotes template to agency Git repo. | 2.5d |
| **T-4.2** | Provision **Cloud Run** internal deployment module (Terraform) for ADK agents (`--no-allow-unauthenticated`, `--ingress=internal-and-cloud-load-balancing`, `--vpc-egress=all-traffic`, direct `*.run.app` blocked, single-region CMEK Artifact Registry, immutable image digests, Secret Manager) *(Binary Authorization deferred to Phase 3)* | Platform Eng | T-1.4, T-1.5 | Sample ADK agent deploys cleanly via Terraform/CI; unreachable from public internet or direct `*.run.app` | **Zone 0:** Author Cloud Run + Artifact Registry + Secret Manager Terraform module. **Zone 1:** Senior Eng applies module, verifies internal-only ingress & Secret Manager IAM. | 2.0d |
| **T-4.3** | Provision **Cloud SQL for PostgreSQL** *(replacing AlloyDB in Phase 1–2)* with **PSC-only (`--no-assign-ip`)**, **IAM database auth**, **TLS `ENCRYPTED_ONLY`**, and single-region CMEK for ADK `DatabaseSessionService` + RLS, plus **BigQuery** (`locations/us` CMEK) for long-term memory & eval results | Data / Platform Eng | T-1.3, T-1.4 | Multi-turn session survives container restart; PSC-only, IAM DB auth, `ENCRYPTED_ONLY`, and CMEK verified | **Zone 0:** Author Cloud SQL Postgres + PSC + BQ Terraform and schema migrations. **Zone 1:** Senior Eng applies Terraform, verifies no public IP, IAM DB auth, and TLS enforcement. | 1.5d |
| **T-4.4** | *(HARD-DEFERRED TO PHASE 3)* Provision **GKE Autopilot** cluster with **gVisor** (`gke-sandbox`), Workload Identity, default-deny NetworkPolicies, Binary Auth, and Secure Web Proxy egress | Platform / K8s Eng | Phase 3 | Deferred — neither Phase 1 nor Phase 2 requires arbitrary code execution | **Zone 0:** Architecture seam documented in ADR-003. **Zone 1:** Phase 3 backlog (est. 3.0d). | 0d *(Ph 3: 3d)* |
| **T-4.5** | *(HARD-DEFERRED TO PHASE 3)* Wrap GKE gVisor sandbox as a narrow **MCP tool** (`execute_python`) behind `mcp.internal.*` / Apigee | Platform Eng | T-4.4 | Deferred — pairs with T-4.4 in Phase 3 | **Zone 0:** MCP tool contract stubbed for Phase 3. **Zone 1:** Phase 3 backlog (est. 2.0d). | 0d *(Ph 3: 2d)* |
| **T-4.6** | Register custom ADK agent into **Gemini Enterprise** (A2A) and verify **GA Gemini US multi-regional** (or Google-managed partner model) inference | Platform Eng | T-3.2, T-4.2 | Staff member invokes custom ADK agent from Gemini Enterprise UI with end-to-end Cloud Trace | **Zone 0:** Draft A2A agent card & registration script. **Zone 1:** Senior Eng registers agent in agency Gemini Enterprise and validates end-to-end trace. | 2.0d |

---

## Workstream 5 — Developer Experience & CI/CD Eval Gates (Weeks 5–6)

| ID | Task | Owner | Depends On | Deliverable / Exit Criteria | TPgM + Agent (Zone 0) vs. Engineer Sign-Off (Zone 1) | Est. |
|---|---|---|---|---|---|---|
| **T-5.1** | Provision **Cloud Workstations** inside the VPC-SC perimeter (private IP, single-region CMEK disks, zero internet egress) using **pre-baked developer container images** in Artifact Registry *(private PyPI mirror deferred to Phase 3)* | Platform Eng | T-1.4, T-1.5 | Dev clones agency repo, runs `pytest`, and tests ADK locally inside Cloud Workstations with zero public egress | **Zone 0:** Author Cloud Workstations Terraform & pre-baked Dockerfile (pinned deps). **Zone 1:** Senior Eng builds/scans image in Artifact Registry, deploys workstation config, verifies offline dev loop. | 1.5d |
| **T-5.2** | Build **Cloud Build** CI/CD pipeline: Zone-0 synthetic-data/secret regex guard → `pytest` (offline) → `shellcheck` / `terraform validate` → **Artifact Analysis** CVE scan → deploy immutable image digest to `dev` *(Binary Auth attestation deferred to Phase 3)* | Platform Eng | T-4.2 | Pipeline blocks PRs on PII/secret pattern match, test failure, or Critical/High CVEs | **Zone 0:** Author `cloudbuild.yaml`, synthetic-data guard script, and CI workflow templates. **Zone 1:** Senior Eng wires agency Cloud Build triggers, SA permissions, and branch protection. | 2.0d |
| **T-5.3** | Implement **ADK `evalset` CI gate** (golden prompts + expected tool-call trajectories + latency/cost assertions) and log results to BigQuery | AI / Platform Eng | T-4.1, T-5.2 | Deliberate prompt mutation dropping HITL fails CI (`SYNTH-09`: `tool_trajectory_avg_score < 1.0`); eval dashboard live in BigQuery | **Zone 0:** Author `evalset` harness, synthetic golden trajectories, and BQ schema. **Zone 1:** Senior Eng integrates SME-approved agency golden prompts and enforces CI gate. | 2.5d |
| **T-5.4** | Configure production **Observability & Online Monitors** (Cloud Trace, Cloud Monitoring dashboards for latency, token spend, Model Armor block rate, HTTP `413`/`503` fail-closed counts, tool error rate, and PagerDuty/email alerts) | SRE / Platform Eng | T-1.6, T-4.6 | Dashboard live; synthetic error triggers alert within SLA | **Zone 0:** Author Cloud Monitoring dashboard JSON & alert policy Terraform. **Zone 1:** Senior Eng binds agency notification channels and runs alert drill. | 1.5d |

---

## Workstream 6 — Pilot Delivery, Security Validation & Handoff (Weeks 7–8)

| ID | Task | Owner | Depends On | Deliverable / Exit Criteria | TPgM + Agent (Zone 0) vs. Engineer Sign-Off (Zone 1) | Est. |
|---|---|---|---|---|---|---|
| **T-6.1** | Deliver **Phase 1 Pilot** (read-only internal policy agent via Gemini Enterprise + Agent Designer) to pilot group (10–20 staff) under the no-PII prompt guardrail | Product / AI Eng | T-3.3, T-3.4 | Pilot staff run real queries; feedback + accuracy logged; zero PII leaks | **Zone 0:** Prepare pilot feedback forms, user training one-pager, and KPI tracker. **Zone 1:** Senior Eng + Product Owner onboard pilot staff and monitor live logs. | 2.0d |
| **T-6.2** | Deliver **Phase 2 Pilot** (custom ADK agent on Cloud Run + `mcp.internal.*` Cloud SQL RLS tool + HITL gate + Model Armor PSC callback) | AI / Platform Eng | T-2.6, T-3.5, T-4.6, T-5.3 | End-to-end workflow completes with HITL approval, full WORM audit trail, and passing `evalset` | **Zone 0:** Draft pilot acceptance checklist & synthetic end-to-end walkthrough scripts. **Zone 1:** Senior Eng runs pilot in `stage`, triages defects, signs off readiness. | 3.0d |
| **T-6.3** | Run **Security & Compliance Verification** executing **`SYNTH-01..10`** (`docs/synthetic-test-pack.md`): indirect prompt injection (`SYNTH-05`), 3LO confused-deputy (`SYNTH-06`), Model Armor/DLP fail-closed + `>2 MB` HTTP `413` cap + buffered DLP redaction (`SYNTH-07`), VPC-SC exfiltration & Search grounding bypass (`SYNTH-08`), ADK `evalset` drift (`SYNTH-09`), HITL threshold splitting/SoD/replay (`SYNTH-10`), and org-policy drift check — with **Week 8 reserved for remediation** | Security Eng / CISO Rep | T-1.5 (enforced Wk 6), T-6.1, T-6.2 | Signed verification report covering `SYNTH-01..10`; all Critical/High findings remediated in Week 8 | **Zone 0:** Maintain `SYNTH-01..10` test pack, automated harness, and report template. **Zone 1:** Security Eng + CISO Rep execute live red-team in `stage`, remediate findings, and sign report. | 3.5d |
| **T-6.4** | Write **Operational Runbooks** (incident response for prompt injection/data leak, two-tier CMEK key rotation, Model Armor PSC failover, model version upgrades, cost-spike kill switch, Phase 3 GA migration checklist for Apigee/Agent Gateway, Agent Identity, SWP & GKE gVisor) | SRE / Platform Eng | T-5.4, T-6.3 | Runbooks reviewed and tabletop-tested with agency ops team | **Zone 0:** Draft full runbook set & tabletop exercise scripts. **Zone 1:** Senior Eng + Ops tabletop-test runbooks against `stage` and approve. | 1.5d |
| **T-6.5** | Conduct **CISO / Agency Sign-Off & Production Cutover** (`stage` → `prod` via Terraform + CI/CD, zero ClickOps) | Platform Lead / CISO | T-6.3, T-6.4 | Written agency approval to operate in `prod`; `prod` deployed cleanly from Git | **Zone 0:** Assemble ATO/sign-off evidence packet & cutover checklist. **Zone 1:** Platform Lead + CISO approve and execute `stage` → `prod` cutover. | 1.5d |

---

## Effort & Staffing Summary (Phase 1–2 Validated Scope)

| Workstream | Phase 1–2 Tasks | Est. Effort (Person-Days) | Primary Roles (Zone 0 + Zone 1) |
|---|---|---|---|
| **W0 — Governance & Scope** | 4 | 3.0d | TPgM + Coding Agent (Z0); Security Lead, Platform Lead, Product Owner (Z1) |
| **W1 — Landing Zone (Terraform)** | 6 | 11.5d | TPgM + Coding Agent (Z0); Senior Platform/Network/Security Eng (Z1) |
| **W2 — Safety, ALB/IAP & Identity** | 6 | 13.0d | TPgM + Coding Agent (Z0); Senior Security/Platform Eng (Z1) |
| **W3 — Data, RAG & Gemini Enterprise** | 5 | 9.5d | TPgM + Coding Agent (Z0); Senior Data/Platform/Security Eng (Z1) |
| **W4 — Custom Runtime & Cloud SQL** | 4 *(+2 deferred)* | 8.0d *(+5.0d Ph 3)* | TPgM + Coding Agent (Z0); Senior Platform/Data Eng (Z1) |
| **W5 — DevEx & CI/CD Eval Gates** | 4 | 7.5d | TPgM + Coding Agent (Z0); Senior Platform/AI Eng (Z1) |
| **W6 — Pilot, Red-Team & Cutover** | 5 | 11.5d | TPgM + Coding Agent (Z0); Senior Eng, CISO Rep, Ops (Z1) |
| **Total (Phase 1–2)** | **34 active** *(36 total)* | **64.0 person-days** *(envelope: ~60–68d)* | **1 TPgM + coding agent (Zone 0) + 2 senior engineers (Zone 1) over 8 calendar weeks** |

---

## Open Decisions to Finalize Before Kickoff (Pre-Kickoff Gate)
1. **Data overlay (T-0.1):** Is this strictly GovRAMP/FedRAMP Moderate, or does it also touch **HIPAA**, **CJIS**, or **IRS Pub 1075 (FTI)**? *(Must be locked before Week 1 Terraform apply.)*
2. **In-process Model Armor trade-off (T-2.4):** Confirm CISO acceptance of running fail-closed Model Armor inside the ADK callback (fronted by Internal ALB + IAP + Cloud Armor + `mcp.internal.*` seam) for Phase 1–2, deferring Apigee X / GA Agent Gateway and Binary Authorization to Phase 3.
3. **Phase 1 no-PII guardrail (T-3.3):** Confirm acceptable-use banner/training prohibiting staff from pasting citizen PII into Phase 1 read-only policy Q&A prompts.
4. **Runtime preference for Phase 2 (T-4.2):** Confirm **Cloud Run** (100% GA, lowest CISO friction) for Phase 2, keeping single-region **Vertex AI Agent Engine** and **GKE Autopilot + gVisor** (T-4.4/4.5) in Phase 3.
