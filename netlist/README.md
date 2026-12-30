# Netlists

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

Extracted ngspice netlists from the analog electronics lesson Markdown files.

## Source files

- `../lessons/LESSON1-17.md` — Lessons 1–17
- `../lessons/LESSON18-25.md` — Lessons 18–25
- `../lessons/LESSON26-42.md` — Lessons 26–42

## Contents

93 standalone ngspice netlists (plus shared `opamp.sub`) covering:

- **Lessons 1–17**: RC/RL/RLC, diodes, rectifiers, clippers, clampers, zeners, BJT switch, BJT bias, CE amplifier, MOSFET I–V, MOSFET bias, common-source, source follower, current mirrors, active-loaded CS
- **Lessons 18–25**: Emitter follower, output resistance, BJT cascode, CE frequency response, MOS cascode, differential pairs (BJT and MOS), offset/CMRR, two-stage CMOS op-amp
- **Lessons 26–42**: Folded-cascode OTA, output stages (Class A/B/AB), op-amp characterization, behavioral macromodel, inverting/non-inverting/difference amplifiers, integrators/differentiators, active filters (Sallen-Key, MFB), comparators, Schmitt triggers, PLL (charge pump, loop filter, Colpitts VCO, behavioral lock-in demo), feedback fundamentals, oscillators (Wien bridge, phase-shift), mixers (behavioral, diode ring, Gilbert cell), LNA, AM modulation/demodulation, superheterodyne receiver

## Naming convention

Each file is named `lessonNN_<circuit-name>.cir`, where `NN` is the lesson number and `<circuit-name>` is derived from the circuit title comment in the lesson Markdown.

Example:
- `lesson01_rc-low-pass-step-response-and-frequency-response.cir`
- `lesson16_simple-bjt-current-mirror.cir`
- `lesson36_pll-lock-in-demonstration.cir`

## How to run

```bash
cd netlist
ngspice -b lesson01_rc-low-pass-step-response-and-frequency-response.cir
```

Or validate all netlists from the repository root:

```bash
python3 scripts/validate_netlists.py        # Lessons 26-42
# python3 scripts/validate_netlists.py --all  # include legacy Lessons 1-25
```

## Notes

- Lesson 14 does not have a complete standalone netlist in the source Markdown, so it is not included.
- Lessons 26–33 fragment netlists were repaired into standalone circuits (device models included; `opamp.sub` included where needed). The shared `opamp.sub` file must stay beside the netlists when running them.
- Lesson 36 includes the behavioral PLL lock-in demonstration (behavioral VCO, mathematical model — not discrete transistors).
- Lesson 26 includes the device-current/small-signal bench (`lesson26_lesson-26-device-currents-and-small-signal-parameters.cir`), which is new in this repair batch.
- All 93 standalone netlists (36 in Lessons 1–25, 57 in Lessons 26–42) pass `python3 scripts/validate_netlists.py --all` (ngspice 36, 27 °C). All 90 diagram-bearing circuits were checked element-by-element against `aispice draw` → `aispice netlist` roundtrip.
- Legacy Lessons 1–25 repairs: `lesson07_positive-clamper.cir` now includes its `D1N4148` model card, and `lesson13_cs-amplifier-bss138.cir` / `lesson15_common-drain-source-follower.cir` include a 1 MΩ output load so the AC-coupled output node is not floating. Their Markdown fences and schematics/figures were updated to match.
- Run netlists from a directory containing `opamp.sub` (or copy it beside them). The `scripts/validate_netlists.py` helper isolates runs in a temporary directory automatically.

## License

GPLv3 — see `../LICENSE` for details.
