# Analog Electronics Slow Burn — PCB-Level, Razavi-First, Netlist-Driven

> **Superseded:** this is the original standalone Lesson 1 file. The consolidated Lessons 1–17 file is `LESSON1-17.md`; use that for the full sequence.

> **Known errata:** Lesson 1 and the lesson-plan map have a few known faults. Attempt the lesson first, then check **Errata — Lesson 1 and the lesson plan** at the end of this file. The main text is intentionally unchanged.

**Format:** 10 phases, 44 lessons. Razavi *Fundamentals of Microelectronics* primary; *Design of Analog CMOS ICs* as supplementary bridge only. PCB-level discrete components throughout. No VLSI, no layout, no process modeling.

**Workflow:** text-only. You write netlists, run `ngspice -b`, export data, plot with matplotlib. No QUCS GUI.

**Device models:** 2N3904 (BJT), 2N7000 (MOSFET), 1N4148 (diode), LM741 (op-amp for comparison).

**Lesson format (seven parts):**
1. Concept — one paragraph, Razavi reference
2. Hand derivation — every step, assumptions stated
3. Worked numerical example — full arithmetic, predicted numbers
4. Circuit — schematic description and SPICE netlist
5. Analysis commands — exact ngspice syntax
6. Comparison table — predicted vs simulated
7. Numericals to solve — answers checked by simulation

---

## Razavi vs Hajimiri: which course for which purpose

First, make sure you’re comparing like with like. Both professors have two different courses, and they sit at different levels:

- **Razavi Electronics 1** — undergraduate device electronics (diodes, BJT, MOSFET, biasing, amplifiers). This is the video companion to *Fundamentals of Microelectronics*.
- **Razavi Electronics 2** — advanced analog IC design (cascodes, current sources, diff pairs, op-amps, frequency response, feedback, noise). This follows *Design of Analog CMOS Integrated Circuits*.
- **Hajimiri EE 44** — introductory circuits and systems (nodal/mesh, op-amps, time domain, Laplace, Bode, Fourier, two-ports). This is circuit theory, not device electronics.
- **Hajimiri EE 114** — advanced analog IC design (device physics, amplifiers, current sources, diff pairs, op-amps, high-frequency analysis, feedback, stability, noise).

So the fair comparisons are **Razavi E1 vs Hajimiri EE 44** (foundations) and **Razavi E2 vs Hajimiri EE 114** (analog IC design).

### Quick comparison

| | Razavi E1 | Hajimiri EE 44 | Razavi E2 | Hajimiri EE 114 |
|---|---|---|---|---|
| **Level** | Undergrad electronics | Intro circuits/systems | Advanced analog IC | Advanced analog IC |
| **Focus** | Devices → circuits | Mathematical circuit theory | Transistor-level IC building blocks | Transistor-level IC design with a design-oriented framework |
| **Style** | Slow, deliberate, every algebra step | Abstract, mathematical, systems view | Same as E1, but IC-focused | Fast, conceptual, framework-driven |
| **Best for** | Your main path | Fixing shaky Laplace/Bode/time-constant foundations | The op-amp/IC track later | A second pass for high-frequency, feedback, noise |
| **Production** | Bare classroom recording | Classroom recording | Bare classroom recording | Classroom recording, somewhat more polished |
| **Self-study difficulty** | Moderate | Moderate–high (math) | Moderate–high | High |

### What each is actually like

**Razavi is the better first teacher.** He derives everything in real time, states assumptions, draws the small-signal model, and works through the algebra. That is exactly what your lesson format needs. The downside is pacing: he can spend a long time on a derivation, and the videos are plain classroom recordings. But for self-study, “slow and explicit” beats “fast and elegant.”

**Hajimiri is the better second teacher.** He is more interested in insight, generalizable methods, and design trade-offs. His EE 114 course uses the generalized time- and transfer-constant framework, asymptotic gain, return ratio, and other tools that give you a deeper view of high-frequency and feedback behavior. The downside is that he assumes fluency and moves quickly; if you don’t already know the basics, it can feel like watching a masterclass rather than learning the material.

### For your specific path

Your lessons are Razavi-first, PCB-level, simulation-driven. So:

1. **Keep Razavi Electronics 1 as your primary video spine.** It matches your textbook, your lesson order, and your seven-part format. Watch a lecture, then immediately build the circuit in ngspice and compare.
2. **Use Hajimiri EE 44 only as a math supplement.** If Lessons 1–4’s Laplace/Bode/time-constant material feels mechanical, his lectures on the Heaviside operator, poles/zeros, and Bode plots are excellent. Don’t replace Razavi with it; EE 44 won’t teach you diodes, BJTs, or MOSFETs.
3. **Use Razavi Electronics 2 for the op-amp/IC track later.** It is the natural bridge from your PCB-level lessons to diff pairs, current mirrors, op-amps, frequency response, and feedback. It is more accessible for self-study than EE 114.
4. **Treat Hajimiri EE 114 as a second pass, not a parallel course.** Use selected lectures later for high-frequency analysis, feedback, stability, and noise. It will deepen your understanding, but running it alongside Razavi E1 now would double your workload and mix two different notations.

### How to make the two complement each other

- **Pause-and-predict:** watch Razavi derive a result, pause before he finishes, write your prediction, then simulate it. This turns passive watching into active learning.
- **Two-teacher exercise:** derive one circuit Razavi-style (small-signal model, KCL/KVL), then re-analyze it Hajimiri-style (time constants, asymptotic gain). Compare what each method makes obvious.
- **Use Hajimiri as a cross-check:** his time- and transfer-constant method is a fast way to estimate poles and bandwidth. Test it against ngspice on the same circuit.
- **One lecture per session, not a binge.** Watch 45–60 minutes, then spend 60–90 minutes simulating and writing. The video is the lecture; the netlist is the homework.

### Bottom line

For learning now: **Razavi E1 is the right primary course; Hajimiri is the right supplement, not the main path.** Use Hajimiri EE 44 for mathematical foundations and EE 114 later for advanced insight. Don’t try to follow both in parallel.

---

## Minimum device physics for this course

**Purpose.** You need enough physics to trust the terminal equations and know when a model is lying. You do not need band structure, Fermi levels, doping statistics, or process physics. The lessons use compact models; this page is the bridge.

### The four equations that matter

**Thermal voltage**

$V_T = \frac{kT}{q} \approx 25.85\,\text{mV at }27^\circ\text{C}.$

It sets $g_m$ and the exponential sensitivities.

**pn junction / diode**

$I_D = I_S\left(e^{V_D/(nV_T)}-1\right).$

For hand work, a forward diode is about 0.6–0.7 V and has a small dynamic resistance $r_d = nV_T/I_D$. Reverse bias gives a voltage-dependent junction capacitance:

$C_j = \frac{C_{j0}}{(1+V_R/V_{bi})^M}.$

Setting $M=0$ in the lesson BJT model makes $C_{jc}$ constant. A real card has $M\approx0.3$–$0.5$, so $C_{jc}$ falls at reverse bias.

**BJT (active region)**

$I_C=I_S e^{V_{BE}/V_T}, \qquad I_B=I_C/\beta, \qquad I_E=(\beta+1)I_B,$

$g_m=I_C/V_T, \qquad r_\pi=\beta/g_m, \qquad r_o=V_A/I_C.$

Charge storage:

$C_\pi=C_{je}+g_m\tau_F, \qquad C_\mu=C_{jc}.$

The $g_m\tau_F$ term is base-charging capacitance; it grows with current. This is the physics behind Lesson 20’s Miller effect.

**MOSFET (saturation)**

With the lesson model’s default $W/L=1$:

$I_D=\frac12 K_p(V_{GS}-V_{TH})^2(1+\lambda V_{DS}),$

$g_m=\sqrt{2K_pI_D}, \qquad r_o=\frac{1}{\lambda I_D}.$

Body effect:

$V_{TH}=V_{TO}+\gamma\left(\sqrt{\Phi+V_{SB}}-\sqrt{\Phi}\right).$

In the triode region, replace the square law with the triode expression; the boundary is $V_{DS}=V_{GS}-V_{TH}$.

### What the model parameters mean

| Parameter | Meaning | Where it shows up |
|---|---|---|
| `Is` | Saturation current | Diode/BJT exponential |
| `Bf` | Forward beta | Base current, input resistance |
| `Vaf` | Early voltage | $r_o$, gain |
| `Rb`, `Rc` | Parasitic resistances | High-current/high-frequency behavior |
| `Cje`, `Mje` | Base-emitter junction capacitance and grading | $C_\pi$, $f_H$ |
| `Cjc`, `Mjc` | Base-collector junction capacitance and grading | Miller effect, $f_H$ |
| `Tf` | Forward transit time | $C_\pi$, $f_T$ |
| `Vto` | Zero-body-bias threshold | Bias, region of operation |
| `Kp` | Transconductance parameter | $I_D$, $g_m$ |
| `Lambda` | Channel-length modulation | $r_o$, gain |
| `Gamma` | Body-effect coefficient | $V_{TH}$ shift |
| `Phi` | Surface potential | Body-effect formula |

### What to skip

- Band structure, Fermi–Dirac statistics, doping statistics
- Detailed drift/diffusion derivations
- Fabrication, layout, and short-channel effects (not in this course)
- Exact pn-junction electrostatics

### Where skipping can bite

- **Lesson 20 — $C_{jc}$ bias dependence.** Read only the junction-capacitance paragraph. The lesson model sets $M=0$; a vendor card does not.
- **Lesson 21 — body effect.** The model’s `Gamma` and `Phi` are enough; you do not need the derivation from silicon physics.
- **Temperature.** $V_{BE}$ falls about $2\,\text{mV}/^\circ\text{C}$, $V_{TH}$ falls roughly $2\,\text{mV}/^\circ\text{C}$, and mobility falls, so gain and bias shift. The lessons are at $27^\circ\text{C}$ unless stated.

**Rule of thumb:** if a lesson uses a parameter, know its terminal meaning and its sign. If a chapter derives it from silicon physics, you can skip the derivation and return only when a result surprises you.

---

## The plan

| Phase | Lessons | Focus | Razavi | Numericals per lesson |
|---|---|---|---|---|
| 1 | 1–4 | Linear basics (RC, RL, RLC, second-order) | *Fundamentals* §6 | 3–5 |
| 2 | 5–7 | Diodes | *Fundamentals* §3 | 4–5 |
| 3 | 8–13 | BJT fundamentals | *Fundamentals* §4–§5, §11 | 5–6 |
| 4 | 14–18 | MOSFET fundamentals | *Fundamentals* §6–§7 | 5–6 |
| 5 | 19–21 | Current mirrors | *Fundamentals* §9.1–§9.4 | 5–6 |
| 6 | 22–24 | Differential amplifiers | *Fundamentals* §10 | 8–10 |
| 7 | 25–30 | Transistor-level op-amp (two-stage, folded-cascode, output stage, frequency response, characterization) | *Fundamentals* §9.5, §12 | 8–10 |
| 8 | 31–34 | Op-amp applications (inverting, non-inverting, integrator, active filters, comparators, non-idealities) | *Fundamentals* §8, §14 | 5–8 |
| 9 | 35–38 | Feedback, oscillators, PLL (two lessons: PLL basics + PLL design) | *Fundamentals* §12, §14; S&S §17.4 for PLL | 8–10 |
| 10 | 39–42 | RF basics (mixers, LNAs, AM, superhet) | *RF Microelectronics* §2–§6 | 5–8 |

**IC bridges (supplementary only):** folded-cascode op-amp (Lesson 26) taught as "how ICs achieve high gain"; no layout, no process modeling, no short-channel effects. Razavi *Design of Analog CMOS ICs* cited only where it treats a PCB-relevant topic better than *Fundamentals*.

**Op-amp track:** Phases 5–8. Current mirrors (19–21) → diff pair (22–24) → transistor-level op-amp (25–30) → applications (31–34). By Lesson 31, the op-amp is a known, hand-characterized circuit; every application uses it.

**PLL track:** Lessons 35–36. Square-wave PFD (D flip-flop), charge pump, loop filter, behavioral square-wave VCO (Lesson 35), then real LC VCO integrated (Lesson 36).

---

## How to request lessons

Say "Lesson N" and I'll write it in full seven-part format. You can request several at once (e.g., "Lessons 2 and 3"), but each is substantial — one at a time is the safe pace. If you finish faster, request the next batch; the plan is self-paced.

If a lesson's format needs adjustment after you try it, say so before requesting the next. The template is fixed; the depth adapts.

---

## Lesson 1 — RC Low-Pass: Step Response and Frequency Response

**Razavi *Fundamentals* §6.1.** S&S §1.4 as secondary reference.

### 1. Concept

The RC low-pass filter is the simplest frequency-selective network. At DC the capacitor is an open circuit, so $V_{out} = V_{in}$. As frequency rises, the capacitor's impedance $1/(j\omega C)$ falls, shunting the output. The corner frequency $f_c = 1/(2\pi RC)$ is where the output is $-3\,\text{dB}$ below the input. This circuit is the foundation for every filter, bypass network, and coupling capacitor that follows.

### 2. Hand derivation

**Step response.** KCL at the output node:

$\frac{V_{in} - V_{out}}{R} = C \frac{dV_{out}}{dt}$

Rearrange:

$\frac{dV_{out}}{dt} + \frac{1}{RC} V_{out} = \frac{1}{RC} V_{in}$

For a step $V_{in} = V \cdot u(t)$ with $V_{out}(0) = 0$, the solution is:

$V_{out}(t) = V\left(1 - e^{-t/\tau}\right), \quad \tau = RC$

**Frequency response.** In the $s$-domain:

$H(s) = \frac{1}{1 + sRC}, \quad H(j\omega) = \frac{1}{1 + j\omega RC}$

Magnitude and phase:

$|H(j\omega)| = \frac{1}{\sqrt{1 + (\omega RC)^2}}, \quad \phi = -\arctan(\omega RC)$

Corner at $\omega_c = 1/(RC)$, i.e. $f_c = 1/(2\pi RC)$. At the corner: $|H| = 1/\sqrt{2} \approx -3.01\,\text{dB}$, $\phi = -45°$. Above the corner, the magnitude rolls off at $-20\,\text{dB/decade}$.

**Assumptions:** ideal resistor (no parasitics), ideal capacitor (no ESR/ESL), ideal source (zero output impedance), no load (output is open). The real-world effects section will relax these.

### 3. Worked numerical example

**Given:** $R = 1\,\text{k}\Omega$, $C = 1\,\mu\text{F}$, $V = 1\,\text{V}$ step at $t = 0$.

**Time constant:**

$\tau = RC = (10^3)(10^{-6}) = 10^{-3}\,\text{s} = 1\,\text{ms}$

**Corner frequency:**

$f_c = \frac{1}{2\pi RC} = \frac{1}{2\pi \cdot 10^{-3}} = \frac{1000}{2\pi} \approx 159.15\,\text{Hz}$

**Step response values:**

- At $t = \tau = 1\,\text{ms}$: $V_{out} = 1 \cdot (1 - e^{-1}) = 1 - 0.367879 = 0.632121\,\text{V} \approx 632\,\text{mV}$
- At $t = 2\tau = 2\,\text{ms}$: $V_{out} = 1 - e^{-2} = 1 - 0.135335 = 0.864665\,\text{V} \approx 865\,\text{mV}$
- At $t = 3\tau = 3\,\text{ms}$: $V_{out} = 1 - e^{-3} = 1 - 0.049787 = 0.950213\,\text{V} \approx 950\,\text{mV}$
- At $t = 5\tau = 5\,\text{ms}$: $V_{out} = 1 - e^{-5} = 1 - 0.006738 = 0.993262\,\text{V} \approx 993\,\text{mV}$

**Frequency response values:**

- At $f = f_c = 159.15\,\text{Hz}$: $|H| = 1/\sqrt{2} = 0.7071$ ($-3.01\,\text{dB}$), $\phi = -45°$
- At $f = 10 f_c = 1.5915\,\text{kHz}$: $\omega RC = 10$, $|H| = 1/\sqrt{101} \approx 0.0995$ ($-20.04\,\text{dB}$), $\phi = -\arctan(10) \approx -84.29°$
- At $f = f_c/10 = 15.915\,\text{Hz}$: $\omega RC = 0.1$, $|H| = 1/\sqrt{1.01} \approx 0.9950$ ($-0.043\,\text{dB}$), $\phi = -\arctan(0.1) \approx -5.71°$

**Predicted summary:**

| Quantity | Predicted |
|---|---|
| $\tau$ | 1.000 ms |
| $f_c$ | 159.15 Hz |
| $V_{out}(\tau)$ | 632.1 mV |
| $V_{out}(2\tau)$ | 864.7 mV |
| $V_{out}(5\tau)$ | 993.3 mV |
| $\|H(f_c)\|$ | $-3.01$ dB |
| $\phi(f_c)$ | $-45.0°$ |
| $\|H(10 f_c)\|$ | $-20.04$ dB |
| $\phi(10 f_c)$ | $-84.29°$ |

### 4. Circuit

**Schematic:** source `V1` from node `in` to ground; resistor `R1` from `in` to `out`; capacitor `C1` from `out` to ground.

```
       R1=1k
in o──/\/\/\──o out
              |
             === C1=1u
              |
             gnd
```

**Netlist (`rc_lowpass.cir`):**

```
* RC low-pass: step response and frequency response
* R = 1k, C = 1u, V = 1V step at t=0

V1  in  0  DC 0 AC 1 PULSE(0 1 0 1u 1u 100m 200m)
R1  in  out  1k
C1  out 0    1u

* Transient: 5 ms, 1 us step
.tran 1u 5m

* AC: 1 Hz to 1 MHz, 100 points per decade
.ac dec 100 1 1Meg

* Export data for plotting
.control
run
wrdata rc_tran.txt v(out) v(in)
setplot ac1
wrdata rc_ac.txt v(out)
.endc

.end
```

Note: `PULSE(0 1 0 1u 1u 100m 200m)` — 0 V initial, 1 V pulse, 0 s delay, 1 µs rise, 1 µs fall, 100 ms pulse width, 200 ms period. The rise/fall times are finite (1 µs) to avoid numerical trouble in ngspice; the pulse width and period are long enough that the 5 ms transient sees only the rising edge.

### 5. Analysis commands

Run:

```
ngspice -b rc_lowpass.cir
```

This runs both analyses in batch mode and writes `rc_tran.txt` (time, $v(out)$, $v(in)$) and `rc_ac.txt` (frequency, $v(out)$ complex). The `.control` block executes `run` (runs both analyses) and `wrdata` for each.

**Plot script (`plot_rc.py`):**

```python
import numpy as np
import matplotlib.pyplot as plt

# Transient
tran = np.loadtxt('rc_tran.txt')
t = tran[:, 0] * 1e3          # s -> ms
vout = tran[:, 1]
vin = tran[:, 2]

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 8))

ax1.plot(t, vin, '--', label='V(in)')
ax1.plot(t, vout, '-', label='V(out)')
ax1.axhline(0.632, color='gray', ls=':', lw=0.8)
ax1.axvline(1.0, color='gray', ls=':', lw=0.8)
ax1.plot(1.0, 0.632, 'ro')
ax1.annotate('(1 ms, 632 mV)', (1.0, 0.632), textcoords='offset points', xytext=(8, -12))
ax1.set_xlabel('Time (ms)')
ax1.set_ylabel('Voltage (V)')
ax1.set_title('RC low-pass: step response (R=1k, C=1u)')
ax1.legend()
ax1.grid(True, alpha=0.3)

# AC: magnitude in dB and phase in degrees
ac = np.loadtxt('rc_ac.txt')
f = ac[:, 0]
v = ac[:, 1] + 1j * ac[:, 2]
mag_db = 20 * np.log10(np.abs(v))
phase = np.angle(v, deg=True)

ax2.semilogx(f, mag_db, '-', label='|H| (dB)')
ax2.axhline(-3.01, color='gray', ls=':', lw=0.8)
ax2.axvline(159.15, color='gray', ls=':', lw=0.8)
ax2.plot(159.15, -3.01, 'ro')
ax2.annotate('(159 Hz, -3 dB)', (159.15, -3.01), textcoords='offset points', xytext=(8, 8))
ax2.set_xlabel('Frequency (Hz)')
ax2.set_ylabel('|H| (dB)')
ax2.set_title('RC low-pass: frequency response')
ax2.grid(True, which='both', alpha=0.3)
ax2.legend(loc='lower left')

ax3 = ax2.twinx()
ax3.semilogx(f, phase, 'r--', label='Phase (deg)')
ax3.set_ylabel('Phase (deg)', color='r')
ax3.tick_params(axis='y', labelcolor='r')
ax3.legend(loc='upper right')

plt.tight_layout()
plt.savefig('rc_lowpass.png', dpi=150)
plt.show()
```

Run:

```
python plot_rc.py
```

This produces `rc_lowpass.png` (a two-panel figure: step response on top, Bode magnitude + phase on bottom) and opens an interactive window.

### 6. Comparison table

| Quantity | Predicted | Simulated | Difference | Explanation |
|---|---|---|---|---|
| $\tau$ (63.2% point) | 1.000 ms | (measure from plot) | | |
| $V_{out}(\tau)$ | 632.1 mV | | | |
| $V_{out}(2\tau)$ | 864.7 mV | | | |
| $V_{out}(5\tau)$ | 993.3 mV | | | |
| $\|H(f_c)\|$ | $-3.01$ dB | | | |
| $\phi(f_c)$ | $-45.0°$ | | | |
| $\|H(10 f_c)\|$ | $-20.04$ dB | | | |
| $\phi(10 f_c)$ | $-84.29°$ | | | |

**Expected:** all rows within 0.5% (the RC is linear and analytically exact; any difference is plotting resolution or the finite rise time of the pulse). If a row differs by more than 1%, check: (a) the pulse rise time (1 µs is short compared to $\tau = 1$ ms, so it should be negligible), (b) the `wrdata` export format, (c) the plotting axis scaling.

### 7. Numericals to solve

Solve each by hand first, then verify in ngspice by changing the netlist.

**Problem 1.** With $R = 1\,\text{k}\Omega$, $C = 10\,\mu\text{F}$, calculate $\tau$, $f_c$, and $V_{out}$ at $t = 1\,\text{ms}$, $2\,\text{ms}$, $5\,\text{ms}$. Predict the step response and Bode plot, then simulate.

**Problem 2.** With $R = 10\,\text{k}\Omega$, $C = 1\,\mu\text{F}$, calculate $\tau$, $f_c$, and the magnitude and phase at $f = 100\,\text{Hz}$, $1\,\text{kHz}$, $10\,\text{kHz}$. Predict, then simulate.

**Problem 3.** Add a load resistor $R_L = 1\,\text{k}\Omega$ from `out` to ground. Derive the new transfer function $H(s)$ (hint: the load is in parallel with C). Calculate the new DC gain, $\tau$, and $f_c$. Predict, then simulate. (This is the loading problem; it appears in every filter cascade.)

**Problem 4.** Change the source rise time from 1 µs to 1 ms. Predict what the step response looks like now (hint: the input is no longer a step; it is comparable to $\tau$). Simulate and compare. What is the 10–90% rise time of the output, and how does it compare to the input?

**Problem 5.** Replace the capacitor with $C = 100\,\text{nF}$ and add a series $R_{ESR} = 1\,\Omega$ with the capacitor (real capacitors have ESR). Predict the effect on the Bode plot at high frequency (hint: the ESR introduces a zero). Simulate and identify the zero frequency.

---

## After Lesson 1

You now have the format. The workload per lesson is:

- Reading: 1–2 h (Razavi section, plus the lesson)
- Hand derivation and numericals: 1–2 h (pencil, paper, calculator)
- Netlist and simulation: 30 min
- Plotting and comparison: 30 min
- Problem solving: 1–2 h (depending on lesson)

That is 4–7 h per lesson, which is a slow burn at ~1 lesson/week, faster if you have more time.

**To request the next lesson:** say "Lesson 2" (RC high-pass and RL circuits). Or request a batch ("Lessons 2 and 3"). The format is fixed; the depth adapts.

**If the format needs adjustment after Lesson 1:** say so before requesting the next. The template is intentionally strict; if it's too much or too little, we adjust once and proceed.

---

## Errata — Lesson 1 and the lesson plan

> **How to use this section:** attempt the lesson and the numericals first, then read the relevant entry. The main text is left unchanged so you can see the mistake; this section is the correction layer. The goal is not to hide the fault but to learn how to catch it.

### Lesson 1 — ngspice writes from the wrong plot

**Where:** the `.control` block in `rc_lowpass.cir`.

**Fault:** `run` executes both the `.tran` and `.ac` analyses. The current plot after `run` is the last one (`ac1`), so `wrdata rc_tran.txt v(out) v(in)` can write AC data into the transient file. The later `setplot ac1` writes AC data again.

**Correction:** set the plot explicitly before each export:

```ngspice
.control
run
setplot tran1
wrdata rc_tran.txt v(out) v(in)
setplot ac1
wrdata rc_ac.txt v(out)
.endc
```

**What to learn:** ngspice has a current-plot context. Never assume which plot is active after `run`; name it. The same fault appears in Lessons 2 and 3.

### Lesson 1, Problem 5 — the ESR zero is outside the sweep

**Where:** Problem 5, $C=100\,\text{nF}$, $R_{ESR}=1\,\Omega$, `.ac dec 100 1 1Meg`.

**Fault:** the ESR zero is at

$f_z = \frac{1}{2\pi R_{ESR} C} \approx 1.59\,\text{MHz},$

above the 1 MHz sweep limit. You cannot identify it in the requested plot.

**Correction:** extend the sweep to 10 MHz (`.ac dec 100 1 10Meg`), or use a larger capacitor so the zero moves into the sweep.

**What to learn:** the measurement window must cover the feature you are asked to find.

### Lesson plan — 44 vs 42 and the phase drift

**Where:** the opening table in `LESSON1.md`.

**Fault:** the header says 44 lessons; the phase table sums to 42. The delivered lessons also drift: MOSFETs start at Lesson 11 and current mirrors at Lesson 16, while the table says Phase 3 is BJT 8–13 and Phase 4 is MOSFET 14–18.

**Correction:** use the canonical map in the errata section of `LESSON1-17.md`, or update the table after the lesson series is stable.

**What to learn:** a plan is a hypothesis. Keep the map and the material in sync; otherwise you will look for a lesson that does not exist.

**Lesson 1 content otherwise:** the RC derivation, numbers, and comparison table are correct. The only Lesson 1 faults are the plot context and the ESR sweep range.