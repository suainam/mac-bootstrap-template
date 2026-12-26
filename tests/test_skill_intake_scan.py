"""Focused tests for fail-closed NVIDIA SkillSpector results."""

from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.skill_supply_chain import (  # noqa: E402
    AuditResult,
    BundleCatalogEntry,
    DEFAULT_REGISTRY,
    RegistryError,
    inspect_skill_content,
    load_registry,
    promote_external_bundle,
    scan_skill_security,
)


def write_registry_for_external(tmp_path: Path, skill: str, approved_hash: str | None = None) -> Path:
    approval = "false" if approved_hash is None else "true"
    hash_line = "" if approved_hash is None else f', "approved_hash": "{approved_hash}"'
    registry_path = tmp_path / "skills-sources.jsonc"
    registry_path.write_text(
        f'''{{
          "version": 2,
          "paths": {{"local_root": "agent-skills/local", "quarantine_root": "agent-skills/external/quarantine", "lockfile": ".agent-state/skills-lock.json", "run_log_root": ".agent-state/skill-sync-runs", "snapshot_root": ".agent-state/skill-snapshots"}},
          "defaults": {{
            "external": {{"scope": "global", "agents": ["codex"], "audit": {{"required": true, "allow_unaudited": false, "allow_scripts": false}}, "gate": {{"manual_approval": true, "approved": {approval}{hash_line}}}}},
            "internal": {{"scope": "project", "audit": {{"required": false}}, "gate": {{"approved": true}}}}
          }},
          "projects": {{"mac-bootstrap": {{"skills_dir": "${{HOME}}/work/config/mac-bootstrap/.agents/skills"}}}},
          "sources": {{"external": {{"type": "external", "fetcher": "skills.sh", "ref": "owner/repo", "skills": {{"{skill}": {{}}}}}}}}
        }}''',
        encoding="utf-8",
    )
    return registry_path


def test_scan_skill_security_uses_complete_report_and_max_risk(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    registry = load_registry(write_registry_for_external(tmp_path, "safe"))
    skill = registry.skills[("external", "safe")]
    report = {
        "execution_successful": True,
        "analysis_completeness": {"is_complete": True},
        "risk_assessment": {"severity": "LOW"},
    }

    def fake_run(command, **kwargs):
        if command[-1] == "--version":
            return SimpleNamespace(returncode=0, stdout="SkillSpector v2.14.0", stderr="")
        output_path = Path(command[command.index("--output") + 1])
        output_path.write_text(json.dumps(report), encoding="utf-8")
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr("scripts.skill_intake.subprocess.run", fake_run)
    result = scan_skill_security(skill, tmp_path)
    assert result.status == "pass"
    assert result.risk_level == "LOW"

    report["risk_assessment"]["severity"] = "HIGH"
    result = scan_skill_security(skill, tmp_path)
    assert result.status == "fail"
    assert result.risk_level == "HIGH"


def test_scan_skill_security_blocks_incomplete_report_without_raising(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A partial-coverage verdict must block that skill, not abort the whole run."""
    registry = load_registry(write_registry_for_external(tmp_path, "safe"))
    skill = registry.skills[("external", "safe")]

    def fake_run(command, **kwargs):
        if command[-1] == "--version":
            return SimpleNamespace(returncode=0, stdout="SkillSpector v2.14.0", stderr="")
        Path(command[command.index("--output") + 1]).write_text(
            json.dumps({"execution_successful": True, "analysis_completeness": {"is_complete": False}, "risk_assessment": {"severity": "LOW"}}),
            encoding="utf-8",
        )
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr("scripts.skill_intake.subprocess.run", fake_run)
    result = scan_skill_security(skill, tmp_path)

    assert result.status == "warn"
    assert result.raw["block_reason"] == "incomplete_analysis"


def test_scan_skill_security_blocks_on_scanner_timeout(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    registry = load_registry(write_registry_for_external(tmp_path, "safe"))
    skill = registry.skills[("external", "safe")]

    def fake_run(command, **kwargs):
        if command[-1] == "--version":
            return SimpleNamespace(returncode=0, stdout="SkillSpector v2.14.0", stderr="")
        raise subprocess.TimeoutExpired(command, timeout=kwargs.get("timeout", 0))

    monkeypatch.setattr("scripts.skill_intake.subprocess.run", fake_run)
    result = scan_skill_security(skill, tmp_path)

    captured = capsys.readouterr()
    assert "[skillspector] scanning external/safe" in captured.err
    assert "[skillspector] timeout after" in captured.err
    assert captured.out == ""
    assert result.status == "warn"
    assert result.risk_level == "UNASSESSED"
    assert result.raw["block_reason"].startswith("scanner_timeout")


def test_incomplete_scan_blocks_only_the_affected_bundle_skill(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One unverifiable skill must not stop its sibling skills from updating."""
    registry = load_registry(DEFAULT_REGISTRY)
    bundle = registry.bundles["mattpocock-skills"]
    keep = replace(registry.skills[("mattpocock-skills", "to-spec")], gate=replace(
        registry.skills[("mattpocock-skills", "to-spec")].gate,
        approved_hash="sha256:" + "0" * 64,
        auto_update=True,
    ))
    blocked = replace(registry.skills[("mattpocock-skills", "grilling")], gate=replace(
        registry.skills[("mattpocock-skills", "grilling")].gate,
        approved_hash="sha256:" + "0" * 64,
        auto_update=True,
    ))
    registry = replace(
        registry,
        skills={
            **registry.skills,
            (keep.source_id, keep.name): keep,
            (blocked.source_id, blocked.name): blocked,
        },
    )

    candidate = tmp_path / registry.paths["candidate_root"] / bundle.source_id
    entries = []
    for skill in (keep, blocked):
        skill_dir = candidate / skill.name
        skill_dir.mkdir(parents=True)
        (skill_dir / "SKILL.md").write_text(f"# {skill.name}\n", encoding="utf-8")
        active_dir = tmp_path / bundle.quarantine_path / skill.name
        active_dir.mkdir(parents=True)
        (active_dir / "SKILL.md").write_text(f"# old {skill.name}\n", encoding="utf-8")
        entries.append(
            BundleCatalogEntry(
                name=skill.name,
                relative_path=Path(skill.name),
                content_hash=inspect_skill_content(skill_dir).content_hash,
            )
        )
    from scripts.skill_supply_chain import write_bundle_catalog

    write_bundle_catalog(bundle, tuple(entries), tmp_path, output_path=candidate / "catalog.json")

    def scan(skill, path):
        if skill.name == blocked.name:
            return AuditResult("warn", "LOW", "NVIDIA SkillSpector 2.14.0", {"block_reason": "incomplete_analysis"})
        return AuditResult("pass", "LOW", "NVIDIA SkillSpector 2.14.0", {})

    monkeypatch.setattr("scripts.skill_intake.scan_skill_security", scan)

    result = promote_external_bundle(registry, bundle, tmp_path)

    assert result.promoted == ("to-spec",)
    assert any(item.startswith(f"{blocked.name}:") for item in result.blocked)


def test_scan_skill_security_fails_closed_on_scanner_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    registry = load_registry(write_registry_for_external(tmp_path, "safe"))
    skill = registry.skills[("external", "safe")]

    def fail_run(command, **kwargs):
        if command[-1] == "--version":
            return SimpleNamespace(returncode=0, stdout="SkillSpector v2.14.0", stderr="")
        return SimpleNamespace(returncode=2, stdout="", stderr="scanner failure")

    monkeypatch.setattr("scripts.skill_intake.subprocess.run", fail_run)
    with pytest.raises(RegistryError, match="without a JSON report"):
        scan_skill_security(skill, tmp_path)
