"""MCP connection builder for Google Developer Knowledge (https://developerknowledge.googleapis.com/mcp).

Uses Application Default Credentials (ADC) — never hardcoded API keys — and passes
X-goog-user-project so quota/billing attributes cleanly to your GCP project.
"""

from __future__ import annotations

import os
import subprocess

from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams

DEV_KNOWLEDGE_MCP_URL = "https://developerknowledge.googleapis.com/mcp"


def _get_access_token() -> str:
    """Resolve an OAuth2 access token via ADC, falling back to gcloud in local dev."""
    try:
        import google.auth
        import google.auth.transport.requests

        creds, _ = google.auth.default(
            scopes=["https://www.googleapis.com/auth/cloud-platform"]
        )
        creds.refresh(google.auth.transport.requests.Request())
        if creds.token:
            return creds.token
    except Exception:
        pass
    out = subprocess.check_output(
        ["gcloud", "auth", "print-access-token"], text=True, timeout=10
    ).strip()
    return out


def build_mcp_headers(project_id: str, token: str | None = None) -> dict[str, str]:
    """Build authenticated headers for the Google Developer Knowledge MCP server."""
    headers: dict[str, str] = {}
    if project_id:
        headers["X-goog-user-project"] = project_id
    tok = token if token is not None else _get_access_token()
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    return headers


def build_dev_knowledge_toolset(
    project_id: str | None = None,
    token: str | None = None,
    tool_filter: list[str] | None = None,
) -> McpToolset:
    """Create an ADK McpToolset wired to Google's Developer Knowledge MCP server.

    Args:
        project_id: GCP quota project ID (defaults to GCP_PROJECT_ID / LAB_PROJECT_ID).
        token: Optional bearer token (pass an explicit value in offline unit tests).
        tool_filter: Optional subset of MCP tools to expose (least privilege).
    """
    proj = (
        project_id
        if project_id is not None
        else os.getenv("GCP_PROJECT_ID") or os.getenv("LAB_PROJECT_ID") or ""
    )
    headers = build_mcp_headers(proj, token=token)
    params = StreamableHTTPConnectionParams(
        url=DEV_KNOWLEDGE_MCP_URL,
        headers=headers,
    )
    return McpToolset(connection_params=params, tool_filter=tool_filter)
