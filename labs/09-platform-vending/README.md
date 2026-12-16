# Lab 9: Platform Vending (offline core)

Deterministic core of an agentic "project vending" command. No GCP calls.

- `platform_vending/models.py` — bounded `VendRequest`
- `platform_vending/policy.py` — allow/deny + approval threshold
- `platform_vending/planner.py` — `VendPlan` + tfvars for `terraform/project-vending` (placeholder IDs only)
- `platform_vending/swarm_spec.py` — coordinator + specialists as data
- `platform_vending/agent.py` — optional ADK agent, dry-run tools only

Verify:
```
python3 labs/09-platform-vending/vend_dry_run.py --request examples/request.json
python3 labs/09-platform-vending/vend_dry_run.py --describe
python3 -m pytest -q labs/09-platform-vending
```
