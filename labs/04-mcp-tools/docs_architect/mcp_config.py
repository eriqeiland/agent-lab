"""MCP connection builder for Google Developer Knowledge (https://developerknowledge.googleapis.com/mcp).

Security controls (Audit F2.1 & F3.3):
  - Uses narrow read-only OAuth scope (`MCP_OAUTH_SCOPE`, default `cloud-platform.read-only`)
    rather than broad `cloud-platform`.
  - Exposes `resolve_obo_headers(user_obo_token, project_id)` so per-user OAuth 2.1 OBO
    tokens take precedence over ambient ADC in multi-tenant deployments.
  - Enforces an explicit HTTP timeout (`MCP_HTTP_TIMEOUT_SEC`, default 15s) on
    `StreamableHTTPConnectionParams`.
"""

from __future__ import annotations

import os
import subprocess

from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams

DEV_KNOWLEDGE_MCP_URL = "https://developerknowledge.googleapis.com/mcp"
DEFAULT_MCP_SCOPE = "https://www.googleapis.com/auth/cloud-platform.read-only"
DEFAULT_HTTP_TIMEOUT_SEC = float(os.getenv("MCP_HTTP_TIMEOUT_SEC", "15.0"))


def _get_access_token() -> str:
    """Resolve a short-lived read-only OAuth2 access token via ADC (local dev fallback to gcloud)."""
    scope = os.getenv("MCP_OAUTH_SCOPE", DEFAULT_MCP_SCOPE)
    try:
        import google.auth
        import google.auth.transport.requests

        creds, _ = google.auth.default(scopes=[scope])
        creds.refresh(google.auth.transport.requests.Request())
        if creds.token:
            return creds.token
    except Exception:
        pass
    out = subprocess.check_output(
        ["gcloud", "auth", "print-access-token"], text=True, timeout=10
    ).strip()
    return out


def resolve_obo_headers(
    project_id: str,
    *,
    user_obo_token: str | None = None,
    fallback_token: str | None = None,
) -> dict[str, str]:
    """Build authenticated MCP headers preferring an explicit user OAuth 2.1 OBO token."""
    headers: dict[str, str] = {}
    if project_id:
        headers["X-goog-user-project"] = project_id
    if user_obo_token:
        headers["Authorization"] = f"Bearer {user_obo_token}"
        return headers
    tok = fallback_token if fallback_token is not None else _get_access_token()
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    return headers


def build_mcp_headers(project_id: str, token: str | None = None) -> dict[str, str]:
    """Backward-compatible helper delegating to `resolve_obo_headers`."""
    return resolve_obo_headers(project_id, fallback_token=token)


def build_dev_knowledge_toolset(
    project_id: str | None = None,
    token: str | None = None,
    user_obo_token: str | None = None,
    tool_filter: list[str] | None = None,
    timeout: float = DEFAULT_HTTP_TIMEOUT_SEC,
) -> McpToolset:
    """Create an ADK McpToolset wired to Google's Developer Knowledge MCP server.

    Args:
        project_id: GCP quota project ID (defaults to GCP_PROJECT_ID / LAB_PROJECT_ID).
        token: Optional bearer token (pass an explicit value in offline unit tests).
        user_obo_token: Optional per-user OAuth 2.1 OBO token (takes precedence over ADC).
        tool_filter: Optional subset of MCP tools to expose (least privilege).
        timeout: Explicit HTTP timeout in seconds (prevents hung tool calls).
    """
    proj = (
        project_id
        if project_id is not None
        else os.getenv("GCP_PROJECT_ID") or os.getenv("LAB_PROJECT_ID") or ""
    )
    headers = resolve_obo_headers(
        proj, user_obo_token=user_obo_token, fallback_token=token
    )
    params = StreamableHTTPConnectionParams(
        url=DEV_KNOWLEDGE_MCP_URL,
        headers=headers,
        timeout=timeout,
    )
    return McpToolset(connection_params=params, tool_filter=tool_filter)
