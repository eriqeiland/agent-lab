# Zone-0 Terraform Skeletons (Lean Default + Regulated Opt-In)

One Terraform codebase supporting **two cost profiles** via variables — no Assured
Workloads required by default:

| Profile | Est. Idle Cost | Variables to Set |
|---|---|---|
| **Lean Landing Zone (Default)** | **~$0–$5/month** | `project_id`, `billing_account`, `monthly_budget_usd = 20` (Google-managed encryption, Cloud Run `min=0`, private via IAM, BigQuery/Firestore free tier) |
| **Regulated State Agency (Opt-In, ADR-003)** | Enterprise budget | Add `folder_id` (normal or Assured Workloads folder), `regional_cmek_key_id`, `vpc_network`, and `vpc_subnetwork` |

## Modules
| Module | Owner (Zone 1 Sign-Off) | What It Provisions |
|---|---|---|
| [`landing-zone/`](landing-zone/) | Security Eng + Platform Eng | Billing Budget Alert (\$20 default, 50/90/100%) + optional folder-level v2 Org Policies (free) |
| [`kms/`](kms/) | Security Eng | Optional two-tier Cloud KMS CMEK (`locations/us` + single-region keyring, 90-day rotation) |
| [`cloud-run-adk/`](cloud-run-adk/) | Platform Eng | Scale-to-zero Cloud Run v2 ADK/MCP service, dedicated runtime SA, optional CMEK & Direct VPC egress |
