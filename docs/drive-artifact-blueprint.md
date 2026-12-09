# Google Drive / Workspace Equivalent: Program Delivery Navigator

> **Design rule:** **Git** is the technical source of truth (Terraform, ADK code, ADRs, `evalset`s, CI). **Google Drive** is the stakeholder & executive layer where state-agency sponsors, CISOs, and procurement live. Keep a **1:1 mapping** so nothing drifts.

---

## 1. Shared Drive Folder Structure

```text
📁 Agentic Platform Delivery Navigator — [Agency Name]
├── 📁 00_Executive_Briefing
│   ├── 📄 Delivery_Navigator_Overview          (Google Doc ← docs/delivery-navigator-template.md)
│   └── 📊 Gate_Review_Deck                     (Google Slides: 1 slide per Gate 0–4 + Verdict)
├── 📁 01_Governance_and_Assumptions
│   ├── 📗 Master_Assumptions_WBS_and_RAID      (Google Sheet — 4 tabs: Assumptions, 36-Task WBS, RAID, Budget Burn)
│   └── 📄 Compliance_Overlay_and_Two_Zone_Policy (Google Doc ← T-0.1 & T-0.2 sign-off)
├── 📁 02_Architecture_and_ADRs
│   ├── 📄 ADR-001_Tool_Design                  (Google Doc ← docs/adr/001-tool-design.md)
│   ├── 📄 ADR-002_Workflow_vs_Model_Control    (Google Doc ← docs/adr/002-workflow-vs-model-control.md)
│   └── 📄 ADR-003_State_Agency_FedRAMP_Arch    (Google Doc ← docs/adr/003-state-agency-fedramp-architecture.md)
├── 📁 03_Security_and_Red_Team
│   ├── 📗 Synthetic_Test_Matrix_SYNTH_01_10    (Google Sheet ← docs/synthetic-test-pack.md)
│   └── 📄 Red_Team_and_Eval_Report_Template    (Google Doc ← T-6.3 CISO evidence)
└── 📁 04_Gate_Sign_Offs_and_Runbooks
    ├── 📄 Operational_Runbooks_and_IR          (Google Doc ← T-6.4)
    └── 📁 Signed_Gate_Approvals                (PDFs of Gate 0–4 Go/No-Go sign-offs)
```

---

## 2. Tab Design for `Master_Assumptions_WBS_and_RAID` (Google Sheet)

| Tab | Columns | Conditional Formatting / Formula |
|---|---|---|
| **Assumptions** | `ID`, `Category`, `Assumption`, `Risk if Wrong`, `Validation Method`, `Target Gate`, `Owner`, `Status` | Red = `Blocked`, Amber = `Unvalidated`, Green = `Validated`; count of open assumptions per gate drives Gate Readiness banner |
| **WBS (36 Tasks)** | `ID`, `Workstream`, `Task`, `TPgM + Agent (Zone 0)`, `Engineer Sign-Off (Zone 1)`, `Depends On`, `Est. Days`, `Status`, `PR Link` | Rollup `SUMIF` by Workstream & Status vs. 64.0d baseline |
| **RAID** | `Type`, `ID`, `Description`, `Impact`, `Mitigation`, `Owner`, `Due`, `Status` | Auto-highlight High-impact open risks |
| **Role_Artifacts** | `Role (TPgM / Eng 1 / Eng 2)`, `Artifact`, `Gate`, `Repo Path / GCP Primitive`, `Sign-Off Status` | Tracks Zone 0 PR → Zone 1 live apply handoff |

---

## 3. Should We Install `clasp` (Google Apps Script CLI)?

| Context | Recommendation | Why |
|---|---|---|
| **Zone 0 (Internal TPgM / Template Automation)** | **Optional — only if you need Apps Script triggers** | Good for custom Google Sheets menu buttons (e.g., *"Refresh Gate Readiness"* or *"Export CISO Sign-Off PDF"*), version-controlled in Git via `clasp push`. Note: `clasp login` requires interactive browser OAuth, so run it on your **MacBook**, not headless in Antigravity. |
| **Zone 1 (Regulated Agency / FedRAMP Moderate)** | **No — do not use `clasp` / Apps Script for agency data** | Apps Script runs in the Workspace script runtime outside your GCP **Assured Workloads / VPC-SC** perimeter and lacks CMEK/VPC-SC guarantees. Keep agency automation in **Cloud Build / Cloud Run** inside Zone 1. |
| **Right now (creating the Drive folders/files from Antigravity)** | **Use the connected `gdrive` CLI first** | Antigravity already has `gdrive` pre-authenticated (no `clasp login` needed) to create the Drive folder tree and upload Markdown/CSV artifacts directly. Add `clasp` later only if you want live in-Sheet Apps Script macros. |
