# Project Vending for a Cloud Workstation Fleet

Design doc for ADR-010 (`docs/adr/010-project-vending-workstation-fleet.md`). Builds on
ADR-008 and `terraform/cloud-workstation/`. Code lives in `terraform/project-vending/`
(factory module) and `labs/09-platform-vending/` (the `vend` command). Placeholders only:
`<PROJECT_ID>`, `<ORG_DOMAIN>`, `<FOLDER_ID>`, `<BILLING_ACCOUNT_ID>`.

## 1. Problem

A shared project works for one team. At fleet scale it fails in five ways, and one project
per developer fixes each:

| Concern | Shared project | Project per developer |
|---|---|---|
| Blast radius | One leaked workstation SA reaches every developer's resources | Credentials are scoped to one project with no peers |
| Cost attribution | Labels only, easy to miss, disputes at month end | Billing export groups by project and `team` label with no allocation model |
| Quota isolation | One developer's GPU or CPU burst blocks everyone | Regional quota is per project |
| Offboarding | Hunt per-user disks, SAs, bindings | Delete the project. Everything goes with it |
| Org policy | Re-applied per resource, drifts | Inherited from the team folder at project creation |

## 2. Target architecture

```mermaid
flowchart LR
  A[vend request<br/>CLI or chat] --> B[Intake<br/>normalise + vend_request_id]
  B --> C{Policy gate<br/>deterministic}
  C -- reject --> R[Rejected with reason]
  C -- pass --> D[Plan<br/>terraform plan + cost estimate]
  D --> E{Approval<br/>human gate}
  E -- denied --> R
  E -- approved --> F[Terraform project factory<br/>terraform/project-vending/]
  F --> G[Workstation cluster + config<br/>terraform/cloud-workstation/]
  G --> H[Verifier<br/>post-vend checks]
  H -- fail --> X[Rollback: destroy by state]
  H -- pass --> I[Registration<br/>inventory + owner + TTL]
  I --> J[TTL reaper<br/>scheduled]
  J --> K[Stop, grace, delete project]
```

Resource layout: `org -> <team folder> -> project ws-<team>-<dev>-<env>`. The folder holds
org policies. The project is linked to `<BILLING_ACCOUNT_ID>`, attached to a Shared VPC host
as a service project, and labelled `team`, `owner`, `env`, `ttl_expires`, `vend_request_id`.

## 3. Control plane choice

Options compared:

| Criterion | Terraform project factory | Config Controller / KCC | Cloud Build trigger + scripts |
|---|---|---|---|
| Review before change | `terraform plan` artifact is the approval object | Diff is weaker, reconcile is continuous | Script output only |
| Drift handling | Scheduled `plan`, detect and alert | Continuous repair | None |
| Operating cost | A runner and a state bucket | A GKE-backed control plane to patch and scale | Low |
| Team skill fit | Already used in this repo | New skill set | Low |
| Rollback | `destroy` against recorded state | Delete the CR, depends on deletion policy | Hand-written |

**Pick: Terraform project factory.** Our approval gate needs a reviewable plan, the repo
already speaks Terraform, and at tens to low hundreds of projects drift is a scheduled
check, not a runtime concern. Cloud Build is kept only as the runner that executes
Terraform under a dedicated SA.

**What would change the decision:**
- More than about 500 live projects, or drift incidents more than monthly: move to KCC for continuous reconciliation.
- Need for per-request latency under 1 minute: pre-provision a warm pool of projects.
- Platform team adopting GitOps for all infra: express requests as manifests in a repo and let a controller apply them.

## 4. Guardrails

| Guardrail | Mechanism |
|---|---|
| Org policy | Set on `<FOLDER_ID>` with v2 `gcloud org-policies set-policy` (see `AGENTS.md`). Includes `compute.vmExternalIpAccess` deny, `iam.disableServiceAccountKeyCreation`, `gcp.resourceLocations`, `compute.requireShieldedVm`, `iam.allowedPolicyMemberDomains` = `<ORG_DOMAIN>` |
| No public IP | `disable_public_ip_addresses = true` inherited from ADR-008, verified post-vend |
| Budget caps | Per-project budget at vend time, alerts at 50/90/100 percent. At 100 percent a Pub/Sub handler detaches billing or stops workstations (decision per env) |
| TTL and reaper | `ttl_expires` label, max TTL by env (dev 90d). Reaper stops at expiry, deletes after a 7 day grace. Owner can extend once with approval |
| Least-privilege SAs | Workstation SA keeps ADR-008 roles only. Runner SA can create projects in one folder, cannot touch org IAM. Separate read-only SA for the verifier and reaper-dry-run |
| Audit logging | Admin Activity always on. Data Access logs for IAM and Workstations on the folder, sink to a locked log bucket in a central audit project |
| Quota and count limits | Max live projects per team and per developer (default 1 per env), checked by the policy gate. Alert at 80 percent of the project-creation and billing-link quotas |
| Break-glass | Named group, time-boxed IAM grant (max 4h) via a separate approval path, every use pages the platform on-call and is logged with the `vend_request_id` or incident id. Never part of the vend flow |

## 5. Swarm as a command

```
vend workstation --team payments --env dev --ttl 30d [--dry-run] [--owner dev@<ORG_DOMAIN>]
```

`--dry-run` is the default until Phase 3. Output is a plan summary and a `vend_request_id`.

### Role split

| Agent | Kind | Job | Tool allow-list (names from `labs/09-platform-vending/platform_vending/swarm_spec.py`) |
|---|---|---|---|
| coordinator | LLM orchestration only | Delegates to subagents, owns the final report, enforces HITL gates | `delegate` |
| intake | LLM (small model) plus schema validation | Turn free text or flags into a typed `VendRequest` | `parse_request` |
| policy | Deterministic code | Allowed teams, env, TTL max, quotas, naming, owner domain. Deny override is never allowed | `evaluate_policy` |
| provisioner | Deterministic code, LLM only to summarise the plan | Build tfvars, `terraform plan`; apply only after approval | `plan_vend`, `terraform_plan` (apply is a HITL gate, not an agent tool) |
| cost-guard | Deterministic code | Compare estimate and budget cap to the team threshold | `check_budget` |
| verifier | Deterministic code | Check plan and tfvars against guardrails, post-apply checks in later phases | `verify_plan` |

Target state: `lookup_team`, `read_quota`, `terraform_apply` (approval token) and rollback
`terraform_destroy` arrive in Phase 2 and are not in the lab code yet.

Rule from ADR-002: anything with a fixed answer is code. The LLM never holds
`terraform_apply`, never sees credentials, and its output is parsed against a schema before
use. Tool allow-lists are enforced by the runner, per agent, not by prompt.

### Human gates
1. **Approval gate** after plan: approver sees plan diff, cost estimate, TTL, owner. Approval yields a one-time token bound to the plan hash, so a changed plan needs re-approval.
2. **Extension and break-glass** always human.
3. In Phase 4 (prod), two approvers: team lead and platform.

### Idempotency and failure
- `vend_request_id` is a hash of `(team, owner, env)` plus a nonce chosen by the client. Project id derives from it. Re-running the same request resolves to the same Terraform state and is a no-op or resume.
- Every step records `{step, status, input_hash}` in a request ledger. A retry skips steps already `ok` with the same input hash.
- Apply failure: Terraform is retried once for transient errors, then rollback is `terraform destroy` on the request state. The project is deleted only if it was created by this request.
- Verifier failure after apply: same rollback, request marked `failed_verified` with reasons.
- Rollback itself failing: mark `orphan_candidate`, page, and the reaper reports it in its next sweep.

### Observability
One trace per `vend_request_id` (OpenTelemetry, `--otel_to_cloud` as in `AGENTS.md`). Spans:
`intake`, `policy`, `plan`, `approval_wait`, `apply`, `verify`, `register`. Structured logs
carry `vend_request_id`, `team`, `env`, `step`, `status`. No prompts or owner emails in
span attributes; use hashed owner id.

### Sequence

```mermaid
sequenceDiagram
  actor Dev as Developer
  participant CLI as vend CLI
  participant In as intake
  participant Po as policy
  participant Co as cost-guard
  participant Pr as provisioner
  actor Ap as Approver
  participant Ve as verifier
  participant Led as ledger + inventory
  Dev->>CLI: vend workstation --team X --env dev --ttl 30d
  CLI->>In: raw request
  In-->>CLI: VendRequest + vend_request_id
  CLI->>Led: open request
  CLI->>Po: VendRequest
  Po-->>CLI: pass or reject(reasons)
  CLI->>Pr: terraform plan
  Pr-->>CLI: plan hash + diff
  CLI->>Co: estimate + budget
  Co-->>CLI: cost, within team cap
  CLI->>Ap: plan, cost, TTL
  Ap-->>CLI: approval token(plan hash)
  CLI->>Pr: apply(token)
  Pr-->>CLI: project + workstation ids
  CLI->>Ve: run checks
  alt checks pass
    Ve-->>CLI: ok
    CLI->>Led: register owner, TTL, budget
    CLI-->>Dev: workstation URL
  else checks fail
    Ve-->>CLI: failed(reasons)
    CLI->>Pr: destroy (rollback)
    CLI-->>Dev: failed + vend_request_id
  end
```

## 6. Failure modes

| Failure | Detection | Response |
|---|---|---|
| Project-count or billing-link quota hit | Policy gate quota read, apply error | Reject early, alert at 80 percent, raise quota ticket |
| Partial apply (project exists, workstation not) | Verifier, ledger step status | Rollback by destroy, retry from clean |
| Duplicate request | Same `vend_request_id` | Return existing result |
| Org-policy not inherited (wrong folder) | Verifier effective-policy check | Fail and roll back, alert platform |
| Budget not attached | Verifier | Fail and roll back. No project without a budget |
| Reaper deletes live project | TTL label tampering, owner extension race | Reaper is dry-run by default, 7 day grace, restore window via project undelete (30 days) |
| Orphaned project (no ledger entry) | Weekly sweep of folder vs inventory | Label `orphan`, notify, delete after grace |
| LLM intake misreads request | Schema validation, plan shown to approver | Approver catches it, intake output never goes to apply unchecked |
| Runner SA compromise | Audit log alerts on actions outside the folder | Disable runner, rotate, review state |

### Metrics and SLOs

| Metric | SLO |
|---|---|
| Time to vend (request to usable workstation, excluding approval wait) | p95 under 10 min |
| Approval wait | Reported, p50 under 4h business hours |
| Failed vend rate (after rollback) | Under 2 percent weekly |
| Rollback success rate | 100 percent. Any miss is an incident |
| Orphaned projects | 0 older than 7 days |
| Cost per developer per month | Tracked by team, alert when over 120 percent of the env baseline |
| Expired projects not reaped within grace | 0 |
| Policy gate false reject rate | Under 5 percent, reviewed monthly |

## 7. Phased rollout

| Phase | Scope | Exit criterion |
|---|---|---|
| 1. Dry-run only | `vend` produces plan and cost, no apply. Tests in `labs/09-platform-vending/` | Policy gate tests green, plans reviewed by platform |
| 2. Shadow | Run against a sandbox folder with real applies by platform staff, compare to hand-made baseline | 20 vends, 0 orphans, rollback tested by fault injection |
| 3. Dev self-service | Developers vend `env=dev` in their team folder, approval by team lead | Failed vend rate and time to vend SLOs met for 4 weeks |
| 4. Prod with approval | `env=prod` workstations or regulated opt-in (CMEK, private endpoint), two approvers | Security review and break-glass drill passed |

Phase promotion is a human decision, aligned with the shadow-mode Go/No-Go style in
`docs/gcp-5-phase-delivery-workflow.md`.

### Intentionally not built yet
- KCC or any continuous reconciler.
- Warm pool of pre-created projects.
- Automatic billing detach on budget breach (alerts only at first).
- Self-approval, even for small TTLs.
- Cross-region failover for the ledger.
- Chargeback invoicing. Billing export queries are enough for now.
- GPU workstation classes.

## Steps to reproduce (when sibling code lands)
```bash
cd terraform/project-vending && terraform fmt -check && terraform init -backend=false && terraform validate
python3 -m pytest labs/09-platform-vending -q
```
