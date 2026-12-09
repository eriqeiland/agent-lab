# Lab 4: Tools via MCP (Google Developer Knowledge MCP)

**PAA exam sections:** Section 2 (Coding agents & MCP, ~17%) & Section 3 (Custom agents, ~33%)

## What it does
Connects an ADK agent (`docs_architect`) directly to Google's official hosted MCP server:
- **Endpoint:** `https://developerknowledge.googleapis.com/mcp`
- **Auth:** Application Default Credentials (ADC) + `X-goog-user-project` (zero hardcoded API keys)
- **Tools (least-privilege filter):** `search_documents`, `get_documents`, `answer_query`

## Prerequisite (free)
```bash
gcloud services enable developerknowledge.googleapis.com --project="$GCP_PROJECT_ID"
```

## Run tests (offline, no network or credentials needed)
```bash
pytest -q labs/04-mcp-tools/tests
```

## Run live
```bash
cd labs/04-mcp-tools
adk run docs_architect
```
Ask it: *"How does VPC Service Controls handle developerknowledge.googleapis.com? Cite your sources."*
