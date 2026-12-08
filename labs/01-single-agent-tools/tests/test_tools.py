"""Offline tests for Lab 1 (PAA study buddy). No network or API key needed."""

import pytest

from study_buddy.tools import _services, lookup_topic


@pytest.mark.parametrize("q", ["ADK", "mcp", "Cloud Run", "CloudRun", "Model Armor", "a2a?"])
def test_lookup_found(q):
    r = lookup_topic(q)
    assert r["status"] == "found"
    assert r["section"] and r["what"] and r["exam_note"]


def test_lookup_not_found_lists_known():
    r = lookup_topic("Quantum Bucket")
    assert r["status"] == "not_found"
    assert "Agent Development Kit (ADK)" in r["known"]


def test_every_topic_has_all_fields():
    for entry in _services().values():
        assert set(entry) == {"name", "section", "what", "use_when", "exam_note"}


def test_agent_wiring():
    from study_buddy.agent import root_agent

    assert {t.__name__ for t in root_agent.tools} == {"lookup_topic"}
    assert "professional agentic architect" in root_agent.instruction.lower()
    assert "never run commands" in root_agent.instruction.lower()
