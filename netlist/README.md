# Netlists

Extracted ngspice netlists from the analog electronics lesson Markdown files.

## Source files

- `LESSON1-17.md` — Lessons 1–17
- `LESSON18-25.md` — Lessons 18–25
- `LESSON26-42.md` — Lessons 26–42

## Contents

90 complete, standalone ngspice netlists covering:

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

Or run all netlists:

```bash
for f in *.cir; do
  echo "=== $f ==="
  ngspice -b "$f" > "${f%.cir}.log" 2>&1
  tail -5 "${f%.cir}.log"
done
```

## Notes

- Lesson 14 does not have a complete standalone netlist in the source Markdown, so it is not included.
- Lesson 26 includes two fragment circuits (`lesson-26-output-resistance` and `same-devices-and-models-with-vinp-and-vinn-driven-...`) that reference device models from the preceding block; they are included as-is but are not complete standalone circuits.
- Lesson 36 includes the behavioral PLL lock-in demonstration (behavioral VCO, mathematical model — not discrete transistors).
- All netlists were verified element-by-element against `aispice draw` → `aispice netlist` roundtrip before extraction.

## License

GPLv3 — see `../LICENSE` for details.
