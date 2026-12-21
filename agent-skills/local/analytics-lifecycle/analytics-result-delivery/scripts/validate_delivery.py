#!/usr/bin/env python3
"""Validate an analytics delivery manifest (stdlib only).

Usage: validate_delivery.py --manifest PATH

Manifest (JSON):
{
  "demand_id": "REQ-1234",
  "project_root": "optional, relative to the manifest directory (default: manifest directory)",
  "artifacts": [
    {"id": "tech", "role": "technical_html", "path": "technical.html",
     "demand_id": "optional, must equal the root demand_id",
     "required": true}
  ]
}

Roles: technical_html, business_html, technical_md, business_md (exactly one
each), attachment, evidence, review (any number). `required` defaults to true.

Output: one JSON object on stdout.
  {"status": "passed"|"failed", "demand_id", "errors": [{"code","message",...}],
   "checks": [{"name","status"}], "external_links_unverified": [{"page","url"}],
   "fragments_unverified": [{"page","url"}]}
Exit codes: 0 passed, 1 failed, 2 unreadable manifest or schema violation
(status "error").

Only local files are checked. http(s) links are listed, never fetched, and
nothing here claims that a browser, a remote host or a warehouse was verified.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from urllib.request import url2pathname

HTML_ROLES = ("technical_html", "business_html")
MD_ROLES = ("technical_md", "business_md")
EXACTLY_ONE = HTML_ROLES + MD_ROLES
ROLES = EXACTLY_ONE + ("attachment", "evidence", "review")
EXTERNAL_SCHEMES = {"http", "https", "ftp"}
IGNORED_SCHEMES = {"mailto", "tel"}


class SchemaError(Exception):
    pass


class _Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.title_parts: list[str] = []
        self.in_title = False
        self.title_seen = False
        self.hrefs: list[str] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: v for k, v in attrs if v is not None}
        if tag == "title" and not self.title_seen:
            self.in_title = True
            self.title_seen = True
        if tag in ("a", "area") and a.get("href") is not None:
            self.hrefs.append(a["href"])
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "a" and "name" in a:
            self.ids.add(a["name"])

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)

    @property
    def title(self) -> str:
        return " ".join("".join(self.title_parts).split())


def _read_text(path: str) -> str:
    with open(path, "rb") as fh:
        return fh.read().decode("utf-8", errors="replace")


def _parse_html(path: str) -> tuple[_Page, str]:
    text = _read_text(path)
    page = _Page()
    page.feed(text)
    page.close()
    return page, text


def load_manifest(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        raise SchemaError(f"cannot read manifest as JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise SchemaError("manifest must be a JSON object")
    demand = data.get("demand_id")
    if not isinstance(demand, str) or not demand.strip():
        raise SchemaError("demand_id must be a non-empty string")
    root = data.get("project_root")
    if root is not None and (not isinstance(root, str) or not root):
        raise SchemaError("project_root must be a non-empty string when present")
    arts = data.get("artifacts")
    if not isinstance(arts, list) or not arts:
        raise SchemaError("artifacts must be a non-empty list")
    for i, art in enumerate(arts):
        where = f"artifacts[{i}]"
        if not isinstance(art, dict):
            raise SchemaError(f"{where} must be an object")
        for key in ("id", "path"):
            if not isinstance(art.get(key), str) or not art[key].strip():
                raise SchemaError(f"{where}.{key} must be a non-empty string")
        if art.get("role") not in ROLES:
            raise SchemaError(f"{where}.role must be one of {', '.join(ROLES)}")
        if "required" in art and not isinstance(art["required"], bool):
            raise SchemaError(f"{where}.required must be a boolean")
        if "demand_id" in art and not isinstance(art["demand_id"], str):
            raise SchemaError(f"{where}.demand_id must be a string")
    return data


class Validator:
    def __init__(self, manifest_path: Path, data: dict) -> None:
        base = manifest_path.resolve().parent
        root = data.get("project_root")
        self.root = Path(os.path.normpath(base / root)) if root else base
        if not self.root.is_dir():
            raise SchemaError("project_root is not a directory")
        self.demand_id: str = data["demand_id"]
        self.arts: list[dict] = data["artifacts"]
        self.errors: list[dict] = []
        self.checks: list[dict] = []
        self.external: list[dict] = []
        self.fragments_unverified: list[dict] = []
        self.abs: dict[str, str] = {}  # artifact id -> normalized absolute path
        self.pages: dict[str, tuple[_Page, str]] = {}  # html role -> parsed
        self.page_links: dict[str, set[str]] = {}  # html role -> linked artifact ids
        self._ids_cache: dict[str, set[str]] = {}

    # -- helpers ---------------------------------------------------------
    def err(self, code: str, message: str, **extra: str) -> None:
        self.errors.append({"code": code, "message": message, **extra})

    def run_check(self, name: str, fn) -> None:
        before = len(self.errors)
        fn()
        self.checks.append(
            {"name": name, "status": "passed" if len(self.errors) == before else "failed"}
        )

    def by_role(self, role: str) -> list[dict]:
        return [a for a in self.arts if a["role"] == role]

    def one(self, role: str) -> dict | None:
        found = self.by_role(role)
        return found[0] if len(found) == 1 else None

    def exists(self, art: dict) -> bool:
        return os.path.exists(self.abs[art["id"]])

    # -- checks ----------------------------------------------------------
    def check_roles(self) -> None:
        for role in EXACTLY_ONE:
            n = len(self.by_role(role))
            if n != 1:
                self.err("role_count", f"role {role} must have exactly one artifact, found {n}")

    def check_ids_paths(self) -> None:
        seen_ids: set[str] = set()
        for art in self.arts:
            if art["id"] in seen_ids:
                self.err("duplicate_id", f"duplicate artifact id {art['id']}", artifact=art["id"])
            seen_ids.add(art["id"])
        norm_seen: dict[str, str] = {}
        real_seen: dict[str, str] = {}
        for art in self.arts:
            p = self.abs[art["id"]]
            if p in norm_seen:
                self.err(
                    "duplicate_path",
                    f"{art['id']} repeats the path of {norm_seen[p]}",
                    artifact=art["id"],
                )
                continue
            norm_seen[p] = art["id"]
            if os.path.exists(p):
                r = os.path.realpath(p)
                if r in real_seen:
                    self.err(
                        "duplicate_path",
                        f"{art['id']} resolves to the same target as {real_seen[r]}",
                        artifact=art["id"],
                    )
                real_seen.setdefault(r, art["id"])

    def check_demand(self) -> None:
        for art in self.arts:
            d = art.get("demand_id")
            if d is not None and d != self.demand_id:
                self.err(
                    "demand_id_mismatch",
                    f"{art['id']} has demand_id {d!r}, expected {self.demand_id!r}",
                    artifact=art["id"],
                )

    def check_paths(self) -> None:
        for art in self.arts:
            p = self.abs[art["id"]]
            if os.path.exists(p):
                continue
            if os.path.islink(p):
                self.err(
                    "broken_symlink",
                    f"{art['path']} is a symlink whose target does not exist",
                    artifact=art["id"],
                )
            else:
                self.err("missing_path", f"{art['path']} does not exist", artifact=art["id"])

    def load_pages(self) -> None:
        for role in HTML_ROLES:
            art = self.one(role)
            if art and self.exists(art) and os.path.isfile(self.abs[art["id"]]):
                self.pages[role] = _parse_html(self.abs[art["id"]])
            elif art and self.exists(art):
                self.err("not_a_file", f"{art['path']} is not a file", artifact=art["id"])

    def check_html_identity(self) -> None:
        titles: dict[str, str] = {}
        for role, (page, text) in self.pages.items():
            art = self.one(role)
            assert art
            if not page.title:
                self.err("empty_title", f"{art['path']} has no non-empty <title>", artifact=art["id"])
            else:
                titles[role] = page.title.casefold()
            if self.demand_id not in text:
                self.err(
                    "demand_id_missing",
                    f"{art['path']} does not contain demand_id {self.demand_id}",
                    artifact=art["id"],
                )
        if len(titles) == 2 and titles["technical_html"] == titles["business_html"]:
            self.err("title_not_distinct", "technical and business pages share the same title")
        for role in MD_ROLES:
            art = self.one(role)
            if art and self.exists(art) and os.path.isfile(self.abs[art["id"]]):
                if self.demand_id not in _read_text(self.abs[art["id"]]):
                    self.err(
                        "demand_id_missing",
                        f"{art['path']} does not contain demand_id {self.demand_id}",
                        artifact=art["id"],
                    )

    def _index(self) -> dict[str, str]:
        idx: dict[str, str] = {}
        for art in self.arts:
            p = self.abs[art["id"]]
            idx.setdefault(p, art["id"])
            if os.path.exists(p):
                idx.setdefault(os.path.realpath(p), art["id"])
        return idx

    def _fragment_ids(self, path: str) -> set[str]:
        key = os.path.realpath(path)
        if key not in self._ids_cache:
            self._ids_cache[key] = _parse_html(path)[0].ids
        return self._ids_cache[key]

    def check_links(self) -> None:
        index = self._index()
        for role, (page, _text) in self.pages.items():
            art = self.one(role)
            assert art
            page_abs = self.abs[art["id"]]
            linked: set[str] = set()
            self.page_links[role] = linked
            for raw in page.hrefs:
                href = re.sub(r"[\t\r\n]", "", raw).strip()
                if not href:
                    continue
                parts = urlsplit(href)
                scheme = parts.scheme.lower()
                if scheme == "javascript":
                    self.err("javascript_link", f"javascript link in {art['path']}: {href}", page=art["id"])
                    continue
                if scheme in IGNORED_SCHEMES:
                    continue
                if scheme in EXTERNAL_SCHEMES:
                    item = {"page": art["id"], "url": href}
                    if item not in self.external:
                        self.external.append(item)
                    continue
                if scheme == "file":
                    if parts.netloc not in ("", "localhost"):
                        self.err("unsupported_link", f"unsupported file URL host: {href}", page=art["id"])
                        continue
                    target = url2pathname(parts.path)
                elif scheme:
                    self.err("unsupported_link", f"unsupported link scheme: {href}", page=art["id"])
                    continue
                else:
                    target = unquote(parts.path)
                if not target:
                    target = page_abs
                elif not os.path.isabs(target):
                    target = os.path.join(os.path.dirname(page_abs), target)
                target = os.path.normpath(target)
                if not os.path.exists(target):
                    code = "broken_symlink" if os.path.islink(target) else "broken_link"
                    self.err(code, f"link target does not exist: {href}", page=art["id"])
                    continue
                hit = index.get(target) or index.get(os.path.realpath(target))
                if hit:
                    linked.add(hit)
                elif os.path.isfile(target):
                    self.err(
                        "unregistered_link",
                        f"{art['path']} links to a file missing from the manifest: {href}",
                        page=art["id"],
                    )
                if parts.fragment:
                    self._check_fragment(art, href, target, unquote(parts.fragment))

    def _check_fragment(self, page: dict, href: str, target: str, frag: str) -> None:
        if frag == "top" or not os.path.isfile(target):
            return
        if target.lower().endswith((".html", ".htm")):
            if frag not in self._fragment_ids(target):
                self.err("missing_fragment", f"anchor #{frag} not found in link target: {href}", page=page["id"])
        else:
            item = {"page": page["id"], "url": href}
            if item not in self.fragments_unverified:
                self.fragments_unverified.append(item)

    def check_peer_links(self) -> None:
        tech, biz = self.one("technical_html"), self.one("business_html")
        if not tech or not biz:
            return
        if "technical_html" in self.page_links and biz["id"] not in self.page_links["technical_html"]:
            self.err("missing_peer_link", "technical page does not link to the business page", page=tech["id"])
        if "business_html" in self.page_links and tech["id"] not in self.page_links["business_html"]:
            self.err("missing_peer_link", "business page does not link to the technical page", page=biz["id"])

    def check_reachability(self) -> None:
        if len(self.page_links) != 2:
            return
        reach = self.page_links["technical_html"] | self.page_links["business_html"]
        pages = {a["id"] for a in (self.one(r) for r in HTML_ROLES) if a}
        for art in self.arts:
            if art.get("required", True) and art["id"] not in pages and art["id"] not in reach:
                self.err(
                    "unreachable_artifact",
                    f"required artifact {art['id']} ({art['path']}) is not linked from either page",
                    artifact=art["id"],
                )

    # -- driver ----------------------------------------------------------
    def run(self) -> dict:
        for art in self.arts:
            p = art["path"]
            self.abs[art["id"]] = os.path.normpath(p if os.path.isabs(p) else os.path.join(self.root, p))
        self.run_check("roles", self.check_roles)
        self.run_check("ids_and_paths", self.check_ids_paths)
        self.run_check("demand_id", self.check_demand)
        self.run_check("paths_exist", self.check_paths)
        self.load_pages()
        self.run_check("html_md_content", self.check_html_identity)
        self.run_check("local_links", self.check_links)
        self.run_check("peer_links", self.check_peer_links)
        self.run_check("reachability", self.check_reachability)
        return {
            "status": "failed" if self.errors else "passed",
            "demand_id": self.demand_id,
            "errors": self.errors,
            "checks": self.checks,
            "external_links_unverified": self.external,
            "fragments_unverified": self.fragments_unverified,
        }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate an analytics delivery manifest.")
    ap.add_argument("--manifest", required=True, type=Path)
    args = ap.parse_args(argv)
    try:
        data = load_manifest(args.manifest)
        result = Validator(args.manifest, data).run()
    except SchemaError as exc:
        print(json.dumps({"status": "error", "errors": [{"code": "schema", "message": str(exc)}]}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
