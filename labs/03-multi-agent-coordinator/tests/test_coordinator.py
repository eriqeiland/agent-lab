"""Offline unit tests for Lab 3 (Multi-agent Coordinator + 3 Specialists). No API key needed."""

import pytest

from dct_market_advisor.agent import (
    commercial_strategist,
    economics_analyst,
    pubsec_advisor,
    root_agent,
)
from dct_market_advisor.tools import (
    assess_pubsec_requirements,
    compare_remote_hands_vs_fte,
    estimate_staffing_cost,
    lookup_commercial_layer,
    lookup_ma_deal,
)


def test_coordinator_topology_and_tool_isolation():
    assert root_agent.name == "dct_coordinator"
    assert root_agent.tools == []
    assert [a.name for a in root_agent.sub_agents] == [
        "economics_analyst",
        "commercial_strategist",
        "pubsec_advisor",
    ]
    # Every specialist has a non-empty description (required for LLM delegation) and disjoint tools.
    seen_tools: set[str] = set()
    for sub in root_agent.sub_agents:
        assert sub.description and len(sub.description) > 20
        names = {t.__name__ for t in sub.tools}
        assert names and names.isdisjoint(seen_tools)
        seen_tools |= names
    assert seen_tools == {
        "estimate_staffing_cost",
        "compare_remote_hands_vs_fte",
        "lookup_commercial_layer",
        "lookup_ma_deal",
        "assess_pubsec_requirements",
    }


def test_economics_tools():
    r = estimate_staffing_cost(base_salary_usd=100000, seats_24x7=1)
    assert r["status"] == "ok"
    assert r["loaded_cost_per_fte_usd"] == 143000.0
    assert r["annual_24x7_cost_usd"] == 643500.0
    assert estimate_staffing_cost(-1)["status"] == "error"

    low = compare_remote_hands_vs_fte(monthly_hours=10, remote_hands_rate_usd=250)
    high = compare_remote_hands_vs_fte(monthly_hours=80, remote_hands_rate_usd=250)
    assert low["status"] == "ok" and "Remote / Smart Hands" in low["recommendation"]
    assert high["status"] == "ok" and "Dedicated FTE" in high["recommendation"]


@pytest.mark.parametrize("layer", ["hyperscalers", "colocation", "facilities_mep", "pure_play_dct"])
def test_commercial_layers_found(layer):
    r = lookup_commercial_layer(layer)
    assert r["status"] == "found" and r["players"] and r["model"]


def test_ma_deals_lookup():
    r = lookup_ma_deal("Motivair")
    assert r["status"] == "found"
    assert "$850M" in r["deals"][0]["value"]
    assert len(lookup_ma_deal("all")["deals"]) == 5
    assert lookup_ma_deal("UnknownCorp")["status"] == "not_found"


@pytest.mark.parametrize("lvl", ["sled", "fedramp_moderate", "il5", "il6", "scif"])
def test_pubsec_levels(lvl):
    r = assess_pubsec_requirements(lvl)
    assert r["status"] == "found" and r["clearance"] and r["vehicles"]
