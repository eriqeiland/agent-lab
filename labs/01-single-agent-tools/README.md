# Lab 1: Single agent + tools (PAA Study Buddy)

**PAA exam section:** Section 3 — Developing custom agents (~33%)

## What's built
- `lookup_topic(name)` — explains 12 core PAA topics/services from `services.json`
- `quiz_me(section, index)` — serves scenario-based multiple-choice questions across PAA Sections 1–5 from `questions.json`
- `compare_runtimes(requirements)` — recommends Vertex AI Agent Engine vs. Cloud Run vs. GKE with trade-offs and cost/security guardrails
- **22 offline tests** in `tests/test_tools.py` (no API key or network required)

## Run it locally
```bash
cd labs/01-single-agent-tools
adk run study_buddy        # terminal chat (uses GOOGLE_API_KEY from Settings > Environment)
# or: adk web              # browser UI
```

## Stretch exercise
Add 2 more PAA scenario questions to `study_buddy/questions.json` from any weak section, then re-run `pytest -q`.
