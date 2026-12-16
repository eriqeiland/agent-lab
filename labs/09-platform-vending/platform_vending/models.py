"""Strictly bounded request model for the project-vending command."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class VendRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    requester: str = Field(pattern=r"^[A-Za-z0-9._+-]{1,64}@[A-Za-z0-9.-]{1,100}$")
    team: str = Field(pattern=r"^[a-z][a-z0-9-]{2,29}$")
    env: Literal["dev", "test", "prod"]
    cost_center: str = Field(pattern=r"^CC-[0-9]{4}$")
    machine_tier: Literal["small", "medium", "large", "gpu"]
    budget_usd: float = Field(gt=0, le=100_000)
    ttl_days: int = Field(ge=1, le=365)
    region: str = Field(default="us-central1", pattern=r"^[a-z]+-[a-z]+[0-9]$")
    justification: str = Field(min_length=10, max_length=500)
