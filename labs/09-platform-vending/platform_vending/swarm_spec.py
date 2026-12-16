"""Swarm-as-a-command topology, as data."""

from __future__ import annotations

SWARM = {
    "coordinator": {
        "role": "Orchestrates the vend command; owns the final report.",
        "tools": ["delegate"],
        "reads": ["request.json"],
        "writes": [],
        "hitl_gates": ["approval above budget threshold", "any non-dry-run apply"],
    },
    "subagents": {
        "intake": {"tools": ["parse_request"], "reads": ["request.json"], "writes": [], "hitl_gates": []},
        "policy": {"tools": ["evaluate_policy"], "reads": ["request"], "writes": [], "hitl_gates": ["deny override: never allowed"]},
        "provisioner": {"tools": ["plan_vend", "terraform_plan"], "reads": ["request", "policy decision"], "writes": ["tfvars.json (local)"], "hitl_gates": ["terraform apply"]},
        "cost-guard": {"tools": ["check_budget"], "reads": ["plan"], "writes": [], "hitl_gates": ["budget above threshold"]},
        "verifier": {"tools": ["verify_plan"], "reads": ["plan", "tfvars.json"], "writes": [], "hitl_gates": []},
    },
}


def describe() -> str:
    lines = [f"coordinator: {SWARM['coordinator']['role']}"]
    c = SWARM["coordinator"]
    lines.append(f"  tools={c['tools']} reads={c['reads']} writes={c['writes']} hitl={c['hitl_gates']}")
    for name, s in SWARM["subagents"].items():
        lines.append(f"- {name}: tools={s['tools']} reads={s['reads']} writes={s['writes']} hitl={s['hitl_gates']}")
    return "\n".join(lines)
