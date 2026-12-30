# Analog Electronics Slow Burn — Study Plan for Lessons 1–42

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

## Overview

This plan covers the complete analog electronics course contained in three documents:

| Document | Lessons | Topics |
|----------|---------|--------|
| `LESSON1-17.md` | Lessons 1–17 | Linear basics (RC, RL, RLC), diodes, BJT fundamentals, MOSFET fundamentals, current mirrors, active loads, differential pairs |
| `LESSON18-25.md` | Lessons 18–25 | BJT emitter follower, cascode, frequency response/Miller effect, differential pairs, op-amp characterization, behavioral op-amp macromodel |
| `LESSON26-42.md` | Lessons 26–42 | Folded-cascode OTA, output stages, frequency response, op-amp characterization/macromodel, amplifier applications, integrators/differentiators, active filters, comparators, PLL, oscillators, mixers, LNAs, AM modulation, superheterodyne receiver |

**Total: 42 lessons** — approximately 4,900 pages of material across ~9,000 lines.

All reference values in Lessons 26–42 were verified with **ngspice 36** at 27 °C. Lessons 1–25 were developed in earlier sessions.

---

## How to Use This Study Plan

Each lesson follows the same 7-part structure:

1. **Concept** — The theory and intuition (read first, with netlist closed)
2. **Hand derivation** — Step-by-step math with assumptions stated
3. **Worked numerical example** — Fully worked numbers to compare against
4. **Circuit** — ngspice netlist(s) to run exactly as written
5. **Analysis commands** — Exact `ngspice -b` commands to run
6. **Comparison table** — Hand vs. Reference sim vs. Your sim (fill in your results)
7. **Numericals** — Problems to solve, including at least one design problem per lesson

**Recommended workflow for each lesson:**

1. **Read the Concept and Hand derivation sections** with the netlist closed. Write your predicted numbers on paper first.
2. **Predict before you simulate.** Write down expected gain, bandwidth, offset, THD, etc. This is the most important step — it reveals what you actually understand vs. what you assume.
3. **Run the netlist exactly as written.** `ngspice -b <netlist>.cir > <netlist>.log 2>&1`
4. **Compare your measurements to the Reference sim column.** If you disagree by more than a few percent, check the Trap boxes before blaming the simulator.
5. **Do the Numericals.** At least one problem per lesson is a design problem — not just calculation.
6. **Keep a lab card:** prediction, measured value, discrepancy, one sentence on why.

---

## Study Order and Tracks

### Track A: Sequential (Recommended for first pass)

Work through lessons in numerical order: 1 → 42. Each lesson builds on the previous one. Do not skip lessons unless you already know the material cold.

### Track B: Focused (If you have limited time)

If you only need specific topics, follow these sub-tracks:

| Track | Lessons | Topic |
|-------|---------|-------|
| **Linear basics** | 1–4 | RC, RL, RLC, second-order systems |
| **Diodes** | 5–7 | Diode I–V, rectifiers, clippers/clampers, Zener |
| **BJT fundamentals** | 8–13 | BJT switch, bias, CE amplifier, small-signal |
| **MOSFET fundamentals** | 14–18 | MOSFET I–V, bias, CS, CD/CG |
| **Current mirrors & diff pairs** | 19–24 | Current mirrors, differential pairs, offset/mismatch/CMRR |
| **Op-amp internals** | 25–30 | Two-stage op-amp, folded-cascode, output stages, frequency response, characterization, macromodel |
| **Op-amp applications** | 31–33 | Inverting/non-inverting/difference amps, integrators/differentiators, active filters |
| **Comparator/PLL/filter** | 34–38 | Comparators, PLL basics/design, feedback, oscillators |
| **RF/Analog systems** | 39–42 | Mixers, LNA, AM modulation, superheterodyne |

---

## Time Estimates

These are estimates for doing each lesson properly (reading, predicting, simulating, comparing, doing numericals):

| Lesson | Estimated Time |
|--------|---------------|
| Lessons 1–17 | ~3–4 hours each |
| Lessons 18–25 | ~2–3 hours each |
| Lessons 26–33 | ~2–3 hours each |
| Lessons 34–42 | ~2–3 hours each |
| **Total estimated time** | **~60–80 hours** |

At 1–2 lessons per week, this is a **6–12 month** self-study course.

---

## Prerequisites

Before starting Lesson 1, you should be comfortable with:

- Basic algebra and solving simultaneous equations
- Complex numbers (phasors, $j\omega$)
- Basic calculus (derivatives, integrals — needed for capacitor/inductor equations)
- Basic trigonometry
- Basic circuit concepts: voltage, current, resistance, power, series/parallel circuits

If you are rusty on any of these, spend a week reviewing before starting Lesson 1.

---

## Tools You Need

- **ngspice 36** (installed and in your PATH) — `ngspice --version` should report ngspice-36
- **Python 3** with `numpy` for FFT analysis and data parsing
- **A text editor** for editing netlists
- **A spreadsheet or notebook** for recording predictions vs. measurements

---

## Lesson-by-Lesson Quick Reference

| Lesson | Topic | Key Numbers to Verify |
|--------|-------|----------------------|
| 1 | RC Low-Pass | Step response, $f_c = 1/(2\pi RC)$ |
| 2 | RC High-Pass / RL Circuits | High-pass response, RL time constant |
| 3 | RLC Series Resonance | $f_0 = 1/(2\pi\sqrt{LC})$, Q factor |
| 4 | Second-Order Systems | Pole-zero, step response |
| 5 | Diode I–V, Load-Line | Diode equation, load-line analysis |
| 6 | Rectifiers | Half-wave, full-wave, bridge |
| 7 | Clippers, Clampers, Zener Regulators | Clipping levels, Zener regulation |
| 8 | BJT as Switch | Cutoff, saturation |
| 9 | BJT Bias | Fixed, emitter-stabilized, divider bias |
| 10 | Small-Signal CE | $g_m$, $r_\pi$, midband gain |
| 11 | MOSFET I–V | Output/transfer curves |
| 12 | MOSFET Bias | Current source bias |
| 13 | Common-Source | $g_m$, $r_o$, gain |
| 14 | Source Degeneration | $R_S$, body effect |
| 15 | Common-Drain/Common-Gate | CD/CG gain |
| 16 | Current Mirrors | Basic, cascode |
| 17 | Active Load | CS with active load |
| 18 | BJT Emitter Follower | Voltage buffer |
| 19 | BJT Cascode | Output resistance, base-current limit |
| 20 | BJT Frequency Response | Miller effect, $f_H$ |
| 21 | MOSFET Cascode | Output resistance, Miller suppression |
| 22 | BJT Differential Pair | Diff gain, CMRR |
| 23 | MOSFET Diff Pair | With active load |
| 24 | Offset/Mismatch/CMRR | Resistor mismatch, CMRR |
| 25 | Two-Stage Op-Amp | $A_0$, UGF, PM, Miller comp |
| 26 | Folded-Cascode OTA | Intrinsic gain 664k (116.4 dB), $R_{out}$ 19.69 MΩ |
| 27 | Output Stages | Class A/B/AB THD/efficiency |
| 28 | Freq. Response/Stability | Poles, PM, capacitive loads |
| 29 | Op-Amp Characterization | Offset 17.3 µV, CMRR 95.8 dB, slew 3.73 V/µs |
| 30 | Behavioral Macromodel | UGF 910 kHz, PM 65.5°, SR 0.976 V/µs |
| 31 | Inverting/Non-Inverting/Diff Amps | Gain 9.9999, CMRR 179.33 dB |
| 32 | Integrators/Differentiators | Slope 10.053 V/s, $f_L$ 15.95 Hz |
| 33 | Active Filters | Sallen–Key LP/BP, MFB BP, $f_0$, $Q$ |
| 34 | Comparators | Threshold 0.501 V, hysteresis 2.28 V (±1.14 V), relaxation 12.82 kHz |
| 35 | PLL Basics | Charge pump, loop filter, VCO |
| 36 | PLL Design | Colpitts VCO ~240 kHz (theory 225 kHz), lock range 220–260 kHz |
| 37 | Feedback | Loop gain 10⁵, gain-10 loop PM 87.7° @ ~99 kHz; closed-loop BW 103.3/93.5 kHz |
| 38 | Oscillators | Wien bridge ~1551 Hz, buffered phase-shift ~2676 Hz, relaxation ~12.82 kHz |
| 39 | Mixers | IF 457 kHz, ideal conversion gain 2.5; diode ring ≈4 mV IF; Gilbert ≈59 mV IF |
| 40 | LNA | Gain 8.47 (18.56 dB) @ 100 MHz, bias ~3.3 mA, NF estimate ~3 dB |
| 41 | AM | Mod index 0.5, sidebands 999/1001 kHz; detector 0.409 V @ 1 kHz |
| 42 | Superhet | IF 10.7 MHz, image 121.4 MHz; IF2 2.78 V, detector 0.895 V @ 1 kHz |

---

## Suggested Study Schedule

| Phase | Lessons | Focus | Estimated Time |
|-------|---------|-------|----------------|
| **Foundation** | 1–7 | Linear circuits, diodes | 3–4 weeks |
| **Transistors** | 8–17 | BJT/MOSFET, bias, small-signal, mirrors | 6–8 weeks |
| **Op-Amp Core** | 18–30 | Two-stage OTA, folded-cascode, output stages, stability, macromodel | 6–8 weeks |
| **Applications** | 31–33 | Amplifiers, integrators, filters | 4–6 weeks |
| **Systems** | 34–42 | Comparators, PLL, oscillators, mixer, LNA, AM, superhet | 6–8 weeks |
| **Total** | **42 lessons** | **Complete analog electronics course** | **~6–12 months** |

---

## Tips for Success

1. **Never skip the hand derivation.** The point is not to get the right answer from ngspice — it's to learn to predict behavior before you see it.
2. **If your sim doesn't match the reference within ~10%**, stop and find why. Check the Trap boxes first.
3. **Keep a lab notebook.** Write down predictions, measurements, and one-sentence explanations for discrepancies.
4. **Don't skip the Numericals.** At least one problem per lesson is a design problem — this is where you actually learn to design, not just analyze.
5. **If you get stuck on a lesson, don't skip it.** Go back to the previous lesson and review. The material is cumulative.
6. **Build the circuits if you have a breadboard.** The netlists are designed to work with real components too (within tolerance).

---

## File Locations

| Document | Contents |
|----------|----------|
| `lessons/LESSON1-17.md` | Lessons 1–17 |
| `lessons/LESSON18-25.md` | Lessons 18–25 |
| `lessons/LESSON26-42.md` | Lessons 26–42 |

Standalone `.cir` netlists live in `netlist/` (keep `opamp.sub` alongside them). Run them with:
```bash
cd netlist
ngspice -b <netlist>.cir > <netlist>.log 2>&1
```

---

**Start with Lesson 1.** Good luck.