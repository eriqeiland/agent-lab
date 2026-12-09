# Zone-0 Terraform Skeletons (ADR-003 / State-Agency FedRAMP Moderate)

These modules implement the **GA, FedRAMP High–inherited** architecture in
`docs/adr/003-state-agency-fedramp-architecture.md` with **zero real IDs or secrets**.

## Two-Zone Handoff
- **Zone 0 (TPgM + Coding Agent):** Authors modules, runs `terraform fmt -check` and
  `terraform validate` (no cloud creds) in CI, and opens Pull Requests.
- **Zone 1 (Engineer 1 & Engineer 2):** Reviews PRs, configures a CMEK-encrypted GCS
  remote state backend inside the Assured Workloads folder, supplies real `*.tfvars`
  (never committed), and applies via Cloud Build (`DRY_RUN=0`).

## Modules
| Module | Owner (Zone 1 Sign-Off) | What It Provisions |
|---|---|---|
| [`landing-zone/`](landing-zone/) | Security Eng + Platform Eng | Folder-level v2 Org Policies (US-only locations, no SA keys, no Search grounding, `mapsgrounding` denylist) + Billing Budget Alert (50/90/100%) |
| [`kms/`](kms/) | Security Eng | Two-tier Cloud KMS CMEK (`locations/us` for Gemini Enterprise/GCS/BQ + single-region keyring for Vertex AI/Cloud SQL/Cloud Run/AR, 90-day rotation) |
| [`cloud-run-adk/`](cloud-run-adk/) | Platform Eng | Internal-only Cloud Run v2 ADK/MCP service, dedicated least-privilege runtime SA, Direct VPC egress (`ALL_TRAFFIC`), Secret Manager mount, max-instances cap |

## Offline validation (Zone 0, \$0)
```bash
terraform fmt -check -recursive terraform/
for m in terraform/landing-zone terraform/kms terraform/cloud-run-adk; do
  (cd "$m" && terraform init -backend=false && terraform validate)
done
```
