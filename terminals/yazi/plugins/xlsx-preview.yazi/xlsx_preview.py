#!/usr/bin/env python3
"""Minimal xlsx/xlsm -> aligned text previewer using only the Python stdlib.

Why not DuckDB/GDAL: corporate DLP (CorpLink EDLP, "%TSD-Header-###%" container)
transparently decrypts files only for whitelisted processes. Python is
whitelisted, GDAL is not, so duckdb's st_read() only sees ciphertext.
"""
import re
import sys
import unicodedata
import zipfile
import xml.etree.ElementTree as ET

MAX_ROWS = 200
MAX_COLS = 80
MAX_CELL = 48
NS = {
    "m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
M = NS["m"]
ROW = "{%s}row" % M
COL_RE = re.compile(r"([A-Z]+)")


def col_index(ref):
    m = COL_RE.match(ref or "")
    if not m:
        return None
    n = 0
    for ch in m.group(1):
        n = n * 26 + ord(ch) - 64
    return n - 1


def sheet_targets(z):
    """Return [(name, zip_path), ...] in workbook order."""
    out = []
    try:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        targets = {rel.get("Id"): rel.get("Target", "") for rel in rels}
        for sheet in wb.findall("m:sheets/m:sheet", NS):
            rid = sheet.get("{%s}id" % NS["r"])
            target = targets.get(rid, "").lstrip("/")
            if not target:
                continue
            if not target.startswith("xl/"):
                target = "xl/" + target
            out.append((sheet.get("name", target), target))
    except Exception:
        pass
    if not out:
        for name in sorted(z.namelist()):
            if name.startswith("xl/worksheets/") and name.endswith(".xml"):
                out.append((name.rsplit("/", 1)[-1], name))
    return out


def read_shared(z):
    out = []
    try:
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            out.append("".join(t.text or "" for t in si.iter("{%s}t" % M)))
    except Exception:
        pass
    return out


def read_rows(z, path, shared):
    rows = []
    with z.open(path) as fh:
        for _, elem in ET.iterparse(fh, events=("end",)):
            if elem.tag != ROW:
                continue
            cells = {}
            next_idx = 0
            for c in elem.findall("m:c", NS):
                idx = col_index(c.get("r"))
                if idx is None:
                    idx = next_idx
                next_idx = idx + 1
                t = c.get("t")
                v = c.find("m:v", NS)
                val = v.text if v is not None and v.text is not None else ""
                if t == "s" and val.isdigit():
                    i = int(val)
                    val = shared[i] if i < len(shared) else ""
                elif t == "inlineStr":
                    val = "".join(x.text or "" for x in c.iter("{%s}t" % M))
                elif t == "b":
                    val = "TRUE" if val == "1" else "FALSE"
                val = val.replace("\t", " ").replace("\n", " ").replace("\r", " ")
                cells[idx] = val
            if cells:
                width = min(max(cells) + 1, MAX_COLS)
                rows.append([cells.get(i, "") for i in range(width)])
            else:
                rows.append([])
            elem.clear()
            if len(rows) >= MAX_ROWS:
                break
    return rows


def dwidth(s):
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in s)


def truncate(s, width):
    if dwidth(s) <= width:
        return s
    out = ""
    for ch in s:
        if dwidth(out) + dwidth(ch) > width - 1:
            break
        out += ch
    return out + "…"


def render(rows):
    widths = []
    for row in rows:
        for i, cell in enumerate(row):
            if i >= len(widths):
                widths.append(0)
            widths[i] = min(max(widths[i], dwidth(cell)), MAX_CELL)
    out = []
    for row in rows:
        parts = []
        for i, width in enumerate(widths):
            cell = truncate(row[i] if i < len(row) else "", width)
            parts.append(cell + " " * (width - dwidth(cell)))
        out.append("  ".join(parts).rstrip())
    return out


def preview(path):
    with zipfile.ZipFile(path) as z:
        sheets = sheet_targets(z)
        if not sheets:
            return "xlsx: no worksheet found"
        name, sheet_path = sheets[0]
        shared = read_shared(z)
        rows = read_rows(z, sheet_path, shared)
    lines = ["[%s]  sheets: %s" % (name, ", ".join(n for n, _ in sheets)), ""]
    lines += render(rows)
    return "\n".join(lines) if rows else "xlsx: empty worksheet"


try:
    skip = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    text = preview(sys.argv[1])
    print("\n".join(text.split("\n")[max(0, skip):]))
except Exception as e:
    print("xlsx preview error: %s" % e)
