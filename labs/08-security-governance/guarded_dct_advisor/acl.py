"""Two-Stage ACL Trimming for Retrieval Pipelines (Audit F2.2).

Enforces defense-in-depth authorization before retrieved records enter an LLM context:
  - Stage 1 (Pre-filter): deterministic tenant + clearance metadata filter at query time.
  - Stage 2 (Live AuthZ): live fine-grained policy check (OpenFGA / SpiceDB / source ACL
    seam) verifying the invoking user's current entitlements on each candidate record ID.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterable

CLEARANCE_RANK: dict[str, int] = {
    "public": 0,
    "internal": 1,
    "cui_il5": 2,
    "secret_il6": 3,
}


@dataclass(frozen=True)
class CorpusRecord:
    record_id: str
    tenant_id: str
    clearance: str
    content: str


def filter_corpus_by_clearance(
    records: Iterable[CorpusRecord],
    *,
    user_tenant: str,
    user_clearance: str,
) -> list[CorpusRecord]:
    """Stage 1: Metadata pre-filter enforcing tenant isolation and clearance ceiling."""
    user_rank = CLEARANCE_RANK.get(user_clearance, -1)
    if user_rank < 0 or not user_tenant:
        return []
    return [
        r
        for r in records
        if r.tenant_id == user_tenant
        and CLEARANCE_RANK.get(r.clearance, 999) <= user_rank
    ]


def authorize_records_two_stage(
    records: Iterable[CorpusRecord],
    *,
    user_id: str,
    user_tenant: str,
    user_clearance: str,
    live_authz_check: Callable[[str, str], bool],
) -> list[CorpusRecord]:
    """Run Stage 1 metadata pre-filtering followed by Stage 2 live fine-grained AuthZ."""
    if not user_id:
        return []
    candidates = filter_corpus_by_clearance(
        records, user_tenant=user_tenant, user_clearance=user_clearance
    )
    return [r for r in candidates if live_authz_check(user_id, r.record_id)]
