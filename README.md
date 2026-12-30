# Analog Electronics Slow Burn — Lessons 1–42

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

- **`lessons/LESSON1-17.md`** — Lessons 1–17: RC/RL/RLC circuits, diodes and rectifiers, clippers/clampers/Zener regulators, BJT switching/bias/small-signal analysis, MOSFET I–V curves/bias/common-source/common-drain, current mirrors, active loads
- **`lessons/LESSON18-25.md`** — Lessons 18–25: BJT emitter follower, BJT and MOS cascodes, frequency response and the Miller effect, BJT/MOS differential pairs, offset/mismatch/CMRR, two-stage CMOS op-amp
- **`lessons/LESSON26-42.md`** — Lessons 26–42: Folded-cascode OTA, output stages, stability and capacitive loads, op-amp characterization, behavioral macromodel, amplifier applications, integrators/differentiators, active filters, comparators, PLL, feedback, oscillators, mixers, LNA, AM modulation, superheterodyne receiver

**All 93 standalone netlists were validated with ngspice 36 at 27 °C** (`python3 scripts/validate_netlists.py --all`). Lesson 14 has no standalone deck—it asks you to modify the Lesson 13 common-source netlist.

## Interactive Atlas

Open **`index.html`** in a browser for a standalone, offline-friendly atlas of the whole course:

- **42 lessons** across five tracks: Foundations (1–7), Devices (8–17), Amplifier Core (18–30), Applications (31–34), and Systems & RF (35–42)
- **90 schematic plates** (`figures/`) with matching editable aiSPICE `.asc` sources (`schematics/`)
- **94 dark-oscilloscope graphs** (`graphs/`) generated from the netlists (93 waveforms plus one operating-point bar chart)
- Search, track/path filters, expandable lesson cards, reference checkpoints, and a dual-mode schematic/waveform lightbox

Two study paths are defined in [`lessons/STUDY_PLAN.md`](lessons/STUDY_PLAN.md):

- **Path A — Core Analog (Lessons 1–34):** devices, mirrors, differential pairs, op-amp internals, amplifiers, integrators, filters, and comparators
- **Path B — Complete + RF (Lessons 1–42):** everything in Path A plus PLL, oscillators, mixers, LNA, AM, and the superheterodyne receiver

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
   cd netlist
   ngspice -b <netlist>.cir > <netlist>.log 2>&1
   ```
   Keep `opamp.sub` beside the netlists; decks using the shared `OPAMP` subcircuit include it from there.
4. **Compare** your results with the **Reference sim** column in each lesson's comparison table.
5. **Do the numericals.** At least one problem per lesson is a design problem.
6. **Check the waveform** in `graphs/` (or browse `index.html`) to see the simulated response plotted on a dark oscilloscope.

## Generating the Scope Graphs

All 94 dark-oscilloscope graphs in `graphs/` are regenerated from the netlists with:

```bash
python3 graphs/generate_scope_graphs.py
```

The script runs each deck in its own disposable temporary directory, copies `netlist/opamp.sub` into that directory, and writes `graphs/<base>.png`. Expected summary:

```text
=== Generated: 94 / 94  |  Failed: 0 ===
```

See [`graphs/README.md`](graphs/README.md) for the generator's `wrdata` parsing rules, plot styling, worked examples, and troubleshooting.

## Repository Contents

| File | Description |
|------|-------------|
| `index.html` | Standalone interactive atlas: 42 lessons, 90 schematic plates, 94 graphs, filters, and lightbox |
| `lessons/LESSON1-17.md` | Lessons 1–17: RC/RL/RLC, diodes/rectifiers, BJT/MOSFET fundamentals, current mirrors, active loads |
| `lessons/LESSON18-25.md` | Lessons 18–25: Emitter follower, cascodes, frequency response/Miller, differential pairs, offset/CMRR, two-stage op-amp |
| `lessons/LESSON26-42.md` | Lessons 26–42: Folded-cascode OTA, output stages, stability, characterization, macromodel, applications, filters, comparators, PLL, oscillators, mixers, LNA, AM, superheterodyne receiver |
| `lessons/STUDY_PLAN.md` | Study plan with lesson-by-lesson breakdown and time estimates |
| `figures/` | Rendered schematic PNGs embedded beside the complete netlists (90 figures) |
| `schematics/` | Editable `.asc` schematic sources and the custom `OPAMP5.asy` symbol (see `schematics/README.md`) |
| `netlist/` | Standalone ngspice netlists (93 `.cir` files across Lessons 1–42—Lesson 14 has no standalone deck—plus shared `opamp.sub`; see `netlist/README.md`) |
| `graphs/` | 94 dark-oscilloscope PNGs (93 waveforms + 1 operating-point chart) plus `generate_scope_graphs.py` and `README.md` |
| `scripts/` | Validation, Markdown/netlist sync, and aiSPICE diagram regeneration helpers |
| `lessons/NETWORK_AND_LINES_THEORY.md` | Network analysis and transmission-line theory prerequisite reference |
| `schematics/SCHEMATIC_CONVERSION.md` | Schematic conversion procedure and roundtrip verification notes |
| `LICENSE` | GPLv3 license text |

## License

All lessons and this README are licensed under the **GNU General Public License v3.0** — see `LICENSE` for details.

---

**Author:** Diptopal Basu (embeddedfreedom@gmail.com)

**Disclaimer:** This material is provided for educational purposes. The lessons are simplified teaching models, not vendor-specific models. Always verify with real component datasheets before building hardware.
