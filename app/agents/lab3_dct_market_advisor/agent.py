"""ADK Web UI entrypoint exposing Lab 3 (`dct_market_advisor`) with shared runtime guardrails."""

import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parents[3]
for _rel in ("labs/03-multi-agent-coordinator", "labs/08-security-governance"):
    _p = str(_REPO / _rel)
    if _p not in sys.path:
        sys.path.insert(0, _p)

from dct_market_advisor.agent import root_agent as _base_agent  # noqa: E402
from guarded_dct_advisor.guardrails import after_model_guard, before_model_guard  # noqa: E402

root_agent = _base_agent.model_copy(
    update={
        "before_model_callback": before_model_guard,
        "after_model_callback": after_model_guard,
    }
)

__all__ = ["root_agent"]
