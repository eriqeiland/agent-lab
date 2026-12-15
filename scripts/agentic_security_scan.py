#!/usr/bin/env python3
"""Enterprise Agentic Architecture Security & Spec Scanner (Harness Layer 2: GUARD).

Runs deterministic static security checks across:
  1. Repository code (`labs/`, `app/`, `terraform/`, `Dockerfile`):
     - SEC-001 (CRITICAL): Broad `cloud-platform` OAuth scope in MCP/auth code.
     - SEC-002 (HIGH): Reusable `hitl_approved` boolean without one-time token consumption.
     - SEC-003 (HIGH): External MCP/corpus tools combined with write tools without `after_tool_callback`.
     - SEC-004 (MEDIUM): `MODEL_ARMOR_FAIL_CLOSED` set in Terraform but unread in runtime guardrails.
     - SEC-005 (HIGH): Cloud Run Terraform missing least-privilege SA IAM bindings or permitting `allUsers`.
     - SEC-006 (HIGH): `Dockerfile` missing non-root `USER` or `--max_llm_calls` cap.
     - SEC-007 (MEDIUM): Hosted `app/agents/` wrappers missing `before_model_callback` / `after_model_callback`.
  2. New agent / agentic system specs (`--spec <path>`):
     - SEC-008 (HIGH): Validates that a Markdown or YAML agent spec explicitly defines all
       6 required enterprise control sections (Corpus Isolation, Identity/OBO, ACL Trimming,
       Session Taint & HITL, Model Armor/DLP, and Evals/Rollback).

Exit code: 0 if zero CRITICAL/HIGH findings; 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

REQUIRED_SPEC_CONTROLS: list[tuple[str, re.Pattern[str]]] = [
    ("Corpus Isolation / Quarantined Reader", re.compile(r"(quarantin|output_schema|control.*data\s+plane|corpus\s+isolation)", re.I)),
    ("Identity / OBO Token Propagation", re.compile(r"(obo|on-behalf-of|oauth\s*2|3-legged|iap\s+jwt|identity\s+propagation)", re.I)),
    ("ACL Trimming / Least-Privilege IAM", re.compile(r"(acl\s+trim|pre-filter|openfga|spicedb|least[- ]privilege)", re.I)),
    ("Session Taint & One-Time HITL", re.compile(r"(taint|hitl|human[- ]in[- ]the[- ]loop|one-time\s+approval)", re.I)),
    ("Inline Screening (Model Armor / DLP)", re.compile(r"(model\s+armor|cloud\s+dlp|fail[- ]closed|redaction)", re.I)),
    ("Eval Bar & Rollback Gate", re.compile(r"(eval|trajectory|rollback|shadow\s+mode)", re.I)),
]


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: str  # CRITICAL, HIGH, MEDIUM
    path: str
    message: str


def scan_repo(repo_root: Path) -> list[Finding]:
    """Run SEC-001 through SEC-007 across the repository."""
    findings: list[Finding] = []

    # SEC-001: Broad cloud-platform OAuth scope (exclude cloud-platform.read-only).
    broad_scope_rx = re.compile(r"auth/cloud-platform[\"'\s]")
    for py_file in sorted((repo_root / "labs").rglob("*.py")):
        if "tests" in py_file.parts:
            continue
        text = py_file.read_text(encoding="utf-8")
        if broad_scope_rx.search(text):
            findings.append(
                Finding(
                    "SEC-001",
                    "CRITICAL",
                    str(py_file.relative_to(repo_root)),
                    "Broad OAuth scope 'auth/cloud-platform' detected; use narrow read-only scope or user OBO.",
                )
            )

    # SEC-002: Reusable hitl_approved boolean without one-time token consumption.
    for py_file in sorted((repo_root / "labs").rglob("*.py")):
        if "tests" in py_file.parts:
            continue
        text = py_file.read_text(encoding="utf-8")
        if 'state.get("hitl_approved"' in text or "state.get('hitl_approved'" in text:
            findings.append(
                Finding(
                    "SEC-002",
                    "HIGH",
                    str(py_file.relative_to(repo_root)),
                    "Reusable boolean 'hitl_approved' detected; use one-time argument-bound token consumed in after_tool_callback.",
                )
            )

    # SEC-003: Agent combining mutating/HITL tools with no after_tool_callback.
    for py_file in sorted((repo_root / "labs").rglob("agent.py")):
        text = py_file.read_text(encoding="utf-8")
        if "publish_" in text and "after_tool_callback" not in text:
            findings.append(
                Finding(
                    "SEC-003",
                    "HIGH",
                    str(py_file.relative_to(repo_root)),
                    "Agent exposes mutating tool without after_tool_callback for token consumption & output screening.",
                )
            )

    # SEC-004: MODEL_ARMOR_FAIL_CLOSED alignment between Terraform and runtime guardrails.
    tf_cloud_run = repo_root / "terraform" / "cloud-run-adk" / "main.tf"
    guardrails_py = repo_root / "labs" / "08-security-governance" / "guarded_dct_advisor" / "guardrails.py"
    if tf_cloud_run.exists() and guardrails_py.exists():
        tf_text = tf_cloud_run.read_text(encoding="utf-8")
        gr_text = guardrails_py.read_text(encoding="utf-8")
        if "MODEL_ARMOR_FAIL_CLOSED" in tf_text and "MODEL_ARMOR_FAIL_CLOSED" not in gr_text:
            findings.append(
                Finding(
                    "SEC-004",
                    "MEDIUM",
                    str(guardrails_py.relative_to(repo_root)),
                    "Terraform sets MODEL_ARMOR_FAIL_CLOSED but guardrails.py does not read it.",
                )
            )

    # SEC-005: Terraform Cloud Run & Cloud Workstations IAM bindings & no public allUsers.
    tf_dir = repo_root / "terraform" / "cloud-run-adk"
    if tf_dir.exists():
        combined_tf = "\n".join(p.read_text(encoding="utf-8") for p in sorted(tf_dir.glob("*.tf")))
        if "google_project_iam_member" not in combined_tf:
            findings.append(
                Finding(
                    "SEC-005",
                    "HIGH",
                    "terraform/cloud-run-adk",
                    "Missing explicit least-privilege runtime SA IAM bindings (google_project_iam_member).",
                )
            )
        if re.search(r'member\s*=\s*"(allUsers|allAuthenticatedUsers)"', combined_tf):
            findings.append(
                Finding(
                    "SEC-005",
                    "CRITICAL",
                    "terraform/cloud-run-adk",
                    "Public Cloud Run IAM member (allUsers/allAuthenticatedUsers) is prohibited.",
                )
            )

    ws_dir = repo_root / "terraform" / "cloud-workstation"
    if ws_dir.exists():
        ws_tf = "\n".join(p.read_text(encoding="utf-8") for p in sorted(ws_dir.glob("*.tf")))
        if "disable_public_ip_addresses" not in ws_tf or "idle_timeout" not in ws_tf:
            findings.append(
                Finding(
                    "SEC-005",
                    "HIGH",
                    "terraform/cloud-workstation",
                    "Cloud Workstations module must enforce disable_public_ip_addresses and idle_timeout.",
                )
            )
        if "google_project_iam_member" not in ws_tf:
            findings.append(
                Finding(
                    "SEC-005",
                    "HIGH",
                    "terraform/cloud-workstation",
                    "Cloud Workstations module missing least-privilege SA IAM bindings.",
                )
            )
        if re.search(r'member\s*=\s*"(allUsers|allAuthenticatedUsers)"', ws_tf):
            findings.append(
                Finding(
                    "SEC-005",
                    "CRITICAL",
                    "terraform/cloud-workstation",
                    "Public IAM member (allUsers/allAuthenticatedUsers) is prohibited on Cloud Workstations.",
                )
            )

    # SEC-006: Dockerfile non-root USER and --max_llm_calls.
    dockerfile = repo_root / "Dockerfile"
    if dockerfile.exists():
        df_text = dockerfile.read_text(encoding="utf-8")
        if not re.search(r"^USER\s+\S+", df_text, re.M):
            findings.append(
                Finding("SEC-006", "HIGH", "Dockerfile", "Container runs as root; add non-root USER.")
            )
        if "--max_llm_calls" not in df_text:
            findings.append(
                Finding("SEC-006", "HIGH", "Dockerfile", "Missing --max_llm_calls runaway loop cap.")
            )

    # SEC-007: Hosted app/agents/ wrappers must carry runtime callbacks.
    app_agents = repo_root / "app" / "agents"
    if app_agents.exists():
        for agent_file in sorted(app_agents.glob("*/agent.py")):
            text = agent_file.read_text(encoding="utf-8")
            if "guarded_dct_advisor" in text:
                continue
            if "before_model_callback" not in text or "after_model_callback" not in text:
                findings.append(
                    Finding(
                        "SEC-007",
                        "MEDIUM",
                        str(agent_file.relative_to(repo_root)),
                        "Hosted UI wrapper missing before_model_callback / after_model_callback.",
                    )
                )

    return findings


def scan_spec(spec_path: Path) -> list[Finding]:
    """Run SEC-008 against a new agent or agentic system design spec (.md / .yaml)."""
    text = spec_path.read_text(encoding="utf-8")
    findings: list[Finding] = []
    for label, rx in REQUIRED_SPEC_CONTROLS:
        if not rx.search(text):
            findings.append(
                Finding(
                    "SEC-008",
                    "HIGH",
                    str(spec_path),
                    f"Agentic spec missing required enterprise control: {label}.",
                )
            )
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Enterprise Agentic Security & Spec Scanner")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--spec", type=Path, action="append", default=[], help="Spec file(s) to audit (SEC-008).")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output.")
    args = parser.parse_args(argv)

    findings = scan_repo(args.repo_root.resolve())
    for sp in args.spec:
        findings.extend(scan_spec(sp))

    blocking = [f for f in findings if f.severity in ("CRITICAL", "HIGH")]

    if args.as_json:
        print(json.dumps({"findings": [asdict(f) for f in findings], "blocking_count": len(blocking)}, indent=2))
    else:
        if not findings:
            print("Agentic security scan PASSED (0 findings).")
        else:
            for f in findings:
                print(f"[{f.severity}] {f.rule_id} {f.path}: {f.message}")
            print(f"Summary: {len(findings)} finding(s), {len(blocking)} blocking (CRITICAL/HIGH).")

    return 1 if blocking else 0


if __name__ == "__main__":
    sys.exit(main())
