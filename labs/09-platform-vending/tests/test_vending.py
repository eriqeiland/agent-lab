import json
import re
import subprocess
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

from platform_vending import dry_run as dr
from platform_vending.agent import before_tool_guard
from platform_vending.models import VendRequest
from platform_vending.planner import STEPS, PlanDenied, build_plan
from platform_vending.policy import evaluate
from platform_vending.swarm_spec import SWARM, describe

LAB = Path(__file__).resolve().parents[1]
BASE = json.loads((LAB / "examples" / "request.json").read_text())


def req(**kw):
    return VendRequest.model_validate({**BASE, **kw})


def test_happy_path_allowed():
    d = evaluate(req())
    assert d.allowed and not d.requires_approval


def test_prod_denied():
    d = evaluate(req(env="prod"))
    assert not d.allowed and "prod" in d.reasons[0]


def test_budget_cap_denied():
    assert not evaluate(req(budget_usd=900)).allowed


def test_ttl_max_denied():
    assert not evaluate(req(ttl_days=120)).allowed


def test_region_denied():
    assert not evaluate(req(region="asia-east1")).allowed


def test_gpu_tier_denied():
    assert not evaluate(req(machine_tier="gpu")).allowed


def test_approval_threshold():
    assert not evaluate(req(budget_usd=300)).requires_approval
    d = evaluate(req(budget_usd=301))
    assert d.allowed and d.requires_approval


def test_model_bounds():
    for bad in ({"budget_usd": 0}, {"ttl_days": 0}, {"team": "X"}, {"extra": 1}, {"justification": "short"}):
        with pytest.raises(ValidationError):
            req(**bad)


def test_tfvars_shape_and_steps():
    plan = build_plan(req())
    assert plan.steps == STEPS and STEPS[0] == "validate" and STEPS[-1] == "notify"
    assert plan.tfvars["billing_account"] and "max_budget_cap" in plan.tfvars
    (slug, p), = plan.tfvars["projects"].items()
    required = {"project_id", "folder_id", "owner", "cost_center", "env", "vend_request_id", "budget_cap"}
    assert required <= set(p)
    assert set(p) <= required | {"region", "machine_type", "developer_members"}
    assert re.fullmatch(r"[a-z][a-z0-9-]{4,28}[a-z0-9]", p["project_id"])
    json.dumps(plan.tfvars)


def test_plan_denied_raises():
    with pytest.raises(PlanDenied):
        build_plan(req(env="prod"))


def test_no_real_ids_in_output():
    s = json.dumps(dr.dry_run(BASE))
    assert "folders/000000000000" in s and "000000-000000-000000" in s
    assert not re.search(r"folders/(?!0+\b)\d+", s)
    assert not re.search(r"AIza|-----BEGIN", s)


def test_dry_run_never_shells_out(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("shell out attempted")

    monkeypatch.setattr(subprocess, "run", boom)
    monkeypatch.setattr(subprocess, "Popen", boom)
    assert dr.dry_run(BASE)["dry_run"] is True


def test_swarm_spec_and_guard():
    assert set(SWARM["subagents"]) == {"intake", "policy", "provisioner", "cost-guard", "verifier"}
    assert "provisioner" in describe()

    class T:
        name = "terraform_apply"

    assert before_tool_guard(T(), {}, None)["error"]


def test_cli():
    out = subprocess.run([sys.executable, str(LAB / "vend_dry_run.py"), "--request",
                          str(LAB / "examples/request.json")], capture_output=True, text=True)
    assert out.returncode == 0 and json.loads(out.stdout)["allowed"]
