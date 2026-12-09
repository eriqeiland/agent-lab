# Lab 3: Multi-Agent Coordinator (`dct_market_advisor`)

**PAA exam sections:** Section 3 — Multi-agent coordination (~33%) & Section 4 — Cloud Trace (~22%)

## Architecture (Coordinator + 3 Narrow Specialists)
```mermaid
flowchart TD
    U["User question"] --> C["dct_coordinator (root_agent)<br/>No direct tools; routes via sub-agent descriptions"]
    C -->|"cost / crossover math"| E["economics_analyst<br/>estimate_staffing_cost, compare_remote_hands_vs_fte"]
    C -->|"value chain / M&A"| M["commercial_strategist<br/>lookup_commercial_layer, lookup_ma_deal"]
    C -->|"clearances / IL5-IL6 / SLED"| P["pubsec_advisor<br/>assess_pubsec_requirements"]
```

## Run tests (offline, \$0)
```bash
pytest -q labs/03-multi-agent-coordinator/tests
```

## Run locally
```bash
cd labs/03-multi-agent-coordinator
adk run dct_market_advisor
```
Try:
- *"If we need 60 hours/month of Smart Hands at \$250/hr, should we hire a dedicated \$90k DCT instead?"*
- *"What did Schneider Electric pay for Motivair, and why?"*
- *"What clearance and facility rules apply to a DoD IL6 data center technician?"*
