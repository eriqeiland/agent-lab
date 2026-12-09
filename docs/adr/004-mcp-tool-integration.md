# ADR-004: Connecting ADK agents to hosted MCP servers (Developer Knowledge MCP)

- **Date:** 2026-12-08
- **Status:** Accepted
- **PAA exam section:** Section 2 — Coding agents (~17%) & Section 3 — Custom agents (~33%)

## Context
Hardcoding documentation snippets into JSON files (as in Lab 1) works for static study
cards, but drifts quickly as Google Cloud APIs and compliance scopes evolve. Wrapping
every Google API as custom Python functions duplicates schemas and maintenance across
coding agents (Antigravity / Gemini CLI) and custom runtime agents (ADK).

## Decision
Connect ADK agents to Google's official **Developer Knowledge MCP server**
(`https://developerknowledge.googleapis.com/mcp`) using `McpToolset` +
`StreamableHTTPConnectionParams`:
1. **ADC over API keys:** Authenticate with short-lived OAuth2 tokens via Application
   Default Credentials (`google.auth.default()`) + `X-goog-user-project` header,
   eliminating static API keys.
2. **Explicit `tool_filter`:** Restrict exposed tools to `search_documents`,
   `get_documents`, and `answer_query` (least-privilege tool surface).
3. **Offline testability:** Isolate header/toolset construction in `mcp_config.py` with
   injectable `token` so CI runs `pytest` with zero network calls or credentials.
4. **VPC-SC networking note:** `developerknowledge.googleapis.com` is **not** supported
   on `restricted.googleapis.com` (`199.36.153.4/30`). Inside a VPC-SC perimeter, route
   it via Private Google Access (`private.googleapis.com` / `199.36.153.8/30`) using a
   Cloud DNS response policy.

## Alternatives considered
| Option | Pros | Cons | Why not (for now) |
|---|---|---|---|
| Static JSON docs (Lab 1 pattern) | 100% offline, deterministic | Drifts when GCP launches/changes features | Keep for exam flashcards; use MCP for live docs |
| Custom Python REST client | Full control over field masks & byte limits | Extra boilerplate & schema maintenance | Unnecessary unless custom metadata filtering is required |

## Consequences
- **Good:** Always-current authoritative Markdown citations (`documents/...`), zero
  scraping, same MCP protocol shared across Antigravity and ADK.
- **Trade-offs / risks:** Remote network dependency + per-project quota (instruction
  includes 429 fallback from `answer_query` to `search_documents` + `get_documents`).
- **How we verify it:** Offline tests in `labs/04-mcp-tools/tests/test_mcp_agent.py` +
  live `adk run docs_architect` against `antigrav-homelab`.
