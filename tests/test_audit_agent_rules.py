from __future__ import annotations

import importlib.util
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "scripts" / "audit-agent-rules.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("audit_agent_rules", SCRIPT_PATH)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_global_budget_flags_excess_lines_and_bytes():
    mod = _load_module()

    ok_text = "\n".join(f"rule {i}" for i in range(mod.GLOBAL_MAX_LINES_LIMIT))
    lines, byte_count, warnings = mod.check_global_budget(ok_text)
    assert lines == mod.GLOBAL_MAX_LINES_LIMIT
    assert byte_count <= mod.GLOBAL_MAX_BYTES_LIMIT
    assert warnings == []

    too_many_lines = "\n".join(f"r{i}" for i in range(mod.GLOBAL_MAX_LINES_LIMIT + 1))
    _, _, line_warnings = mod.check_global_budget(too_many_lines)
    assert any("non-empty line budget exceeded" in w for w in line_warnings)

    too_many_bytes = "x" * (mod.GLOBAL_MAX_BYTES_LIMIT + 1)
    _, _, byte_warnings = mod.check_global_budget(too_many_bytes)
    assert any("byte budget exceeded" in w for w in byte_warnings)


def test_audit_global_hosts_reports_budget_status(tmp_path, monkeypatch):
    mod = _load_module()
    small = tmp_path / "small.md"
    large = tmp_path / "large.md"
    missing = tmp_path / "missing.md"

    small.write_text("short rule\n", encoding="utf-8")
    large.write_text("a" * (mod.GLOBAL_MAX_BYTES_LIMIT + 10), encoding="utf-8")

    monkeypatch.setattr(
        mod,
        "GLOBAL_HOSTS",
        [("Small", small), ("Large", large), ("Missing", missing)],
    )

    results = {item["host"]: item for item in mod.audit_global_hosts()}
    assert results["Small"]["status"] == "OK"
    assert results["Small"]["warnings"] == []
    assert results["Large"]["status"] == "WARN"
    assert results["Large"]["bytes"] > mod.GLOBAL_MAX_BYTES_LIMIT
    assert results["Missing"]["status"] == "MISSING"


def test_audit_global_hosts_counts_raw_crlf_bytes(tmp_path, monkeypatch):
    mod = _load_module()
    crlf_file = tmp_path / "crlf.md"
    payload = ("a" * (mod.GLOBAL_MAX_BYTES_LIMIT - 1)).encode("utf-8") + b"\r\n"
    assert len(payload) == mod.GLOBAL_MAX_BYTES_LIMIT + 1
    crlf_file.write_bytes(payload)

    monkeypatch.setattr(mod, "GLOBAL_HOSTS", [("CRLF", crlf_file)])
    results = {item["host"]: item for item in mod.audit_global_hosts()}
    assert results["CRLF"]["bytes"] == mod.GLOBAL_MAX_BYTES_LIMIT + 1
    assert results["CRLF"]["status"] == "WARN"
    assert any("byte budget exceeded" in w for w in results["CRLF"]["warnings"])
