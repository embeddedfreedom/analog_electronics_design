#!/usr/bin/env python3
"""Regenerate aiSPICE schematics/figures for figures embedded in lessons/LESSON26-42.md.

Pipeline (see schematics/SCHEMATIC_CONVERSION.md):
  markdown ngspice block -> temp .cir
  -> aispice draw --effort 3 -> schematics/<figure>.asc (directives retained)
  -> strip TEXT directive lines -> temp clean .asc
  -> aispice render --scale 2 -> figures/<figure>.png
  -> aispice netlist -> element-by-element roundtrip check

Usage:
    python3 scripts/regenerate_diagrams.py [--only 34,38] [--aispice PATH]
                                           [--skip-roundtrip-check]
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD = ROOT / "lessons" / "LESSON26-42.md"
SCHEM = ROOT / "schematics"
FIGS = ROOT / "figures"


def lesson_num(stem: str) -> int:
    m = re.search(r"lesson-?(\d+)", stem)
    return int(m.group(1)) if m else -1


def norm_token_line(line: str) -> str:
    line = line.strip()
    line = re.sub(r"\s+", " ", line)
    return line.replace(" ;", ";")


def element_lines(netlist: str) -> list[str]:
    """Return normalized element/model/include/control lines for comparison."""
    # Join SPICE continuation lines (models are often wrapped with '+').
    merged: list[str] = []
    for raw in netlist.splitlines():
        s = raw.strip()
        if not s or s.startswith("*"):
            continue
        if s.startswith("+") and merged:
            merged[-1] = merged[-1] + " " + s[1:].strip()
        else:
            merged.append(s)
    out = []
    for s in merged:
        if s.lower().startswith(("tran ", "ac ", "dc ", "op", "setplot", "wrdata", "print")):
            continue
        # canonicalize numeric suffixes for comparison (spice output may add units)
        s = re.sub(r"\b([0-9.]+)meg\b", lambda m: f"{m.group(1)}e6", s, flags=re.I)
        s = re.sub(r"\b([0-9.]+)mil\b", lambda m: f"{m.group(1)}e-3", s, flags=re.I)
        toks = norm_token_line(s).split()
        low = [t.lower() for t in toks]
        # aiSPICE's default generic models are not part of the source circuit.
        if len(low) == 3 and low[0] == ".model" and low[1] == low[2] and low[1] in {"nmos", "pmos", "npn", "pnp", "d"}:
            continue
        # aiSPICE emits the optional BJT substrate node (0) explicitly.
        if low and low[0].startswith("q") and len(low) == 6 and low[4] == "0":
            low = low[:4] + low[5:]
        out.append(" ".join(low))
    return out


def find_figure_blocks(lines: list[str]):
    """Yield (figure_stem, netlist_text) for each figure preceded by a fence."""
    for idx, line in enumerate(lines):
        m = re.search(r"!\[[^\]]*\]\((?:\.\./)?figures/([^)]+)\.png\)", line)
        if not m:
            continue
        end = idx - 1
        while end >= 0 and lines[end].strip() != "```":
            end -= 1
        if end < 0:
            continue
        start = end - 1
        while start >= 0 and not lines[start].startswith("```ngspice"):
            start -= 1
        if start < 0:
            continue
        yield m.group(1), "\n".join(lines[start + 1 : end]) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated lesson numbers, e.g. 34,38")
    ap.add_argument("--aispice", default=os.environ.get("AISPICE", "/tmp/opencode/aispice/aispice"))
    ap.add_argument("--skip-roundtrip-check", action="store_true")
    args = ap.parse_args()
    aispice = shutil.which(args.aispice) or args.aispice
    if not Path(aispice).exists():
        print(f"aispice binary not found: {aispice}", file=sys.stderr)
        return 2
    only = {int(x) for x in args.only.split(",")} if args.only else None
    lines = MD.read_text().splitlines()
    jobs = [(stem, txt) for stem, txt in find_figure_blocks(lines)
            if only is None or lesson_num(stem) in only]
    if not jobs:
        print("No matching figure blocks found.")
        return 1
    symbols = str(SCHEM)
    failures = []
    with tempfile.TemporaryDirectory(prefix="aispice_regen_") as td:
        tmp = Path(td)
        for stem, txt in jobs:
            cir = tmp / f"{stem}.cir"
            asc = tmp / f"{stem}.asc"
            clean = tmp / f"{stem}.clean.asc"
            png = tmp / f"{stem}.png"
            cir.write_text(txt)
            r = subprocess.run(
                [aispice, "--symbols", symbols, "draw", "--effort", "3",
                 "--output", str(asc), "--force", str(cir)],
                capture_output=True, text=True,
            )
            if r.returncode != 0 or not asc.exists():
                failures.append((stem, "draw", (r.stdout + r.stderr).strip()[-300:]))
                print(f"FAIL draw {stem}")
                continue
            # Editable schematic keeps directives; render copy strips TEXT lines.
            SCHEM.mkdir(exist_ok=True)
            FIGS.mkdir(exist_ok=True)
            shutil.copy2(asc, SCHEM / f"{stem}.asc")
            clean.write_text("\n".join(
                l for l in asc.read_text().splitlines() if not l.startswith("TEXT ")
            ) + "\n")
            r = subprocess.run(
                [aispice, "--symbols", symbols, "render", str(clean),
                 "-o", str(png), "--scale", "2"],
                capture_output=True, text=True,
            )
            if r.returncode != 0 or not png.exists():
                failures.append((stem, "render", (r.stdout + r.stderr).strip()[-300:]))
                print(f"FAIL render {stem}")
                continue
            shutil.copy2(png, FIGS / f"{stem}.png")
            if not args.skip_roundtrip_check:
                r = subprocess.run(
                    [aispice, "--symbols", symbols, "netlist", str(asc)],
                    capture_output=True, text=True,
                )
                if r.returncode != 0:
                    failures.append((stem, "netlist", (r.stdout + r.stderr).strip()[-300:]))
                    print(f"FAIL netlist {stem}")
                    continue
                orig = element_lines(txt)
                back = element_lines(r.stdout)
                missing = [x for x in orig if x not in back]
                extra = [x for x in back if x not in orig]
                if missing or extra:
                    # tolerate .include ordering and comments; report real diffs
                    failures.append((stem, "roundtrip", f"missing={missing[:4]} extra={extra[:4]}"))
                    print(f"FAIL roundtrip {stem}")
                    continue
            print(f"OK {stem}")
    print(f"\n{len(jobs) - len(failures)}/{len(jobs)} diagrams regenerated and verified.")
    for stem, stage, msg in failures:
        print(f"  {stem} [{stage}]: {msg}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
