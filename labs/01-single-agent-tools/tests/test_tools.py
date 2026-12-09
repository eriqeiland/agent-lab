"""Offline tests for Lab 1 (PAA study buddy). No network or API key needed."""

import pytest

from study_buddy.tools import _questions, _services, compare_runtimes, lookup_topic, quiz_me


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


@pytest.mark.parametrize("sec", ["1", "2", "3", "4", "5", "all", "Section 3"])
def test_quiz_me_covers_all_sections(sec):
    r = quiz_me(sec)
    assert r["status"] == "ok"
    assert len(r["options"]) == 4
    assert 0 <= r["answer_index"] < 4
    assert r["explanation"]


def test_quiz_me_wraps_index_and_handles_invalid():
    q0 = quiz_me("3", index=0)
    q_wrap = quiz_me("3", index=q0["total_in_section"])
    assert q0["id"] == q_wrap["id"]
    bad = quiz_me("99")
    assert bad["status"] == "not_found"
    assert "1" in bad["valid_sections"]


def test_question_bank_has_all_five_sections():
    sections = {q["section"] for q in _questions()}
    assert sections == {"1", "2", "3", "4", "5"}


@pytest.mark.parametrize(
    "req,expected",
    [
        ("run untrusted agent code in a sandbox with GPUs", "GKE"),
        ("ADK agent with managed sessions and no Dockerfiles", "Agent Engine"),
        ("stateless MCP server container that scales to zero", "Cloud Run"),
    ],
)
def test_compare_runtimes_recommendations(req, expected):
    r = compare_runtimes(req)
    assert r["status"] == "recommended"
    assert expected in r["recommended"]
    assert r["tradeoffs"] and r["cost_and_security_check"]


def test_compare_runtimes_clarifies_ambiguous_or_empty():
    assert compare_runtimes("")["status"] == "clarify"
    assert compare_runtimes("something nice")["status"] == "clarify"


def test_agent_wiring():
    from study_buddy.agent import root_agent

    assert {t.__name__ for t in root_agent.tools} == {
        "lookup_topic",
        "quiz_me",
        "compare_runtimes",
    }
    assert "professional agentic architect" in root_agent.instruction.lower()
    assert "never run commands" in root_agent.instruction.lower()
