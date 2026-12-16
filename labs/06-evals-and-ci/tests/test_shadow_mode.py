"""Offline tests for Phase 3 Cloud Run Shadow Mode & Go/No-Go Gate."""

import importlib.util
import json
import sys
from pathlib import Path

LAB6_DIR = Path(__file__).resolve().parents[1]


def _load_shadow():
    spec = importlib.util.spec_from_file_location("shadow_mode", LAB6_DIR / "shadow_mode.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_shadow_readiness_go_and_no_go(tmp_path):
    sm = _load_shadow()
    records = [
        sm.ShadowRecord(
            case_id=f"c{i}",
            prompt=f"Question {i}",
            human_decision="Hire 1 FTE",
            shadow_decision="Hire 1 FTE" if i < 18 else "Use Remote Hands",
            agreed=(i < 18),
            latency_ms=1200 + i * 50,
            tokens=3800,
        )
        for i in range(20)
    ]

    # 18/20 = 0.90 >= 0.85 -> GO LIVE.
    go = sm.evaluate_shadow_readiness(records, min_cases=20, min_agreement=0.85)
    assert go["go_live"] is True
    assert go["agreement_rate"] == 0.9
    assert go["blockers"] == []

    # Stricter 0.95 bar -> NO-GO with explicit blocker.
    nogo = sm.evaluate_shadow_readiness(records, min_cases=20, min_agreement=0.95)
    assert nogo["go_live"] is False
    assert any("agreement_below_bar" in b for b in nogo["blockers"])

    # BigQuery NDJSON export writes 1 valid JSON object per line.
    out = tmp_path / "shadow.ndjson"
    written = sm.write_bigquery_ndjson(records, out)
    assert written == 20
    parsed = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert len(parsed) == 20 and parsed[0]["case_id"] == "c0"
    # Raw prompts are never written by default (PII); a stable hash is.
    assert all("prompt" not in row and len(row["prompt_sha256"]) == 64 for row in parsed)
    sm.write_bigquery_ndjson(records, out, include_prompt=True)
    assert json.loads(out.read_text(encoding="utf-8").splitlines()[0])["prompt"] == "Question 0"

    # Misses export cleanly into ADK EvalCase stubs.
    stubs = sm.export_misses_to_eval_stubs(records)
    assert [s["eval_id"] for s in stubs] == ["shadow_miss_c18", "shadow_miss_c19"]
