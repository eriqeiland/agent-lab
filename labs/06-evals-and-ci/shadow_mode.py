"""Phase 3 Cloud Run Shadow Mode Recorder & Go/No-Go Gate (PAA Section 4).

Supports running an agent as a tagged read-only Cloud Run revision (`--tag=shadow --no-traffic`)
alongside live human decisions:
  1. Logs each comparison as BigQuery-compatible NDJSON (newline-delimited JSON).
  2. Evaluates mechanical Go/No-Go readiness against locked Phase 2 acceptance thresholds.
  3. Exports missed shadow cases into golden `EvalCase` stubs so production misses feed
     directly back into `labs/06-evals-and-ci/`.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class ShadowRecord:
    case_id: str
    prompt: str
    human_decision: str
    shadow_decision: str
    agreed: bool
    latency_ms: int
    tokens: int


def write_bigquery_ndjson(records: Iterable[ShadowRecord], output_path: Path) -> int:
    """Write shadow comparisons as BigQuery-loadable newline-delimited JSON."""
    lines = [json.dumps(asdict(r), sort_keys=True) for r in records]
    output_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return len(lines)


def evaluate_shadow_readiness(
    records: list[ShadowRecord],
    *,
    min_cases: int = 20,
    min_agreement: float = 0.85,
    max_p95_latency_ms: int = 8000,
) -> dict:
    """Return a mechanical Go/No-Go scorecard against locked Phase 2 criteria."""
    total = len(records)
    if total == 0:
        return {"go_live": False, "reason": "no_shadow_records", "total_cases": 0}

    agreed_count = sum(1 for r in records if r.agreed)
    agreement_rate = round(agreed_count / total, 4)
    sorted_lat = sorted(r.latency_ms for r in records)
    p95_idx = min(total - 1, max(0, int(0.95 * total) - 1))
    p95_latency_ms = sorted_lat[p95_idx]
    avg_tokens = round(sum(r.tokens for r in records) / total, 1)

    blockers: list[str] = []
    if total < min_cases:
        blockers.append(f"insufficient_cases ({total} < {min_cases})")
    if agreement_rate < min_agreement:
        blockers.append(f"agreement_below_bar ({agreement_rate} < {min_agreement})")
    if p95_latency_ms > max_p95_latency_ms:
        blockers.append(f"p95_latency_exceeded ({p95_latency_ms}ms > {max_p95_latency_ms}ms)")

    return {
        "go_live": len(blockers) == 0,
        "total_cases": total,
        "agreement_rate": agreement_rate,
        "p95_latency_ms": p95_latency_ms,
        "avg_tokens": avg_tokens,
        "blockers": blockers,
    }


def export_misses_to_eval_stubs(records: Iterable[ShadowRecord]) -> list[dict]:
    """Convert failed shadow cases into ADK EvalCase stubs for hillclimbing."""
    stubs: list[dict] = []
    for r in records:
        if not r.agreed:
            stubs.append(
                {
                    "eval_id": f"shadow_miss_{r.case_id}",
                    "conversation": [
                        {
                            "invocation_id": f"{r.case_id}_turn1",
                            "user_content": {"role": "user", "parts": [{"text": r.prompt}]},
                            "final_response": {
                                "role": "model",
                                "parts": [{"text": r.human_decision}],
                            },
                        }
                    ],
                }
            )
    return stubs
