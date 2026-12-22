# MECS — Modular Electronic Circuits Simulator

## Implementation Plan

**Status:** Planning only — no code has been written yet.

**Version:** 1.3

**Revision:** 6 — real-time signal I/O contract: students feed live external signals (for example a song file) into netlist circuits, the simulator modulates/demodulates/processes them in real time, and the recovered signal is played out; visualisers display the live waveforms throughout. Reference models remain C; workbooks and instructor solutions added.

**Date:** 1 December 2026

**Working directory:** `/home/dipto/3.Technology/Electronics/MECS`

**Reference architecture:** MDCS at `/home/dipto/3.Technology/Digital_Control_Systems/Control_Systems_Emulator/MDCS`

**Document purpose:** This document consolidates the planning discussion: the requirements, the student product contract, the proposed architecture, the relationship to existing SPICE-family simulators, the accuracy strategy, the milestone plan, and the decisions and open questions.

---

## 1. Project Summary

MECS (Modular Electronic Circuits Simulator) is a real-time circuit simulator built around ordinary differential equations and a fixed-step RK4 solver — not a SPICE-style implicit MNA solver.

Reference models are C programs using a reusable component/device library. Students build their own circuits in a small SPICE-like netlist, parsed once at load into the same C API. There is no schematic GUI. The simulator runs indefinitely in soft real time, streams telemetry to Python visualisers, and produces time-domain, DC, frequency-response, and spectral plots. **Live external signals can be fed into the simulator (for example a song file into an AM modulator) and the recovered signal played out (for example after demodulation), turning MECS into a live software-defined radio bench.** The educational loop is MDCS's: the student derives the expected behaviour by hand, assembles the circuit, runs it in real time, measures, and compares.

The project follows the structure and real-time philosophy of MDCS (the user's control-systems emulator), applied to electronic circuits.

Target circuit families (eventually):

- AM and FM transmitters and receivers
- LNAs (common-source, cascode, inductively degenerated)
- Superheterodyne receivers (RF stage, mixer, IF, detector, AGC)
- PLLs (PFD, charge pump, loop filter, VCO, divider)
- Spread-spectrum and frequency-hopping systems (PRBS/chip-sequence sources, hopping LO, chip-rate timing)
- Digital modulations: BPSK, QPSK, higher-order PSK, with symbol stream sources, constellation mapping, carrier recovery, matched filtering
- General analog building blocks: Class A, Class B, Class C amplifiers; Common Emitter and Emitter Follower (Common Collector) stages; single-stage and multi-stage filters, oscillators, mixers, multipliers, AGC, limiters, FM discriminators, RSSI detectors, pre-emphasis/de-emphasis
- Receiver architectures: superheterodyne, direct-conversion (zero-IF), image-reject (Hartley/Weaver), SSB

Starting point: absolute basics at the component level.

The destination is the systems layer: complete, time-scaled AM/FM, superheterodyne, spread-spectrum/frequency-hopping, PSK/digital, and PLL demonstrations — including LNAs and image-rejection analysis. The component and device layers are the scaffolding that makes those systems trustworthy. The build order starts with the basics but is timeboxed; the systems demonstration is the payoff, not a distant afterthought.

**Foundation rule:** every component and behavioural block added before M3 must be general enough to serve these end-game systems without a core change. Specifically:
- Inductor currents (`DYNAMIC_I`) are in the state vector from Session 1 so LC tanks, VCOs, and LNA matching networks work without refactor.
- Time scaling is first-class so RF carriers, hop LO transitions, chip rates, and symbol rates can run live.
- Behavioural blocks (multiplier, VCO, PFD/CP/divider, op-amp) are authored once and reused across AM, FM, superhet, spread-spectrum, PSK/digital, and PLL models.
- Spectrum and Bode plots cover mixer products, sidebands, LO feedthrough, and image rejection.
- Symbol-rate baseband paths (NRZ, constellation mapping, matched filtering, carrier recovery) share the same state-space engine — no separate digital simulator.

### 1.1 Educational contract (1 December 2026)

**MECS is a student-facing educational simulator in the MDCS tradition: the student does the circuit analysis and assembles the circuit; the framework does the numerics and the real-time execution.**

- **Audience:** electronics students learning circuit analysis and design. They read a workbook, derive the expected behaviour by hand, build the circuit in a small netlist, run it in real time, measure, and compare. They do not edit the framework.
- **Real-time signal I/O:** students can feed live external signals into a running circuit (for example a song file into an AM modulator, or an IF tone into a mixer) and stream the recovered signal out (for example after demodulation), turning MECS into a live software-defined radio bench. The input path maps external samples onto netlist source nodes each RK4 step; the output path streams processed samples to a signal sink or visualiser.
- **Student interface:** a compact SPICE-like netlist (R, L, C, sources, probes, devices, analyses). It is parsed once at load into the same C API used by reference models. It is deliberately a subset of SPICE, not a general netlist standard.
- **Reference models:** complete, author-written C models for every circuit and system in the roadmap. Component-level circuits also have netlist equivalents; full systems (AM/FM/superhet/PLL/digital) remain C because they need modulation, control state machines, and measurement logic. They ship with conventional analog notes, derivations, measurements, comparison tables, and validation evidence.
- **Workbooks are the primary student deliverable.** Each exercise is: theory reference → student hand analysis → build task (starter netlist) → prediction → real-time run → measurement → comparison → extension. Instructor solutions are separate.
- **No GUI:** students edit text netlists; there is no schematic capture, drag-and-drop, or topology editor. The netlist is the student-facing circuit language.
- **Author-facing framework:** the C component/device library, solver, real-time loop, analysis stack, and netlist parser are framework code. The engine assembles the equations; neither author nor student hand-derives per-circuit ODEs.
- **Real-time is required for workbook exercises:** live feedback is the point. Pre-flight gates every student circuit against the step budget; exercises are designed to run in real time on the target machine. Reference models and validation may run offline.
- **Private learning:** the author's own basics sprint, concept labs, and exploratory experiments remain private and are not part of the student product.
- **Public deliverables:** framework source (GPLv3), reference models, notes, workbooks, instructor solutions, visualisers, validation reports, and demonstrations.

Every reference model package ships with simulator, visualiser, notes, README, optional presets, and validation evidence. Every workbook exercise ships with a prompt, schematic, starter netlist, prediction table, and a separate instructor solution. Reference notes show the derivation as a worked reference; the workbook asks the student to reproduce it before consulting the notes.

### 1.2 Student experience

The intended loop is:

1. Open a workbook exercise. Read the objective, theory reference, schematic, and specifications.
2. Derive by hand: bias point, small-signal parameters, gain, input/output impedance, corner frequency, or whatever the exercise asks. Record the predictions in the workbook table.
3. Copy the starter netlist to `exercise.cir` and build or modify it using the netlist reference (§8.5).
4. Run it (`./run_netlist.py exercise.cir`); pre-flight checks topology and the real-time step budget.
5. Watch the live visualiser; measure the quantities the workbook asks for.
6. Compare measured against predicted, explain the difference, and iterate: change a value or topology, predict again, run again.
7. Consult the reference notes only after attempting the derivation. Instructor solutions are separate.

**Live signal loop (systems exercises):** for modulation/demodulation exercises, an external signal source (song file, microphone, test tone, or arbitrary waveform) feeds into the circuit input node each RK4 step; the simulator processes it in real time; the recovered output signal is streamed to a signal sink or visualiser. The workbook specifies the input source, carrier, and expected recovered signal.

The workbook is explicit that the bench is MECS. Reference notes keep the lab-manual framing; each reference model's `README.md` states that the figures are produced by MECS and validated against ngspice to within the stated tolerance, with a link to `validation/report.md`.

---

## 2. Requirements

### 2.1 Simulation philosophy

- Circuits are modelled with ODEs and solved with RK4.
- Not a QUCS/ngspice-style solver: no implicit integration, no Newton-at-every-timestep MNA engine for the dynamic part.
- Real-time execution, running indefinitely.
- High RF frequencies are acknowledged as not feasible in real time; the simulator targets low/moderate frequencies and uses exact time scaling for RF demonstrations.

### 2.2 Circuit definition

- Reference models are written in C against the component/device API; the engine assembles the equations.
- Student exercises are written in a small SPICE-like netlist. The netlist is parsed once at load into the same C API; it is a student front end, not a second simulator or a runtime DSL.
- No schematic GUI and no drag-and-drop editor. Students build by editing netlists; they do not edit framework internals.
- Component-level building blocks first, then larger systems. System-level reference models remain C; netlists cover component-level exercises and sub-blocks.

### 2.3 Visualisation

- Plot all relevant graphs (time-domain signals, device curves, etc.).
- Draw frequency-response graphs (Bode magnitude/phase), spectra, and DC sweeps.

### 2.4 Device models

- Transparent, textbook-complete device models.
- BJT: Ebers–Moll as the learning model, extended to Gummel–Poon as the SPICE-parity model, with Miller capacitance/effect and supporting effects.
- FET: MOSFET Level 1 (Shichman–Hodges + Meyer capacitances); JFET later.
- Accuracy should be reasonably close to other SPICE models when compared like-for-like.

### 2.5 Real-time behaviour

- Soft real-time execution with wall-clock pacing.
- Indefinite runtime with bounded memory.
- Live telemetry and live plots.

---

## 3. Reference Materials Reviewed

The parent folder `/home/dipto/3.Technology/Electronics/` contains extensive electronics material. The most relevant references for MECS:

### 3.1 Device modelling and simulation

- Andrei Vladimirescu — *The SPICE Book*
- Kenneth Kundert — *The Designer's Guide to SPICE and Spectre*
- Farid Najm — *Circuit Simulation*
- Jan Ogrodzki — *Circuit Simulation Methods and Algorithms*
- Jiri Vlach & Kishore Singhal — *Computer Methods for Circuit Analysis and Design*

### 3.2 Analog and RF circuit design

- Behzad Razavi — *Fundamentals of Microelectronics*, *Design of Analog CMOS Integrated Circuits*, *RF Microelectronics*
- Paul Gray & Robert Meyer — *Analysis and Design of Analog Integrated Circuits*
- Sedra & Smith — *Microelectronic Circuits*
- Paul Horowitz & Winfield Hill — *The Art of Electronics*
- R. Jacob Baker — *CMOS Circuit Design, Layout, and Simulation*
- Thomas H. Lee — *The Design of CMOS Radio-Frequency Integrated Circuits*
- Ali Hajimiri & Thomas H. Lee — *The Design of Low Noise Oscillators*
- Jon Hagen — *Radio-Frequency Electronics*
- Bowick — *RF Circuit Design*
- Ludwig & Bogdanov — *RF Circuit Design*
- Pozar — *Microwave Engineering*
- ARRL Handbook

### 3.3 Existing simulation material

- `NgSPICE Simulation Files/RC Circuit/` — RC circuit with AC sweep and transient plots
- `Lines_and_Fields/` — simple KiCad resistor circuit (Kirchhoff's laws)
- `qucs-0.0.19/`, `Xschem/`, QUCS tutorials and getting-started guides
- `Notes for Training/Circuit Suggestions.txt` — a phased roadmap of analog circuits:
  - Phase 1 (Razavi): wide-swing cascode current mirror, CMOS differential pair, bandgap reference
  - Phase 2 (Gray & Meyer): two-stage op-amp, folded-cascode OTA, amplifier noise
  - Phase 3 (Hajimiri): inductively degenerated LNA, cross-coupled LC VCO, Gilbert cell mixer

This roadmap maps naturally onto the MECS milestone plan.

---

## 4. Relationship to MDCS

MECS closely follows the MDCS structure and conventions:

### 4.1 What carries over

- Per-circuit model folders, each with `docs/`, `simulator/` (C), `visualiser/` (Python), `Makefile`, `run_sim.py`, `README.md`.
- C core for deterministic real-time execution.
- Python for plotting and analysis.
- Real-time pacing with `clock_nanosleep(CLOCK_MONOTONIC)` on absolute deadlines.
- Lockstep timing, jitter alerts, self-healing absolute timeline.
- socat PTY telemetry from simulator to visualiser.
- Decimated sample streams and bounded memory for indefinite runs.
- Linux-only, GPLv3 headers, `AGENTS.md`, `build/` output, `scripts/`.

### 4.2 What is different

- MDCS hand-codes one physics model per folder.
- MECS adds a reusable component/device library and solver; each model folder contains an author-written circuit program that instantiates and wires components. The engine assembles the equations; the author does not hand-derive them.
- MECS adds DC operating-point analysis, small-signal AC/Bode analysis, FFT/spectrum analysis, and SPICE-parity validation.
- MECS adds a student-facing netlist front end for workbook exercises, parsed once into the same C API.
- MECS adds a student-facing package per reference model: visualiser, notes, optional presets, and validation evidence.
- MECS adds a separate workbook tree with starter netlists and instructor solutions.
- MECS notes are conventional analog chapters (derivation, predicted values, measurement, comparison, real-world effects), serving as worked reference solutions; workbooks are the student path.

---

## 5. Relationship to ngspice, Xyce, and Qucs-S

### 5.1 Comparison

| Dimension        | ngspice                                               | Xyce                               | Qucs-S                                  | MECS                                                                                  |
| ---------------- | ----------------------------------------------------- | ---------------------------------- | --------------------------------------- | ------------------------------------------------------------------------------------- |
| Core formulation | Modified Nodal Analysis (MNA)                         | MNA                                | MNA (via ngspice/Xyce/Qucsator backend) | State-space ODE + capacitance matrix                                                  |
| Integration      | Implicit (trapezoidal/Gear), adaptive step            | Implicit BDF/trapezoidal, adaptive | Implicit via backend                    | Explicit **fixed-step RK4**                                                           |
| Execution model  | Batch / interactive, faster-than-real-time            | Batch, MPI-parallel HPC            | GUI batch                               | **Soft real-time, wall-clock-locked, indefinite**                                     |
| Circuit entry    | SPICE netlist (+ scripting)                           | SPICE netlist (+ scripting)        | Schematic capture GUI                   | **C API (reference models) + SPICE-like netlist (students)**                          |
| Device models    | Extensive, production-grade (Gummel–Poon, BSIM, etc.) | Extensive, advanced                | Backend-dependent                       | Textbook-comprehensive (EM/GP BJT, Level 1 MOS), **fully transparent and modifiable** |
| Analyses         | DC, AC, transient, noise, distortion, pole-zero       | + harmonic balance, UQ             | DC, AC, transient, S-params             | DC, AC/Bode, FFT, swept-sine; noise later                                             |
| Circuit scale    | Small to large                                        | Very large / parallel              | Small to medium                         | Small (tens of nodes)                                                                 |
| Stiff circuits   | Handles well                                          | Handles well                       | Handles well                            | **Weakness** — small `dt` required                                                    |
| Live interaction | Limited                                               | None                               | None                                    | **Live plots; students build/rewire via netlist at load time; no in-run topology editor** |
| RF at real speed | No                                                    | No                                 | No                                      | No — but **exact time scaling** for live demos                                        |

### 5.2 The real differences

1. **Explicit RK4 vs implicit MNA.** SPICE tools solve a nonlinear algebraic system with Newton–Raphson at every time step and choose step sizes adaptively to control local error. MECS uses fixed-step RK4 on an explicit state-space model. The trade is simplicity, transparency, determinism, and real-time pacing for numerical efficiency and stiffness tolerance.

2. **Wall-clock execution vs simulated-time execution.** SPICE tools run as fast as they can and produce a waveform file. MECS runs one simulated second per wall-clock second (or a defined real-time factor), indefinitely, with live telemetry. It is a running instrument, not a batch calculation.

3. **Two entry levels over one engine.** Reference models are native C: circuit, sources, modulation, control state machines, measurement logic, and real-time loop in one process. Student exercises use a small SPICE-like netlist that is parsed once at load into the same C API; it is a front end, not the framework's runtime representation. There is no re-parse or restart within a run: the netlist is loaded once, and editing it starts a fresh run. There is no separate simulation engine. The netlist exists for accessibility, not as a general netlist standard.

4. **Transparency.** An Ebers–Moll transistor in MECS is a documented set of equations that can be read and probed internally, and modified by the author. Production SPICE models are more accurate for silicon but less transparent for learning.

5. **Interactivity and state access.** The author can change component values and topology mid-run in C; students build and rewire by editing a netlist and rerunning. Reference models ship with curated presets. In all cases, PLL lock, oscillator startup, AGC action, and demodulated audio are watched live. Fixed-step determinism makes the simulation reproducible and embeddable (potentially on an MCU or connected to hardware later, as MDCS does with HIL).

6. **Exact time scaling.** Scaling all L, C, and transit times by $k$ preserves voltages, currents, impedances, Q, and device operating points while slowing all dynamics by $k$. This lets RF topologies run live at scaled frequencies with plots labelled in physical units.

### 5.3 Why build it

- It is a real-time circuit bench: watch a CE amplifier bias up, see Miller capacitance reduce bandwidth, watch a PLL lock, hear an AM station demodulate.
- It makes system-level circuits natural: PLLs, AGC loops, superheterodyne receivers, and modulators are control systems wrapped around circuits; in SPICE they are awkward netlists plus post-processing, in MECS they are code.
- It is transparent by construction: every device equation, state variable, and numerical choice is visible and modifiable.
- It is deterministic and embeddable: fixed-step RK4 has no adaptive-step variability and a state vector that can be inspected or moved to hardware later.
- It enables compelling live demonstrations: interactive circuit behaviour is difficult to show with batch SPICE.
- It fills a visible gap: complete, runnable AM/FM/superheterodyne/spread-spectrum/frequency-hopping/PSK/digital/PLL demonstrations are rare in circuit simulators. Most examples stop at a single block (detector, mixer, VCO) or move to system-level tools with behavioural blocks. A code-defined, real-time, documented receiver chain — including heterodyne image rejection, hop LO timing, PSK constellation/EVM/BER, and LNA gain/NF — is a genuine differentiator.
- Building it is itself educational: implementing Ebers–Moll, Miller effect, stiffness, RK4, and topology handling teaches more than using a mature simulator.
- It makes the student do the intellectual work: derive the expected behaviour, assemble the circuit, measure, and explain the difference. That is MDCS's loop applied to circuits, and it is how circuit basics become intuition rather than memorised formulas.

### 5.4 When not to build it

- If the goal is to verify a real design against silicon, use ngspice/Xyce or a commercial simulator. MECS models will not match a foundry PDK.
- If the goal is large circuits, high frequency, or production accuracy, SPICE-family tools win outright.
- If the only goal were "simulate this circuit accurately," building a simulator is irrational — use ngspice.
- If the goal is a production schematic editor or a general SPICE replacement, MECS is the wrong shape: the student netlist is deliberately small, there is no GUI, and reference systems remain C.

MECS is the circuit analogue of MDCS: a real-time, code-first, transparent emulator for learning, experimentation, and demonstration. The healthiest relationship is complementary: **use ngspice as the validation oracle** for device models and small-signal results, and use MECS for live, interactive, system-level work.

---

## 6. Architecture

### 6.1 Repository layout

```
MECS/
├── AGENTS.md
├── README.md
├── PLAN_v1.3.md
├── requirements.txt
├── run_netlist.py     # parse, pre-flight, build, and run a workbook netlist
├── LICENSES/
├── framework/
│   ├── core/          # state vector, topology, RK4, real-time loop, telemetry
│   ├── components/    # R, L, C, transformer, probes, sources, dependent sources
│   ├── devices/       # diode, BJT, MOSFET, JFET, varactor, op-amp, OTA,
│   │                  # multiplier, PLL blocks (PFD, charge pump, VCO, divider)
│   ├── analysis/      # DC operating point, AC/Bode, FFT, swept sine, sweeps
│   ├── netlist/       # student netlist parser, symbol table, line-numbered errors
│   └── common/        # config, safe math, keypress, logging
├── models/
│   ├── rc_lowpass/
│   ├── rc_highpass/
│   ├── rlc_series/
│   ├── rlc_bandpass/
│   ├── diode_rectifier/
│   ├── bjt_ce_amplifier/
│   ├── bjt_class_a_amplifier/
│   ├── bjt_class_b_amplifier/
│   ├── bjt_class_c_amplifier/
│   ├── bjt_emitter_follower/
│   ├── mosfet_cs_amplifier/
│   ├── opamp_active_filter/
│   ├── sallen_key_lowpass/
│   ├── mfb_bandpass/
│   ├── ladder_lowpass/
│   ├── filter_cascade_4th/
│   ├── agc/
│   ├── limiter/
│   ├── fm_discriminator/
│   ├── rssi/
│   ├── pre_emphasis/
│   ├── ssb_tx/
│   ├── ssb_rx/
│   ├── direct_conversion_rx/
│   ├── lc_vco/
│   ├── varactor_tuned_oscillator/
│   ├── jfet_common_source/
│   ├── gilbert_mixer/
│   ├── pll/
│   ├── am_transmitter/
│   ├── am_receiver/
│   ├── fm_transmitter/
│   ├── fm_receiver/
│   ├── superhet_receiver/
│   ├── heterodyne_receiver/
│   ├── lna_common_source/
│   ├── lna_cascode/
│   ├── lna_inductive/
│   ├── spread_spectrum_tx/
│   ├── frequency_hopping_rx/
│   ├── bpsk_tx/
│   ├── bpsk_rx/
│   ├── qpsk_tx/
│   └── qpsk_rx/
├── workbooks/         # student exercises: prompts, starter netlists, schematics
├── solutions/         # instructor solutions: worked derivations, final netlists
├── validation/        # ngspice parity harness, shared configs, reports
├── scripts/           # socat bridges, config generator
├── docs/notes/        # engineering notes
└── build/
```

Each reference model folder follows the MDCS pattern:

```
models/<circuit>/
├── docs/              # reference notes (derivation shown)
├── simulator/         # C reference model + Makefile
├── visualiser/        # scope.py / bode.py / spectrum.py
├── presets/           # curated value variants (optional)
├── run_sim.py
└── README.md
```

Workbook exercises live in a separate tree, one folder per exercise:

```
workbooks/<milestone>/<exercise>/
├── exercise.md        # objective, theory reference, schematic, tasks, prediction table
├── starter.cir        # student starting netlist; copy to exercise.cir before editing
├── schematic.svg
└── README.md          # how to run and what to record

solutions/<milestone>/<exercise>/
├── solution.md        # worked derivation, expected values, common mistakes
├── final.cir          # completed netlist
└── results/           # reference plots and measurements
```

### 6.2 ODE formulation

Circuits are solved as a state-space ODE:

$\dot{x} = f(x,t), \qquad x = [\text{dynamic node voltages},\ \text{inductor currents},\ \text{behavioral states}]$

Both `DYNAMIC_V` (capacitor voltages) and `DYNAMIC_I` (inductor currents) states are present in the state vector from Session 1. An RL or RLC circuit does not require a core change — only the inductor component is added later.

Each RK4 stage:

1. Evaluate all resistive device currents, source currents, and inductor currents from the current state.
2. Stamp a **capacitance matrix** $C(v)$ from all capacitors, including device junction/diffusion capacitances (Cπ, Cμ, Cgs, Cgd).
3. Solve $C(v)\,\dot{v} = i_{\text{total}}(v, i_L, t)$ for the derivatives (small dense LU solve).
4. Apply RK4 with a fixed step `dt`.

The author never performs these steps by hand. They declare nodes and components through the API; the engine performs the stamping and derivative evaluation. §8.1 makes the division of responsibility explicit.

Consequences:

- **Miller effect is not hardcoded.** Cbc/Cgd are stamped as floating capacitors, so input capacitance multiplication, pole splitting, and bandwidth degradation emerge from the solve automatically.
- Nonlinear capacitances (bias-dependent Cje/Cjc, Meyer Cgs/Cgd) are handled naturally as $C(v)$.
- Inductor equations are $L\,di_L/dt = v_L$, with a small default DCR to avoid ideal-inductor-loop singularities.

**Node classification:**

Every node is classified into one of four types:

| Node type | Physical meaning | Voltage determined by |
|---|---|---|
| `SOURCE` | Node pinned by a voltage source | `v = V_source` (boundary condition) |
| `DYNAMIC_V` | Node with a capacitive path to ground | `C·dv/dt = i_inj` (integrated state) |
| `DYNAMIC_I` | Inductor current state | `L·di/dt = v_L` (integrated state) |
| `ALGEBRAIC` | Resistor-only / current-source node | `0 = i_inj` (instant KCL solve) |

`DYNAMIC_I` states live in the state vector alongside capacitor voltages and behavioral states. Both `DYNAMIC_V` and `DYNAMIC_I` are supported from Session 1 — an RL or RLC circuit does not require a core change; only the inductor component is added later.

**Topology handling:**

- Nodes with no capacitive path to ground are classified `ALGEBRAIC` and solved by a small Newton step each stage. This avoids capacitor-loop singularities without stiff parasitics.
- Ideal voltage sources become prescribed supernodes (`SOURCE` type).
- Floating ideal voltage sources: Session 1 requires one terminal at ground (`b == ground`); a floating source is rejected with a clear message. Floating support (supernode machinery with source current as an extra unknown) is deferred to M1 — the two-node API does not change, so no circuit file needs rewriting.
- The build-time validator rejects or fixes unsupported topologies with clear error messages.
- Floating capacitive islands get a documented reference (large resistor + tiny capacitance to ground) so common-mode is defined without adding stiff dynamics.

### 6.3 RK4 pipeline and numerical safeguards

- Fixed-step, double precision.
- Integer step counter (`t = n·dt`) so simulation time never drifts.
- Safe exponential (`expl`-style limiting) and pn-junction voltage limiting.
- NaN/overflow traps.
- Optional energy monitor for LC circuits.
- `dt` advisor: linearize at the operating point, estimate the fastest eigenvalue (Gershgorin bound or numerical Jacobian), enforce the RK4 stability bound `dt < 2.785/|λ|max`, and recommend `dt ≈ τ_min/10` to `τ_min/20` for accuracy. The pre-flight check turns this into a real-time feasibility verdict.
- Pulse/PWL sources have finite rise/fall times; no ideal discontinuities inside an RK4 step.
- Step-halving convergence check available at setup or in validation mode.

**Derivative computation per state type:**

- `DYNAMIC_V`: `C(v)·dv/dt = i_inj(v, i_L, t)` — capacitor current from KCL.
- `DYNAMIC_I`: `L·di_L/dt = v_L` — inductor voltage from KCL at the node above the inductor; the node voltage itself is algebraic.
- `SOURCE` and `ALGEBRAIC`: no derivative; `SOURCE` voltages are prescribed, `ALGEBRAIC` voltages satisfy `0 = i_inj` at each RK4 stage.

### 6.4 DC operating point

A separate Newton solver on the resistive network (with gmin/source stepping) computes DC bias, used for:

- initial conditions (start biased circuits at the operating point instead of a long settling transient),
- small-signal AC linearization,
- device parameter extraction (gm, gds, Cπ, Cμ at bias).

Oscillators start from zero state (plus optional tiny seed) so startup is visible.

### 6.5 Real-time execution

- Wall-clock-locked loop: absolute deadlines, `clock_nanosleep`, jitter statistics and alerts (MDCS pattern).
- If compute falls behind: report a real-time-factor warning and either slip simulation time or reduce telemetry rate — never silently drift.
- Telemetry decimated to plot rate; ring buffers; optional full-rate CSV streaming in rotating files, so runtime is indefinite with bounded memory.
- Keys: pause/resume, quit, toggle analysis (MDCS-style `S/T/Q`).
- **Real-time signal I/O:** external analog signals (for example a song file, microphone, or IF tone) are buffered into the C simulator and sampled each RK4 step onto an `EXTERNAL` netlist source node; the probed output signal is decimated to the signal sample rate and streamed out to a signal sink or Python visualiser. Signal sample rate and RK4 `dt` are synchronized by sample-and-hold or linear interpolation so the simulation clock and signal clock stay aligned. Underruns/overruns are reported; signal never corrupts the simulation state or blocks the RK4 hot loop.

---

## 7. Component and Device Library

### 7.1 Passive components

- R, C (optional ESR/ESL), L (DCR + optional parallel C)
- Coupled inductors/transformer
- Potentiometer
- Smooth switch
- Voltage and current probes
- Component tolerances: each R, C, L carries a tolerance parameter (default $\pm 1\%$ for R, $\pm 20\%$ for ceramic C, $\pm 20\%$ for electrolytic C, $\pm 10\%$ for L). Two ways to use them: (a) **preset corners** — `--preset tolerance` sets worst-case values, hours to implement, sufficient for most teaching; (b) **Monte Carlo** — $N$ runs with values drawn from the tolerance distribution, histogram of results, about a week to implement. Temperature coefficients TC1/TC2 per component (used when device temperature is enabled, §7.8).

### 7.2 Sources

- DC, sine, pulse, PWL, exponential
- AM/FM modulated-source helpers
- PRBS / chip-sequence source for spread-spectrum and frequency-hopping models
- Frequency-agile / hopping LO source (arbitrary frequency step sequence, dwell time per hop)
- Symbol-stream source (bit rate, symbol rate, NRZ/Manchester line coding, preamble)
- Constellation mapper (BPSK, QPSK, higher-order PSK: I/Q baseband symbols from bit stream)
- VCVS, VCCS, CCVS, CCCS
- Noise sources (later phase)
- **Hum / mains interference sources:**
  - Direct injection: 50 Hz or 60 Hz sine (plus 100/120/180 Hz harmonics) added to a node. Simplest.
  - Capacitive coupling: 1–10 pF from a virtual "mains" node to a circuit node. Models wire-to-wire coupling.
  - Ground loop: 0.1–1 $\Omega$ in the ground return path, with a 50/60 Hz current flowing through it. Models the classic audio ground-loop hum.
  - All three are existing components (sine, capacitor, resistor) — no framework changes.

### 7.3 Diode

- Shockley equation
- Series resistance
- Junction capacitance CJ0/VJ/M/FC
- Transit time TT
- Optional breakdown (BV/IBV)
- SPICE-compatible default parameters

**Temperature:** device parameters adjust with temperature as in SPICE — $I_S(T) = I_S(T_{\text{NOM}}) \cdot (T/T_{\text{NOM}})^{XTI/N} \cdot \exp\!\left(\frac{E_G q}{k}\left(\frac{1}{T_{\text{NOM}}} - \frac{1}{T}\right)\right)$, plus junction capacitances. Global `SimOpts.T` sets the operating temperature (default $27\,^\circ\text{C}$). **Electrothermal (optional, §7.8):** per-device thermal state with $C_{\text{th}} \cdot dT/dt = P - (T - T_{\text{ambient}})/R_{\text{th}}$, where $P$ is the instantaneous device dissipation. Thermal time constants are milliseconds to seconds; the electrical states are microseconds. This introduces slow dynamics that RK4 handles naturally (a slow state that barely moves per step), but the combined system is stiffer than pure electrical, which is noted in §11.6.

### 7.4 BJT

**Learning model: Ebers–Moll + hybrid-pi.** **Parity model: Gummel–Poon.**

Ebers–Moll is the model of record for notes and intuition: it exposes $g_m$, $r_\pi$, $r_o$, junction capacitances, and the Miller effect without Gummel–Poon's extra parameters. Gummel–Poon is the SPICE-compatible target and reduces to EM when high-level injection, recombination, and related parameters are neutral. Implement EM first, build the canonical circuits against it, then extend to GP and compare like-for-like. Do not make GP the first model; it adds numerical machinery before it adds understanding.

Features:

- IS, BF, BR, NF, NR
- Forward and reverse operation
- Early effect (VAF/VAR), base-width modulation
- High-level injection (IKF/IKR)
- Recombination (ISE/NE, ISC/NC)
- RB/IRB/RBM, RC, RE (internal Newton solve per device to keep the global state small)
- CJE/VJE/MJE, CJC/VJC/MJC/XCJC, CJS
- TF/XTF/VTF/ITF/PTF, TR — diffusion capacitances
- Cbc is the Miller capacitance; the Miller effect emerges from the solve
- Temperature parameters: TNOM, XTI, EG, XTB
- Noise parameters: KF/AF (later phase)

EM subset: IS, BF, BR, NF, NR, VAF/VAR, RB/RC/RE, CJE/CJC, TF/TR. GP adds high-level injection (IKF/IKR), recombination (ISE/NE, ISC/NC), and the remaining temperature and parasitic terms.

**Temperature:** device parameters adjust with temperature as in SPICE — $I_S(T) = I_S(T_{\text{NOM}}) \cdot (T/T_{\text{NOM}})^{XTI/N} \cdot \exp\!\left(\frac{E_G q}{k}\left(\frac{1}{T_{\text{NOM}}} - \frac{1}{T}\right)\right)$, plus $\beta(T)$, $V_{BE}(T)$ (about $-2\,\text{mV}/^\circ\text{C}$), and junction capacitances. Global `SimOpts.T` sets the operating temperature (default $27\,^\circ\text{C}$). **Electrothermal (optional, §7.8):** per-device thermal state with $C_{\text{th}} \cdot dT/dt = P - (T - T_{\text{ambient}})/R_{\text{th}}$, where $P = V_{CE} \cdot I_C$ is the instantaneous device dissipation. Thermal time constants are milliseconds to seconds; the electrical states are microseconds. This introduces slow dynamics that RK4 handles naturally (a slow state that barely moves per step), but the combined system is stiffer than pure electrical, which is noted in §11.6.

### 7.5 MOSFET

Target model: **Level 1 Shichman–Hodges**, matching ngspice Level 1 behaviour.

Features:

- VTO, KP, GAMMA (body effect), PHI, LAMBDA, W/L
- RD/RS
- Meyer capacitances Cgs/Cgd/Cgb
- Cgd gives the Miller effect
- Junction diodes
- Optional EKV-style subthreshold model later

Parity claim applies to Level 1 against ngspice Level 1, not against BSIM.

**Temperature:** device parameters adjust with temperature as in SPICE — mobility $\propto T^{-1.5}$, $V_{TO}(T)$, $K_P(T)$, junction capacitances. Global `SimOpts.T` sets the operating temperature (default $27\,^\circ\text{C}$). **Electrothermal (optional, §7.8):** per-device thermal state with $C_{\text{th}} \cdot dT/dt = P - (T - T_{\text{ambient}})/R_{\text{th}}$, where $P = V_{DS} \cdot I_D$ is the instantaneous device dissipation.

### 7.6 JFET and varactor

- JFET (Shichman–Hodges analog: IDSS, VP, lambda, transconductance gm)
- Varactor: $C(V) = C_0 / (1 + V/V_R)^M$ for VCO tuning and frequency-agile LO

**Temperature:** as SPICE for JFET; varactor temperature coefficients as per model card. **Electrothermal (optional, §7.8):** as for MOSFET, with $P = V_{DS} \cdot I_D$ (JFET) or $P = V \cdot I_{\text{leak}}$ (varactor, usually negligible).

### 7.7 Behavioural blocks

- Op-amp: A0, GBW, second pole, slew rate, rails, Rout
- OTA
- Analog multiplier
- Sine VCO
- PFD + charge pump + divider
- Mixer (switching and Gilbert variants): sum/difference products, conversion gain, LO leakage
- Image-rejection helper (I/Q quadrature paths for heterodyne analysis)
- Matched filter / integrate-and-dump (symbol-rate baseband for PSK demodulation)
- Carrier recovery (Costas loop or squaring loop for BPSK/QPSK carrier phase tracking)
- Symbol timing recovery (early-late gate or Gardner for symbol clock synchronization)
- Pulse shaping: raised-cosine / root-raised-cosine transmit and receive filters
- AGC (automatic gain control): envelope detector + loop filter + variable gain
- Limiter: hard/soft clipping for FM demodulation chains
- FM discriminator / ratio detector: FM-to-AM conversion for demodulation
- RSSI detector: logarithmic or diode-based signal-strength measurement
- Pre-emphasis / de-emphasis: FM audio weighting networks
- Fading / multipath channel model: Rayleigh/Rician with Doppler (for digital comms)

These sit alongside real transistor-level versions, so a PLL or mixer can be built from devices or from behavioural blocks. Behavioural blocks are authored once and reused across AM, FM, superhet, spread-spectrum, frequency-hopping, PSK/digital, and PLL models.

All model equations are documented in each model's `docs/` with references to the parent textbooks.

### 7.8 Real-world effects

Effects that turn an idealised circuit into a bench measurement. All are optional per model (enabled by flags in `SimOpts` or per-component parameters) and used to make the notes' "real-world effects" section concrete.

- **Temperature:** global `SimOpts.T`; device parameters adjust as in §7.3–7.6. Used by temperature sweeps (DC OP at multiple $T$, Bode at multiple $T$) and by the notes' "how much does the gain drift" sections. Standard in every model from M1 onward.
- **Electrothermal (thermal drift over time):** optional per-device thermal state. $C_{\text{th}} \cdot dT/dt = P - (T - T_{\text{ambient}})/R_{\text{th}}$, with $P = V_{CE} \cdot I_C$ (BJT), $V_{DS} \cdot I_D$ (MOSFET), $I^2 R$ (resistor). Enables thermal runaway demos (Class A), crossover-distortion-vs-temperature (Class B), and bias drift over minutes. Adds slow states to the state vector; RK4 integrates them alongside the electrical states. First scheduled in M5.
- **Hum / mains interference:** three models (§7.2). Direct injection for "what does 60 Hz on the input do"; capacitive coupling for "why does an unshielded wire hum"; ground loop for "why does a differential input still hum when both ends share ground". Schedules across M2–M4 as models need them.
- **Component tolerances:** per-component, used as preset corners (fast) or Monte Carlo (thorough). §7.1 lists the parameters.
- **Noise:** statistical sources, scheduled M5 (§9, §11.5).

Each real-world effect is documented in the model's `docs/notes.md` as a named sub-section: what it is physically, why the ideal model doesn't show it, and what the measurement shows when the effect is enabled.

### 7.9 Filters (single-stage and multi-stage)

Analog filters are a first-class model family, distinct from the signal-processing blocks in §7.7 (matched filter, pulse shaping). The engine has no stage abstraction: a filter is a network of R/L/C and, when active, op-amp/OTA blocks. Single-stage and multi-stage filters use the same authoring path; the whole network is stamped and solved together, so inter-stage loading is captured automatically.

**Single-stage blocks**

- First-order passive sections: RC low-pass/high-pass, RL low-pass/high-pass.
- Second-order passive sections: RLC band-pass, notch, low-pass, high-pass.
- Second-order active sections: Sallen–Key (low-pass, high-pass, band-pass), multiple-feedback (MFB) band-pass, Tow–Thomas state-variable biquad.
- Each block ships as a model package (simulator, visualiser, notes, optional presets, validation report).

**Multi-stage and higher-order**

- Cascade sections by connecting one section's output node to the next section's input node; no framework change and no per-stage ODE derivation.
- Buffered cascades (op-amp/OTA between sections) and unbuffered passive cascades are both supported. The notes derive the ideal product of the isolated stage responses, compare it with the measured overall response, and explain the difference as inter-stage loading.
- Standard alignments — Butterworth, Chebyshev, Bessel, elliptic — are realised as cascaded biquads or as an LC ladder.
- LC ladders use series inductors (`DYNAMIC_I`) and shunt capacitors (`DYNAMIC_V`); the default DCR avoids the ideal-inductor-loop singularity. An $N$-th-order ladder carries $N$ states plus algebraic nodes.
- State count grows linearly with order; the dense capacitance-matrix solve grows roughly cubically but stays small at the plan's "tens of nodes" scale. Filter variants reuse the engine and notes template, so the incremental cost is one model package each.

**Analysis and validation**

- AC/Bode with poles/zeros, group delay, input/output impedance; transient step and impulse response; swept-sine for large-signal active filters.
- Parity is checked per stage and overall: the same netlist runs in ngspice at the same component values, and the cascade is compared at tolerance corners as well as nominal.
- Filter responses are sensitive to component tolerance, $Q$, and temperature, so the §7.8 effects and the preset/Monte Carlo paths are directly useful here.

**Constraints**

- Wide separation between poles (for example a 1 Hz and a 1 MHz corner in one cascade) and very high-$Q$ sections set `dt` from the fastest pole. Pre-flight reports the step budget (§8.2); time scaling buys wall-clock headroom for live demos but does not reduce the total step count. Reference-model demos with extreme cases run offline or in slow motion (§11.6); workbook filter exercises stay inside the real-time envelope.
- The op-amp macromodel (A0, GBW, second pole, slew rate, rails, Rout) is sufficient for the M2 active filters; transistor-level op-amps are used where the notes need device-level accuracy (§11.2).
- Filter noise analysis is deferred to M5 with the rest of the noise work (§9).

---

## 8. Circuit Authoring Interfaces

MECS has two authoring levels over one engine.

**Reference-model API (C).** A compact C API; circuits are built by adding nodes and components. **Authors do not hand-derive the state equations.** They declare nodes and components; the engine stamps the capacitance matrix and evaluates the derivative functions from the component models. If a supported circuit requires hand-derived equations, that is a framework gap to fix, not the intended workflow.

**Student netlist.** Workbook exercises use a small SPICE-like netlist, parsed once at load into this same API. Students write netlists, not C. The netlist is a front end: it creates the same `Circuit` object, so there is no second solver and no duplicated device physics.

The C API is the implementation and reference-model interface. Advanced students may read the C reference models, but the workbook path does not require C.

```c
Circuit *c = circuit_new("bjt_ce_amp");
Node *gnd = circuit_ground(c);
Node *vin = circuit_node(c, "vin");
Node *vout = circuit_node(c, "vout");
Node *vcc = circuit_node(c, "vcc");

add_vsource_dc(c, vcc, gnd, 12.0);          /* grounded: b == gnd */
add_vsource_dc(c, top_cell, mid_tap, 1.5);  /* floating: deferred to M1 */
add_vsource_sine(c, vin, gnd, 0.010, 1e3, 0.0);   /* 10 mV, 1 kHz */
add_resistor(c, 47e3, vcc, vout);
add_resistor(c, 4.7e3, vout, gnd);
add_capacitor(c, 10e-6, vin, gnd);

BJTModel m = bjt_gummel_poon_default();
m.IS = 1e-14; m.BF = 150; m.VAF = 100;
m.CJE = 20e-12; m.CJC = 5e-12; m.TF = 400e-12;
BJT *q1 = add_bjt(c, &m, base, vout, gnd);

probe_voltage(c, vout, "v_out");
probe_current(c, q1->collector, "i_c");

SimOpts o = sim_defaults();
o.dt = 1e-6; o.timescale = 1; o.realtime = true; o.t_end = SIM_FOREVER;
return sim_run(c, &o);
```

A workbook circuit is a netlist:

```
* rc_lowpass.cir
V1 in 0 PULSE(0 1 0 1u 1u 1 2)
R1 in out 1k
C1 out 0 1u
.tran 1u 5m
.probe V(out)
.end
```

This is the student-facing form. §8.5 defines the supported grammar; §8.6 defines the workbook that wraps it.

**Source API contract (Session 1):** `add_vsource_dc(c, a, b, V)` takes two nodes. Session 1 validates `b == ground` (or `a == ground`) and rejects a floating source with a clear message. The two-node signature is unchanged when floating support lands in M1 — only the validation relaxes, so no circuit file needs rewriting.

**State layout:** the state vector holds capacitor voltages (`DYNAMIC_V`), inductor currents (`DYNAMIC_I`), and behavioral states. Both voltage and current states are supported from Session 1; the inductor component itself is added in Session 2/M1 without touching the core solver.

A Python DSL is not needed in v1: the netlist is the student-facing layer, and reference models stay in C, matching MDCS.

### 8.1 What the engine derives vs. what the author writes

There is no symbolic math engine and no CAS. The API does not "derive" equations in the algebraic sense. It evaluates pre-coded device equations and assembles the circuit numerically.

| Layer                                                                                                               | Who provides it                              | When                       |
| ------------------------------------------------------------------------------------------------------------------- | -------------------------------------------- | -------------------------- |
| Device constitutive equations (diode Shockley, BJT Ebers–Moll/Gummel–Poon, MOSFET Level 1, capacitor/inductor laws) | Component library, written once in C         | Once per device type       |
| Device parameter defaults and parameter structs                                                                     | Component library                            | Once per device type       |
| Analytic Jacobians and charge/capacitance terms                                                                     | Component library                            | Once per device type       |
| KCL/network equations, capacitance matrix $C(v)$, resistive current vector $i(v)$                                   | Engine, by stamping                          | Automatically, per circuit |
| Algebraic-node solve and voltage-source supernodes                                                                  | Engine                                       | Automatically, per circuit |
| Topology, component values, sources, probes                                                                         | Author's C file or student netlist            | Per circuit                |
| Netlist parsing and pre-flight validation                                                                            | Framework, by parsing into the C API          | Once per student circuit   |
| Behavioural blocks not in the library (custom VCO, PLL element, control loop)                                       | Author, as state equations or library blocks | Only when needed           |

So the MDCS contrast is:

- **MDCS:** the author writes the plant ODEs for each system; the framework integrates them.
- **MECS:** the plant is the circuit; the component library encodes the physics; the engine assembles and integrates it. The per-circuit derivation burden is replaced by wiring components.

The cost is that adding a new device type requires implementing its equations once, carefully. Standard circuits built from supported components require no hand derivation. M0 exists to prove that claim on the simplest case: an RC circuit declared as two components must produce the correct first-order ODE without the author writing it.

### 8.2 Pre-flight checks and experiment guardrails

A "wrong circuit" is two different problems:

1. **Structurally invalid** — floating nodes, capacitor loops, inductor cutsets, ideal-voltage-source loops, no DC path to ground, conflicting sources. These are rejected before simulation with a specific error and a suggested fix.
2. **Valid but numerically expensive** — very small $R C$, very large $L/R$, fast device parasitics, extreme bias. These do not crash; they force a small `dt`, which can exceed the real-time budget.

Every circuit therefore passes a pre-flight check before `sim_run`:

- **Topology validation:** connectivity, ground reference, source/capacitor/inductor loops, algebraic-node classification into `SOURCE`, `DYNAMIC_V`, `DYNAMIC_I`, or `ALGEBRAIC`. A floating voltage source (neither terminal at ground) is rejected with a clear message in Session 1; floating support lands in M1 without API change.
- **DC operating point:** if it fails, report the node or device and the likely cause.
- **Fastest-mode estimate:** linearize at the operating point and find the largest pole magnitude $|\lambda|_{\max}$, or estimate $\tau_{\min}$ from the $R C$ and $L/R$ combinations.
- **Step budget:** RK4 stability requires $dt < 2.785/|\lambda|_{\max}$; accuracy requires roughly $dt \approx \tau_{\min}/10$ to $\tau_{\min}/20$. Convert this to steps per second and compare with the measured real-time budget of the machine.
- **Mode decision:** reference models run in real time if feasible; otherwise they suggest a time-scale factor $k$ or fall back to slow-motion/offline with a visible real-time factor. Workbook circuits have no offline fallback: they must meet the real-time budget or be revised.

Students may change **both values and topology** in their own netlist. This is the point of the workbook: they assemble the circuit, not just tune a finished one. Pre-flight is therefore a hard gate, not a suggestion: it rejects invalid topologies with a specific error and rejects circuits that cannot meet the real-time step budget, with the measured budget and a suggested fix (larger R, smaller C, fewer stages, or a larger time-scale factor).

Workbook exercises declare a recommended component range and a target `dt` in the exercise metadata. The ranges keep the intended solution inside the real-time envelope without removing the student's design choices; the pre-flight budget check remains the hard gate. Reference models keep their curated preset envelopes.

The curated envelope lives in the model package (for example `presets/experiment.json`: parameter name, default, minimum, maximum, units) for reference models, and in the exercise metadata for workbooks. It is not part of the C API.

**Preset selection:** each reference model's `run_sim.py` accepts `--preset <name>` to select a curated variant (for example `--preset fast`, `--preset slow`). Workbook exercises may declare variants in the same way. Preset names and their parameter deltas are documented in the model's README or the exercise.

The author can override warnings and run anyway; students cannot. Author mode is permissive and diagnostic; workbook mode is guarded and real-time.

### 8.3 Reference notes template

Each reference model's `docs/notes.md` is a conventional analog chapter, not simulator documentation. It is the worked reference solution for the corresponding workbook: it shows the derivation the student is asked to reproduce. The template is fixed:

1. **Circuit description** — one paragraph of what the circuit does and why it matters.
2. **Schematic** — the circuit drawn as a schematic figure, not as code.
3. **Hand derivation** — conventional analog style. Small-signal equivalent circuit (hybrid-$\pi$ for BJT, hybrid-$\pi$/T for MOSFET, $s$-domain for filters), KCL/KVL applied to the equivalent circuit, resulting transfer function or gain expression. **Assumptions stated explicitly** (e.g., "assume $V_A = \infty$", "assume $C_\mu$ is constant", "assume active region"). References to §3.2 texts where the derivation mirrors a textbook treatment.
4. **Predicted values** — a table of the numbers from the derivation: gain, input/output impedance, corner frequency, bias point, lock time, conversion gain, etc.
5. **Measurement** — simulation output presented as lab data. Figures are lab-bench style: scope traces with grid and cursors, Bode plots with $\pm$ dB and $\pm$ degrees axes, DC curve-tracer outputs, spectrum analyser screenshots. Axis labels in physical units (Hz, $\Omega$, dB, $^\circ$). No mention of "simulation", "RK4", "state vector", or `dt`.
6. **Comparison table** — predicted vs measured, one row per quantity, difference column, one-sentence explanation per difference (e.g., "0.2% bias shift from Early effect", "5% bandwidth difference from bias-dependent $C_\mu$").
7. **Real-world effects** — temperature drift (gain vs $T$, bias vs $T$), thermal drift over time (if electrothermal enabled), hum (if hum sources enabled), component tolerance (preset corners or Monte Carlo histogram), noise (if noise analysis enabled). Each with a figure and one paragraph.
8. **What this model does NOT capture** — explicit limitations: ideal LO with no phase noise, no package parasitics, no PCB trace inductance, no dielectric absorption, no EMI/EMC. Honest list of what a bench would show that the model doesn't.
9. **Validation** — the ngspice comparison summary: DC OP within X mV, AC gain within Y dB, transient RMS within Z%, spectra within W dB. Links to `validation/report.md` for the full parity suite output.

The notes are written **as the model is built**, not deferred. §8.4 covers voice and figure style; §8.3 is the structure; §8.6 is the workbook structure. Notes are **compact** — each circuit gets its own derivation and comparison, 4–8 h of writing per model, not a full textbook chapter.

### 8.4 Reference notes voice and figure style guide

The reference notes are written as an analog textbook chapter, not as simulator documentation. The conventions:

- **Voice:** third person, textbook tone. "The midband gain is $A_v = -g_m(R_C \parallel R_L \parallel r_o)$" — not "The simulator computes…" or "The RK4 integrator produces…".
- **Notation:** conventional analog notation throughout. $g_m$, $r_\pi$, $r_o$, $C_\pi$, $C_\mu$, $\beta$, $V_{BE}$, $A_v$, $f_H$, $f_L$, $Z_{\text{in}}$, $Z_{\text{out}}$, $s = j\omega$. The state-space formulation is a property of the engine, not of the notes. No `x`, no `dx/dt`, no `C(v)`, no mention of RK4 or `dt` in `docs/notes.md`.
- **Schematic:** drawn as a circuit (resistor symbols, transistor symbols, source symbols), with values labelled. Not as `add_resistor(c, ...)` code.
- **Figures:** lab-bench style. Scope traces have grid, time/div, volts/div, cursors. Bode plots have magnitude and phase, gain/phase margin markers. DC curve-tracer outputs show the family of curves with parameter labels. Spectra have harmonic/mixer-product markers. Figures look like they came from an oscilloscope or a network analyser — because the student is reading them as measurements.
- **Framing:** results are "measurements" or "the bench shows", not "simulation output". "The measured midband gain is $-178$, within $1\%$ of the predicted $-180$." Not "the simulation produced $-178$".
- **README honesty:** `README.md` (not `docs/notes.md`) contains one sentence: *"The measurements in `docs/notes.md` are produced by MECS (this repository) and validated against ngspice to within the tolerances stated in `validation/report.md`."* The `docs/notes.md` itself contains no such disclosure — the student reads it as a lab manual. This is the intended contract: pedagogy in the notes, honesty in the README.
- **Workbook voice is different.** The workbook is second person, imperative, and task-oriented: "Derive…", "Build…", "Predict…", "Run…", "Compare…". It gives the problem statement and the prediction table, not the worked derivation. §8.6 defines the structure.

Every reference model's notes are reviewed against this guide before the model is considered done (§14 milestone rule).

### 8.5 Student netlist format

The netlist is the student's circuit language: a small, line-oriented, SPICE-like format. It is parsed once at load, validated, and converted into the same C API calls a reference model would make. It is deliberately not a general SPICE dialect.

**Lexical rules**

- One element or directive per line; blank lines and lines beginning with `*` or `#` are ignored.
- The first non-space character determines the line type, as in SPICE.
- Names are case-insensitive. Ground is `0` or `gnd`.
- Values use SPICE suffixes: `T`, `G`, `Meg`, `K`, `m` (milli), `u`, `n`, `p`, `f`. `M` is milli; `Meg` is mega.
- No expressions, loops, conditionals, or scripting in v1. Values are numeric literals.

**Elements (added by milestone)**

| Form | Meaning |
|---|---|
| `R<name> n+ n- value` | Resistor |
| `C<name> n+ n- value [IC=<v>]` | Capacitor |
| `L<name> n+ n- value [IC=<i>]` | Inductor |
| `V<name> n+ n- DC value` | DC voltage source |
| `V<name> n+ n- SIN(offset amplitude freq [phase])` | Sine source |
| `V<name> n+ n- PULSE(v1 v2 delay rise fall width period)` | Pulse source |
| `V<name> n+ n- PWL(t1 v1 t2 v2 ...)` | Piecewise-linear source |
| `V<name> n+ n- EXTERNAL [dc=<v>]` | External real-time signal source; uses `dc` (default `0`) for DC OP/AC linearization, and overwrites voltage each RK4 step from the configured input feed (song file, microphone, test tone). M2+ |
| `I<name> n+ n- ...` | Current source, same source forms |
| `D<name> anode cathode model` | Diode (M1) |
| `Q<name> collector base emitter model` | BJT (M1) |
| `M<name> drain gate source bulk model` | MOSFET (M2) |
| `J<name> drain gate source model` | JFET (M4) |
| `O<name> out in+ in- model` | Op-amp macromodel (M2); the model card carries rails and gain/bandwidth |
| `E<name> n+ n- nc+ nc- gain` | VCVS (M2) |
| `G<name> n+ n- nc+ nc- gain` | VCCS (M2) |
| `X<name> n1 n2 ... subckt` | Subcircuit instance (M2) |

**Directives**

| Form | Meaning |
|---|---|
| `.model name type (param=value ...)` | Device model card |
| `.tran tstep tstop [tstart]` | Transient analysis |
| `.dc source start stop step` | DC sweep |
| `.ac dec npoints fstart fstop` | AC/Bode analysis |
| `.temp temp` | Device temperature for the run (M5) |
| `.probe V(node) I(element)` | Signals to stream and plot |
| `.options dt=... timescale=... realtime=...` | Simulation options |
| `.feed <source> TYPE [path=<file>] [freq=<Hz>] [rate=<Hz>] [gain=<g>] [loop=LOOP]` | Configures an `EXTERNAL` source element (e.g. `V1`): `TYPE` is `file` (with `path=...`), `mic`, or `tone` (with `freq=...`); `LOOP` is `yes` or `no`. M2+ |
| `.signal V(node) [gain=<g>]` | Routes a probed node voltage to the live signal output sink (device/pipe appropriate to the signal band) at signal rate; defaults to the single `.probe` if omitted. M2+ |
| `.include file` | Include a model-card file (M1) |
| `.subckt name n1 n2 ...` / `.ends` | Subcircuit definition (M2) |
| `.end` | End of netlist |

**Example**

```
* rc_lowpass.cir
V1 in 0 PULSE(0 1 0 1u 1u 1 2)
R1 in out 1k
C1 out 0 1u
.tran 1u 5m
.probe V(out)
.end
```

**Errors and validation**

Every parse or pre-flight failure is line-numbered and actionable:

```
exercise.cir:4: R1: unknown node 'outt' (did you mean 'out'?)
exercise.cir:7: C1: duplicate element name 'C1'
exercise.cir:9: no DC path from node 'bias' to ground
```

The parser rejects unsupported elements with the milestone that will add them (for example, `Q` before M1). It enforces node-count and file-size limits, and `.include` is restricted to the exercise directory. The netlist is never evaluated as code.

**Scope boundary**

The netlist covers component-level circuits and sub-blocks. Full systems (AM/FM/superhet/PLL/digital) remain C reference models because they need modulation, control state machines, and measurement logic that do not belong in a student netlist. Workbooks for those systems combine netlist sub-block exercises with guided analysis of the reference model.

### 8.6 Workbook structure

A workbook exercise is the student's primary path. It is not a reference note and not a lab-report template: it is a guided sequence that makes the student derive, build, measure, and explain. Each exercise is one folder (§6.1).

The fixed structure:

1. **Objective** — one paragraph: what the student will be able to do after the exercise.
2. **Theory reference** — the specific textbook section or reference-note section to read first. No full derivation here; the student is expected to work it.
3. **Circuit and specifications** — schematic, component values, source definition, and the quantity to measure.
4. **Hand analysis** — prompts, not answers: derive the bias point, small-signal parameters, gain, input/output impedance, corner frequency, etc. The workbook provides a table with blank predicted-value cells.
5. **Build** — copy `starter.cir` to `exercise.cir`, then fill the `TODO` values or add the missing element using §8.5. The exercise states which nodes and elements are required, not the final netlist.
6. **Predict** — the student fills the prediction table before running. This is the commitment step; it is what makes the measurement meaningful.
7. **Run and measure** — the command, the visualiser, and the exact measurements to take (cursor readings, Bode markers, DC values).
8. **Compare** — predicted vs measured table; the student explains each difference in one sentence.
9. **Extend** — one or two variations: change a value or topology, predict first, then run. This is where intuition is built.
10. **Self-check** — sanity checks, common mistakes, and the pre-flight errors the student is likely to see.

The instructor solution is a separate folder with the worked derivation, the completed netlist, expected values, and a list of common mistakes. It is not linked from the student workbook.

**Authoring budget:** 2–4 h per exercise. **Student time:** 1–3 h per exercise. **Cold-run rule:** an exercise is done only when someone who knows the theory but not the circuit can complete it using only the workbook and the framework.

### 8.7 Real-time signal I/O

MECS can be used as a live signal and software-defined radio bench: an external signal (song file, microphone, line-in, IF tone, or test tone) is fed into a running circuit, processed in real time, and the output is streamed out or displayed on a visualiser. Signal filter exercises introduce this path in M2, and AM/FM modulation and demodulation exercises build on it in M3.

**Input path**

- A netlist source declared `V<name> n+ n- EXTERNAL [dc=<v>]` accepts sample values each RK4 step during transient execution (and uses `dc`, default `0`, for DC operating point and AC linearization).
- `.feed <source> TYPE [path=<file>] [freq=<Hz>] [rate=<Hz>] [gain=<g>] [loop=LOOP]` binds to a named `EXTERNAL` element (e.g. `V1`) and configures the feed: a WAV/RAW file, the system microphone/line-in, an IF tone, or a generated test tone; sample rate, gain, and looping.
- The Python driver (`run_netlist.py`) or C loader streams decoded signal samples into a bounded ring buffer in the C simulator (never per-step Python IPC inside the RK4 hot loop); each simulation step reads/interpolates the current sample and writes it onto the source before RK4 derivative evaluation.
- Signal sample rate and RK4 `dt` are synchronized by sample-and-hold or linear interpolation, so the simulation clock and the signal clock stay aligned without corrupting the ODE.

**Output path**

- `.probe V(node)` / `I(element)` selects signals to stream to visualisers; `.signal V(node) [gain=<g>]` selects which probed node voltage drives the live signal output (or defaults to the single `.probe` when only one is declared).
- The C simulator decimates/resamples the `.signal` signal to the signal device sample rate and streams buffered blocks to the signal sink (device/pipe appropriate to the signal band via `signal.py` or C signal output) alongside the live visualiser telemetry.
- The processed/recovered signal is streamed out live as the simulation runs.

**Synchronization, safety, and time scaling**

- Signal buffer underruns/overruns are reported as real-time-factor warnings; signal never corrupts simulation state or blocks RK4 steps.
- If compute falls behind, telemetry rate is reduced or simulation time slips — never silently drift (same rule as §6.5).
- **Time scaling rule:** exact time scaling (§10) scales *all* $L$, $C$, and transit times by $k$, which scales signal-path filters and envelope detectors as well as RF carriers ($t_{\text{sim}} = k\,t_{\text{physical}}$). Therefore, live normal-rate signal exercises run **unscaled (`timescale = 1`)** for signal circuits (M2) and LF/IF-carrier modulation demos (e.g. 20–50 kHz carrier, which fits §12's real-time desktop envelope). When `timescale > 1` is used for high-frequency RF carriers, either the signal stream is time-stretched by the same factor $k$ (slow-motion playback) or test tones replace normal-speed signals.

**Example — M2 live signal low-pass filter with a signal input**

```
* signal_lpf.cir
V1 in 0 EXTERNAL
R1 in out 1k
C1 out 0 100n
.feed V1 file path=signal.wav rate=44100 gain=0.5 loop=yes
.options dt=5u timescale=1 realtime=yes
.tran 5u 10
.probe V(in) V(out)
.signal V(out)
.end
```

---

## 9. Analyses and Plotting

- **Transient scope:** live scrolling traces (pyqtgraph), cursors/measurements, CSV export.
- **DC:** operating-point table; DC sweeps (diode I–V, BJT output curves, transfer curves).
- **AC / frequency response:** linearize the ODE at the operating point — $A=\partial f/\partial x$, $B=\partial f/\partial u$, $C_{out}$, $D_{out}$ — then

$H(j\omega) = C_{out}(j\omega I - A)^{-1}B + D_{out}$

→ Bode magnitude/phase, poles/zeros, gain/phase margins, input/output impedance, group delay. Because it comes from the same device equations, Miller/pole-splitting behaviour stays consistent with transient.

- **Spectrum:** FFT with windowing; harmonics, THD, mixer sum/difference products, AM sidebands, FM Bessel spectrum.
- **Large-signal frequency response:** swept-sine transient with lock-in detection for circuits where small-signal AC is invalid (mixers, limiters); P1dB/compression for LNAs.
- **Heterodyne analysis:** image rejection ratio, LO leakage/feedthrough, conversion gain, adjacent-channel interference, IF selectivity. Run as transient + FFT or swept-sine; small-signal AC is stated as invalid where mixing occurs.
- **Receiver linearity:** IIP3 / IM3 (two-tone intermodulation), P1dB compression, blocking / desensitization. Two-tone transient with FFT to measure intermodulation products.
- **Phase noise:** VCO/PLL phase-noise floor and close-in noise via transient + FFT of the oscillator output; Leeson model comparison where applicable.
- **Noise figure:** input-referred noise, NF cascade via Friis formula; required for LNA figures and receiver chain analysis.
- **LNA stability:** Rollett stability factor K and Delta check; unconditional vs conditional stability.
- **PSK / digital modulations:** constellation diagram (I/Q scatter), eye diagram (symbol-rate overlay), EVM (error vector magnitude), BER (bit-error rate vs Eb/N0), carrier-phase and symbol-tracking error. These share the same transient engine — symbol stream, matched filter, carrier recovery, and symbol timing recovery run as ODE states, not a separate digital simulator.
- **Noise:** thermal/shot/flicker sources, input-referred noise and NF (later phase; required for LNA figures).
- **Temperature sweep:** run DC OP and AC at $T \in \{0, 25, 50, 75, 100\}\,^\circ\text{C}$; plot gain/bandwidth/bias vs $T$. Used by notes' temperature-drift sections.
- **Thermal (T vs t):** if electrothermal is enabled, plot device $T(t)$ alongside the electrical waveforms. Used for thermal-runaway and bias-drift demos.
- **Tolerance analysis:** preset corners (worst-case R/C/L combinations) or Monte Carlo ($N$ runs with random values, histogram of outputs). Used by notes' tolerance sections.
- **Hum analysis:** spectrum of the output with the hum source enabled; plot at 50/60 Hz and harmonics. Used by notes' hum sections.
- **Student plots:** reference-model visualisers open to a fixed, annotated layout. Workbook netlists use the same visualisers, with signals selected by `.probe`; the workbook tells the student what to measure. Plots are labelled in physical units.
- **Signal output:** for real-time signal I/O exercises (signal filters, modulation/demodulation), the `.signal` signal (or sole `.probe`) is streamed to a signal sink (device/pipe appropriate to the signal band via `signal.py` or C signal output) and optionally displayed on a live scope. `signal.py` handles output streaming and input level metering.

Plotting stack:

- `pyqtgraph` for live data
- `matplotlib` for Bode/spectrum/DC report figures
- Each model gets standard `scope.py`, `bode.py`, `spectrum.py` visualisers built on a shared `mecs_plot` helper
- PSK models add `constellation.py` and `eye.py` visualisers
- Real-time signal I/O models add `signal.py` for output streaming and input level metering

---

## 10. Time Scaling (Key Feature for RF Demonstrations)

Exact, not an approximation:

- Scale **all** inductances, capacitances, and device transit times (TF/TR) by a factor $k$.
- Leave resistances, voltages, currents, and gm unchanged.
- Then resonance and all dynamics slow by $k$; impedances, Q, voltages, currents, and device operating points are identical.
- Simulation time $t_{sim} = k\,t_{physical}$.

So a 1 MHz AM carrier with $k=100$ runs as a 10 kHz waveform in real time, while plots are labelled with the physical frequency.

This makes AM/FM, superhet, LNA, and PLL demonstrations feasible in real time without changing the circuit's behaviour — only its presentation speed. It is a first-class `SimOpts.timescale` option. The pre-flight check computes the required $k$ when a circuit's natural dynamics exceed the real-time step budget.

---

## 11. Accuracy Strategy (SPICE Parity)

Accuracy is a first-class requirement, not a later polish phase.

### 11.1 The like-for-like principle

SPICE agreement is realistic when four things match:

1. the same device equations (model level),
2. the same model-card parameters and defaults,
3. the same temperature and physical constants,
4. the same topology, initial conditions, and source definitions.

If MECS uses Ebers–Moll and is compared to ngspice's default BJT (Gummel–Poon), deviations are model differences, not solver bugs. Therefore:

- Implement **Ebers–Moll first** as the transparent learning model, then extend to **Gummel–Poon** as the SPICE-parity model. Claim GP parity only after GP is implemented; compare EM against GP configured to reduce to EM.
- Implement **MOSFET Level 1 exactly as ngspice does** (Shichman–Hodges + body effect + lambda + Meyer capacitances + junction diodes). Claim parity against ngspice Level 1, not against BSIM.
- Match the **ngspice diode equations** (Shockley, RS, CJ0/VJ/M/FC, TT, breakdown, temperature).
- Use the **exact SPICE defaults and constants** — IS, BF, VAF, CJE, TF, TNOM = 27 °C, q, k, etc.

### 11.2 Model and numerics requirements

- **BJT:** Ebers–Moll first; then the full Gummel–Poon parameter set (a superset of Ebers–Moll) as the parity target.
- **MOSFET:** Level 1 with RD/RS, body effect, channel-length modulation, Meyer Cgs/Cgd/Cgb, junction caps.
- **Diode/JFET/varactor:** same equations and defaults as their SPICE counterparts.
- **Temperature:** TNOM, XTI, EG, XTB from the start for BJT/diode.
- **Op-amps:** build real transistor-level op-amps for accuracy-sensitive models; keep behavioural op-amps only for system-level demos.
- **LNA figures:** gain, noise figure (NF), input/output match, stability (K factor) documented per LNA model; NF deferred to the noise phase.
- **Analytic Jacobians** for DC and AC (not finite differences). Device models provide analytic $g_m$, $g_\pi$, $g_\mu$, $g_o$, and capacitance derivatives exactly as SPICE computes them.
- **Operating-point solver:** Newton–Raphson with `reltol`, `abstol`, `vntol`, gmin stepping, source stepping, and junction voltage limiting.

### 11.3 Integration accuracy

- Fixed-step RK4: with $dt \approx \tau_{\min}/10$ to $\tau_{\min}/20$ (roughly 60–125 steps per fastest period), amplitude/phase error is typically below 0.1% for smooth circuits, and the solution converges to the same ODE as SPICE's implicit solver as $dt \to 0$.
- `dt` advisor and pre-flight feasibility check based on linearized eigenvalues (§8.2).
- Step-halving convergence test at setup or in validation runs.
- Two operating modes:
  - **Real-time/demo mode** — dt chosen for wall-clock feasibility, documented simplifications if any.
  - **Validation mode** — offline, small dt, no time scaling, tight tolerances for comparing against ngspice.
- Optional adaptive RK45 or implicit reference solver **for validation only**. RK4 remains the runtime solver.

### 11.4 SPICE-parity test suite

- A **single source of truth** for each test circuit's parameters (shared JSON/header), used to generate both the ngspice netlist and the MECS C circuit. No hand-copied parameter drift.
- **Netlist/C equivalence:** the same circuit expressed as a workbook netlist and as a C reference model produces identical state trajectories at the same `dt` (same engine, same stamps). The parser is tested, not trusted.
- Automated comparisons for:
  - DC operating point (node voltages, branch currents)
  - DC sweeps (diode I–V, BJT output curves, transfer curves)
  - AC magnitude/phase and bandwidth
  - Filters: per-stage and overall AC magnitude/phase, corner frequency, roll-off, group delay, and inter-stage loading at nominal and tolerance corners
  - transient waveforms (resampled to a common grid)
  - spectra (harmonic and mixer products)
  - PLL lock time and loop dynamics
  - Heterodyne: image rejection ratio, LO leakage, conversion gain
  - Spread spectrum / frequency hopping: hop timing, chip-rate transitions, dwell-time accuracy
  - PSK / digital: constellation rotation, EVM, symbol-timing error, BER vs Eb/N0 (transient + ideal AWGN reference)
- ngspice runs with tight tolerances and small `maxstep` as the reference; MECS runs at several `dt` values to demonstrate convergence.
- Quantitative gates in the test config; a build fails if a model regresses beyond tolerance.
- **Temperature:** DC OP and AC compared against ngspice `.temp` sweep at multiple $T$.
- **Electrothermal:** device $T(t)$ trajectory compared against a reference (ngspice's thermal models or an analytic RC thermal solution) for a small Class A amplifier.
- **Hum:** the 50/60 Hz injection, coupling, and ground-loop models compared against hand analysis (transfer function of the coupling path) rather than ngspice, since hum is not a standard SPICE test case.
- **Tolerances:** Monte Carlo output distribution compared against a reference run with the same random seed; corner cases compared against ngspice at the corner values.

### 11.5 Expected accuracy targets

| Analysis                      | Target vs ngspice, same model card                                  |
| ----------------------------- | ------------------------------------------------------------------- |
| DC operating point            | node voltages within ~1 mV, currents within ~1%                     |
| DC sweeps                     | curve error ~1% or better                                           |
| AC/Bode                       | gain within 0.1–0.5 dB, phase within 2–3°, bandwidth within a few % |
| Filter cascades (AC)          | per-stage and overall gain within 0.1–0.5 dB; corner within a few %; stopband within 1–2 dB |
| Transient, linear circuits    | <0.1–1% RMS with adequate dt                                        |
| Transient, nonlinear circuits | ~1–2% RMS with adequate dt                                          |
| Harmonic/mixer spectra        | levels within 1–2 dB; frequencies exact                             |
| PLL lock time                 | within ~5–10%                                                       |
| PSK constellation/EVM         | EVM within ~2–5% at adequate Eb/N0; symbol timing within one sample |
| PSK BER                       | matches AWGN theory within ~0.5 dB Eb/N0 at practical BER           |
| Temperature (DC OP vs ngspice `.temp` sweep) | node voltages within ~2 mV across 0–100 °C |
| Thermal (device $T(t)$ vs analytic) | within ~2 °C after settling |
| Tolerance (corner vs ngspice at corner) | same as DC/AC targets at the corner values |

These are targets to be confirmed by the parity suite. For EM, the ngspice reference is Gummel–Poon with high-level-injection and recombination parameters neutralized, so the comparison is like-for-like. GP parity is validated separately when GP lands.

### 11.6 The stiffness limitation

SPICE uses implicit integration, so a fast device parasitic (e.g., TF = 400 ps with RB = 100 Ω) does not force the whole simulation to take nanosecond steps. Explicit RK4 does: stability and accuracy require `dt` to resolve the fastest mode.

Consequences:

- **AC analysis is unaffected** — it is a linear solve at the operating point, so Bode plots can match ngspice closely even when the transient would be expensive.
- **DC is unaffected** — Newton convergence, not time stepping.
- **Transient with full parasitics can be expensive.** For audio-band signals with realistic BJT parasitics, real-time RK4 may need impractically small steps.

Mitigations:

- Documented "reduced parasitic" model options for real-time demos.
- Exact time scaling so the same dynamics run slower and therefore more accurately per wall-clock second.
- Offline validation at small dt.
- If stiffness becomes the dominant bottleneck, an optional implicit solver can be added later — RK4 stays the default runtime engine.

**Electrothermal stiffness.** Thermal time constants are milliseconds to seconds; electrical time constants are microseconds or faster. RK4 handles the combined system without special machinery — the thermal state is simply a slow state that barely moves per electrical step. But if a device is in a fast-switching regime (Class C, switching mixer), the electrical dynamics dominate `dt` and the thermal drift is resolved with far more precision than it needs. This is wasteful but not wrong; the `dt` advisor (§6.3) uses the fastest electrical mode, and the thermal states ride along. If thermal dynamics ever become the bottleneck, a multirate integrator (electrical at $dt$, thermal at $N \cdot dt$) would fix it — not needed for M0–M4, noted for later.

---

## 12. Performance and Frequency Ceiling

| Signal band        | Representative dt | Feasibility on a desktop (C, small circuit)                 |
| ------------------ | ----------------- | ----------------------------------------------------------- |
| Audio 20 Hz–20 kHz | 0.5–5 µs          | Real-time comfortably                                       |
| LF/IF 100–500 kHz  | 0.1–1 µs          | Borderline to real-time                                     |
| RF 1–100 MHz       | 1–100 ns          | Offline / slow-motion only; use time scaling for live demos |

C is chosen over Python because the hot loop must do 4 RK4 evaluations plus a dense solve per step without interpreter overhead. Netlist parsing happens once at load and is not in the real-time loop; the student's netlist builds the same C structures as a reference model. No allocations in the loop; optional per-model optimization later if needed.

---

## 13. Validation Strategy

- Analytic checks: RC/RL/RLC step and impulse responses, diode I–V, BJT Ebers–Moll/Gummel–Poon DC curves, MOSFET square-law.
- Netlist parser checks: valid and invalid netlists, unit suffixes, node aliases, duplicate names, unsupported-element messages, `.include` confinement, and netlist/C equivalence.
- Cross-check against ngspice/QUCS for linearized AC and transient on the same circuits (BJT CE amp, MOS CS amp, single-stage and cascaded active filters).
- Known-circuit checks: CE gain and Miller bandwidth vs theory; Class A/B/C bias point and conduction angle vs theory; Emitter Follower voltage gain ≈1, input/output impedance vs theory; LC oscillator frequency vs $1/(2\pi\sqrt{LC})$; Gilbert mixer sum/difference frequencies; PLL lock time vs loop bandwidth; heterodyne image rejection and conversion gain vs theory; frequency-hop LO dwell-time accuracy; PSK constellation rotation vs ideal; matched-filter output vs symbol rate; ISI from eye-diagram opening; BER vs AWGN theory; 8-PSK constellation vs ideal.
- Timing checks: jitter statistics and real-time factor, like MDCS.
- Resolution convergence: halve `dt`, confirm results converge (RK4 fourth-order trend).
- Temperature checks: device $V_{BE}(T)$, $\beta(T)$, $I_S(T)$ against SPICE temperature equations; DC OP vs $T$ against ngspice.
- Thermal checks: device $T(t)$ against an analytic RC thermal solution for a small Class A amplifier (heating time constant, steady-state temperature).
- Hum checks: 50/60 Hz transfer through the three models (direct, capacitive, ground loop) against hand analysis.
- Tolerance checks: worst-case corners against ngspice at the corner values; Monte Carlo distribution against analytic expectation.
- The parity suite is the arbiter of accuracy, not intuition.

---

## 14. Milestones

| Phase  | Scope                                                                                                                                                    | Acceptance                                                                                                                                                                    |
| ------ | -------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **M0** | Core engine, R/L/C, sources, probes, RK4, real-time loop, scope visualiser, parity harness skeleton, minimal pre-flight check; student netlist parser (R/C/L/V/I, `.tran`/`.dc`/`.ac`/`.options`/`.probe`, units, line-numbered errors); RC reference model and RC workbook with instructor solution | RC/RL/RLC match analytic; live plot runs indefinitely with no time drift; pre-flight classifies nodes into `SOURCE`/`DYNAMIC_V`/`DYNAMIC_I`/`ALGEBRAIC`, rejects floating sources with a clear message, and validates the real-time step budget; parser accepts valid workbook netlists and rejects invalid ones with line-numbered errors; a cold-run student can derive $\tau$ and $f_c$, write the RC netlist, run it in real time, measure, and compare; RC reference notes, workbook, solution, and README ship |
| **M1** | Diode + Ebers–Moll BJT, DC operating point, AC/Bode; BJT amplifier stages: Common Emitter, Emitter Follower, Class A, Class B, Class C; netlist `D`/`Q`/`.model`; workbooks for each stage | Diode and EM BJT curves match ngspice GP-reduced-to-EM (like-for-like); CE amp gain/BW within target; Class A/B/C bias points and conduction angles match theory; Emitter Follower voltage gain ≈1 with high input/low output impedance; each reference model ships with notes, visualiser, and validation report; each stage has a workbook with starter netlist, prediction table, and solution; a cold-run student builds a CE amplifier, biases it, predicts gain/BW, measures, and compares |
| **M2** | MOSFET Level 1 + Meyer caps, op-amp macromodel, active filters (Sallen–Key, MFB, biquad), multi-stage and LC-ladder filters; netlist `M`/`O`/`X`/`.subckt`, plus real-time signal I/O (`EXTERNAL`, `.feed`, `.signal`); workbooks for single-stage and cascaded filters (including live signal filtering) | CS amp and active-filter Bode match theory/ngspice; cascade response compared against the product of isolated stage responses with loading explained; each model's notes follow §8.3 and §8.4 (derivation, predicted values, measurement, comparison, real-world effects); workbooks cover a single-stage active filter and a 4th-order cascade; live signal passes through a filter netlist cleanly; a cold-run student predicts and measures cutoff, Q, and inter-stage loading |
| **M3** | Behavioural systems: AM TX/RX, FM TX/RX, superhet, PLL using behavioural blocks (multiplier, VCO, PFD/CP/divider, AGC, limiter, FM discriminator); exact time scaling; live system plots and live audio I/O for modulation/demodulation; netlist sub-block exercises where expressible; full systems remain C reference models | Tone or live audio recovered after demodulation; superhet selects/translates the intended carrier; PLL locks with expected dynamics; AGC holds output level; system notes and signal-flow diagrams included; notes follow §8.3/§8.4; each system ships a workbook with at least one netlist sub-block exercise and a guided full-system analysis; a cold-run student completes both |
| **M4** | Transistor-level RF: varactor, LC VCO, Gilbert mixer, transistor-level PLL blocks; LNA (common-source/cascode/inductive); JFET CS amp; direct-conversion receiver; SSB TX/RX; pre-emphasis/de-emphasis; RSSI; netlist `J`/varactor/dependent sources; workbooks for LNA, VCO, mixer, and JFET; progressive-fidelity comparison against the M3 behavioural versions | VCO oscillates at predicted f; mixer spectrum shows correct products; PLL locks; LNA gain matches target; JFET CS amp gain within target; documented differences vs behavioural blocks; notes explain the trade-offs; notes follow §8.3/§8.4; LNA, VCO, mixer, and JFET workbooks ship with solutions and cold-run checks |
| **M5** | Analysis and fidelity: FFT/THD/P1dB, swept-sine, parameter sweeps; Gummel–Poon parity extension; noise analysis; temperature sweeps; electrothermal (thermal drift over time); component tolerances (corners and Monte Carlo); hum analysis (direct/capacitive/ground-loop); heterodyne image rejection/LO leakage/conversion gain; spread-spectrum/frequency-hopping models (PRBS source, hopping LO, chip rate); PSK/digital models (symbol stream, constellation mapper, matched filter, carrier/symbol recovery, pulse shaping, ISI/eye, EVM/BER); receiver linearity IIP3/IM3, phase noise, noise figure, LNA stability K; netlist `.temp`/tolerance/hum options; workbooks for noise, temperature, tolerance, and hum | Standardised analysis reports; GP parity targets met where implemented; noise documented; temperature drift and thermal trajectory verified; tolerance corner and Monte Carlo distributions verified; hum spectrum verified; heterodyne image rejection and conversion gain verified; hop/dwell timing verified; PSK constellation/EVM/BER verified; IIP3/IM3 and phase noise within target; NF documented; LNA stability K checked; notes follow §8.3/§8.4 including real-world effects; real-world-effects workbooks ship with solutions and cold-run checks |
| **M6** | Documentation polish (reference notes reviewed against §8.4, workbooks against §8.6), performance tuning, example consistency | Uniform notes/README/workbook structure across all models including LNA, spread-spectrum, frequency-hopping, heterodyne, PSK/digital, JFET, varactor, AGC, limiter, FM discriminator, RSSI, SSB, direct-conversion; all workbooks cold-run; netlist reference complete; reproducible builds, engineering notes |

**Milestone rule:** a model is not "done" until (a) its reference notes follow §8.3/§8.4, (b) its workbook follows §8.6, (c) its instructor solution is complete, and (d) a cold-run student can complete the workbook using only the workbook and the framework. Documentation, workbooks, and visualisation are acceptance criteria, not cleanup.

**Model package definition:** every reference model from M0 onward ships with a one-command run, a fixed visualiser layout, notes following §8.3/§8.4, a validation report, and optional curated presets. Every workbook exercise ships with a prompt, schematic, starter netlist, prediction table, and a separate instructor solution; every netlist exercise is cold-run tested.

**Systems order:** M0–M2 build the trusted component foundation; M3 delivers the first complete systems demonstrations using behavioural blocks (AM/FM/superhet/PLL/AGC/FM discriminator); M4 adds LNAs, JFET, varactor, direct-conversion, SSB, and transistor-level RF blocks with progressive-fidelity comparisons; M5 adds spread-spectrum/frequency-hopping models, PSK/digital models (BPSK/QPSK/8-PSK), heterodyne analysis (image rejection, LO leakage, conversion gain), receiver linearity (IIP3/IM3), phase noise, noise figure, temperature/thermal/tolerance/hum analysis. Each phase ships reference models and matching workbooks; the student netlist grows with workbook needs. The gap MECS fills — complete, runnable AM/FM/superhet/spread-spectrum/frequency-hopping/PSK/direct-conversion/PLL chains — is reached at M3–M5, not at the end of the project.

### Minimum Viable MECS (useful subset)

1. **M0 — Walking skeleton:** RC low-pass, netlist parser, RK4, real-time loop, live plot, pre-flight check, RC reference notes, RC workbook, and instructor solution. Proves the architecture and the educational loop.
2. **M1 — Nonlinear:** add a diode; rectifier and envelope detector, with workbooks.
3. **M2 — Active:** Ebers–Moll BJT, DC operating point, CE amplifier, Emitter Follower, Class A/B/C amplifier stages, Bode plot, single-stage and cascaded active filters, with workbooks.
4. **M3 — Systems:** behavioural AM/FM/superhet/PLL/AGC/FM discriminator, with netlist sub-block exercises and guided full-system workbooks. The first demo that fills the gap: complete, time-scaled, live system chains.
5. **M4–M5 — End-game scope:** LNAs, JFET, varactor, heterodyne (image rejection, LO leakage, conversion gain), spread-spectrum/frequency-hopping models, PSK/digital models (BPSK/QPSK constellation, EVM, BER), direct-conversion, SSB, transistor-level RF refinement, receiver linearity (IIP3/IM3), phase noise, noise figure, temperature/thermal/tolerance/hum analysis, with workbooks.

M0–M2 is the first publishable tool. M3 is the first compelling demonstration. M4–M5 reach the full end-game scope. Everything after that is refinement, not prerequisite.

---

## 15. Risks and Mitigations

| Risk                                             | Mitigation                                                                                                                |
| ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------- |
| Explicit RK4 stiffness (fast device parasitics)  | Keep only physically meaningful parasitics; per-device internal Newton; dt advisor; time scaling; offline validation mode |
| Real-time is soft, not hard                      | MDCS-style jitter reporting; degrade telemetry rather than corrupt physics                                                |
| Oscillator amplitude/phase drift over long runs  | Active nonlinearities bound amplitude; document ideal-LC drift; optional energy monitor                                   |
| Device model robustness                          | Safe exp, junction limiting, gmin/source stepping for DC                                                                  |
| Voltage-source topology limits                   | Prescribed supernodes; series-R fallback with clear warnings                                                              |
| AC analysis invalid for oscillators/mixers       | Use transient + FFT / swept sine there; state this explicitly in docs                                                     |
| Scope creep                                      | One device at a time; tests before expansion; timeboxed milestones                                                        |
| Model parity rabbit holes                        | Like-for-like comparisons at the implemented model level; grow the parity suite with the simulator                        |
| Student circuits exceed the real-time step budget | Pre-flight hard gate; workbook component ranges; target audio/LF circuits; time scaling; no student override |
| Workbook authoring scope creep | Fixed §8.6 template; 2–4 h per exercise; reuse reference notes; timebox; cold-run test |
| Student netlist grows into a SPICE clone | Fixed subset; no GUI; no behavioral scripting; `.subckt` deferred to M2; unsupported elements name the milestone |
| Students debug netlist syntax instead of circuits | Line-numbered errors with suggestions; starter netlists; common-mistakes section; parser test suite |
| Reference models and workbooks drift | Single component library; netlist/C equivalence tests; workbook values checked in CI |
| Real-time not achieved for workbook circuits | Pre-flight budget; performance budget (§12); component ranges; time scaling; workbook circuits target low/moderate frequencies |
| Overclaiming SPICE parity                        | Like-for-like model comparison; model-validity notes; state EM vs GP explicitly                                           |
| Documentation burden per model | Notes template (§8.3), voice guide (§8.4), workbook template (§8.6); 4–8 h notes + 2–4 h per exercise; acceptance criterion; timebox |
| Project becomes an open-ended obligation         | Milestone timeboxes; explicit stop points; M0–M2 is a complete publishable artifact                                       |
| Notes drift into simulator documentation        | §8.4 voice and figure style guide; review against it before model is done                                                 |
| Real-world effects (T, thermal, hum, tolerance) expand scope | Each is optional per model; scheduled by need; §7.8 consolidates them                                                    |

---

## 16. Effort and Engagement

Assumptions:

- Part-time work (~10 focused hours/week)
- AI assistance for a large share of implementation; user reviews, tests, and decides
- Reuse of MDCS patterns rather than inventing architecture
- "Done" means the full plan, with every reference model's notes following §8.3/§8.4 and every workbook following §8.6; every exercise is cold-run and has an instructor solution.

| Scope                                                                                                           | Focused effort | Calendar at ~10 h/week |
| --------------------------------------------------------------------------------------------------------------- | -------------- | ---------------------- |
| **M0 only** — RC low-pass, netlist parser, RK4, real-time loop, live scope, RC notes + workbook + solution      | 30–55 h        | 3–5.5 weeks            |
| **Core simulator** — M0–M2: linear, diode, EM BJT, MOSFET, single/multi-stage filters, DC OP, Bode, netlist parser, notes + workbooks + solutions | 160–300 h      | 3.5–7 months           |
| **First systems demo** — M0–M3: linear, diode/EM BJT, MOSFET, behavioural AM/FM/superhet/PLL, netlist sub-block workbooks, notes + workbooks + solutions | 260–460 h      | 6–10.5 months          |
| **End-game scope** — M4–M5: LNAs, transistor-level RF, heterodyne, spread-spectrum/frequency-hopping, PSK/digital, GP parity, noise, real-world effects, notes + workbooks + solutions | 400–700 h      | 9–16 months            |
| **Full planned MECS** — M0–M6: through GP, MOSFET, transistor-level RF, systems, analysis, real-world effects, netlist, workbooks, solutions | 530–950 h      | 12–21 months           |
| **Add strict SPICE parity / advanced models / noise**                                                           | 650–1100+ h    | 1.3–2.1 years          |

These are effort estimates, not promises. Notes with conventional derivations and lab-style figures run 4–8 h per model; workbooks add 2–4 h per exercise plus solutions. The student-product layer adds roughly 45–55% to M0 and 40–50% across the roadmap; re-baseline after M0 measures the real cost. Nonlinear convergence, SPICE-parity debugging, and life in general can stretch calendar time by 1.5–2×.

### Engagement model

- Session-based work; no fixed calendar contract.
- Each session should produce a working increment (a device model, a test suite, a visualiser, a bug fix, a notes draft, or a workbook exercise).
- Continuity lives in the repository: `AGENTS.md`, `README.md`, `PLAN_v1.3.md`, per-model docs, workbooks, and solutions.
- The practical commitment is **one milestone at a time**, starting with M0.

### 16.5 Engineering and Operations

- **CI / automated parity:** run the ngspice parity harness, netlist parser tests, and netlist/C equivalence checks on every change (GitHub Actions or equivalent). A build fails if a model or parser regresses beyond tolerance.
- **ngspice dependency:** ngspice must be installed for validation. Document install steps; provide a fallback (skip parity, run analytic-only) when ngspice is unavailable.
- **Cross-platform:** Linux-only is the v1 target. Windows/macOS support is not promised; the C core is portable but the socat PTY telemetry and `clock_nanosleep` are Linux-specific.
- **Bounded memory verification:** a test confirms memory stays flat over long runs (ring buffers, rotating CSV files, no unbounded allocations in the real-time loop).
- **Documentation deployment:** the workbook index and per-model READMEs are the student entry points; no central docs site is planned for v1.

---

## 17. Decisions and Open Questions

### 17.1 Resolved

1. **Student contract:** students derive the expected behaviour by hand, build circuits in a netlist, run them in real time, measure, and compare. They may change values and topology in their own netlist; they do not edit the framework. Workbooks are the primary student deliverable; reference models and notes support them.
2. **Authoring language:** C for reference models, matching MDCS; a small SPICE-like netlist for students, parsed once into the C API. No Python DSL and no GUI in v1.
3. **Equation assembly:** the C API declares nodes and components; the engine stamps the equations. Authors do not hand-derive per-circuit ODEs (§8.1).
4. **Time scaling:** confirmed as a first-class feature (`SimOpts.timescale`), with plots labelled in physical units.
5. **v1 device scope:** Ebers–Moll first as the learning model; Gummel–Poon as the parity target; MOSFET Level 1; JFET (Shichman–Hodges) and varactor scheduled for M4; behavioural blocks for early systems.
6. **Systems order:** behavioural AM/FM/superhet/PLL/AGC/FM discriminator at M3; LNAs, JFET, varactor, direct-conversion, SSB, and transistor-level RF refinement at M4; spread-spectrum/frequency-hopping models, PSK/digital models (symbol stream, constellation mapper, matched filter, carrier/symbol recovery, pulse shaping, ISI/eye), heterodyne analysis (image rejection, LO leakage, conversion gain), receiver linearity (IIP3/IM3), phase noise, and noise figure at M5.
7. **Noise analysis:** deferred to M5 (required for LNA noise figure and PSK Eb/N0).
8. **Documentation:** reference notes, a workbook, and an instructor solution are acceptance criteria for every model/topic, written as the model is built.
9. **End-game foundation:** inductor currents (`DYNAMIC_I`) and time scaling are in the foundation from Session 1 so LC tanks, VCOs, LNA matching networks, hop LO timing, chip rates, and symbol rates work without a core change; behavioural blocks (multiplier, VCO, PFD/CP/divider, op-amp, mixer, image-rejection helper, PRBS source, hopping LO, symbol-stream source, constellation mapper, matched filter, carrier recovery, symbol timing recovery, pulse shaping, AGC, limiter, FM discriminator, RSSI, pre-emphasis/de-emphasis, fading/multipath channel) are authored once and reused across AM/FM/superhet/spread-spectrum/frequency-hopping/PSK/digital/direct-conversion/PLL models.
10. **Workbooks are the primary student path; reference notes are worked reference solutions.** The workbook asks the student to derive, build, predict, measure, compare, and extend (§8.6). The reference notes show the derivation and the measurement (§8.3/§8.4) for consultation after the attempt. Not a full textbook per model — compact derivation and comparison in the 4–8 h range, plus 2–4 h per workbook exercise.
11. **Real-world effects are part of the simulator, not post-processing.** Temperature (device parameters), electrothermal (thermal drift over time), hum (direct/capacitive/ground-loop), tolerances (corners and Monte Carlo) are first-class features in the component/device library and the analysis stack. Scheduled across M1–M5 as models need them; §7.8 consolidates them.
12. **Hum and temperature are not retrofits.** Temperature parameters are already in the device model cards (§7.3–7.6); electrothermal is a per-device thermal state integrated by RK4 alongside the electrical states; hum is three existing components wired in a specific way. No framework change is needed for any of them.
13. **The stiffness limitation is documented honestly** (§11.6), including the electrothermal case. RK4 remains the runtime engine; an implicit solver is a validation-only option.
14. **Filters are a first-class family, single-stage and multi-stage.** The engine solves the whole network, so cascades need no stage abstraction and inter-stage loading is captured automatically. §7.9 defines the family; M0–M2 deliver it.
15. **Netlist is a front end, not a runtime DSL.** It is parsed once at load into the same `Circuit` object as a C reference model. No expressions, loops, or behavioral scripting in v1; complex systems stay in C.
16. **Real-time is a hard gate for workbook exercises.** Pre-flight rejects circuits that cannot meet the step budget; exercises declare component ranges and a target `dt`; reference models and validation may run offline.
17. **Reference models and workbooks both ship.** Each milestone delivers C reference models with notes/validation and workbook exercises with starter netlists and instructor solutions.
18. **Reference notes remain derivation-shown.** The student gets both the worked reference and the exercise, with solutions separate. The notes are not reduced to a bare problem statement.
19. **Workbook assessment is self-check plus instructor solutions in v1.** No autograder is required; whether to add lightweight automated netlist/measurement checks remains open (§17.2).
20. **Real-time signal I/O:** external signals (song file, microphone, line-in, IF tone, test tone) buffer into `EXTERNAL` netlist source nodes (with optional `dc=<v>` for OP/AC) and sample each RK4 step; `.feed` configures the input and `.signal` selects the probed voltage for signal output (or the sole `.probe`). Synchronization between signal sample rate and RK4 `dt` uses sample-and-hold or linear interpolation. Live normal-rate signal exercises run unscaled (`timescale = 1`); `timescale > 1` time-stretches signals or uses test tones. Signal underruns/overruns are reported; signal never corrupts simulation state. Added in Revision 6.

### 17.2 Still open

1. **Live plotting and signal transport:** M0 uses `socat` PTY for live scope telemetry (matching MDCS); whether student packaging later simplifies plotting/signal transport (e.g. pipe/shared memory/in-process) is revisited when real-time signal I/O lands at M2+. Signal I/O uses a device/pipe/backend appropriate to the signal band where available, with a file/pipe fallback.
2. **Accuracy gates:** confirm the tolerances in §11.5 after the first parity runs.
3. **Reference-model preset mechanism:** JSON/TOML config per model, or compile-time constants; keep it minimal.
4. **Op-amp strategy:** behavioural macromodel first; transistor-level only where a system metric demands it.
5. **Netlist scope boundary:** supported subset, `.subckt`/`.model` timing, and when to stop before it becomes a SPICE clone.
6. **Workbook assessment:** self-check only vs automated netlist/measurement checks.
7. **Workbook packaging:** how starter netlists, expected values, and instructor solutions are versioned and kept separate.

---

## 18. Next Step

When the user gives the go-ahead, start with **M0 only**:

- framework skeleton (state vector, component base, RK4, real-time loop)
- R, C, L, DC/sine/pulse/PWL sources, voltage/current probes
- **student netlist parser** for R/C/L/V/I, `.tran`/`.dc`/`.ac`/`.options`/`.probe`, unit suffixes, line-numbered errors
- RC low-pass reference model in C and the equivalent netlist
- minimal pre-flight check (topology validation and `dt` feasibility) applied to both
- telemetry + live Python scope
- RC reference notes (`docs/notes.md` following §8.3/§8.4), README with the honest sentence, optional preset
- **RC workbook Exercise 1.1** (`exercise.md`, `starter.cir`, schematic) and a separate instructor solution (`solution.md`, `final.cir`, expected results)
- cold-run test: the author completes the exercise using only the workbook and framework
- analytic and ngspice comparisons for RC
- timing/jitter verification

M0 proves the architecture and the educational loop on the simplest possible case. If it works, proceed to M1; if not, adjust before committing to the full roadmap.

Real-time signal I/O (`EXTERNAL` source, `.feed` and `.signal` directives, signal in/out) lands at M2 alongside the signal/filter exercises and extends to AM/FM modulation/demodulation at M3; it is not part of M0.
