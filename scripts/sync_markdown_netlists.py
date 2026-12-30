#!/usr/bin/env python3
"""Check/sync standalone ngspice fences in lessons/LESSON26-42.md with netlist/*.cir.

The lesson Markdown is the source of truth for standalone diagrams.  This
helper verifies that every complete netlist fence matches its corresponding
file in netlist/ (matched by the first comment line), and can optionally
rewrite the Markdown fences from the files.

Usage:
    python3 scripts/sync_markdown_netlists.py           # report only
    python3 scripts/sync_markdown_netlists.py --write   # sync files -> Markdown
"""
from __future__ import annotations

import argparse
import glob
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD = ROOT / "lessons" / "LESSON26-42.md"
NET = ROOT / "netlist"


def norm(s: str) -> str:
    return s.replace("\u2212", "-").replace("\u2013", "-").strip()


LICENSE_COMMENT_RE = re.compile(
    r"^(?:"
    r"Copyright\s+\(C\)|"
    r"This program is free software|"
    r"it under the terms of|"
    r"the Free Software Foundation|"
    r"\(at your option\)|"
    r"This program is distributed in the hope|"
    r"but WITHOUT ANY WARRANTY|"
    r"MERCHANTABILITY or FITNESS|"
    r"GNU General Public License|"
    r"You should have received a copy|"
    r"along with this program|"
    r"of MERCHANTABILITY"
    r")",
    re.I,
)


def strip_license_header(txt: str) -> str:
    """Drop a leading `*` comment copyright/GPL block from a deck."""
    lines = txt.splitlines()
    out = []
    skipping = True
    for line in lines:
        if skipping:
            s = line.strip()
            if not s:
                continue
            if s.startswith("*"):
                cand = s.lstrip("*").strip()
                if not cand or LICENSE_COMMENT_RE.match(cand):
                    continue
            skipping = False
        out.append(line)
    return "\n".join(out).strip()


def blocks(lines: list[str]):
    i = 0
    while i < len(lines):
        if lines[i].startswith("```ngspice"):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            yield i, j, "\n".join(lines[i + 1 : j]).strip()
            i = j + 1
        else:
            i += 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    lines = MD.read_text().splitlines()
    files = {}
    for f in sorted(glob.glob(str(NET / "lesson*.cir"))):
        txt = strip_license_header(Path(f).read_text().strip())
        first = txt.splitlines()[0] if txt else ""
        files[norm(first)] = (Path(f).name, txt)
    opamp = strip_license_header((NET / "opamp.sub").read_text().strip())

    replacements = {}
    unmatched = []
    mismatches = []
    for bi, (i, j, body) in enumerate(blocks(lines)):
        first = body.splitlines()[0] if body else ""
        if first.startswith(".subckt OPAMP"):
            if body != opamp:
                mismatches.append((i + 1, "embedded OPAMP subcircuit", "netlist/opamp.sub"))
                replacements[bi] = opamp
            continue
        if norm(first) in files:
            name, txt = files[norm(first)]
            if body != txt:
                mismatches.append((i + 1, first, name))
                replacements[bi] = txt
            continue
        # Shared model / snippet fences are intentionally standalone excerpts.
        if first.startswith((".model", "* BJT lesson model", "* ... same", "D1 am_out")):
            continue
        unmatched.append((i + 1, first))

    for ln, first, name in mismatches:
        print(f"MISMATCH line {ln}: {first}  <->  {name}")
    for ln, first in unmatched:
        print(f"UNMATCHED line {ln}: {first}")
    print(f"Checked {sum(1 for _ in blocks(lines))} fences: "
          f"{len(mismatches)} mismatches, {len(unmatched)} unmatched")

    if args.write and replacements:
        for bi in sorted(replacements, reverse=True):
            i, j, _ = list(blocks(lines))[bi]
            lines[i + 1 : j] = replacements[bi].splitlines()
        MD.write_text("\n".join(lines) + "\n")
        print(f"Updated {len(replacements)} Markdown fences.")
    return 1 if unmatched else 0


if __name__ == "__main__":
    raise SystemExit(main())
