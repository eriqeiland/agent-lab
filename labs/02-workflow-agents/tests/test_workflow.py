"""Offline tests for Lab 2 (SequentialAgent + LoopAgent). No API key needed."""

from types import SimpleNamespace

from google.adk.agents import LoopAgent, SequentialAgent

from arch_review_pipeline.agent import critic, drafter, researcher, review_loop, root_agent
from arch_review_pipeline.tools import PAA_RUBRIC, approve_design


def test_pipeline_topology():
    assert isinstance(root_agent, SequentialAgent)
    assert [a.name for a in root_agent.sub_agents] == [
        "requirements_researcher",
        "critique_revise_loop",
    ]
    assert isinstance(review_loop, LoopAgent)
    assert review_loop.max_iterations == 3
    assert [a.name for a in review_loop.sub_agents] == [
        "architecture_drafter",
        "architecture_critic",
    ]


def test_state_handoff_keys():
    assert researcher.output_key == "architecture_brief"
    assert drafter.output_key == "architecture_draft"
    assert critic.output_key == "review_feedback"
    assert "{architecture_brief}" in drafter.instruction
    assert "{review_feedback?}" in drafter.instruction
    assert "{architecture_draft}" in critic.instruction


def test_approve_design_sets_escalate():
    fake_ctx = SimpleNamespace(actions=SimpleNamespace(escalate=False))
    res = approve_design("All 5 PAA rubric items covered.", fake_ctx)
    assert res == {"status": "approved", "summary": "All 5 PAA rubric items covered."}
    assert fake_ctx.actions.escalate is True


def test_rubric_and_critic_tool_wiring():
    assert len(PAA_RUBRIC) == 5
    assert {t.__name__ for t in critic.tools} == {"approve_design"}
