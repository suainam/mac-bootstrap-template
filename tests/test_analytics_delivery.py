"""Tests for the analytics delivery manifest validator (synthetic data only)."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (
    ROOT
    / "agent-skills/local/analytics-lifecycle/analytics-result-delivery"
    / "scripts/validate_delivery.py"
)
DEMAND = "REQ-0001"


def page(title: str, *links: str, body: str = "", demand: str = DEMAND) -> str:
    anchors = "".join(f'<a href="{h}">link</a>' for h in links)
    return (
        f"<html><head><title>{title}</title></head>"
        f"<body><h1 id='top-h'>{demand}</h1>{body}{anchors}</body></html>"
    )


def build(tmp_path: Path, **overrides: object) -> Path:
    """Write a valid delivery; overrides replace file contents by name."""
    files = {
        "technical.html": page("Technical REQ-0001", "business.html", "data/detail.csv", "tech.md", "biz.md"),
        "business.html": page("Business Summary REQ-0001", "technical.html"),
        "tech.md": f"# {DEMAND} technical\n",
        "biz.md": f"# {DEMAND} business\n",
        "data/detail.csv": "a,b\n1,2\n",
    }
    for name, content in overrides.items():
        files[name.replace("__", "/")] = content  # type: ignore[assignment]
    for name, content in files.items():
        if content is None:
            continue
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    manifest = {
        "demand_id": DEMAND,
        "artifacts": [
            {"id": "tech", "role": "technical_html", "path": "technical.html"},
            {"id": "biz", "role": "business_html", "path": "business.html"},
            {"id": "techmd", "role": "technical_md", "path": "tech.md"},
            {"id": "bizmd", "role": "business_md", "path": "biz.md"},
            {"id": "csv", "role": "attachment", "path": "data/detail.csv"},
        ],
    }
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    return path


def edit(path: Path, fn) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    fn(data)
    path.write_text(json.dumps(data), encoding="utf-8")


def run(manifest: Path) -> tuple[int, dict]:
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--manifest", str(manifest)],
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.returncode, json.loads(proc.stdout)


def codes(result: dict) -> set[str]:
    return {e["code"] for e in result["errors"]}


def test_valid_delivery_passes(tmp_path: Path) -> None:
    rc, out = run(build(tmp_path))
    assert (rc, out["status"], out["errors"]) == (0, "passed", [])
    assert all(c["status"] == "passed" for c in out["checks"])
    assert out["external_links_unverified"] == []


def test_missing_attachment_file(tmp_path: Path) -> None:
    m = build(tmp_path)
    (tmp_path / "data/detail.csv").unlink()
    rc, out = run(m)
    assert rc == 1 and "missing_path" in codes(out)
    assert "broken_link" in codes(out)


def test_broken_symlink_artifact(tmp_path: Path) -> None:
    m = build(tmp_path)
    (tmp_path / "data/detail.csv").unlink()
    (tmp_path / "data/detail.csv").symlink_to(tmp_path / "lake" / "gone.csv")
    rc, out = run(m)
    assert rc == 1 and "broken_symlink" in codes(out)


def test_symlink_to_lake_entity_passes_and_relative_link_uses_visible_dir(tmp_path: Path) -> None:
    lake = tmp_path / "lake"
    lake.mkdir()
    (lake / "real.csv").write_text("x\n", encoding="utf-8")
    m = build(tmp_path)
    (tmp_path / "data/detail.csv").unlink()
    (tmp_path / "data/detail.csv").symlink_to(lake / "real.csv")
    rc, out = run(m)
    assert (rc, out["errors"]) == (0, [])


def test_link_to_resolved_target_matches_symlink_artifact(tmp_path: Path) -> None:
    lake = tmp_path / "lake"
    lake.mkdir()
    (lake / "real.csv").write_text("x\n", encoding="utf-8")
    m = build(
        tmp_path,
        **{"technical.html": page("Technical REQ-0001", "business.html", "lake/real.csv", "tech.md", "biz.md")},
    )
    (tmp_path / "data/detail.csv").unlink()
    (tmp_path / "data/detail.csv").symlink_to(lake / "real.csv")
    rc, out = run(m)
    assert (rc, out["errors"]) == (0, [])


def test_missing_backlink(tmp_path: Path) -> None:
    m = build(tmp_path, **{"business.html": page("Business REQ-0001")})
    rc, out = run(m)
    assert rc == 1 and "missing_peer_link" in codes(out)
    assert [e["page"] for e in out["errors"] if e["code"] == "missing_peer_link"] == ["biz"]


def test_same_title(tmp_path: Path) -> None:
    m = build(
        tmp_path,
        **{
            "technical.html": page("Report REQ-0001", "business.html", "data/detail.csv", "tech.md", "biz.md"),
            "business.html": page("report req-0001", "technical.html"),
        },
    )
    rc, out = run(m)
    assert rc == 1 and "title_not_distinct" in codes(out)


def test_empty_title(tmp_path: Path) -> None:
    m = build(tmp_path, **{"business.html": page("  ", "technical.html")})
    rc, out = run(m)
    assert rc == 1 and "empty_title" in codes(out)


def test_wrong_demand_id_in_page_and_artifact(tmp_path: Path) -> None:
    m = build(tmp_path, **{"business.html": page("Business", "technical.html", demand="REQ-9999")})
    edit(m, lambda d: d["artifacts"][4].update(demand_id="REQ-9999"))
    rc, out = run(m)
    assert rc == 1
    assert {"demand_id_missing", "demand_id_mismatch"} <= codes(out)


def test_artifact_demand_id_inherits_and_may_match(tmp_path: Path) -> None:
    m = build(tmp_path)
    edit(m, lambda d: d["artifacts"][4].update(demand_id=DEMAND))
    assert run(m)[0] == 0


def test_missing_markdown_role(tmp_path: Path) -> None:
    m = build(tmp_path)
    edit(m, lambda d: d["artifacts"].pop(3))
    rc, out = run(m)
    assert rc == 1 and "role_count" in codes(out)


def test_unlinked_required_attachment_and_unregistered_linked_file(tmp_path: Path) -> None:
    m = build(
        tmp_path,
        **{
            "technical.html": page("Technical REQ-0001", "business.html", "tech.md", "biz.md", "extra.csv"),
            "extra.csv": "z\n",
        },
    )
    rc, out = run(m)
    assert rc == 1
    assert {"unreachable_artifact", "unregistered_link"} <= codes(out)
    # not required -> no reachability error
    edit(m, lambda d: d["artifacts"][4].update(required=False))
    _, out2 = run(m)
    assert "unreachable_artifact" not in codes(out2)


def test_attachment_reachable_via_peer_page(tmp_path: Path) -> None:
    m = build(
        tmp_path,
        **{
            "technical.html": page("Technical REQ-0001", "business.html", "tech.md"),
            "business.html": page("Business REQ-0001", "technical.html", "biz.md", "data/detail.csv"),
        },
    )
    rc, out = run(m)
    assert (rc, out["errors"]) == (0, [])


def test_url_encoded_space_path_and_percent_names(tmp_path: Path) -> None:
    m = build(
        tmp_path,
        **{
            "technical.html": page(
                "Technical REQ-0001", "business.html", "my%20data/detail%20one.csv", "tech.md", "biz.md"
            ),
            "my data/detail one.csv": "1\n",
        },
    )
    edit(m, lambda d: d["artifacts"][4].update(path="my data/detail one.csv"))
    rc, out = run(m)
    assert (rc, out["errors"]) == (0, [])


def test_file_url_link_supported(tmp_path: Path) -> None:
    target = (tmp_path / "data/detail.csv").resolve()
    m = build(
        tmp_path,
        **{"technical.html": page("Technical REQ-0001", "business.html", target.as_uri(), "tech.md", "biz.md")},
    )
    rc, out = run(m)
    assert (rc, out["errors"]) == (0, [])


def test_anchor_must_exist_in_html_target(tmp_path: Path) -> None:
    good = build(
        tmp_path,
        **{
            "technical.html": page(
                "Technical REQ-0001", "business.html#sec%201", "data/detail.csv", "tech.md", "biz.md", "#top-h"
            ),
            "business.html": page("Business REQ-0001", "technical.html#top-h", body="<h2 id='sec 1'>s</h2>"),
        },
    )
    rc, out = run(good)
    assert (rc, out["errors"]) == (0, [])
    (tmp_path / "business.html").write_text(
        page("Business REQ-0001", "technical.html#nope"), encoding="utf-8"
    )
    rc, out = run(good)
    assert rc == 1 and "missing_fragment" in codes(out)


def test_fragment_on_non_html_target_is_unverified(tmp_path: Path) -> None:
    m = build(
        tmp_path,
        **{"technical.html": page("Technical REQ-0001", "business.html", "data/detail.csv", "tech.md#sec", "biz.md")},
    )
    rc, out = run(m)
    assert rc == 0
    assert out["fragments_unverified"] == [{"page": "tech", "url": "tech.md#sec"}]


def test_external_urls_unverified_and_mailto_ignored_javascript_rejected(tmp_path: Path) -> None:
    m = build(
        tmp_path,
        **{
            "technical.html": page(
                "Technical REQ-0001",
                "business.html",
                "data/detail.csv",
                "tech.md",
                "biz.md",
                "https://example.invalid/x",
                "mailto:a@example.invalid",
                "tel:123",
            ),
        },
    )
    rc, out = run(m)
    assert rc == 0
    assert out["external_links_unverified"] == [{"page": "tech", "url": "https://example.invalid/x"}]
    (tmp_path / "technical.html").write_text(
        page("Technical REQ-0001", "business.html", "data/detail.csv", "tech.md", "biz.md", "javascript:alert(1)"),
        encoding="utf-8",
    )
    rc, out = run(m)
    assert rc == 1 and "javascript_link" in codes(out)


def test_directory_link_counts_as_existing(tmp_path: Path) -> None:
    (tmp_path / "data").mkdir(exist_ok=True)
    m = build(
        tmp_path,
        **{"technical.html": page("Technical REQ-0001", "business.html", "data/detail.csv", "tech.md", "biz.md", "data/")},
    )
    rc, out = run(m)
    assert (rc, out["errors"]) == (0, [])


def test_broken_local_link(tmp_path: Path) -> None:
    m = build(
        tmp_path,
        **{"technical.html": page("Technical REQ-0001", "business.html", "data/detail.csv", "tech.md", "biz.md", "ghost.html")},
    )
    rc, out = run(m)
    assert rc == 1 and "broken_link" in codes(out)


def test_duplicate_id_and_path(tmp_path: Path) -> None:
    m = build(tmp_path)
    edit(m, lambda d: d["artifacts"].append({"id": "csv", "role": "evidence", "path": "./data/detail.csv"}))
    rc, out = run(m)
    assert rc == 1 and {"duplicate_id", "duplicate_path"} <= codes(out)


def test_project_root_override(tmp_path: Path) -> None:
    sub = tmp_path / "delivery"
    sub.mkdir()
    build(sub)
    outer = tmp_path / "m.json"
    outer.write_text(
        json.dumps({**json.loads((sub / "manifest.json").read_text()), "project_root": "delivery"}),
        encoding="utf-8",
    )
    assert run(outer)[0] == 0


@pytest.mark.parametrize(
    "content",
    [
        "{not json",
        "[]",
        json.dumps({"artifacts": []}),
        json.dumps({"demand_id": "R", "artifacts": [{"id": "a", "role": "bogus", "path": "x"}]}),
        json.dumps({"demand_id": "R", "artifacts": [{"id": "a", "role": "evidence", "path": "x", "required": "yes"}]}),
    ],
)
def test_bad_manifest_returns_2(tmp_path: Path, content: str) -> None:
    path = tmp_path / "m.json"
    path.write_text(content, encoding="utf-8")
    rc, out = run(path)
    assert (rc, out["status"]) == (2, "error")


def test_missing_manifest_file_returns_2(tmp_path: Path) -> None:
    assert run(tmp_path / "nope.json")[0] == 2
