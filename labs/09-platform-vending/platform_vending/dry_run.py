"""Offline dry-run vend. Never shells out and never calls GCP."""

from __future__ import annotations

import json
from pathlib import Path

from .models import VendRequest
from .planner import PlanDenied, build_plan
from .policy import evaluate


def dry_run(request: dict) -> dict:
    req = VendRequest.model_validate(request)
    decision = evaluate(req)
    out = {"dry_run": True, "allowed": decision.allowed, "reasons": list(decision.reasons),
           "requires_approval": decision.requires_approval}
    try:
        plan = build_plan(req, decision)
    except PlanDenied:
        return out
    out.update(steps=list(plan.steps), slug=plan.slug, tfvars=plan.tfvars)
    return out


def dry_run_file(path: str) -> dict:
    return dry_run(json.loads(Path(path).read_text()))
