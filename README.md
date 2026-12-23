# Analog Electronics Slow Burn — Lessons 26–42

Copyright (C) 2026 Diptopal Basu <embeddedfreedom>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.

---

A complete, self-paced analog electronics course covering Lessons 1–42:

- **`LESSON1-17.md`** — Lessons 1–17: RC/RL/RLC circuits, diodes and rectifiers, BJT/MOSFET fundamentals, current mirrors, active loads, differential pairs
- **`LESSON18-25.md`** — Lessons 18–25: Output stages, frequency response, stability, op-amp characterization, and the behavioral macromodel
- **`LESSON26-42.md`** — Lessons 26–42: Amplifier applications, integrators/differentiators, active filters, comparators, PLL, oscillators, mixers, LNA, AM modulation, superheterodyne receiver

**All 93 standalone netlists (Lessons 1–42) were validated with ngspice 36 at 27 °C** (`python3 scripts/validate_netlists.py --all`).

## About

This is a self-study electronics course designed for learning by doing. Each lesson includes:

- **Concept** — The theory and intuition
- **Hand derivation** — Step-by-step math with assumptions stated
- **Worked numerical example** — Fully worked numbers to compare against
- **Circuit** — ngspice netlists to run exactly as written, with a rendered schematic beside each complete netlist
- **Analysis commands** — Exact `ngspice -b` commands to run
- **Comparison table** — Hand vs. Reference sim vs. Your sim
- **Numericals** — Problems to solve, including at least one design problem per lesson
- **Errata** — Per-lesson errata and open questions
- **Trap boxes** — Common pitfalls to avoid

## How to Use

1. **Read the concept and derivation** with the netlist closed.
2. **Write your predicted numbers on paper** before running ngspice.
3. **Run the netlist exactly as written:**
   ```bash
   ngspice -b <netlist>.cir > <netlist>.log 2>&1
   ```
4. **Compare** your results with the **Reference sim** column in each lesson's comparison table.
5. **Do the numericals.** At least one problem per lesson is a design problem.

## Repository Contents

| File | Description |
|------|-------------|
| `LESSON1-17.md` | Lessons 1–17: RC/RL/RLC, diodes, BJT/MOSFET fundamentals, differential pairs, op-amp internals |
| `LESSON18-25.md` | Lessons 18–25: Output stages, frequency response, stability, op-amp characterization |
| `LESSON26-42.md` | Lessons 26–42: Comparators, PLL, oscillators, mixers, LNA, AM, superheterodyne receiver |
| `STUDY_PLAN.md` | Study plan with lesson-by-lesson breakdown and time estimates |
| `figures/` | Rendered schematic PNGs embedded beside the complete netlists (90 figures) |
| `schematics/` | Editable `.asc` schematic sources and the custom `OPAMP5.asy` symbol (see `schematics/README.md`) |
| `netlist/` | Standalone ngspice netlists (including shared `opamp.sub`) for Lessons 26–42 |
| `scripts/` | Validation, Markdown/netlist sync, and aiSPICE diagram regeneration helpers |
| `LICENSE` | GPLv3 license text |

## License

All lessons and this README are licensed under the **GNU General Public License v3.0** — see `LICENSE` for details.

---

**Author:** Diptopal Basu (embeddedfreedom@gmail.com)

**Disclaimer:** This material is provided for educational purposes. The lessons are simplified teaching models, not vendor-specific models. Always verify with real component datasheets before building hardware.