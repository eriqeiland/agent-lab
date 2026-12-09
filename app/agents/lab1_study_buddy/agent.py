"""ADK Web UI entrypoint exposing Lab 1 (`study_buddy`)."""

import sys
from pathlib import Path

_LAB_DIR = Path(__file__).resolve().parents[3] / "labs" / "01-single-agent-tools"
if str(_LAB_DIR) not in sys.path:
    sys.path.insert(0, str(_LAB_DIR))

from study_buddy.agent import root_agent  # noqa: E402

__all__ = ["root_agent"]
