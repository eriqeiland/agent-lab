"""Turn an approved request into an ordered VendPlan + tfvars JSON (no GCP calls)."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

from .models import VendRequest
from .policy import MAX_BUDGET_USD, PolicyDecision, evaluate

MACHINE_TYPES = {"small": "e2-standard-4", "medium": "e2-standard-8", "large": "e2-standard-16"}
STEPS = (
    "validate",
    "create_project",
    "enable_apis",
    "network",
    "workstation_cluster_config",
    "iam",
    "budget",
    "register",
    "notify",
)
# Placeholders only; real values are injected by the operator at apply time.
PLACEHOLDER_FOLDER = "folders/000000000000"
PLACEHOLDER_BILLING = "000000-000000-000000"


@dataclass(frozen=True)
class VendPlan:
    slug: str
    steps: tuple[str, ...]
    requires_approval: bool
    tfvars: dict


class PlanDenied(Exception):
    def __init__(self, reasons):
        super().__init__("; ".join(reasons))
        self.reasons = tuple(reasons)


def slugify(req: VendRequest) -> str:
    base = re.sub(r"[^a-z0-9-]", "-", f"{req.team}-{req.env}".lower())
    return base[:30].strip("-")


def build_plan(req: VendRequest, decision: PolicyDecision | None = None) -> VendPlan:
    decision = decision or evaluate(req)
    if not decision.allowed:
        raise PlanDenied(decision.reasons)
    slug = slugify(req)
    digest = hashlib.sha256(f"{req.requester}|{req.team}|{req.env}|{req.cost_center}".encode()).hexdigest()[:6]
    project_id = f"ws-{slug}"[:20].rstrip("-") + f"-{digest}"  # <= 27 chars
    tfvars = {
        "billing_account": PLACEHOLDER_BILLING,
        "max_budget_cap": MAX_BUDGET_USD,
        "projects": {
            slug: {
                "project_id": project_id,
                "folder_id": PLACEHOLDER_FOLDER,
                "owner": req.requester.split("@")[0],
                "cost_center": req.cost_center.lower(),
                "env": req.env,
                "vend_request_id": f"req-{digest}",
                "budget_cap": req.budget_usd,
                "region": req.region,
                "machine_type": MACHINE_TYPES[req.machine_tier],
                "developer_members": [f"user:{req.requester}"],
            }
        },
    }
    return VendPlan(slug, STEPS, decision.requires_approval, tfvars)
