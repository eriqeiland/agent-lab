"""Offline accessibility, theme, and Firebase Hosting config tests for `site/`."""

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_portfolio_site_accessibility_and_theme():
    html = (REPO_ROOT / "site" / "index.html").read_text(encoding="utf-8")
    # WCAG 2.1 AA landmarks, keyboard nav, and screen-reader hooks.
    assert 'class="skip-link"' in html
    assert '<main id="main-content"' in html
    assert 'role="tablist"' in html
    assert 'role="tabpanel"' in html
    assert 'aria-live="polite"' in html
    assert "prefers-reduced-motion: reduce" in html
    # Dark Chocolate & Crisp Mint palette + Questrial/Avenir stack.
    assert "--bg: #1a120d;" in html
    assert "--accent: #5ee3ad;" in html
    assert "Questrial" in html and "Avenir Next" in html


def test_firebase_hosting_config_and_security_headers():
    cfg = json.loads((REPO_ROOT / "firebase.json").read_text(encoding="utf-8"))
    hosting = cfg["hosting"]
    assert hosting["public"] == "site"
    assert hosting["cleanUrls"] is True
    header_keys = {
        h["key"] for block in hosting["headers"] for h in block["headers"]
    }
    assert {"X-Content-Type-Options", "X-Frame-Options", "Referrer-Policy"} <= header_keys


def test_site_is_mobile_reactive():
    html = (Path(__file__).resolve().parents[2] / "site" / "index.html").read_text()
    assert "viewport-fit=cover" in html
    assert "@media (max-width: 780px)" in html
    assert "@media (max-width: 480px)" in html
    assert 'id="nav-toggle"' in html and 'aria-expanded="false"' in html
    assert 'aria-controls="primary-nav"' in html
    assert "env(safe-area-inset-left)" in html


def test_site_has_no_hardcoded_test_count_and_csp_present():
    html = (REPO_ROOT / "site" / "index.html").read_text(encoding="utf-8")
    assert ">65<" not in html and "all 65" not in html
    cfg = json.loads((REPO_ROOT / "firebase.json").read_text(encoding="utf-8"))
    values = {h["key"]: h["value"] for b in cfg["hosting"]["headers"] for h in b["headers"]}
    assert "frame-ancestors 'none'" in values["Content-Security-Policy"]
