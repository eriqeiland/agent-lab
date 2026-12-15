# ADR-008: Governed Cloud Workstations for Multi-Developer Agentic Engineering

- **Date:** 2026-12-15
- **Status:** Accepted
- **PAA exam section:** Section 2 (Coding agents, ~17%) & Section 5 (Security & governance, ~15%)

## Context
Onboarding multiple developers onto an agentic AI tenant introduces two competing risks:
local laptops drift in tool versions and accumulate static API keys or source code, while
coding agents running shell commands need network and IAM boundaries so a prompt-injected
package or tool call cannot exfiltrate data or mutate production resources.

## Decision
Provision a reusable Zone-0 **Cloud Workstations** configuration (`terraform/cloud-workstation/`):
1. **Single-grant tenant onboarding:** Developers receive `roles/workstations.user` via a
   Google Group (`var.developer_members`, rejecting `allUsers`/`allAuthenticatedUsers`),
   getting an isolated Shielded VM and persistent `/home` disk in ~60 seconds.
2. **Zero public VM IPs & least-privilege SA:** `disable_public_ip_addresses = true` by default;
   `ws-agent-dev-sa` holds only `roles/aiplatform.user`, `roles/artifactregistry.reader`, and
   `roles/logging.logWriter` (zero production deploy or IAM-admin rights).
3. **Cost guardrails:** `idle_timeout = "1800s"` (30 min) and `running_timeout = "43200s"` (12 hr)
   keep idle compute at `$0`, with optional Regulated opt-in (`enable_private_endpoint = true`
   and regional Cloud KMS CMEK).
4. **Built-in Harness:** Golden container images bake in pinned dependencies, `AGENTS.md`,
   `.agents/skills/`, `pytest`, `adk eval`, and `scripts/agentic_security_scan.py`.

## Consequences
- **Good:** Instant onboarding/offboarding, zero source code on personal laptops, consistent
  tooling across every developer, and hard blast-radius separation from Zone-1 production.
- **Trade-offs:** Requires a VPC subnet (and Cloud NAT / Secure Web Proxy for outbound allowlisting)
  plus ~$1 to $2/month per developer for the 50 GB balanced persistent `/home` disk.
- **How we verify it:** `terraform fmt -check`, `terraform validate` in CI, and `SEC-005` checks
  in `scripts/agentic_security_scan.py`.
