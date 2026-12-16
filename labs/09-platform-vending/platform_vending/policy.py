"""Pure, deterministic policy checks. No I/O."""

from __future__ import annotations

from dataclasses import dataclass, field

from .models import VendRequest

MAX_BUDGET_USD = 500.0  # mirrors terraform/project-vending max_budget_cap
APPROVAL_THRESHOLD_USD = 300.0
MAX_TTL_DAYS = 90
ALLOWED_REGIONS = frozenset({"us-central1", "us-east1", "europe-west1"})
ALLOWED_TIERS = frozenset({"small", "medium", "large"})  # gpu needs platform team
SELF_SERVICE_ENVS = frozenset({"dev", "test"})


@dataclass(frozen=True)
class PolicyDecision:
    allowed: bool
    reasons: tuple[str, ...] = field(default_factory=tuple)
    requires_approval: bool = False


def evaluate(req: VendRequest) -> PolicyDecision:
    deny: list[str] = []
    if req.env not in SELF_SERVICE_ENVS:
        deny.append(f"env '{req.env}' is not self-service")
    if req.budget_usd > MAX_BUDGET_USD:
        deny.append(f"budget {req.budget_usd} exceeds cap {MAX_BUDGET_USD}")
    if req.ttl_days > MAX_TTL_DAYS:
        deny.append(f"ttl {req.ttl_days}d exceeds max {MAX_TTL_DAYS}d")
    if req.region not in ALLOWED_REGIONS:
        deny.append(f"region '{req.region}' not allowed")
    if req.machine_tier not in ALLOWED_TIERS:
        deny.append(f"machine tier '{req.machine_tier}' not in allow-list")
    if deny:
        return PolicyDecision(False, tuple(deny))
    needs = req.budget_usd > APPROVAL_THRESHOLD_USD
    reasons = (
        (f"budget above {APPROVAL_THRESHOLD_USD}: human approval required",)
        if needs
        else ("all checks passed",)
    )
    return PolicyDecision(True, reasons, needs)
