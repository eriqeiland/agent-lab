# Agent Requirements Document (ARD) & Security Spec Template

Use this template for every new agent or multi-agent system before writing code.
Validate it automatically with:
```bash
python3 scripts/agentic_security_scan.py --spec path/to/your-spec.md
```

---

## 1. Business Problem & Agent Fit
- **Problem Statement:** *(What operational decision or workflow does this agent own?)*
- **Deterministic vs. Agent Boundary:** *(Which calculations/rules stay in plain code vs. LLM reasoning?)*
- **Named Co-Owners:** Technical Lead (`<name>`) + Subject Matter Expert (`<name>`).

## 2. Corpus Isolation & Quarantined Reader (Control vs. Data Plane)
- **Untrusted Data Sources:** *(Tickets, emails, PDFs, MCP servers, external APIs.)*
- **Quarantined Reader Pattern:** All untrusted text passes through a zero-tool (`tools=[]`) reader enforcing a bounded Pydantic `output_schema` before reaching any tool-privileged agent.
- **Tool Output Screening:** `after_tool_callback` inspects retrieved payloads for indirect prompt injection before returning them to model context.

## 3. Identity, OBO Token Propagation & Confused Deputy Boundaries
- **User Identity Propagation:** External connectors and MCP servers execute under the invoking user's short-lived OAuth 2.1 On-Behalf-Of (OBO) token (or verified IAP JWT), never a shared over-privileged service account.
- **OAuth Scope:** Narrowest read-only or task-specific scope (broad `cloud-platform` prohibited).

## 4. Two-Stage ACL Trimming & Least-Privilege IAM
- **Stage 1 (Pre-Filter):** Retrieval queries filter by `tenant_id` and clearance metadata prior to ranking.
- **Stage 2 (Live Fine-Grained AuthZ):** Live authorization check (OpenFGA / SpiceDB / source ACL) verifies user entitlements on every candidate record ID before context assembly.
- **Runtime IAM:** Dedicated per-service runtime SA with least-privilege Terraform IAM bindings; public `allUsers` invokers prohibited.

## 5. Session Taint Tracking & Deterministic Tool Governance (HITL)
- **Session Tainting:** Any external/untrusted corpus read sets `session_tainted=True` in session state.
- **One-Time Scoped HITL:** Mutating or external-write tools require a one-time human-in-the-loop approval token bound to `(tool_name, sha256(canonical_args))`, consumed immediately in `after_tool_callback` (zero replay). Tainted sessions require fresh step-up approval.

## 6. Inline Screening (Model Armor / Cloud DLP)
- **Inline Gate:** `before_model_callback` invokes Model Armor (`MODEL_ARMOR_TEMPLATE`, `MODEL_ARMOR_FAIL_CLOSED=true`, fail-closed >4 MB) and Cloud DLP redaction/scrubbing for sensitive tenants.
- **Output Redaction:** `after_model_callback` scrubs API keys, PATs, PEM headers, and SSNs before replies leave the service.

## 7. Acceptance Bar, Evals & Rollback Gate
- **Locked Accuracy Bar:** `tool_trajectory_avg_score >= 0.8` (`IN_ORDER`) + `final_response_match_v2 >= 0.8` (LLM-as-a-Judge) across tool use, non-determinism, multi-turn memory, and handoffs.
- **Shadow Mode & Rollback:** Run in shadow mode against live cases before cutover; rollback trigger reverts Cloud Run traffic (`gcloud run services update-traffic --to-revisions=<prev>=100`) on drift or cost-per-case spikes.
