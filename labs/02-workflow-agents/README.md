# Lab 2: Workflow agents (`SequentialAgent` + `LoopAgent`)

**PAA exam section:** Section 3 — Developing custom agents (~33%)

## Pattern
When the order of steps is known upfront, **don't let the LLM decide control flow**.
Use ADK's deterministic workflow agents and pass artifacts via session `state` (`output_key`):

```mermaid
flowchart LR
    U["User scenario"] --> R["requirements_researcher<br/>output_key: architecture_brief"]
    R --> L["LoopAgent (max_iterations=3)"]
    subgraph L["critique_revise_loop"]
        D["architecture_drafter<br/>output_key: architecture_draft"] --> C["architecture_critic<br/>output_key: review_feedback"]
        C -->|"gaps found"| D
        C -->|"all 5 rubric items pass:<br/>approve_design() -> escalate=True"| Done["Approved design"]
    end
```

## Run it locally
```bash
cd labs/02-workflow-agents
adk run arch_review_pipeline
```
Try giving it a scenario like:
> *"Design an internal refund assistant for 500 support reps that reads Zendesk tickets and issues Stripe refunds up to \$500."*

Watch the brief → draft → critique → revision passes, and notice `approve_design` exiting the loop early once every PAA rubric item is satisfied.
