# ADR-010: One-Project-per-Developer Vending for the Cloud Workstation Fleet

- **Date:** 2026-12-16
- **Status:** Draft
- **PAA exam section:** Section 5 (Security & governance, ~15%) & Section 2 (Coding agents, ~17%)

## Context
ADR-008 gives one team a governed Cloud Workstation (`terraform/cloud-workstation/`). That
module assumes a single shared project. At fleet scale (dozens of developers, several teams)
a shared project hits four limits: one compromised workstation SA reaches everyone's
resources, cost lands on one billing line, one noisy developer exhausts regional GPU/CPU
quota, and offboarding means hunting for per-user resources across a shared project.

Constraints: org policies must be inherited, not re-applied per project; every vend must be
auditable; humans approve anything that spends money or widens access; the repo is public,
so all identifiers are placeholders (`<PROJECT_ID>`, `<ORG_DOMAIN>`, `<FOLDER_ID>`,
`<BILLING_ACCOUNT_ID>`).

## Decision
1. **One project per developer per environment**, created under a per-team folder
   `<FOLDER_ID>` that carries the org policies, so the project inherits guardrails at birth.
2. **Control plane: a Terraform project-factory module** (`terraform/project-vending/`), one
   state per vended project, driven by a request manifest. It composes the existing
   `terraform/cloud-workstation/` module for the cluster and config.
3. **Front door: a "swarm as a command" CLI** (`labs/09-platform-vending/`). Deterministic
   code does policy, planning, apply and verification. LLM agents only do intake
   normalisation and human-readable explanation. A human approves every apply in the
   first phases (see `docs/project-vending-workstation-fleet.md`).
4. **Lifecycle by deletion:** every vended project carries a TTL label; a reaper shuts down,
   then deletes, expired projects after a grace period.

## Alternatives considered
| Option | Pros | Cons | Why not (for now) |
|---|---|---|---|
| Shared project, per-user workstations (ADR-008 as is) | Simplest, cheapest to run | Shared blast radius, quota and cost; offboarding is manual | Does not scale past one team |
| Terraform project factory (chosen) | Plan/apply review fits our approval gate; state is inspectable; matches existing `terraform/` code | We own state storage and runner identity; drift detection is scheduled, not continuous | Chosen |
| Config Controller / KCC | Continuous reconciliation, K8s-native drift repair | Needs a GKE-backed control plane to run and patch; steeper skill bar; plan preview is weaker | Revisit past ~500 live projects or if drift becomes a recurring incident |
| Cloud Build trigger wrapping gcloud scripts | Fast to start | Imperative, no state, hard to roll back or reconcile | Becomes a thin runner for Terraform, not a control plane |
| Fully LLM-driven provisioning | Flexible intake | Non-deterministic on the one path that spends money and grants IAM | Violates ADR-002; LLM stays out of apply |

## Consequences
- **Good:** Blast radius is one developer. Cost attribution is exact by project and label.
  Quota is isolated. Offboarding is `delete project`. Org policy comes from the folder.
- **Trade-offs / risks:** Project-count quota and billing-account linking limits need
  raising and monitoring. Per-project VPC/NAT adds baseline cost unless a Shared VPC host
  is used (default: Shared VPC service projects). Terraform state sprawl is handled by one
  state prefix per `vend_request_id`. The runner SA is a high-value target and is
  constrained in the guardrails section of the design doc.
- **How we verify it:** `terraform fmt -check` and `terraform validate` in CI for
  `terraform/project-vending/`; lab tests in `labs/09-platform-vending/` assert the policy
  gate rejects bad requests and that dry-run never calls apply; post-vend verifier checks
  (no public IP, org-policy inheritance, budget attached, TTL label present); metrics and
  SLOs in `docs/project-vending-workstation-fleet.md`.
- **Related:** ADR-002 (workflow vs model control), ADR-005 (multi-agent coordinator),
  ADR-006 (security harness), ADR-008 (Cloud Workstations).
