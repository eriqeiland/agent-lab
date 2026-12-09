"""Offline discovery tests using ADK's real AgentLoader (`app/agents/`)."""

from pathlib import Path

from google.adk.cli.utils.agent_loader import AgentLoader

REPO_ROOT = Path(__file__).resolve().parents[2]
AGENTS_DIR = REPO_ROOT / "app" / "agents"


def test_adk_agent_loader_discovers_and_loads_all_three_agents():
    loader = AgentLoader(str(AGENTS_DIR))
    discovered = sorted(loader.list_agents())
    assert discovered == [
        "lab1_study_buddy",
        "lab3_dct_market_advisor",
        "lab8_guarded_dct_advisor",
    ]

    expected_roots = {
        "lab1_study_buddy": "study_buddy",
        "lab3_dct_market_advisor": "dct_coordinator",
        "lab8_guarded_dct_advisor": "guarded_dct_advisor",
    }
    for app_name, expected_root in expected_roots.items():
        loaded = loader.load_agent(app_name)
        assert loaded.name == expected_root


def test_dockerfile_uses_non_root_and_no_reload():
    dockerfile = (REPO_ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert "USER appuser" in dockerfile
    assert "adk" in dockerfile and "--no-reload" in dockerfile
    assert "--otel_to_cloud" in dockerfile
    # Prevent regression: --logo-text alone crashes ADK unless --logo-image-url is also set.
    assert "--logo-text" not in dockerfile or "--logo-image-url" in dockerfile
