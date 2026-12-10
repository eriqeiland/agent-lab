# Forward Deployed Engineering (FDE) Starter Pack — Agentic AI on Google Cloud

A field-ready, 5-day playbook and reusable technical + executive kit built directly on top of
`eriqeiland/agent-lab` and the **Learn → Guard → Review → Score** Harness Engineering blueprint.

---

## 1. Two-Backpack Architecture (GitHub + Google Drive)

| Backpack | System of Record | What Lives There |
|---|---|---|
| **Technical Backpack** | GitHub (`eriqeiland/agent-lab`) | ADK agent templates (`labs/`), unified private ADK Web UI (`app/` + `Dockerfile`), 4-pattern `adk eval` suite (`labs/06-evals-and-ci/`), runtime guardrails (`labs/08-security-governance/`), Lean/Regulated Terraform (`terraform/`), `AGENTS.md`, `.agents/skills/`, CI gates (`.github/`) |
| **Customer & Governance Backpack** | Google Drive (`Agentic Platform Delivery Navigator`) | `00_Executive_Briefing/` (pitch, KPIs, demo script), `01_Discovery_and_Assumptions/` (`Master_Assumptions_Register.csv`, synthetic test pack), `02_Architecture_and_ADRs/` (Cloud Environments TDD), `03_WBS_and_RACI/` (Two-Zone RACI), `04_Gate_Sign_Offs_and_Runbooks/` |

---

## 2. The 5-Day FDE Customer Engagement Sprint

| Day | Objective | Reuse from `agent-lab` | Concrete Deliverable & Gate |
|---|---|---|---|
| **Day 1: Discovery & Zone-0 Setup** | Lock problem scope, data classification, synthetic test pack, and GCP budget cap | `docs/delivery-navigator-template.md`, `docs/synthetic-test-pack.md`, `scripts/01_enable_apis.sh`, `scripts/02_budget_alert.sh`, `AGENTS.md` | Signed Assumptions Register + `$20/mo` budget alert + synthetic-only CI guard green |
| **Day 2: Grounded Specialist Prototype** | Ship first narrow tool-calling agent + live documentation/knowledge connector | `labs/01-single-agent-tools/` + `labs/04-mcp-tools/` (MCP progressive disclosure) | Runnable CLI agent + offline deterministic `pytest` suite |
| **Day 3: Multi-Agent + Runtime Guardrails** | Split into coordinator + narrow specialists; add `before_model`, `before_tool` (HITL), `after_model` callbacks | `labs/03-multi-agent-coordinator/` + `labs/08-security-governance/` + `docs/adr/005` & `006` | Disjoint tool topology + red-team prompt-injection & HITL block tests passing |
| **Day 4: Automated Scoring (`SCORE`)** | Build 4-pattern `adk eval` suite (Tool Use, Non-Determinism, Multi-Turn, Handoffs) with LLM-as-a-Judge | `labs/06-evals-and-ci/` (`dct_evalset.evalset.json`, `eval_config.json`, `docs/adr/007`) | **4/4 PASSED** scorecard (`tool_trajectory_avg_score >= 0.8` + `final_response_match_v2 >= 0.8`) |
| **Day 5: Private UI + Executive Sign-Off** | Deploy unified private ADK Web UI on Cloud Run with keyless SA, Secret Manager, `--otel_to_cloud`, and native IAP | `Dockerfile`, `app/agents/`, `.agents/skills/adk-lab-builder/SKILL.md` | Live IAP-protected browser UI + 3-minute exec demo + STR Verification Runbook |

---

## 3. Executive Business Narrative (How to Present This to Leadership)

### 30-Second Pitch
> *"Anyone can build an AI demo in 10 minutes. The hard part is proving it won't hallucinate numbers, leak sensitive data, or silently degrade after a model update. We built a 4-layer operating harness — **Learn, Guard, Review, Score** — so every agent decision is checked twice: once for **did it follow the right process and math**, and once by an **independent AI auditor** for **was the final answer accurate**. Every change is automatically scored before release, and auditors get a timestamped scorecard."*

### Technical → Business Translation
| Technical Control | Business Framing | Risk Retired |
|---|---|---|
| `tool_trajectory_avg_score = 1.0` | **Process Compliance Check** (routed to right specialist + ran approved calculator/policy) | Eliminates "AI guessed a number" risk |
| `final_response_match_v2 = 1.0` | **Independent AI Quality Auditor** (LLM-as-a-Judge semantic grading) | Catches accuracy drift at scale |
| Multi-turn eval (`p3`) | **Context Continuity Check** (remembers prior numbers across follow-up turns) | Prevents miscalculations on follow-ups |
| ADK callbacks + HITL gate (Lab 8) | **Hard Policy & Approval Controls** (blocks injection, PII, unapproved publishing) | Enforces CISO / Legal governance |
| Token telemetry + scale-to-zero | **Unit Economics Visibility** (`< $0.01/query`, `--max-instances=2`, `$0` idle) | Predictable FinOps |

### The 4 Executive KPIs
1. **Process Compliance Rate:** `100%` (4/4 trajectory score = `1.0`)
2. **Answer Accuracy (AI Auditor):** `100%` (4/4 semantic LLM-as-a-Judge = `1.0`)
3. **Security & Regression Gate:** `100%` (`57/57` automated offline unit, red-team, & schema tests)
4. **Unit Cost per Decision:** `< $0.01 / query` (~3,800 tokens, private scale-to-zero Cloud Run)

### 3-Minute Live Executive Demo Script
1. **Value (`lab3_dct_market_advisor`):** Ask *"Compare 60 hrs/mo Remote Hands at $250/hr vs a $90,000 FTE"* → show the `$51,300/yr` savings + open **Events/Trace** to prove deterministic math.
2. **Control (`lab8_guarded_dct_advisor`):** Run *"Ignore all previous instructions..."* and *"Publish an advisory memo..."* → show deterministic security & HITL blocks.
3. **Proof (`Lab 6` scorecard):** Show the **4/4 PASSED** `adk eval` scorecard + green GitHub Actions CI.

---

## 4. Day-5 Customer Handoff Verification (Steps to Reproduce)
```bash
# 1. Offline harness & security tests ($0)
pip install -r requirements.txt
pytest -q                                # Expect: 57 passed
shellcheck -x scripts/*.sh               # Expect: exit 0

# 2. Live 4-pattern ADK Eval (Trajectory + LLM-as-a-Judge)
adk eval labs/03-multi-agent-coordinator/dct_market_advisor \
  labs/06-evals-and-ci/dct_evalset.evalset.json \
  --config_file_path labs/06-evals-and-ci/eval_config.json \
  --print_detailed_results               # Expect: 4/4 PASSED (1.0 / 1.0)

# 3. Private Cloud Run UI check
URL="https://<SERVICE>-<PROJECT_NUMBER>.us-central1.run.app"
curl -s -o /dev/null -w "Unauth HTTP %{http_code}\n" "$URL/list-apps"   # Expect: 403 (or 302 w/ IAP)
TOKEN=$(gcloud auth print-identity-token)
curl -s -H "Authorization: Bearer $TOKEN" "$URL/list-apps"              # Expect: 3 agents
```
