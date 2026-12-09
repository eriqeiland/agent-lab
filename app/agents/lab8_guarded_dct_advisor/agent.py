"""ADK Web UI entrypoint exposing Lab 8 (`guarded_dct_advisor`)."""

import sys
from pathlib import Path

_LAB_DIR = Path(__file__).resolve().parents[3] / "labs" / "08-security-governance"
if str(_LAB_DIR) not in sys.path:
    sys.path.insert(0, str(_LAB_DIR))

from guarded_dct_advisor.agent import root_agent  # noqa: E402

__all__ = ["root_agent"]
