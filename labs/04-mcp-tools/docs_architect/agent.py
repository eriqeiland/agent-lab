"""Lab 4: ADK agent connected to Google's official Developer Knowledge MCP server.

PAA exam sections: Section 2 (MCP configuration, 17%) & Section 3 (Custom agents, 33%).
"""

import os

from google.adk.agents import Agent

from .mcp_config import build_dev_knowledge_toolset

INSTRUCTION = """You are a Google Cloud Documentation Architect backed by the official
Google Developer Knowledge MCP server (search_documents, get_documents, answer_query).

Rules:
- ALWAYS verify Google Cloud, ADK, Firebase, or Antigravity answers with the MCP tools
  before replying; do not rely on memory for flags, endpoints, or compliance scope.
- Never guess or fabricate `documents/...` resource names — only pass exact resource
  names returned by `search_documents` or `answer_query` into `get_documents`.
- Cite the authoritative `documents/...` source names in every answer.
- If `answer_query` hits a 429 quota error, fall back to `search_documents` + `get_documents`.
- Never run commands or modify cloud resources; you research and advise only.
"""


def create_agent(project_id: str | None = None, token: str | None = None) -> Agent:
    """Factory so tests can build the agent offline without live GCP credentials."""
    toolset = build_dev_knowledge_toolset(
        project_id=project_id,
        token=token,
        tool_filter=["search_documents", "get_documents", "answer_query"],
    )
    return Agent(
        name="docs_architect",
        model=os.getenv("LAB4_MODEL", "gemini-3.5-flash-lite"),
        description="Google Cloud architect agent grounded in live official docs via MCP.",
        instruction=INSTRUCTION,
        tools=[toolset],
    )


# In offline CI/pytest (where no GCP token exists), pass token="" only if explicitly offline.
_offline_token = "" if os.getenv("LAB4_OFFLINE_TEST") == "1" else None
root_agent = create_agent(token=_offline_token)
