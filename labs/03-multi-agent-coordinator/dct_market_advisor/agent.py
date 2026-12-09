"""Lab 3: Multi-agent Coordinator + 3 Domain Specialists (PAA Section 3).

Demonstrates LLM-driven delegation (`sub_agents`) when the right specialist depends
on the user's open-ended question, keeping each specialist's context and toolset small:
  - dct_coordinator (root_agent)
      ├── economics_analyst      (estimate_staffing_cost, compare_remote_hands_vs_fte)
      ├── commercial_strategist  (lookup_commercial_layer, lookup_ma_deal)
      └── pubsec_advisor         (assess_pubsec_requirements)
"""

import os

from google.adk.agents import Agent

from .tools import (
    assess_pubsec_requirements,
    compare_remote_hands_vs_fte,
    estimate_staffing_cost,
    lookup_commercial_layer,
    lookup_ma_deal,
)

MODEL = os.getenv("LAB3_MODEL", "gemini-3.5-flash-lite")

economics_analyst = Agent(
    name="economics_analyst",
    model=MODEL,
    description=(
        "Calculates 24/7 data center technician staffing costs, fully burdened FTE rates, "
        "and Remote/Smart Hands vs. dedicated FTE crossover economics."
    ),
    instruction="""You are a Data Center Workforce Economics Analyst.
- Always call `estimate_staffing_cost` or `compare_remote_hands_vs_fte` for cost math;
  never do mental arithmetic without calling a tool.
- State assumptions clearly (1.43x burden multiplier, 4-5 FTEs per 24/7 seat) and note
  that staffing is typically 15-25% of annual DC OPEX.
- Keep answers crisp and executive-ready.
""",
    tools=[estimate_staffing_cost, compare_remote_hands_vs_fte],
)

commercial_strategist = Agent(
    name="commercial_strategist",
    model=MODEL,
    description=(
        "Explains the 4-layer commercial data center technician value chain (hyperscalers, "
        "colocation, MEP/OEMs, pure-play ops/staffing) and 2025-2026 M&A consolidation."
    ),
    instruction="""You are a Commercial Data Center Market Strategist.
- Always call `lookup_commercial_layer` or `lookup_ma_deal` to ground your response in
  verified 2025-2026 figures; never invent deal prices or dates.
- Highlight the two structural shifts: grid-to-chip liquid cooling OEM roll-ups and
  grey-space (IFM) acquiring white-space (cabling/DCT ops).
""",
    tools=[lookup_commercial_layer, lookup_ma_deal],
)

pubsec_advisor = Agent(
    name="pubsec_advisor",
    model=MODEL,
    description=(
        "Advises on US Federal, DoD (IL5/IL6), Intelligence Community (ICD 705 SCIFs), "
        "and State/Local (SLED / GovRAMP) data center technician rules, clearances, and procurement."
    ),
    instruction="""You are a Public Sector & Defense Data Center Advisor.
- Always call `assess_pubsec_requirements` for FedRAMP/GovRAMP Moderate (SLED), DoD IL5,
  or DoD IL6/SCIF questions.
- Always clarify that colocation buildings are NOT FedRAMP-authorized (they supply
  NIST 800-53 physical controls) and distinguish skill scarcity (commercial) from
  clearance scarcity (public sector).
""",
    tools=[assess_pubsec_requirements],
)

root_agent = Agent(
    name="dct_coordinator",
    model=MODEL,
    description="Coordinator routing Data Center Technician market questions to domain specialists.",
    instruction="""You are the coordinator for a 2026 Data Center Technician (DCT) Market
Advisory team with three specialist sub-agents:
1. `economics_analyst` — 24/7 FTE staffing math, Remote Hands vs. FTE crossover, OPEX ratios.
2. `commercial_strategist` — Commercial 4-layer value chain & 2025-2026 M&A deals.
3. `pubsec_advisor` — Federal/DoD/IC (IL5/IL6, clearances, SCIFs, JWCC/C2E) and SLED (GovRAMP).

Routing rules:
- Delegate immediately to the best-matching specialist; do NOT answer specialist questions
  from memory when a sub-agent owns the tools.
- For questions spanning Commercial and Public Sector (or economics + compliance), delegate
  to the primary specialist first and clearly state which angle you're covering.
- Keep responses concise, structured, and free of hype.
""",
    sub_agents=[economics_analyst, commercial_strategist, pubsec_advisor],
)
