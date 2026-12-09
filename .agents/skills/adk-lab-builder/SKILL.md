---
name: adk-lab-builder
description: Build, test, and document a new Google ADK lab in eriqeiland/agent-lab following PAA Certification and Harness Engineering (Learn -> Guard -> Review -> Score) best practices.
---

# ADK Lab Builder Skill

Use this skill when adding or modifying a lab under `labs/` in `eriqeiland/agent-lab`.

## 1. Structure Every Lab Consistently
```
labs/<NN>-<slug>/
├── README.md
├── <package_name>/
│   ├── __init__.py       # exports root_agent
│   ├── agent.py          # default model: gemini-3.5-flash-lite
│   └── tools.py          # narrow, typed, deterministic tools
└── tests/
    ├── conftest.py       # adds lab dir to sys.path
    └── test_<slug>.py    # $0 offline unit/topology/security tests
```

## 2. Architecture & Security Checklist
- Default model is `os.getenv("LAB<N>_MODEL", "gemini-3.5-flash-lite")`.
- Keep toolsets narrow and disjoint across sub-agents; coordinators hold 0 tools.
- Never hardcode secrets, real SSNs, or personal emails; synthesize red-team test fixtures programmatically so the CI Zone-0 scanner stays green.
- Add a 1-page ADR in `docs/adr/` explaining the trade-off and PAA exam mapping.

## 3. Verification Before Opening a PR
1. `python3 -m pytest -q` — all labs pass offline; test count increases (never decreases).
2. `shellcheck -x scripts/*.sh` — clean.
3. Live `adk run labs/<NN>-<slug>/<package_name>` smoke test with at least one happy-path and one edge/adversarial prompt.
4. Remove `.adk/`, `__pycache__/`, `.pytest_cache/` before committing.
5. Update root `README.md` status table and fill out `.github/pull_request_template.md`.
