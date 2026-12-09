"""Deterministic, offline-testable tools partitioned by specialist domain (PAA Section 3).

Each specialist receives ONLY its own domain tools to keep context narrow and
tool trajectories clean for `adk eval` and Cloud Trace.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

_DATA = Path(__file__).resolve().parent / "market_data.json"


@lru_cache(maxsize=None)
def _data() -> dict:
    return json.loads(_DATA.read_text(encoding="utf-8"))


# --- Specialist 1: Economics Analyst tools ---------------------------------------

def estimate_staffing_cost(
    base_salary_usd: float,
    seats_24x7: int = 1,
    burden_multiplier: float = 1.43,
    ftes_per_24x7_seat: float = 4.5,
) -> dict:
    """Estimate fully burdened annual staffing cost for 24/7 data center coverage.

    Args:
        base_salary_usd: Annual base salary per technician in USD (e.g. 85000).
        seats_24x7: Number of continuous 24/7/365 positions to cover.
        burden_multiplier: Fully burdened multiplier (BLS benchmark 1.43-1.45x).
        ftes_per_24x7_seat: FTEs required per continuous seat (typically 4-5).

    Returns:
        status "ok" with loaded cost per FTE, total FTEs, and annual total; or "error".
    """
    if base_salary_usd <= 0 or seats_24x7 <= 0 or burden_multiplier < 1.0:
        return {"status": "error", "message": "Salary and seats must be positive; burden >= 1.0."}
    loaded_per_fte = round(base_salary_usd * burden_multiplier, 2)
    total_ftes = round(seats_24x7 * ftes_per_24x7_seat, 2)
    annual_total = round(loaded_per_fte * total_ftes, 2)
    return {
        "status": "ok",
        "loaded_cost_per_fte_usd": loaded_per_fte,
        "loaded_hourly_usd": round(loaded_per_fte / 2080, 2),
        "total_ftes_needed": total_ftes,
        "annual_24x7_cost_usd": annual_total,
        "note": "Staffing typically represents 15-25% of annual DC OPEX.",
    }


def compare_remote_hands_vs_fte(
    monthly_hours: float,
    remote_hands_rate_usd: float = 250.0,
    fte_base_salary_usd: float = 85000.0,
) -> dict:
    """Compare on-demand Colocation Remote/Smart Hands vs. hiring 1 dedicated loaded FTE.

    Args:
        monthly_hours: Expected monthly technician hours at the site.
        remote_hands_rate_usd: Hourly Remote/Smart Hands bill rate ($125-$400+/hr).
        fte_base_salary_usd: Annual base salary of 1 dedicated technician.

    Returns:
        status "ok" with annual comparison, crossover hours/month, and recommendation.
    """
    if monthly_hours < 0 or remote_hands_rate_usd <= 0 or fte_base_salary_usd <= 0:
        return {"status": "error", "message": "Hours must be >= 0; rate and salary > 0."}
    loaded_fte_annual = round(fte_base_salary_usd * 1.43, 2)
    remote_annual = round(monthly_hours * 12 * remote_hands_rate_usd, 2)
    crossover_hrs_mo = round(loaded_fte_annual / (12 * remote_hands_rate_usd), 1)
    rec = (
        "Dedicated FTE / MSP retainer (cheaper than hourly Remote Hands and avoids cluster downtime risk)"
        if remote_annual >= loaded_fte_annual
        else "On-demand Remote / Smart Hands (cheaper than a dedicated FTE at this monthly volume)"
    )
    return {
        "status": "ok",
        "annual_remote_hands_usd": remote_annual,
        "annual_loaded_fte_usd": loaded_fte_annual,
        "crossover_hours_per_month": crossover_hrs_mo,
        "recommendation": rec,
    }


# --- Specialist 2: Commercial Strategist tools -----------------------------------

def lookup_commercial_layer(layer: str) -> dict:
    """Look up a layer of the 2026 commercial Data Center Technician value chain.

    Args:
        layer: One of "hyperscalers", "colocation", "facilities_mep", or "pure_play_dct".

    Returns:
        status "found" with players, business model, and pay signal; or "not_found".
    """
    key = layer.strip().lower().replace("-", "_").replace(" ", "_")
    layers = _data()["commercial_layers"]
    for k, v in layers.items():
        if key == k or key in k or key in v["layer"].lower():
            return {"status": "found", **v}
    return {"status": "not_found", "query": layer, "valid_layers": list(layers.keys())}


def lookup_ma_deal(query: str) -> dict:
    """Look up verified 2025-2026 M&A deals reshaping the commercial DCT value chain.

    Args:
        query: Company name or keyword (e.g. "Eaton", "Motivair", "CBRE", "Salute", "Vertiv", or "all").

    Returns:
        status "found" with matching deal(s), or "not_found".
    """
    q = query.strip().lower()
    deals = _data()["ma_deals"]
    if q in ("", "all"):
        return {"status": "found", "deals": list(deals.values())}
    matches = [
        d for k, d in deals.items()
        if q in k or q in d["acquirer"].lower() or q in d["target"].lower()
    ]
    if matches:
        return {"status": "found", "deals": matches}
    return {"status": "not_found", "query": query, "known_deals": list(deals.keys())}


# --- Specialist 3: Public Sector Advisor tools -----------------------------------

def assess_pubsec_requirements(impact_level: str) -> dict:
    """Return verified Public Sector / Defense DCT compliance, clearance, and procurement mechanics.

    Args:
        impact_level: One of "fedramp_moderate" (or "sled"), "dod_il5" (or "il5"),
            or "dod_il6_scif" (or "il6" / "scif" / "ts_sci").

    Returns:
        status "found" with clearance, timeline, vehicles, and ops constraints; or "not_found".
    """
    q = impact_level.strip().lower().replace("-", "_").replace(" ", "_")
    levels = _data()["pubsec_levels"]
    aliases = {
        "sled": "fedramp_moderate",
        "state": "fedramp_moderate",
        "govramp": "fedramp_moderate",
        "moderate": "fedramp_moderate",
        "il5": "dod_il5",
        "cui": "dod_il5",
        "il6": "dod_il6_scif",
        "scif": "dod_il6_scif",
        "ts_sci": "dod_il6_scif",
        "secret": "dod_il6_scif",
        "top_secret": "dod_il6_scif",
    }
    target = aliases.get(q, q)
    if target in levels:
        return {"status": "found", **levels[target]}
    return {"status": "not_found", "query": impact_level, "valid_levels": list(levels.keys())}
