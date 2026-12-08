# Lab 1: Single agent + tools (PAA Study Buddy)

**PAA exam section:** Section 3 — Developing custom agents (~33%)

## Run it locally
```bash
cd labs/01-single-agent-tools
adk run study_buddy        # terminal chat (uses GOOGLE_API_KEY from Settings > Environment)
# or: adk web              # browser UI
```

## Run tests (offline, no key needed)
```bash
pytest -q
```

## Exercises (done when all 3 tools have tests + ADR-001 updated)
1. **Inspect** `study_buddy/tools.py` and `study_buddy/agent.py`. Notice how ADK turns
   type hints + docstrings into the tool schema.
2. **Add `quiz_me(section: str) -> dict`:** create `study_buddy/questions.json` with
   scenario questions across PAA Sections 1–5. Return `{"status", "section", "question",
   "options", "answer_index", "explanation"}`.
3. **Add `compare_runtimes(requirements: str) -> dict`:** recommend **Agent Engine
   (Agent Runtime)**, **Cloud Run**, or **GKE** based on constraints (managed sessions,
   scale-to-zero HTTP, untrusted code sandbox, GPU).
4. **Test first** in `tests/test_tools.py`, register both tools in `agent.py`, and run
   `pytest -q` plus a live `adk run study_buddy` session.
