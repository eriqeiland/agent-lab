# ADR-003: State-agency Gemini Agent Platform architecture (FedRAMP Moderate baseline)

- **Date:** 2026-12-08
- **Status:** Accepted (Updated after Swarm Architecture & Security Validation)
- **PAA exam section:** Section 5 — Securing and governing agentic workflows (~15%) & Section 4 — Deploying (~22%)

## Context
A US state agency operating under a FedRAMP Moderate / GovRAMP Moderate security
baseline (no federal ATO) wants to deploy low-code and custom agentic workloads on
Google Cloud's Gemini Enterprise Agent Platform within an 8-week Phase 1–2 delivery
window. While core services inherit Google Cloud's FedRAMP High P-ATO inside Assured
Workloads, several agentic capabilities are either excluded (Antigravity, AlphaEvolve,
Google Search/Maps grounding, vendor-managed partner models) or still in Preview /
conditional (Agent Gateway modes, Agent Identity on runtime, Agent Engine multi-region
CMEK & sandbox audit logging).

An independent architecture and security validation identified four High-severity
integration constraints (Model Armor VPC-SC regional TLS, Model Armor `>4 MB`
silent-skip & streaming DLP redaction gap, IAP+WIF `Authorization` stripping & Cloud
Run `X-Serverless-Authorization` collision, and two-tier CMEK key-location mismatch)
plus scope simplifications required to hit an 8-week schedule without weakening core
FedRAMP Moderate controls.

## Decision
Deploy exclusively on **GA, FedRAMP High–inherited** GCP services inside an **Assured
Workloads** folder (*Data Boundary for FedRAMP High*, or the state-required CJIS/HIPAA
overlay), with Phase 1–2 scope simplifications and clean architectural seams so
deferred or Preview control planes can be swapped in during Phase 3 without rewriting
agent code:

1. **Boundary, Org Policies & Two-Tier CMEK:**
   - **Folder-scoped Org Policies (v2):** Enforce US regions / `us` multi-region only
     (never `global`), `iam.disableServiceAccountKeyCreation = true`,
     `vertexai.disableGenAIGoogleSearchGrounding = true`, uniform bucket access, and
     preventive `constraints/gcp.restrictServiceUsage` denylisting
     `mapsgrounding.googleapis.com` (in addition to `gcloud services disable`) via v2
     `gcloud org-policies set-policy <yaml>` targeting the folder via YAML
     `name: folders/${FOLDER_ID}/policies/<constraint>`.
   - **Two-Tier CMEK:** Provision a two-tier Cloud KMS layout in Terraform — a
     `locations/us` multi-region keyring for **Gemini Enterprise** (and `us` GCS/BQ)
     paired with a **single-region** keyring (e.g., `us-central1`) for **Vertex AI**,
     **Cloud SQL**, **Artifact Registry**, **Secret Manager**, and future **Agent
     Engine** — with 90-day rotation and rotated key versions retained for ≥30 days.
   - **Zero Internet Egress & Phased VPC-SC:** Enforce zero internet egress via
     **Private Google Access (`restricted.googleapis.com` only)** in Phase 1–2
     (deferring **Secure Web Proxy** until an external SaaS tool is explicitly
     approved). Run **VPC Service Controls** in **dry-run mode during Weeks 2–5** and
     switch to **enforced mode in Week 6** (covering `aiplatform`, `discoveryengine`,
     `run`, `bigquery`, `storage`, `secretmanager`, `sqladmin`, `kms`, and
     `modelarmor`), removing the Week-3 serial buildout choke point while preserving a
     fully enforced perimeter before red-team and cutover. Enable Data Access Audit
     Logs, VPC Flow Logs, and DNS Logs into a WORM-locked CMEK logging sink.
2. **Low-code tier (Phase 1):** **Gemini Enterprise** (`us` multi-region, `locations/us`
   CMEK) + **Agent Designer** over curated **GCS / BigQuery** corpora. Programmatically
   disable (`discoveryengine.googleapis.com` `engines.patch` + IAM revocation) all
   out-of-scope features: `mapsgrounding.googleapis.com`, **NotebookLM**
   (`roles/discoveryengine.notebookLm*`), **Personalization/Memory**, **User Events**,
   **Prompt Gallery**, **Private/Cloud Knowledge Graph**, **Imagen & Veo**, and
   **durable caching** (ZDR). Pair Phase 1 rollout with an explicit no-PII prompt
   acceptable-use guardrail and documented risk acceptance for any non-disableable UI
   surfaces.
3. **Custom agent runtime (Phase 2, seam = ADK):** Package ADK agents on **Cloud Run**
   (`--no-allow-unauthenticated`, `--ingress=internal-and-cloud-load-balancing`,
   `--vpc-egress=all-traffic`, direct `*.run.app` blocked, dedicated runtime SA).
   Externalize session state and RLS-protected operational data in **Cloud SQL for
   PostgreSQL** (replacing AlloyDB in Phase 1–2 at ~1/3 cost and ops footprint while
   preserving the same Postgres/PSC interface) and long-term memory/eval telemetry in
   **BigQuery** (CMEK + partition TTL). Because Cloud SQL VPC-SC is control-plane only,
   enforce **PSC-only connectivity (`--no-assign-ip`)**, **IAM database
   authentication**, **TLS `ENCRYPTED_ONLY`**, and PostgreSQL row-level security (RLS).
   Defer Binary Authorization attestation to Phase 3 (covered by immutable image
   digests + Artifact Analysis CVE gates in Phase 2). Swapping to single-region
   **Agent Engine** later requires zero business-logic changes.
4. **Governance & Safety (Phase 1–2 simplification, seam = `mcp.internal.*`):**
   - Replace Apigee X in Phase 1–2 with **Internal Application Load Balancer (ALB) +
     IAP + Cloud Armor** fronting Cloud Run services behind a stable `mcp.internal.*`
     internal DNS seam, paired with a fail-closed **Model Armor + Cloud DLP** ADK
     callback. *(Mild trade-off: Model Armor runs in-process in ADK rather than an
     out-of-band proxy — documented for CISO sign-off; the `mcp.internal.*` seam allows
     dropping in Apigee X or GA Agent Gateway in Phase 3 with zero agent-code
     changes.)*
   - **Model Armor PSC Endpoint:** Deploy a **Private Service Connect (PSC) endpoint**
     for `modelarmor.<region>.rep.googleapis.com`, include `modelarmor.googleapis.com`
     in the VPC-SC perimeter, and co-locate template and caller projects (regional
     Model Armor endpoints fail TLS under `restricted.googleapis.com` without PSC).
   - **Payload Caps, Fail-Closed & Buffered DLP Redaction:** Enforce hard request
     payload caps (`<1–2 MB`, returning HTTP `413`) and token caps at Cloud Armor/ALB
     and inside the ADK callback *before* calling Model Armor (preventing the `>4 MB`
     silent-skip fail-open bypass and `<69`-byte rejection). Require
     `continueOnError="false"` so any 5xx/timeout/quota error fails closed, and buffer
     non-streaming responses whenever Cloud DLP / SDP redaction is required (SSE
     streaming `ContinuousScan=true` does not return SDP-redacted text).
5. **Identity, Delegation & HITL (seam = `AuthProvider`):**
   - Per-agent dedicated IAM service accounts + folder-level **IAM Deny policies**
     using `principalSet://` for blast-radius caps.
   - Host **Workforce Identity Federation (WIF)** pool configuration **outside the
     runtime VPC-SC perimeter** (WIF admin APIs do not support VPC-SC and third-party
     identities are unsupported in VPC-SC rules) and bind `principalSet://` in IAM and
     IAM Deny policies.
   - **IAP + WIF & Cloud Run → Cloud Run MCP Auth:** Because IAP+WIF strips
     `Authorization` and never forwards a 3-legged OAuth token, ADK verifies
     `X-Goog-IAP-JWT-Assertion` and runs explicit **OAuth2 Auth Code + PKCE** (or IdP
     OBO) inside `AuthProvider`, storing KMS-encrypted short-TTL tokens keyed by WIF
     `sub`. For Cloud Run → Cloud Run MCP calls over `mcp.internal.*`, ADK's MCP client
     strips/never forwards inbound `X-Serverless-Authorization`, mints a **fresh
     runtime-SA IAM OIDC ID token** (`roles/run.invoker`) in
     `X-Serverless-Authorization`, and passes the user 3LO token in `Authorization` (or
     a dedicated header). Bind IAP only on the user-facing ALB and block direct
     `*.run.app` access.
   - **HITL Approval Gate:** **Cloud Workflows** wait-for-callback approval gate for
     any write, benefit, or financial tool call, enforcing cumulative threshold-splitting
     checks, separation of duties (`approver != requester`), and single-use callback
     tokens (`409`/`410` on replay).
6. **Code Execution Sandbox (Deferred to Phase 3, seam = MCP tool):** Hard-defer
   **GKE Autopilot + gVisor** (`gke-sandbox`) with default-deny NetworkPolicies, Binary
   Auth, and SWP/Flow/DNS logs to Phase 3 (neither Phase 1 nor Phase 2 requires
   arbitrary code execution; exposed later via a narrow `execute_python` MCP server).
7. **Coding Agents (Two-Zone Policy):** **Cloud Workstations** inside VPC-SC (using
   pre-baked developer container images in Phase 2; private PyPI mirror deferred to
   Phase 3) for all agency repos and data; **Antigravity** / coding agents restricted
   strictly to **Zone 0** (public/synthetic `State of Cascadia`, `.invalid`,
   `000-00-XXXX`) under four hard operational boundaries (see WBS).

## Alternatives considered
| Option | Pros | Cons | Why not (for now) |
|---|---|---|---|
| Wait for all Preview features (Agent Gateway, Agent Identity) to reach GA | Less glue code | Delays delivery; no SLA/FedRAMP coverage today | Agency needs a compliant path now |
| Allow Search grounding & Antigravity inside agency projects | Faster developer & search experience | Breaks CMEK/VPC-SC/DRZ and lacks SOC/ISO/FedRAMP | Unacceptable for citizen PII/HIPAA/FTI |
| Stand up Apigee X, AlloyDB, SWP & GKE gVisor in Phase 1–2 | Out-of-band proxy + code sandbox from day 1 | Adds ~25–35 person-days, Apigee Intermediate/Comprehensive VPC-peering cost, and K8s specialist dependency (~10–12 weeks) | Exceeds 8-week Phase 1–2 window; `mcp.internal.*` and Postgres/PSC seams preserve clean Phase 3 upgrade path |

## Consequences
- **Good:** 100% GA, FedRAMP High–inherited production posture achievable in 8 calendar
  weeks; all four High-severity integration gaps closed by design; clean Terraform
  repeatability; zero vendor lock-in on runtime, database, or gateway seams.
- **Trade-offs / risks:**
  - Model Armor executes in-process inside the ADK callback (rather than an out-of-band
    Apigee proxy) and Binary Authorization is deferred to Phase 3 — both acceptable for
    Phase 2 with explicit CISO sign-off and compensated by Cloud Armor, PSC, Artifact
    Analysis CVE gates, and immutable image digests.
  - Effort is realistically **~60–68 person-days** staffed by **1 TPgM + coding agent
    (Zone 0) + 2 senior engineers (Zone 1)** over 8 calendar weeks (see
    [state-agency-platform-wbs.md](../state-agency-platform-wbs.md)).
- **How we verify it:** Folder-scoped v2 org-policy script
  (`scripts/03_fedramp_baseline_policies.sh`), CI `pytest` + Zone-0 synthetic-data
  guard + `adk eval` trajectory gates, VPC-SC dry-run → enforced audit, and Phase 2
  red-team against `SYNTH-01..10` (`docs/synthetic-test-pack.md`).
