#!/usr/bin/env python3
"""python3 labs/09-platform-vending/vend_dry_run.py --request examples/request.json"""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from platform_vending.dry_run import dry_run_file  # noqa: E402
from platform_vending.swarm_spec import describe  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--request", help="path to request JSON")
    p.add_argument("--describe", action="store_true", help="print swarm topology")
    a = p.parse_args()
    if a.describe:
        print(describe())
        return 0
    if not a.request:
        p.error("--request required")
    path = Path(a.request)
    if not path.is_absolute() and not path.exists():
        path = HERE / path
    res = dry_run_file(str(path))
    print(json.dumps(res, indent=2))
    return 0 if res["allowed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
