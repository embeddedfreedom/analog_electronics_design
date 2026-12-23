#!/usr/bin/env python3
"""Run every lesson netlist with ngspice in an isolated temporary directory.

Usage:
    python3 scripts/validate_netlists.py [--only 34,37] [--timeout 90]
    python3 scripts/validate_netlists.py --all   # include legacy Lessons 1-25

ngspice returns status 1 for many successful `.control`-only runs because no
`.plot`/`.print` line is present.  The script therefore classifies a run as a
failure only when the log contains a real ngspice error or a known bad marker.
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NETLIST = ROOT / "netlist"
BAD = re.compile(
    r"(fatal error|simulation(s)? failed|singular matrix|timestep too small|"
    r"could not find|unknown subckt|no such file|syntax error|"
    r"unable to find definition|circuit not parsed)",
    re.I,
)


def lesson_number(path: Path) -> int:
    m = re.search(r"lesson(\d+)", path.name)
    return int(m.group(1)) if m else -1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated lesson numbers, e.g. 34,37")
    ap.add_argument("--all", action="store_true", help="also validate legacy Lessons 1-25")
    ap.add_argument("--timeout", type=int, default=120)
    args = ap.parse_args()
    only = {int(x) for x in args.only.split(",")} if args.only else None
    files = sorted(NETLIST.glob("lesson*.cir"), key=lambda p: (lesson_number(p), p.name))
    if only is not None:
        files = [p for p in files if lesson_number(p) in only]
    elif not args.all:
        files = [p for p in files if lesson_number(p) >= 26]
    if not files:
        print("No netlists found.")
        return 1

    failures = []
    with tempfile.TemporaryDirectory(prefix="ngspice_validate_") as td:
        tmp = Path(td)
        shutil.copy2(NETLIST / "opamp.sub", tmp / "opamp.sub")
        for src in files:
            shutil.copy2(src, tmp / src.name)
            try:
                proc = subprocess.run(
                    ["ngspice", "-b", src.name],
                    cwd=tmp,
                    capture_output=True,
                    text=True,
                    timeout=args.timeout,
                )
                log = (proc.stdout or "") + "\n" + (proc.stderr or "")
                bad = sorted({m.group(0).lower() for m in BAD.finditer(log)})
                # A missing output file is not checked here: several netlists only print.
                if bad:
                    failures.append((src.name, bad))
                    print(f"FAIL {src.name}: {', '.join(bad)}")
                else:
                    print(f"PASS {src.name}")
            except subprocess.TimeoutExpired:
                failures.append((src.name, ["timeout"]))
                print(f"FAIL {src.name}: timeout")
            finally:
                # keep the temp dir small; data files can be large
                for p in tmp.iterdir():
                    if p.name not in {"opamp.sub", src.name}:
                        try:
                            p.unlink()
                        except OSError:
                            pass
    print(f"\n{len(files) - len(failures)}/{len(files)} netlists passed.")
    if failures:
        for name, why in failures:
            print(f"  {name}: {why}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
