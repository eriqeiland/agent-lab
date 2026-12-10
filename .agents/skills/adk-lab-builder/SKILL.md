---
name: adk-lab-builder
description: Build, test, document, and privately deploy Google ADK labs and a unified ADK Web UI to Cloud Run with IAP in eriqeiland/agent-lab following PAA Certification and Harness Engineering (Learn -> Guard -> Review -> Score) best practices.
---

# ADK Lab Builder & Private Cloud Run UI Skill

Use this skill when adding a lab under `labs/` or updating the unified ADK Web UI (`app/agents/` + `Dockerfile`) in `eriqeiland/agent-lab`.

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

## 3. Unified ADK Web UI on Private Cloud Run + IAP (`app/agents/`)
When adding a lab to the unified `agent-lab-ui` container:
1. **Non-colliding wrapper folder:** Create `app/agents/lab<N>_<slug>/` (never reuse the bare package name from `labs/`, or `sys.modules` shadows it).
2. **Must include `agent.py`:** ADK's `AgentLoader` requires `agent.py` exporting `root_agent` inside each subfolder (`__init__.py` alone causes `/list-apps` to return `[]`).
3. **Offline discovery test:** Assert `AgentLoader("app/agents").list_agents()` and `load_agent(name)` in `app/tests/test_ui_discovery.py`.
4. **Hardened `Dockerfile`:** Non-root `USER appuser`, `google-adk[otel]==2.16.0`, `--no-reload`, `--no_use_local_storage`, `--otel_to_cloud`, `--max_llm_calls 25`, and never pass `--logo-text` without `--logo-image-url`.
5. **Private Cloud Run deploy (deployer SA):**
   ```bash
   gcloud run deploy agent-lab-ui \
     --source . --project=antigrav-homelab --region=us-central1 --port=8080 \
     --no-allow-unauthenticated \
     --service-account=agent-lab-runtime@antigrav-homelab.iam.gserviceaccount.com \
     --max-instances=2 --memory=1Gi \
     --set-secrets=GOOGLE_API_KEY=google-api-key:latest \
     --set-env-vars=GOOGLE_GENAI_USE_VERTEXAI=FALSE,GOOGLE_CLOUD_PROJECT=antigrav-homelab,GOOGLE_CLOUD_LOCATION=us-central1
   ```
6. **Least-privilege Owner step (IAP or Cloud Shell proxy):** The deployer SA (`make-it-yours-ops`) intentionally lacks `run.services.setIamPolicy`. The human project Owner enables direct browser sign-in via native Cloud Run IAP (no Load Balancer needed):
   ```bash
   gcloud services enable iap.googleapis.com --project=antigrav-homelab
   gcloud run services update agent-lab-ui --region=us-central1 --project=antigrav-homelab --iap
   gcloud iap web add-iam-policy-binding \
     --resource-type=cloud-run --region=us-central1 --service=agent-lab-ui \
     --project=antigrav-homelab \
     --member="domain:eriqeiland.com" --role="roles/iap.httpsResourceAccessor"
   ```
   Or access privately without IAP using Cloud Shell:
   ```bash
   gcloud run services proxy agent-lab-ui --region=us-central1 --project=antigrav-homelab --port=8080
   # Then click Cloud Shell Web Preview -> Preview on port 8080
   ```

## 4. Verification & Steps to Reproduce (STR) Before Opening a PR
1. `python3 -m pytest -q` — all labs + `AgentLoader` UI tests pass offline; test count increases (never decreases).
2. `shellcheck -x scripts/*.sh` — clean.
3. Live check (`adk run` or authenticated Cloud Run `/list-apps` + `/dev-ui/` + unauthenticated `HTTP 403`).
4. Remove `.adk/`, `__pycache__/`, `.pytest_cache/` before committing.
5. Update root `README.md` status table and include exact copy-pasteable **Steps to Reproduce (STR)** commands in the PR description.
