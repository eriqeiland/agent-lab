"""Offline unit tests for Lab 4 (Google Developer Knowledge MCP). No network needed."""

from google.adk.tools.mcp_tool import McpToolset

from docs_architect.agent import create_agent
from docs_architect.mcp_config import (
    DEV_KNOWLEDGE_MCP_URL,
    build_dev_knowledge_toolset,
    build_mcp_headers,
)


def test_mcp_headers_include_quota_project_and_bearer():
    headers = build_mcp_headers("cascadia-agent-dev", token="synth-token-123")
    assert headers == {
        "X-goog-user-project": "cascadia-agent-dev",
        "Authorization": "Bearer synth-token-123",
    }


def test_mcp_toolset_endpoint_and_filter():
    ts = build_dev_knowledge_toolset(
        project_id="cascadia-agent-dev",
        token="synth-token-123",
        tool_filter=["search_documents", "get_documents", "answer_query"],
    )
    assert isinstance(ts, McpToolset)
    assert ts._connection_params.url == DEV_KNOWLEDGE_MCP_URL
    assert ts._connection_params.headers["X-goog-user-project"] == "cascadia-agent-dev"
    assert set(ts.tool_filter) == {"search_documents", "get_documents", "answer_query"}


def test_agent_wiring_and_guardrails():
    agent = create_agent(project_id="cascadia-agent-dev", token="synth-token-123")
    assert agent.name == "docs_architect"
    assert len(agent.tools) == 1
    assert isinstance(agent.tools[0], McpToolset)
    text = agent.instruction.lower()
    assert "documents/..." in text
    assert "never run commands" in text
    assert "429" in text
