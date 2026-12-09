"""ADK Web UI entrypoint exposing Lab 3 (`dct_market_advisor`)."""

import sys
from pathlib import Path

_LAB_DIR = Path(__file__).resolve().parents[3] / "labs" / "03-multi-agent-coordinator"
if str(_LAB_DIR) not in sys.path:
    sys.path.insert(0, str(_LAB_DIR))

from dct_market_advisor.agent import root_agent  # noqa: E402

__all__ = ["root_agent"]
