# Agentic Architecture Lab

[![CI](https://github.com/eriqeiland/agent-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/eriqeiland/agent-lab/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A production-oriented reference repository for **Agentic Platform Engineering, Forward Deployed Engineering (FDE), and Google Cloud ADK** — implementing all 4 layers of Google Cloud's **Harness Engineering** blueprint (**Learn → Guard → Review → Score**) alongside the **Google Cloud Certified — Professional Agentic Architect (PAA)** exam.

> **Highlights:** 6 runnable ADK labs · 57 automated offline unit/red-team/schema tests · 4/4 live `adk eval` (Trajectory + LLM-as-a-Judge) · Unified private ADK Web UI (`Dockerfile` + Cloud Run IAP) · 7 ADRs (`docs/adr/`) · Lean-to-Regulated Terraform (`terraform/`) · 5-day [FDE Starter Pack](docs/fde-starter-pack.md).

**Environment:** Local CLI + Antigravity workspace (dev, tests, CI) + private Google Cloud project (\$20/month budget alert, dry run by default).

---

## Target certification: Professional Agentic Architect (PAA)

Google Cloud's hybrid agentic certification has **two parts** (both required):
1. **Part 1:** 2-hour proctored multiple-choice exam (50–60 questions, Pearson).
2. **Part 2:** Distinct hands-on challenge labs on Google Skills (unlocked after
   passing Part 1; <5 hours, 2-month window).

Free prep: [GEAR (35 monthly Google Skills credits)](https://developers.google.com/program/gear),
[PAA Learning Path](https://www.skills.google/paths/4525), and
[Official PAA Exam Page](https://cloud.google.com/learn/certification/agentic-architect).

### Exam domains mapped to our 8 labs

| PAA Section | Weight | Covered by |
|---|---|---|
| **1. Building agents using low-code tools** (Agent Designer, CX Agent Studio, Agent Search, RAG Engine) | ~13% | Lab 1 (grounding concepts) + Google Skills low-code labs |
| **2. Using coding agents for app development** (Antigravity skills/rules/hooks/subagents, MCP, Agents CLI, GKE Agent Sandbox) | ~17% | Using Antigravity daily + Lab 4 (MCP) + Lab 8 (sandboxes) |
| **3. Developing custom agents** (ADK, workflows, multi-agent, MCP, A2A, memory/state) | ~33% | Labs 1, 2, 3, 4, 5 |
| **4. Evaluating and deploying agentic workflows** (ADK `evalset`, Online Monitors, Agent Runtime vs. Cloud Run vs. GKE, tracing) | ~22% | Labs 6, 7 |
| **5. Securing and governing agentic workflows** (Agent Identity, PAB, 2-/3-legged OAuth, Agent Gateway, Model Armor, HITL, DLP) | ~15% | Lab 8 + repo guardrails |

---

## The 8 labs

Each lab produces **runnable code + offline tests + a 1-page ADR** in `docs/adr/`.

| # | Folder | Pattern | Status |
|---|---|---|---|
| 1 | [`labs/01-single-agent-tools`](labs/01-single-agent-tools/) | Single ADK agent + 3 narrow, typed tools (`study_buddy`) | Ready (22 tests) |
| 2 | [`labs/02-workflow-agents`](labs/02-workflow-agents/) | `SequentialAgent` + `LoopAgent` (`arch_review_pipeline`) | Ready (4 tests) |
| 3 | [`labs/03-multi-agent-coordinator`](labs/03-multi-agent-coordinator/) | Coordinator + 3 DCT market specialists (`dct_market_advisor`) | Ready (12 tests) |
| 4 | [`labs/04-mcp-tools`](labs/04-mcp-tools/) | Google Developer Knowledge MCP (`docs_architect`) | Ready (3 tests) |
| 5 | `labs/05-memory-and-rag` | Session state, long-term memory, Vertex AI RAG / BigQuery | Planned |
| 6 | [`labs/06-evals-and-ci`](labs/06-evals-and-ci/) | ADK `evalset` (4 patterns: tool use, non-determinism, multi-turn, handoffs) + GCS eval storage | Ready (3 tests + live `adk eval`) |
| 7 | `labs/07-deploy-and-a2a` | Agent Runtime vs. Cloud Run, A2A Agent Cards, private auth | Planned |
| 8 | [`labs/08-security-governance`](labs/08-security-governance/) | ADK runtime guardrails (`before_model`, `before_tool`, `after_model`), HITL gate, Model Armor seam (`guarded_dct_advisor`) | Ready (11 tests) |

> **Harness Engineering & FDE Kit:** See [`AGENTS.md`](AGENTS.md) (context map & failure memory), [`.agents/skills/adk-lab-builder/SKILL.md`](.agents/skills/adk-lab-builder/SKILL.md), [`docs/adr/006-agent-security-harness.md`](docs/adr/006-agent-security-harness.md), and [`docs/fde-starter-pack.md`](docs/fde-starter-pack.md) (5-day FDE playbook & executive narrative).

---

## Quick start (local, \$0)

```bash
pip install -r requirements.txt
pytest -q                              # offline unit tests, no API key needed
cd labs/01-single-agent-tools
adk run study_buddy                    # uses GOOGLE_API_KEY from Settings > Environment
```

## Cloud setup (when ready for Labs 5–8)

1. Create a separate GCP project (e.g. `agent-lab-dev`) and link billing in the Console.
2. Set `LAB_PROJECT_ID` (and optionally `GCP_BILLING_ACCOUNT`) in Antigravity **Settings > Environment**,
   or copy `config/lab.env.example` to `config/lab.env` (git-ignored).
3. Every script is a **dry run by default** — only `DRY_RUN=0` makes changes:
   ```bash
   bash scripts/01_enable_apis.sh          # dry run
   bash scripts/02_budget_alert.sh         # dry run ($20/month default)
   DRY_RUN=0 bash scripts/01_enable_apis.sh
   DRY_RUN=0 bash scripts/02_budget_alert.sh
   ```

## Guardrails
- **Cost:** \$20/month budget alert before deploying; Cloud Run scales to zero with `--max-instances`.
- **Keys:** `GOOGLE_API_KEY` and service-account keys live only in Settings > Environment or Secret Manager — never in chat or git.
- **Least privilege:** separate ops and runtime service accounts; no Owner for automation.
