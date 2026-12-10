"""Offline $0 CI validation for Lab 6 (PAA Section 4 — Harness Layer 4: SCORE).

Validates that the ADK EvalSet and EvalConfig conform to ADK 2.16's Pydantic
schemas, cover all 4 Harness evaluation patterns (tool use, non-deterministic
outcomes, multi-turn memory, multi-agent handoffs), and enforce strict trajectory
thresholds.
"""

from pathlib import Path

from google.adk.evaluation.eval_config import EvalConfig
from google.adk.evaluation.eval_set import EvalSet

LAB6_DIR = Path(__file__).resolve().parents[1]
EVALSET_PATH = LAB6_DIR / "dct_evalset.evalset.json"
CONFIG_PATH = LAB6_DIR / "eval_config.json"

KNOWN_TOOLS = {
    "transfer_to_agent",
    "estimate_staffing_cost",
    "compare_remote_hands_vs_fte",
    "lookup_commercial_layer",
    "lookup_ma_deal",
    "assess_pubsec_requirements",
}


def test_evalset_validates_against_adk_schema():
    eval_set = EvalSet.model_validate_json(EVALSET_PATH.read_text(encoding="utf-8"))
    assert eval_set.eval_set_id == "dct_market_advisor_v1"
    ids = [c.eval_id for c in eval_set.eval_cases]
    assert ids == [
        "p1_tool_use_economics",
        "p2_nondeterministic_ma_deal",
        "p3_multi_turn_memory",
        "p4_multi_agent_handoff_pubsec",
    ]


def test_evalset_covers_multi_turn_and_all_three_specialists():
    eval_set = EvalSet.model_validate_json(EVALSET_PATH.read_text(encoding="utf-8"))
    by_id = {c.eval_id: c for c in eval_set.eval_cases}

    # Pattern 3 must be a true multi-turn conversation (>= 2 user turns).
    assert len(by_id["p3_multi_turn_memory"].conversation) >= 2

    # Every referenced tool must exist on Lab 3, and all 3 specialists must be exercised.
    specialists_hit: set[str] = set()
    for case in eval_set.eval_cases:
        for inv in case.conversation:
            assert inv.intermediate_data and inv.intermediate_data.tool_uses
            for call in inv.intermediate_data.tool_uses:
                assert call.name in KNOWN_TOOLS, f"Unknown tool in evalset: {call.name}"
                if call.name == "transfer_to_agent":
                    specialists_hit.add(call.args["agent_name"])

    assert specialists_hit == {
        "economics_analyst",
        "commercial_strategist",
        "pubsec_advisor",
    }


def test_eval_config_enforces_trajectory_threshold():
    cfg = EvalConfig.model_validate_json(CONFIG_PATH.read_text(encoding="utf-8"))
    traj = cfg.criteria["tool_trajectory_avg_score"]
    threshold = traj.threshold if hasattr(traj, "threshold") else (
        traj["threshold"] if isinstance(traj, dict) else traj
    )
    assert threshold >= 0.8
    assert "final_response_match_v2" in cfg.criteria
