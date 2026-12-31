# Analog Electronics Slow Burn — Lessons 1–17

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

**PCB-level, Razavi-first, netlist-driven.**

> **Known errata:** Lesson 1 and the lesson-plan map have a few known faults. Attempt the lesson first, then check **Errata — Lesson 1 and the lesson plan** immediately after Lesson 1. The main text is intentionally unchanged.

**Format:** 10 phases, 42 lessons. Razavi *Fundamentals of Microelectronics* primary; *Design of Analog CMOS ICs* as supplementary bridge only. PCB-level discrete components throughout. No VLSI, no layout, no process modeling.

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

![Schematic — Lesson 1: RC Low-Pass: Step Response and Frequency Response](../figures/rc-low-pass-step-response-and-frequency-response.png)

![Plot — RC low-pass step response (Transient)](../graphs/rc_tran.png)

![Plot — RC low-pass frequency response (AC)](../graphs/rc_ac.png)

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

**Where:** the opening table in `LESSON1-17.md`.

**Fault:** the header says 44 lessons; the phase table sums to 42. The delivered lessons also drift: MOSFETs start at Lesson 11 and current mirrors at Lesson 16, while the table says Phase 3 is BJT 8–13 and Phase 4 is MOSFET 14–18.

**Correction:** use the canonical lesson map at the end of this file, or update the table after the lesson series is stable.

**What to learn:** a plan is a hypothesis. Keep the map and the material in sync; otherwise you will look for a lesson that does not exist.

**Lesson 1 content otherwise:** the RC derivation, numbers, and comparison table are correct. The only Lesson 1 faults are the plot context and the ESR sweep range.

---

## Lesson 2 — RC High-Pass and RL Circuits

> **Known errata:** Lessons 2–17 are a first draft with several known technical faults. Attempt each lesson first, then check **Errata — Lessons 2–17** at the end of this file. The main text is intentionally unchanged.

**Razavi *Fundamentals* §6.1.** S&S §1.4.

### 1. Concept

Swap R and C in the low-pass and you get a high-pass: the capacitor blocks DC, so the output is zero at DC and approaches the input at high frequency. The same time constant $\tau = RC$ governs the transient. The RL circuit is the dual: an inductor blocks high frequency and passes DC, so series R–L with output across L is a low-pass; output across R is a high-pass. Both are first-order, both have a single pole, and both are the building blocks of differentiators, integrators, and coupling networks.

### 2. Hand derivation

**RC high-pass.** Output across R:

$H(s) = \frac{sRC}{1 + sRC}, \quad |H(j\omega)| = \frac{\omega RC}{\sqrt{1 + (\omega RC)^2}}, \quad \phi = 90° - \arctan(\omega RC)$

Corner at $f_c = 1/(2\pi RC)$. At $f \ll f_c$: $|H| \approx \omega RC$ (differentiator). At $f \gg f_c$: $|H| \approx 1$.

**Step response.** For a step $V_{in} = V u(t)$:

$V_{out}(t) = V e^{-t/\tau}, \quad \tau = RC$

**RL low-pass (output across L).** KCL/KVL gives:

$H(s) = \frac{sL/R}{1 + sL/R} \cdot \frac{1}{sL/R} \cdot \frac{R}{R} = \frac{1}{1 + sL/R}$

Wait — derive carefully. Series R–L driven by $V_{in}$, output across L. Voltage divider: $V_{out} = V_{in} \cdot \frac{j\omega L}{R + j\omega L}$. So:

$H(s) = \frac{sL/R}{1 + sL/R}, \quad \tau = L/R, \quad f_c = \frac{R}{2\pi L}$

This is a **high-pass** (output across L passes high frequencies). For a low-pass RL, take the output across R:

$H_{LP}(s) = \frac{1}{1 + sL/R}, \quad \tau = L/R, \quad f_c = \frac{R}{2\pi L}$

**Assumptions:** ideal R, L, C; ideal source; no load.

### 3. Worked numerical example

**RC high-pass.** $R = 1\,\text{k}\Omega$, $C = 1\,\mu\text{F}$, $V = 1\,\text{V}$ step.

- $\tau = RC = 1\,\text{ms}$, $f_c = 159.15\,\text{Hz}$
- $V_{out}(0^+) = 1\,\text{V}$ (capacitor uncharged, full step across R)
- $V_{out}(\tau) = 1 \cdot e^{-1} = 367.9\,\text{mV}$
- $V_{out}(2\tau) = 1 \cdot e^{-2} = 135.3\,\text{mV}$
- $V_{out}(5\tau) = 1 \cdot e^{-5} = 6.74\,\text{mV}$
- $|H(f_c)| = 1/\sqrt{2} = -3.01\,\text{dB}$, $\phi(f_c) = +45°$
- $|H(10 f_c)| = 10/\sqrt{101} = -0.043\,\text{dB}$, $\phi(10 f_c) = +84.29°$
- $|H(f_c/10)| = 0.1/\sqrt{1.01} = -20.04\,\text{dB}$, $\phi(f_c/10) = +5.71°$

**RL low-pass.** $R = 1\,\text{k}\Omega$, $L = 10\,\text{mH}$, $V = 1\,\text{V}$ step.

- $\tau = L/R = 10^{-2}/10^3 = 10^{-5}\,\text{s} = 10\,\mu\text{s}$
- $f_c = R/(2\pi L) = 1000/(2\pi \cdot 0.01) = 15915\,\text{Hz} \approx 15.92\,\text{kHz}$
- $V_{out}(\tau) = 1 - e^{-1} = 632.1\,\text{mV}$
- $V_{out}(5\tau) = 993.3\,\text{mV}$

### 4. Circuit

**RC high-pass (`rc_highpass.cir`):**

```
* RC high-pass: R=1k, C=1u, V=1V step
V1  in  0  DC 0 AC 1 PULSE(0 1 0 1u 1u 100m 200m)
C1  in  out  1u
R1  out 0    1k
.tran 1u 5m
.ac dec 100 1 1Meg
.control
run
wrdata rc_hp_tran.txt v(out) v(in)
setplot ac1
wrdata rc_hp_ac.txt v(out)
.endc
.end
```

![Schematic — Lesson 2: RC High-Pass and RL Circuits](../figures/rc-high-pass-r-1k-c-1u-v-1v-step.png)

![Plot — RC high-pass step response (Transient)](../graphs/rc_hp_tran.png)

![Plot — RC high-pass frequency response (AC)](../graphs/rc_hp_ac.png)

**RL low-pass (`rl_lowpass.cir`):**

```
* RL low-pass: R=1k, L=10mH, V=1V step
V1  in  0  DC 0 AC 1 PULSE(0 1 0 10n 10n 10m 20m)
R1  in  out  1k
L1  out 0    10m
.tran 10n 100u
.ac dec 100 1 1Meg
.control
run
wrdata rl_lp_tran.txt v(out) v(in)
setplot ac1
wrdata rl_lp_ac.txt v(out)
.endc
.end
```

![Schematic — Lesson 2: RC High-Pass and RL Circuits](../figures/rl-low-pass-r-1k-l-10mh-v-1v-step.png)

![Plot — RL main-text deck, output across L (Transient)](../graphs/rl_lp_step_tran.png)

![Plot — RL main-text deck, output across L (AC)](../graphs/rl_lp_step_ac.png)

Note the rise time is 10 ns for the RL (so it is short compared to $\tau = 10\,\mu\text{s}$), and the transient runs 100 µs (10 time constants).

### 5. Analysis commands

Run each netlist with `ngspice -b rc_highpass.cir` and `ngspice -b rl_lowpass.cir`. The `.control` blocks write data files. Plot with a Python script analogous to Lesson 1 (change the file names and axis scales). The expected figures: RC high-pass step decays from 1 V to 0 with $\tau = 1$ ms; Bode rises from $-20\,\text{dB/decade}$ at low frequency to 0 dB, corner at 159 Hz. RL low-pass step rises to 1 V with $\tau = 10\,\mu\text{s}$; Bode falls at $-20\,\text{dB/decade}$ above 15.9 kHz.

### 6. Comparison table

| Quantity               | Predicted         | Simulated | Difference |
| ---------------------- | ----------------- | --------- | ---------- |
| RC HP: $V_{out}(\tau)$ | 367.9 mV          |           |            |
| RC HP: $f_c$           | 159.15 Hz         |           |            |
| RC HP: $\phi(f_c)$     | $+45°$            |           |            |
| RL LP: $\tau$          | $10\,\mu\text{s}$ |           |            |
| RL LP: $f_c$           | 15.92 kHz         |           |            |
| RL LP: $V_{out}(\tau)$ | 632.1 mV          |           |            |

### 7. Numericals to solve

**Problem 1.** RC high-pass with $R = 10\,\text{k}\Omega$, $C = 100\,\text{nF}$. Calculate $\tau$, $f_c$, and $V_{out}$ at $t = 0^+, \tau, 3\tau$. Predict and simulate.

**Problem 2.** RL low-pass with $R = 100\,\Omega$, $L = 1\,\text{mH}$. Calculate $\tau$, $f_c$, and the rise time (10–90%). Predict and simulate.

**Problem 3.** Cascade an RC high-pass ($R_1 = 1\,\text{k}\Omega$, $C_1 = 1\,\mu\text{F}$) into an RC low-pass ($R_2 = 1\,\text{k}\Omega$, $C_2 = 1\,\mu\text{F}$). Derive $H(s) = H_{HP}(s) \cdot H_{LP}(s)$ (assume no loading — this is wrong, but do it first). Predict the Bode plot. Then simulate and explain the difference (loading).

---

## Lesson 3 — RLC Series Resonance: Q, Bandwidth, Damping

**Razavi *Fundamentals* §6.2.** S&S §16.1.

### 1. Concept

A series R–L–C driven by a voltage source is a second-order system. At the resonant frequency $f_0 = 1/(2\pi\sqrt{LC})$, the inductive and capacitive reactances cancel, and the current is limited only by R. The quality factor $Q$ sets the sharpness of the peak, the bandwidth, and the damping. This is the prototype for every tuned circuit: IF filters, oscillators, matching networks, and the resonance that makes radio work.

### 2. Hand derivation

Series R–L–C, output across R. KVL:

$V_{in} = V_R + V_L + V_C = iR + L\frac{di}{dt} + \frac{1}{C}\int i\,dt$

Differentiate, divide by L:

$\frac{d^2 i}{dt^2} + \frac{R}{L}\frac{di}{dt} + \frac{1}{LC} i = \frac{1}{L}\frac{dV_{in}}{dt}$

Standard form: $\ddot{i} + 2\zeta\omega_n \dot{i} + \omega_n^2 i = \ldots$, with:

$\omega_n = \frac{1}{\sqrt{LC}}, \quad 2\zeta\omega_n = \frac{R}{L} \implies \zeta = \frac{R}{2}\sqrt{\frac{C}{L}}$

Quality factor: $Q = 1/(2\zeta) = \frac{1}{R}\sqrt{\frac{L}{C}} = \frac{\omega_n L}{R} = \frac{1}{\omega_n R C}$.

Resonant frequency: $f_0 = \omega_n/(2\pi) = 1/(2\pi\sqrt{LC})$.

Bandwidth (for $Q > 1$): $\text{BW} = f_0/Q = R/(2\pi L)$.

Transfer function (output across R): $H(s) = \frac{R}{R + sL + 1/(sC)} = \frac{sR/L}{s^2 + sR/L + 1/(LC)}$. At $s = j\omega_n$, $|H| = 1$ (all voltage across R, L and C cancel).

**Assumptions:** ideal R, L, C; no load; series topology.

### 3. Worked numerical example

$R = 10\,\Omega$, $L = 1\,\text{mH}$, $C = 1\,\mu\text{F}$.

- $\omega_n = 1/\sqrt{LC} = 1/\sqrt{10^{-3} \cdot 10^{-6}} = 1/\sqrt{10^{-9}} = 31623\,\text{rad/s}$
- $f_0 = 31623/(2\pi) = 5033\,\text{Hz} \approx 5.03\,\text{kHz}$
- $Q = (1/R)\sqrt{L/C} = (1/10)\sqrt{10^{-3}/10^{-6}} = 0.1 \cdot \sqrt{1000} = 0.1 \cdot 31.62 = 3.162$
- $\zeta = 1/(2Q) = 0.158$
- $\text{BW} = f_0/Q = 5033/3.162 = 1592\,\text{Hz}$
- $\text{BW} = R/(2\pi L) = 10/(2\pi \cdot 10^{-3}) = 1592\,\text{Hz}$ ✓ (consistent)
- Lower/upper $-3\,\text{dB}$ frequencies: $f_1, f_2 = f_0(\sqrt{1 + 1/(4Q^2)} \mp 1/(2Q))$. For $Q = 3.162$: $f_1 \approx 4000\,\text{Hz}$, $f_2 \approx 6300\,\text{Hz}$ (approximately)
- Peak at $f_0$: $|H| = 1$ (0 dB)
- At $f = f_0 \sqrt{1 - 1/(2Q^2)}$ (peak of magnitude, slightly below $f_0$ for low Q): $|H| = Q/\sqrt{1 - 1/(4Q^2)}$. For $Q = 3.162$: peak $\approx 3.21$ (10.1 dB)

### 4. Circuit

```
* RLC series: R=10, L=1mH, C=1u, V=1V step
V1  in  0  DC 0 AC 1 PULSE(0 1 0 100n 100n 10m 20m)
R1  in  n1  10
L1  n1  n2  1m
C1  n2  0   1u
* Output across R: v(in)-v(n1) (this is the voltage across R1)
.tran 100n 10m
.ac dec 200 100 100k
.control
run
wrdata rlc_tran.txt v(in)-v(n1) v(n1) v(n2)
setplot ac1
wrdata rlc_ac.txt v(in)-v(n1)
.endc
.end
```

![Schematic — Lesson 3: RLC Series Resonance: Q, Bandwidth, Damping](../figures/rlc-series-r-10-l-1mh-c-1u-v-1v-step.png)

![Plot — Series RLC step response (Transient)](../graphs/rlc_tran.png)

![Plot — Series RLC frequency response (AC)](../graphs/rlc_ac.png)

Note: the output across R is `v(in) - v(n1)`, not a single node voltage. In ngspice, you can compute this in the plot script, or define a behavioral source to buffer it.

### 5. Analysis commands

`ngspice -b rlc_series.cir`, then a plot script that shows: transient ringing (the step response of an underdamped second-order system, with ringing at $f_0$ decaying with time constant $2Q/\omega_n$), and Bode with peak at $f_0$, $-3\,\text{dB}$ points at $f_1$ and $f_2$, roll-off at $\pm 20\,\text{dB/decade}$ far from resonance.

### 6. Comparison table

| Quantity             | Predicted     | Simulated | Difference |
| -------------------- | ------------- | --------- | ---------- |
| $f_0$                | 5.033 kHz     |           |            |
| $Q$                  | 3.162         |           |            |
| $\zeta$              | 0.158         |           |            |
| $\text{BW}$          | 1592 Hz       |           |            |
| Peak $\|H\|$         | 10.1 dB       |           |            |
| Ringing decay $\tau$ | $2Q/\omega_n$ |           |            |

### 7. Numericals to solve

**Problem 1.** $R = 100\,\Omega$, $L = 1\,\text{mH}$, $C = 100\,\text{nF}$. Calculate $f_0$, $Q$, $\zeta$, $\text{BW}$. Is the system underdamped, critically damped, or overdamped? Predict the step response and simulate.

**Problem 2.** For the same L and C, find the R that gives $Q = 10$ (critically useful for a filter). Calculate $f_0$ and $\text{BW}$. Simulate and verify.

**Problem 3.** For $R = 1\,\text{k}\Omega$, $L = 1\,\text{mH}$, $C = 1\,\mu\text{F}$: calculate $Q$ (it will be small, overdamped). Predict the step response and simulate. Explain why there is no ringing.

**Problem 4.** Replace the series RLC with a parallel RLC (R in parallel with L in parallel with C, driven by a current source). Derive $H(s)$, $f_0$, $Q$. How does $Q$ depend on R in this case? (Hint: opposite of series.) Simulate.

---

## Lesson 4 — Second-Order Systems: Pole-Zero, Step Response

**Razavi *Fundamentals* §6.2.** S&S §16.1.

### 1. Concept

Every second-order system is characterized by $\omega_n$ and $\zeta$. The step response shape (overshoot, settling time, ringing) depends only on $\zeta$. The pole locations in the $s$-plane tell the whole story: real and distinct (overdamped), real and repeated (critically damped), complex conjugate (underdamped). This lesson makes the connection between pole locations and time-domain behavior explicit, which is the foundation for every filter, feedback loop, and oscillator that follows.

### 2. Hand derivation

Standard second-order transfer function:

$H(s) = \frac{\omega_n^2}{s^2 + 2\zeta\omega_n s + \omega_n^2}$

Poles: $s_{1,2} = -\zeta\omega_n \pm \omega_n\sqrt{\zeta^2 - 1}$.

- $\zeta > 1$: two real negative poles (overdamped). Step response is a sum of two exponentials.
- $\zeta = 1$: double real pole (critically damped). Step response reaches final value fastest without overshoot.
- $0 < \zeta < 1$: complex conjugate poles (underdamped). Step response has overshoot and ringing at damped frequency $\omega_d = \omega_n\sqrt{1 - \zeta^2}$.

Step response (underdamped):

$V_{out}(t) = V\left[1 - e^{-\zeta\omega_n t}\left(\cos\omega_d t + \frac{\zeta}{\sqrt{1 - \zeta^2}}\sin\omega_d t\right)\right]$

Key metrics:

- Peak overshoot: $M_p = e^{-\pi\zeta/\sqrt{1 - \zeta^2}}$
- Peak time: $t_p = \pi/\omega_d$
- Settling time (2% band): $t_s \approx 4/(\zeta\omega_n)$
- Rise time (10–90%): $t_r \approx 1.8/\omega_n$ (for $\zeta \approx 0.7$)

### 3. Worked numerical example

$\omega_n = 1000\,\text{rad/s}$ (so $f_n = 159\,\text{Hz}$), three cases: $\zeta = 0.2$ (underdamped), $\zeta = 0.7$ (near critical), $\zeta = 2.0$ (overdamped).

**$\zeta = 0.2$:**

- $\omega_d = 1000\sqrt{1 - 0.04} = 1000 \cdot 0.980 = 980\,\text{rad/s}$
- $M_p = e^{-\pi \cdot 0.2/\sqrt{0.96}} = e^{-0.641} = 0.527$ (52.7% overshoot)
- $t_p = \pi/980 = 3.21\,\text{ms}$
- $t_s = 4/(0.2 \cdot 1000) = 20\,\text{ms}$

**$\zeta = 0.7$:**

- $\omega_d = 1000\sqrt{0.51} = 714\,\text{rad/s}$
- $M_p = e^{-\pi \cdot 0.7/\sqrt{0.51}} = e^{-3.08} = 0.046$ (4.6% overshoot)
- $t_p = \pi/714 = 4.40\,\text{ms}$
- $t_s = 4/(0.7 \cdot 1000) = 5.71\,\text{ms}$

**$\zeta = 2.0$:**

- Overdamped: poles at $-2000 \pm 1000\sqrt{3} = -2000 \pm 1732$, i.e. $s_1 = -268$ and $s_2 = -3732\,\text{rad/s}$
- Slow pole dominates; $t_s \approx 4/268 = 14.9\,\text{ms}$

**Pole locations:**

- $\zeta = 0.2$: $s = -200 \pm j 980$
- $\zeta = 0.7$: $s = -700 \pm j 714$
- $\zeta = 2.0$: $s = -268, -3732$

### 4. Circuit

A second-order RC–RC cascade with buffering (to isolate the stages and get a pure second-order response) or a series RLC (Lesson 3, output across C for a low-pass). The RLC is the cleanest realization of the standard form; reuse the Lesson 3 netlist but change the output to across C:

```
* Second-order low-pass (RLC, output across C)
V1  in  0  DC 0 AC 1 PULSE(0 1 0 100n 100n 20m 40m)
R1  in  n1  100
L1  n1  n2  100m
C1  n2  0   10u
* Output across C: v(n2)
.tran 100n 50m
.control
run
wrdata so_tran.txt v(n2) v(in)
.endc
.end
```

![Schematic — Lesson 4: Second-Order Systems: Pole-Zero, Step Response](../figures/second-order-low-pass-rlc-output-across-c.png)

![Plot — Second-order low-pass RLC step response](../graphs/so_tran.png)

For $\omega_n = 1/\sqrt{LC} = 1/\sqrt{10^{-1} \cdot 10^{-5}} = 1000\,\text{rad/s}$ ✓. $\zeta = (R/2)\sqrt{C/L} = (100/2)\sqrt{10^{-5}/10^{-1}} = 50 \cdot 0.01 = 0.5$. So this gives $\zeta = 0.5$ (underdamped, ~16% overshoot).

### 5. Analysis commands

`ngspice -b second_order.cir`. Plot step response; measure overshoot, peak time, settling time. Then change R (100 → 10 → 1000) to get $\zeta = 0.05, 0.5, 5$ and observe the shape change. The plot script can overlay all three cases.

### 6. Comparison table

| Quantity   | Predicted ($\zeta=0.5$) | Simulated | Difference |
| ---------- | ----------------------- | --------- | ---------- |
| $M_p$      | 16.3%                   |           |            |
| $t_p$      | 3.63 ms                 |           |            |
| $t_s$ (2%) | 8 ms                    |           |            |
| $\omega_d$ | 866 rad/s               |           |            |

### 7. Numericals to solve

**Problem 1.** For $\zeta = 0.5$, $\omega_n = 1000\,\text{rad/s}$, calculate $M_p$, $t_p$, $t_s$, $\omega_d$. Then design an RLC (choose R, L, C) that gives these values. Simulate and verify.

**Problem 2.** Design a second-order low-pass with $f_c = 1\,\text{kHz}$ and $\zeta = 0.707$ (maximally flat, Butterworth). Choose L and C first (from $\omega_n = 1/\sqrt{LC}$), then R (from $\zeta$). Simulate and measure the $-3\,\text{dB}$ frequency (it is $\omega_n$, not $f_c$ — explain why).

**Problem 3.** For the same $\omega_n = 1000\,\text{rad/s}$, plot the pole locations for $\zeta = 0.1, 0.3, 0.5, 0.7, 1.0$. What is the locus of the poles as $\zeta$ varies? (Answer: a circle of radius $\omega_n$ around the origin, in the left half-plane.)

**Problem 4.** A system has poles at $s = -100 \pm j 500$. Calculate $\omega_n$, $\zeta$, $M_p$, $t_s$. Simulate the step response and verify.

---

## Lesson 5 — Diode I–V, Load-Line, Small-Signal Resistance

**Razavi *Fundamentals* §3.1.** S&S §4.1.

### 1. Concept

The diode is the first nonlinear device. Its I–V characteristic is exponential: $I_D = I_S(e^{V_D/(nV_T)} - 1)$. At a DC bias point, the diode can be linearized to a small-signal resistance $r_d = nV_T/I_D$. The load-line method solves diode circuits graphically: the resistor gives a line, the diode gives the exponential, and the intersection is the operating point. The small-signal resistance is the foundation for every nonlinear-device analysis that follows.

### 2. Hand derivation

**Shockley equation:**

$I_D = I_S\left(e^{V_D/(nV_T)} - 1\right)$

For $V_D \gg nV_T$: $I_D \approx I_S e^{V_D/(nV_T)}$.

**Load-line.** A resistor $R$ in series with a voltage source $V_S$ and a diode:

$V_S = I_D R + V_D$

This is a straight line in the $I_D$–$V_D$ plane, with intercepts $I_D = V_S/R$ (at $V_D = 0$) and $V_D = V_S$ (at $I_D = 0$). The operating point is where the line intersects the diode curve.

**Small-signal resistance.** Linearize around the operating point $(V_{D0}, I_{D0})$:

$r_d = \left.\frac{dV_D}{dI_D}\right|_{I_{D0}} = \frac{nV_T}{I_{D0}}$

At $I_D = 1\,\text{mA}$, $n = 1$: $r_d = 25.85\,\Omega$. At $I_D = 10\,\text{mA}$: $r_d = 2.585\,\Omega$.

**Assumptions:** Shockley model (no series resistance, no breakdown, no high-level injection); room temperature; $n$ constant.

### 3. Worked numerical example

$V_S = 5\,\text{V}$, $R = 1\,\text{k}\Omega$, diode: $I_S = 10^{-14}\,\text{A}$, $n = 1$, $V_T = 25.85\,\text{mV}$.

**Load-line:** $I_D = (5 - V_D)/1000$.

**Solve by iteration.** Guess $V_D = 0.7\,\text{V}$:

- $I_D$ from load line: $(5 - 0.7)/1000 = 4.3\,\text{mA}$
- $I_D$ from diode: $10^{-14} e^{0.7/0.02585} = 10^{-14} e^{27.08} = 10^{-14} \cdot 5.76 \times 10^{11} = 5.76\,\text{mA}$

Not equal (4.3 vs 5.76). The diode current is higher, so $V_D$ must be slightly lower. Try $V_D = 0.69\,\text{V}$:

- Load line: $(5 - 0.69)/1000 = 4.31\,\text{mA}$
- Diode: $10^{-14} e^{0.69/0.02585} = 10^{-14} e^{26.69} = 10^{-14} \cdot 3.90 \times 10^{11} = 3.90\,\text{mA}$

Now diode is lower. Try $V_D = 0.695\,\text{V}$:

- Load line: 4.305 mA
- Diode: $10^{-14} e^{26.88} = 4.72\,\text{mA}$

Closer. Try $V_D = 0.693\,\text{V}$:

- Load line: 4.307 mA
- Diode: $10^{-14} e^{26.80} = 4.36\,\text{mA}$

Very close. **Operating point: $V_D \approx 0.693\,\text{V}$, $I_D \approx 4.31\,\text{mA}$.**

**Small-signal resistance:** $r_d = nV_T/I_D = 0.02585/0.00431 = 6.0\,\Omega$.

**Predicted summary:**

| Quantity | Predicted |
| -------- | --------- |
| $V_D$    | 693 mV    |
| $I_D$    | 4.31 mA   |
| $r_d$    | 6.0 Ω     |

### 4. Circuit

**DC sweep (`diode_iv.cir`):**

```
* Diode I-V and load line
V1  in  0  DC 0
R1  in  n1  1k
D1  n1  0  D1N4148
.model D1N4148 D(Is=2.682n N=1.836 Rs=0.5664 Ikf=44.17m Xti=3 Eg=1.11 Cjo=4p M=0.3333 Vj=0.7 Fc=0.5 Bv=100 Ibv=100u Tt=11.54n)
.dc V1 0 5 0.01
.control
run
wrdata diode_iv.txt v(n1) i(V1)
.endc
.end
```

![Schematic — Lesson 5: Diode I–V, Load-Line, Small-Signal Resistance](../figures/diode-i-v-and-load-line.png)

![Plot — Diode I–V curve and load line](../graphs/diode_iv.png)

The `.dc V1 0 5 0.01` sweeps the source from 0 to 5 V in 10 mV steps. `v(n1)` is $V_D$; `i(V1)` is the current through the source (with sign; negate for $I_D$).

### 5. Analysis commands

`ngspice -b diode_iv.cir`. Plot $I_D$ vs $V_D$ (the diode curve). Overlay the load line $I_D = (5 - V_D)/1000$. Find the intersection; compare to the predicted 693 mV, 4.31 mA. Then run a second netlist with a small AC signal superimposed on the DC bias (`.dc` for bias, then `.ac` with a small-signal source) to measure $r_d$.

### 6. Comparison table

| Quantity             | Predicted | Simulated | Difference |
| -------------------- | --------- | --------- | ---------- |
| $V_D$ (at $V_S=5$ V) | 693 mV    |           |            |
| $I_D$                | 4.31 mA   |           |            |
| $r_d$                | 6.0 Ω     |           |            |

### 7. Numericals to solve

**Problem 1.** $V_S = 3\,\text{V}$, $R = 1\,\text{k}\Omega$, same diode. Find $V_D$, $I_D$, $r_d$ by iteration. Simulate and compare.

**Problem 2.** $V_S = 12\,\text{V}$, $R = 470\,\Omega$. Find the operating point. Simulate.

**Problem 3.** A diode is biased at $I_D = 1\,\text{mA}$. What is $r_d$? At $10\,\text{mA}$? At $100\,\mu\text{A}$? Plot $r_d$ vs $I_D$ on a log-log axis. (Answer: $r_d \propto 1/I_D$, a straight line on log-log.)

**Problem 4.** Two diodes in series, driven by $V_S = 5\,\text{V}$ through $R = 1\,\text{k}\Omega$. Find the operating point (hint: each diode drops ~0.7 V, so the total is ~1.4 V, leaving 3.6 V across R). Simulate and verify.

**Problem 5.** A diode with a 10 Ω series resistor (model it with `Rs=10` in the `.model` card). Find the operating point at $V_S = 5\,\text{V}$, $R = 1\,\text{k}\Omega$. How does the series resistance change $V_D$? Simulate.

---

## Lesson 6 — Rectifiers: Half-Wave, Full-Wave, Bridge

**Razavi *Fundamentals* §3.3.** S&S §4.4.

### 1. Concept

Rectifiers convert AC to DC. The half-wave rectifier uses one diode and passes only the positive half-cycles. The full-wave (center-tapped) uses two diodes and passes both halves. The bridge uses four diodes and is the standard for offline power supplies (no center tap needed). The output filter capacitor smooths the pulsating DC; the ripple depends on the load, the capacitor, and the frequency. This is the first circuit where the diode's nonlinearity does useful work.

### 2. Hand derivation

**Half-wave.** Input $V_{in} = V_p \sin(\omega t)$. Diode conducts when $V_{in} > V_D$ (approximately 0.7 V for silicon). Output:

$V_{out}(t) = \begin{cases} V_{in}(t) - V_D & V_{in} > V_D \\ 0 & \text{otherwise} \end{cases}$

DC value (average): $V_{dc} \approx V_p/\pi - V_D/2$ (roughly; for $V_p \gg V_D$, $V_{dc} \approx V_p/\pi$).

**With filter capacitor.** The capacitor charges to $V_p - V_D$ at the peak, then discharges through the load with time constant $R_L C$. The ripple voltage:

$V_{ripple} \approx \frac{I_{load}}{f C} = \frac{V_{dc}}{f R_L C}$

where $f$ is the ripple frequency (equal to the input frequency for half-wave, twice for full-wave).

**Full-wave (center-tapped).** Two diodes, center-tapped transformer. Each diode conducts on alternate half-cycles. Ripple frequency = $2f$. Ripple voltage is half that of half-wave for the same $C$ and $R_L$.

**Bridge.** Four diodes, no center tap. Two diodes conduct on each half-cycle. Same ripple frequency as full-wave ($2f$). Two diode drops in series ($2V_D \approx 1.4$ V) instead of one.

**Assumptions:** ideal diodes except for the $V_D$ drop; $V_p \gg V_D$; capacitor large enough that discharge is approximately linear.

### 3. Worked numerical example

**Half-wave.** $V_{in} = 10\sin(2\pi \cdot 60 t)$ V (10 V peak, 60 Hz). $R_L = 1\,\text{k}\Omega$, $C = 1000\,\mu\text{F}$, $V_D = 0.7\,\text{V}$.

- Peak output: $V_p - V_D = 10 - 0.7 = 9.3\,\text{V}$
- DC (no cap): $V_{dc} \approx V_p/\pi - V_D/2 = 10/\pi - 0.35 = 3.18 - 0.35 = 2.83\,\text{V}$
- With cap: $V_{dc} \approx 9.3\,\text{V}$ minus half the ripple. Ripple: $V_{ripple} \approx V_{dc}/(f R_L C) = 9.3/(60 \cdot 1000 \cdot 10^{-3}) = 9.3/60 = 0.155\,\text{V}$. So $V_{dc} \approx 9.3 - 0.0775 = 9.22\,\text{V}$.
- PIV (peak inverse voltage): $2 V_p = 20\,\text{V}$ (for half-wave)

**Full-wave.** Same input, same $R_L$, same $C$.

- Peak output: $V_p - V_D = 9.3\,\text{V}$
- Ripple frequency: 120 Hz
- Ripple: $V_{ripple} \approx 9.3/(120 \cdot 1000 \cdot 10^{-3}) = 9.3/120 = 0.0775\,\text{V}$ (half of half-wave)
- DC: $\approx 9.26\,\text{V}$
- PIV: $2 V_p - V_D \approx 19.3\,\text{V}$ (each diode)

**Bridge.** Same input.

- Peak output: $V_p - 2V_D = 10 - 1.4 = 8.6\,\text{V}$
- Ripple frequency: 120 Hz
- Ripple: $V_{ripple} \approx 8.6/(120 \cdot 1000 \cdot 10^{-3}) = 0.0717\,\text{V}$
- DC: $\approx 8.56\,\text{V}$
- PIV: $V_p - V_D \approx 9.3\,\text{V}$ (each diode)

### 4. Circuit

**Half-wave (`hw_rect.cir`):**

```
* Half-wave rectifier with filter
V1  in  0  SIN(0 10 60)
D1  in  out  D1N4148
C1  out 0    1000u
R1  out 0    1k
.model D1N4148 D(Is=2.682n N=1.836 Rs=0.5664)
.tran 100u 100m
.control
run
wrdata hw.txt v(in) v(out)
.endc
.end
```

![Schematic — Lesson 6: Rectifiers: Half-Wave, Full-Wave, Bridge](../figures/half-wave-rectifier-with-filter.png)

![Plot — Half-wave rectifier with filter](../graphs/hw.png)

**Full-wave (center-tapped) and bridge** are similar; add the second diode (and center-tapped source for full-wave) or the four diodes (bridge).

### 5. Analysis commands

`ngspice -b hw_rect.cir`. Plot input and output. Measure peak output, ripple, and DC average. Then change `C1` from 1000 µF to 100 µF and 10000 µF, and observe the ripple change.

### 6. Comparison table

| Quantity           | Predicted | Simulated | Difference |
| ------------------ | --------- | --------- | ---------- |
| Peak output        | 9.3 V     |           |            |
| DC (with cap)      | 9.22 V    |           |            |
| Ripple (half-wave) | 155 mV    |           |            |
| PIV                | 20 V      |           |            |

### 7. Numericals to solve

**Problem 1.** Half-wave, $V_p = 5\,\text{V}$, $f = 50\,\text{Hz}$, $R_L = 470\,\Omega$, $C = 470\,\mu\text{F}$. Calculate peak output, DC, ripple, PIV. Simulate.

**Problem 2.** Full-wave center-tapped, same input and load. Calculate peak output, DC, ripple, PIV. Simulate. Compare ripple to half-wave (should be half).

**Problem 3.** Bridge rectifier, same input and load. Calculate peak output, DC, ripple, PIV. Simulate. Why is the bridge the standard choice for offline supplies?

**Problem 4.** A half-wave rectifier with $C = 100\,\mu\text{F}$ and $R_L = 1\,\text{k}\Omega$ at 60 Hz. Calculate ripple. Then double C and halve $R_L$ separately; predict ripple in each case. Simulate and verify.

**Problem 5.** A bridge rectifier at 60 Hz with $C = 1000\,\mu\text{F}$ and $R_L = 100\,\Omega$. Calculate $V_{dc}$, ripple, and the capacitor's charging time. (Hint: the capacitor charges in a short pulse near the peak, then discharges for most of the cycle.)

---

## Lesson 7 — Clippers, Clampers, Zener Regulators

**Razavi *Fundamentals* §3.4.** S&S §4.5.

### 1. Concept

Clippers limit the voltage at a node (protection, waveform shaping). Clampers shift a waveform's DC level (AC coupling with a defined reference). Zener diodes regulate voltage by operating in reverse breakdown: the voltage across the Zener is nearly constant over a range of currents. These three circuits are the practical applications of the diode's nonlinearity — the first circuits that do useful signal processing.

### 2. Hand derivation

**Clipper.** A diode in parallel with the output, with a bias voltage $V_B$:

- If $V_{in} > V_B + V_D$: diode conducts, output clamped to $V_B + V_D$.
- If $V_{in} < V_B + V_D$: diode off, output follows input.

For a symmetric clipper, two diodes with opposite polarity.

**Clamper.** A capacitor in series with the signal, a diode to ground (or to a reference). The capacitor charges to the peak of the input during the first half-cycle, then the diode is off, and the output is the input shifted by the capacitor voltage. The DC level shifts by $V_p - V_D$.

**Zener regulator.** A Zener diode in reverse, in series with a resistor $R_S$ from the supply $V_S$. The Zener holds $V_Z$ across the load $R_L$ as long as the Zener current $I_Z$ is in the range $[I_{Z,min}, I_{Z,max}]$.

- $I_Z = (V_S - V_Z)/R_S - V_Z/R_L$
- Line regulation: $\Delta V_{out}/\Delta V_S \approx r_z/(R_S + r_z)$
- Load regulation: $\Delta V_{out}/\Delta I_L \approx -r_z$

where $r_z$ is the Zener's dynamic resistance (typically 5–50 Ω).

**Assumptions:** ideal diodes except $V_D$; Zener operating in breakdown; load within the regulation range.

### 3. Worked numerical example

**Clipper.** $V_{in} = 5\sin(\omega t)$ V, diode with $V_D = 0.7$ V, bias $V_B = 2$ V. Output clamped at $2.7$ V on the positive side. Negative side: diode off, output follows input down to $-5$ V.

**Clamper.** $V_{in} = 5\sin(\omega t)$ V, $C = 1\,\mu\text{F}$, $R = 100\,\text{k}\Omega$, diode $V_D = 0.7$ V. The capacitor charges to $V_p - V_D = 4.3$ V during the first positive peak. After that, the output is $V_{in} - 4.3$ V, so the negative peak is $-5 - 4.3 = -9.3$ V and the positive peak is $5 - 4.3 = 0.7$ V.

**Zener regulator.** $V_S = 12$ V, $V_Z = 5.1$ V, $R_S = 470\,\Omega$, $R_L = 1\,\text{k}\Omega$, $r_z = 10\,\Omega$.

- $I_L = V_Z/R_L = 5.1/1000 = 5.1\,\text{mA}$
- $I_{R_S} = (V_S - V_Z)/R_S = (12 - 5.1)/470 = 14.68\,\text{mA}$
- $I_Z = I_{R_S} - I_L = 14.68 - 5.1 = 9.58\,\text{mA}$
- Power in Zener: $P_Z = V_Z I_Z = 5.1 \cdot 9.58 = 48.9\,\text{mW}$
- Line regulation: $\Delta V_{out}/\Delta V_S \approx 10/(470 + 10) = 0.0208$ (2.08%)
- Load regulation: $\Delta V_{out} = -r_z \Delta I_L = -10 \cdot 10^{-3} = -10\,\text{mV/mA}$

### 4. Circuit

**Clipper (`clipper.cir`):**

```
* Positive clipper with bias
V1  in  0  SIN(0 5 1k)
V2  vb  0  DC 2
D1  out vb D1N4148
R1  in  out 1k
.model D1N4148 D(Is=2.682n N=1.836 Rs=0.5664)
.tran 1u 3m
.control
run
wrdata clipper.txt v(in) v(out)
.endc
.end
```

![Schematic — Lesson 7: Clippers, Clampers, Zener Regulators](../figures/positive-clipper-with-bias.png)

![Plot — Positive clipper with bias](../graphs/clipper.png)

**Clamper (`clamper.cir`):**

```
* Positive clamper
V1  in  0  SIN(0 5 1k)
C1  in  out 1u
D1  out 0  D1N4148
R1  out 0  100k
.model D1N4148 D(Is=2.682n N=1.836 Rs=0.5664)
.tran 1u 5m
.control
run
wrdata clamper.txt v(in) v(out)
.endc
.end
```

![Schematic — Lesson 7: Clippers, Clampers, Zener Regulators](../figures/positive-clamper.png)

![Plot — Positive clamper](../graphs/clamper.png)

**Zener regulator (`zener.cir`):**

```
* Zener regulator
V1  in  0  DC 12
R1  in  z  470
D1  z   0  D1N4733
R2  z   0  1k
.model D1N4733 D(Is=1e-14 N=1.5 Bv=5.1 Ibv=10m Rs=10)
.dc V1 10 15 0.1
.control
run
wrdata zener.txt v(z)
.endc
.end
```

![Schematic — Lesson 7: Clippers, Clampers, Zener Regulators](../figures/zener-regulator.png)

![Plot — Zener regulator](../graphs/zener.png)

### 5. Analysis commands

`ngspice -b clipper.cir`, `clamper.cir`, `zener.cir`. For the clipper and clamper, plot input and output over 3–5 ms. For the Zener, sweep $V_S$ from 10 to 15 V and plot $V_Z$ vs $V_S$ (line regulation).

### 6. Comparison table

| Quantity                    | Predicted | Simulated | Difference |
| --------------------------- | --------- | --------- | ---------- |
| Clipper positive clip level | 2.7 V     |           |            |
| Clamper negative peak       | -9.3 V    |           |            |
| Zener $I_Z$                 | 9.58 mA   |           |            |
| Zener line regulation       | 2.08%     |           |            |

### 7. Numericals to solve

**Problem 1.** Design a symmetric clipper that limits the output to $\pm 3$ V for a $\pm 10$ V sine input. Choose diode orientation and bias. Simulate.

**Problem 2.** Design a clamper that shifts a 5 V sine to have a positive peak at 0 V and a negative peak at $-10$ V. Simulate.

**Problem 3.** Zener regulator with $V_S = 15$ V, $V_Z = 9.1$ V, $R_L = 470\,\Omega$. Choose $R_S$ so that $I_Z = 10\,\text{mA}$ at nominal. Calculate power dissipation in the Zener. Simulate.

**Problem 4.** Zener regulator with $V_S$ varying from 10 to 15 V, $V_Z = 5.1$ V, $R_S = 220\,\Omega$, $R_L = 470\,\Omega$. Calculate $V_{out}$ at each extreme. Simulate and plot $V_{out}$ vs $V_S$.

**Problem 5.** For the Zener regulator in Problem 4, what is the minimum $R_L$ for which regulation is maintained? (Hint: $I_Z$ must stay above $I_{Z,min}$; assume $I_{Z,min} = 1\,\text{mA}$.) Simulate at the boundary.

---

## Lesson 8 — BJT as a Switch (Large-Signal)

**Razavi *Fundamentals* §4.5.** S&S §6.1.

### 1. Concept

Before the small-signal amplifier, the BJT is a switch. In cutoff, the transistor is off (no collector current). In saturation, it is fully on (minimum $V_{CE}$, maximum $I_C$). The switch is the basis for digital logic, power switching, and the output stage of every amplifier. This lesson establishes the large-signal behavior, which the small-signal model (Lesson 10) linearizes around.

### 2. Hand derivation

**Regions of operation (NPN):**

- **Cutoff:** $V_{BE} < 0.7\,\text{V}$ (approximately), $I_B = 0$, $I_C \approx 0$.
- **Active:** $V_{BE} \approx 0.7\,\text{V}$, $I_C = \beta I_B$, $V_{CE} > V_{CE,sat}$.
- **Saturation:** $V_{BE} \approx 0.7\,\text{V}$, $V_{CE} \approx V_{CE,sat} \approx 0.2\,\text{V}$ (small), $I_C < \beta I_B$.

**Switch analysis.** Given $V_{CC}$, $R_C$, $R_B$, $V_{in}$:

- Base current: $I_B = (V_{in} - V_{BE})/R_B$
- If $I_B > 0$: transistor is on (active or saturation)
- Check saturation: $I_{C,sat} = (V_{CC} - V_{CE,sat})/R_C$. If $\beta I_B > I_{C,sat}$, the transistor is in saturation.
- In saturation: $I_C = I_{C,sat}$, $V_{CE} = V_{CE,sat}$.

**Assumptions:** $V_{BE} = 0.7\,\text{V}$ (constant), $V_{CE,sat} = 0.2\,\text{V}$, $\beta$ constant.

### 3. Worked numerical example

$V_{CC} = 5\,\text{V}$, $R_C = 1\,\text{k}\Omega$, $R_B = 10\,\text{k}\Omega$, $V_{in} = 5\,\text{V}$, $\beta = 100$.

- $I_B = (5 - 0.7)/10^4 = 0.43\,\text{mA}$
- $\beta I_B = 43\,\text{mA}$
- $I_{C,sat} = (5 - 0.2)/1000 = 4.8\,\text{mA}$
- Since $\beta I_B \gg I_{C,sat}$: **saturation**
- $I_C = 4.8\,\text{mA}$, $V_{CE} = 0.2\,\text{V}$

The transistor is deeply saturated (10× overdrive). To bring it to the edge of saturation: $R_B$ such that $\beta I_B = I_{C,sat}$, i.e. $I_B = 48\,\mu\text{A}$, $R_B = (5 - 0.7)/48\,\mu\text{A} = 89.6\,\text{k}\Omega$.

### 4. Circuit

```
* BJT switch, 2N3904
V1  vin  0  PULSE(0 5 0 1u 1u 500u 1m)
V2  vcc  0  DC 5
RB  vin  b  10k
RC  vcc  c  1k
Q1  c    b  0  Q2N3904
.model Q2N3904 NPN(Is=6.734f Xti=3 Eg=1.11 Vaf=74.03 Bf=416.4 Ne=1.259 Ise=6.734f Ikf=66.78m Xtb=1.5 Br=.7371 Nc=2 Isc=0 Ikr=0 Rc=1 Cjc=3.638p Mjc=.3085 Vjc=.75 Fc=.5 Cje=4.493p Mje=.2593 Vje=.75 Tr=239.5n Tf=301.2p Itf=.4 Vtf=4 Xtf=2 Rb=10)
.tran 1u 2m
.control
run
wrdata bjt_switch.txt v(vin) v(c) i(V2)
.endc
.end
```

![Schematic — Lesson 8: BJT as a Switch (Large-Signal)](../figures/bjt-switch-2n3904.png)

![Plot — BJT switch (2N3904)](../graphs/bjt_switch.png)

### 5. Analysis commands

`ngspice -b bjt_switch.cir`. Plot $V_{in}$, $V_C$ (collector voltage), and $I_C$ (collector current, extracted from `i(V2)` with sign). Observe the switching: when $V_{in}$ goes high, $V_C$ drops to ~0.2 V; when low, $V_C$ rises to 5 V. Measure the rise/fall times (set by $R_C$ and the load capacitance, plus the BJT's own capacitances).

### 6. Comparison table

| Quantity                     | Predicted | Simulated | Difference |
| ---------------------------- | --------- | --------- | ---------- |
| $I_B$                        | 0.43 mA   |           |            |
| $I_C$ (sat)                  | 4.8 mA    |           |            |
| $V_{CE}$ (sat)               | 0.2 V     |           |            |
| $R_B$ for edge of saturation | 89.6 kΩ   |           |            |

### 7. Numericals to solve

**Problem 1.** $V_{CC} = 12\,\text{V}$, $R_C = 470\,\Omega$, $R_B = 4.7\,\text{k}\Omega$, $V_{in} = 3.3\,\text{V}$, $\beta = 150$. Is the transistor saturated? Calculate $I_B$, $I_C$, $V_{CE}$. Simulate.

**Problem 2.** For the circuit in Problem 1, find the $R_B$ that puts the transistor at the edge of saturation. Simulate at that $R_B$ and verify $V_{CE} \approx 0.2$ V.

**Problem 3.** Design a switch that drives a 100 mA load from a 3.3 V logic input, with $V_{CC} = 12$ V. Choose $R_B$ for 2× overdrive (i.e. $\beta I_B = 2 I_{C,load}$). Assume $\beta = 100$. Simulate.

**Problem 4.** A PNP switch (emitter to $V_{CC}$, collector to load, base to control). Derive the on/off conditions. Design for a 50 mA load from a 5 V supply. Simulate.

**Problem 5.** What is the power dissipated in the BJT in saturation (Problem 1)? In cutoff? In active (if it were biased at the midpoint)? Which is largest, and why does this matter for switching power supplies?

---

## Lesson 9 — BJT Bias: Fixed, Emitter-Stabilized, Divider

**Razavi *Fundamentals* §5.2.** S&S §6.3.

### 1. Concept

Biasing sets the DC operating point around which the small-signal amplifier works. Three topologies: fixed bias (simple, but β-dependent), emitter-stabilized (adds $R_E$ for negative feedback, much less β-dependent), and voltage-divider bias (the standard, β-independent if the divider current is large). The bias point determines $g_m$, $r_\pi$, $r_o$, and thus the gain, bandwidth, and swing. Getting the bias right is 80% of amplifier design.

### 2. Hand derivation

**Fixed bias.** $V_{CC}$ through $R_B$ to base, $R_C$ to collector.

- $I_B = (V_{CC} - V_{BE})/R_B$
- $I_C = \beta I_B$
- $V_{CE} = V_{CC} - I_C R_C$

β-dependent: a 2:1 β spread gives a 2:1 $I_C$ spread. Bad for production.

**Emitter-stabilized.** Add $R_E$ from emitter to ground.

- $I_B = (V_{CC} - V_{BE})/(R_B + (\beta + 1)R_E)$
- $I_C = \beta I_B$
- $V_{CE} = V_{CC} - I_C(R_C + R_E)$

The $(\beta + 1)R_E$ term in the denominator reduces the β-dependence. For $\beta R_E \gg R_B$, $I_C \approx (V_{CC} - V_{BE})/R_E$, independent of β.

**Voltage-divider bias.** $R_1$ from $V_{CC}$ to base, $R_2$ from base to ground, $R_E$ from emitter to ground.

Thevenin equivalent of the divider: $V_{BB} = V_{CC} R_2/(R_1 + R_2)$, $R_{BB} = R_1 \parallel R_2$.

- $I_B = (V_{BB} - V_{BE})/(R_{BB} + (\beta + 1)R_E)$
- $I_C = \beta I_B$
- $V_{CE} = V_{CC} - I_C(R_C + R_E)$

For $\beta R_E \gg R_{BB}$: $I_C \approx (V_{BB} - V_{BE})/R_E$, essentially β-independent. Rule of thumb: choose divider current $\ge 10 I_B$.

**Assumptions:** $V_{BE} = 0.7\,\text{V}$ (constant), $\beta$ constant, active region.

### 3. Worked numerical example

**Fixed bias.** $V_{CC} = 12\,\text{V}$, $R_B = 1\,\text{M}\Omega$, $R_C = 4.7\,\text{k}\Omega$, $\beta = 100$.

- $I_B = (12 - 0.7)/10^6 = 11.3\,\mu\text{A}$
- $I_C = 100 \cdot 11.3\,\mu\text{A} = 1.13\,\text{mA}$
- $V_{CE} = 12 - 1.13 \cdot 4.7 = 12 - 5.31 = 6.69\,\text{V}$ (active ✓)

If $\beta = 200$: $I_C = 2.26\,\text{mA}$, $V_{CE} = 12 - 10.6 = 1.4\,\text{V}$ (still active, but barely). If $\beta = 300$: $I_C = 3.39\,\text{mA}$, $V_{CE} = 12 - 15.9 = -3.9\,\text{V}$ — impossible, so the transistor is in saturation. Fixed bias fails for high β.

**Emitter-stabilized.** Same $V_{CC}$, $R_C = 4.7\,\text{k}\Omega$, $R_B = 1\,\text{M}\Omega$, $R_E = 470\,\Omega$, $\beta = 100$.

- $I_B = (12 - 0.7)/(10^6 + 101 \cdot 470) = 11.3/(10^6 + 47470) = 11.3/1.047 \times 10^6 = 10.8\,\mu\text{A}$
- $I_C = 1.08\,\text{mA}$
- $V_{CE} = 12 - 1.08(4.7 + 0.47) = 12 - 5.58 = 6.42\,\text{V}$

If $\beta = 200$: $I_B = 11.3/(10^6 + 201 \cdot 470) = 11.3/1.094 \times 10^6 = 10.3\,\mu\text{A}$, $I_C = 2.06\,\text{mA}$, $V_{CE} = 12 - 2.06 \cdot 5.17 = 1.35\,\text{V}$ (still active). Better than fixed bias, but still β-dependent because $R_B$ is large.

**Voltage-divider.** $V_{CC} = 12\,\text{V}$, $R_1 = 47\,\text{k}\Omega$, $R_2 = 10\,\text{k}\Omega$, $R_C = 4.7\,\text{k}\Omega$, $R_E = 1\,\text{k}\Omega$, $\beta = 100$.

- $V_{BB} = 12 \cdot 10/57 = 2.105\,\text{V}$
- $R_{BB} = 47 \parallel 10 = 8.246\,\text{k}\Omega$
- $I_B = (2.105 - 0.7)/(8246 + 101 \cdot 1000) = 1.405/109246 = 12.86\,\mu\text{A}$
- $I_C = 1.286\,\text{mA}$
- $V_{CE} = 12 - 1.286(4.7 + 1) = 12 - 7.33 = 4.67\,\text{V}$ (active ✓)

If $\beta = 200$: $I_B = 1.405/(8246 + 201000) = 1.405/209246 = 6.71\,\mu\text{A}$, $I_C = 1.342\,\text{mA}$, $V_{CE} = 12 - 1.342 \cdot 5.7 = 4.35\,\text{V}$. Only 4% change — excellent β-independence.

### 4. Circuit

**Voltage-divider (`bjt_bias.cir`):**

```
* BJT voltage-divider bias
V1  vcc  0  DC 12
R1  vcc  b  47k
R2  b    0  10k
RC  vcc  c  4.7k
RE  e    0  1k
Q1  c    b  e  Q2N3904
.model Q2N3904 NPN(Is=6.734f Xti=3 Eg=1.11 Vaf=74.03 Bf=416.4 Ne=1.259 Ise=6.734f Ikf=66.78m Xtb=1.5 Br=.7371 Nc=2 Isc=0 Ikr=0 Rc=1 Cjc=3.638p Mjc=.3085 Vjc=.75 Fc=.5 Cje=4.493p Mje=.2593 Vje=.75 Tr=239.5n Tf=301.2p Itf=.4 Vtf=4 Xtf=2 Rb=10)
.op
.control
run
print all
.endc
.end
```

![Schematic — Lesson 9: BJT Bias: Fixed, Emitter-Stabilized, Divider](../figures/bjt-voltage-divider-bias.png)

### 5. Analysis commands

`ngspice -b bjt_bias.cir`. The `.op` analysis prints the operating point: $I_C$, $V_{CE}$, $V_{BE}$, $g_m$, $r_\pi$, $r_o$. Compare to hand calculation. Then change the model card's `Bf` to 200 and 400, re-run, and observe the bias shift.

### 6. Comparison table

| Quantity | Predicted (β=100) | Simulated | Difference |
| -------- | ----------------- | --------- | ---------- |
| $I_C$    | 1.286 mA          |           |            |
| $V_{CE}$ | 4.67 V            |           |            |
| $V_{BE}$ | 0.7 V             |           |            |

### 7. Numericals to solve

**Problem 1.** Design a voltage-divider bias for $V_{CC} = 15\,\text{V}$, $I_C = 2\,\text{mA}$, $V_{CE} = 7.5\,\text{V}$, $\beta = 150$. Choose $R_1$, $R_2$, $R_C$, $R_E$. Simulate.

**Problem 2.** For the fixed bias circuit with $V_{CC} = 12\,\text{V}$, $R_C = 4.7\,\text{k}\Omega$, design $R_B$ for $I_C = 1\,\text{mA}$ at $\beta = 100$. Simulate at $\beta = 100, 200, 400$ and plot $I_C$ vs β. Explain why fixed bias is bad.

**Problem 3.** For the emitter-stabilized circuit, find the $R_B$ that gives the same β-independence as the voltage divider (i.e. $I_C$ varies by <5% for $\beta$ from 100 to 400). Simulate.

**Problem 4.** Voltage-divider bias with $V_{CC} = 12\,\text{V}$, $I_C = 1\,\text{mA}$, $V_{CE} = 6\,\text{V}$, $R_E = 1\,\text{k}\Omega$. Choose $R_1$ and $R_2$ using the rule divider current = $10 I_B$. Simulate and verify.

**Problem 5.** For Problem 4, what is the maximum $I_C$ variation if the divider current is reduced to $2 I_B$? (This is the trade-off: larger divider current means better β-independence but lower input impedance and more power.) Simulate.

---

## Lesson 10 — Small-Signal Model; CE Midband Gain

**Razavi *Fundamentals* §5.3.** S&S §7.1–7.2.

### 1. Concept

The small-signal model linearizes the BJT around its bias point. The three key parameters are $g_m$ (transconductance), $r_\pi$ (input resistance), and $r_o$ (output resistance from Early effect). The common-emitter (CE) amplifier uses these to achieve voltage gain. The midband gain is $A_v = -g_m (R_C \parallel R_L \parallel r_o)$ — the negative sign is inversion, the magnitude is the gain. The input and output impedances follow from the model. This is the most important lesson in the BJT track: every amplifier that follows builds on this model.

### 2. Hand derivation

**Small-signal parameters at bias point $I_C$:**

- $g_m = I_C/V_T$ (transconductance), $V_T = 25.85\,\text{mV}$ at room temp
- $r_\pi = \beta/g_m = V_T/I_B$
- $r_o = V_A/I_C$ (Early effect; $V_A$ from model card, typically 50–150 V)

**Hybrid-π model.** Between base and emitter: $r_\pi$. From collector to emitter: $g_m v_{be}$ (current source) in parallel with $r_o$. Base-emitter capacitance $C_\pi$, collector-base capacitance $C_\mu$ (these matter for frequency response, Lesson 13).

**CE amplifier (with $R_C$, no $R_E$, load $R_L$):**

- Input: $v_{in}$ to base, emitter grounded.
- Output: collector through $R_C$ to $V_{CC}$, load $R_L$ to ground (AC).
- Midband gain: $A_v = -g_m (R_C \parallel R_L \parallel r_o)$
- Input resistance: $R_{in} = R_B \parallel r_\pi$ (where $R_B$ is the bias network's Thevenin resistance)
- Output resistance: $R_{out} = R_C \parallel r_o$

**With emitter degeneration $R_E$ (bypassed or not):**

- If $R_E$ is fully bypassed by a large capacitor: same as above (midband).
- If $R_E$ is unbypassed: $A_v = -g_m R_C/(1 + g_m R_E) \approx -R_C/R_E$ (for large $g_m R_E$). Gain reduced, but linearity and bandwidth improved.

**Assumptions:** active region, small signal ($v_{be} \ll V_T$), midband (capacitors are open for coupling, short for bypass), $r_o$ large (often neglected in hand calc but included for accuracy).

### 3. Worked numerical example

Bias from Lesson 9's voltage divider: $I_C = 1.286\,\text{mA}$, $V_{CE} = 4.67\,\text{V}$, $\beta = 100$, $V_A = 74\,\text{V}$ (from 2N3904 model card).

- $g_m = 1.286/25.85 = 49.75\,\text{mA/V}$
- $r_\pi = 100/49.75 = 2.01\,\text{k}\Omega$
- $r_o = 74/1.286 = 57.5\,\text{k}\Omega$

With $R_C = 4.7\,\text{k}\Omega$, no load ($R_L = \infty$):

- $A_v = -49.75 \cdot (4.7 \parallel 57.5) = -49.75 \cdot 4.35 = -216$
- $R_{in} = R_B \parallel r_\pi = 8.246\,\text{k}\Omega \parallel 2.01\,\text{k}\Omega = 1.61\,\text{k}\Omega$
- $R_{out} = R_C \parallel r_o = 4.7 \parallel 57.5 = 4.35\,\text{k}\Omega$

With load $R_L = 10\,\text{k}\Omega$:

- $A_v = -49.75 \cdot (4.7 \parallel 10 \parallel 57.5) = -49.75 \cdot 3.10 = -154$
- Gain drops because the load steals current.

**Predicted summary:**

| Quantity           | Predicted  |
| ------------------ | ---------- |
| $g_m$              | 49.75 mA/V |
| $r_\pi$            | 2.01 kΩ    |
| $r_o$              | 57.5 kΩ    |
| $A_v$ (no load)    | -216       |
| $A_v$ (10 kΩ load) | -154       |
| $R_{in}$           | 1.61 kΩ    |
| $R_{out}$          | 4.35 kΩ    |

### 4. Circuit

**CE amplifier (`ce_amp.cir`):**

```
* CE amplifier, voltage-divider bias, no load
V1  vcc  0  DC 12
V2  vin  0  DC 0 AC 1
R1  vcc  b  47k
R2  b    0  10k
RC  vcc  c  4.7k
RE  e    0  1k
C1  vin  b  10u
C2  c    out 10u
RL  out  0  10k
Q1  c    b  e  Q2N3904
.model Q2N3904 NPN(Is=6.734f Xti=3 Eg=1.11 Vaf=74.03 Bf=416.4 Ne=1.259 Ise=6.734f Ikf=66.78m Xtb=1.5 Br=.7371 Nc=2 Isc=0 Ikr=0 Rc=1 Cjc=3.638p Mjc=.3085 Vjc=.75 Fc=.5 Cje=4.493p Mje=.2593 Vje=.75 Tr=239.5n Tf=301.2p Itf=.4 Vtf=4 Xtf=2 Rb=10)
.op
.ac dec 100 10 10Meg
.control
run
print all
setplot ac1
wrdata ce_ac.txt v(out) v(b)
.endc
.end
```

![Schematic — Lesson 10: Small-Signal Model; CE Midband Gain](../figures/ce-amplifier-voltage-divider-bias-no-load.png)

![Plot — CE amplifier, voltage-divider bias, no load](../graphs/ce_ac.png)

Note: the coupling capacitors $C_1$, $C_2$ are large (10 µF) so they are shorts in the midband (say 1 kHz to 100 kHz). The bypass capacitor on $R_E$ is omitted in this netlist — the emitter degeneration is unbypassed. If you want the fully-bypassed version, add a 100 µF capacitor from emitter to ground.

### 5. Analysis commands

`ngspice -b ce_amp.cir`. The `.op` prints the bias point (compare to Lesson 9's hand calc). The `.ac` gives the Bode plot: midband gain, lower corner (from coupling caps), upper corner (from $C_\pi$, $C_\mu$, Lesson 13). Measure the midband gain and compare to the hand calculation. Then remove $R_L$ and re-run to confirm $A_v = -216$.

### 6. Comparison table

| Quantity                | Predicted  | Simulated | Difference |
| ----------------------- | ---------- | --------- | ---------- |
| $I_C$                   | 1.286 mA   |           |            |
| $g_m$                   | 49.75 mA/V |           |            |
| $r_\pi$                 | 2.01 kΩ    |           |            |
| $A_v$ (with 10 kΩ load) | -154       |           |            |
| $A_v$ (no load)         | -216       |           |            |
| $R_{in}$                | 1.61 kΩ    |           |            |
| $R_{out}$               | 4.35 kΩ    |           |            |

### 7. Numericals to solve

**Problem 1.** Design a CE amplifier with $V_{CC} = 12\,\text{V}$, $I_C = 2\,\text{mA}$, $A_v = -100$ (no load). Choose $R_C$, $R_E$, $R_1$, $R_2$. Calculate $g_m$, $r_\pi$, $r_o$, $A_v$, $R_{in}$, $R_{out}$. Simulate.

**Problem 2.** For the CE in Problem 1, add a load $R_L = 10\,\text{k}\Omega$. Calculate the new gain. Simulate and verify.

**Problem 3.** For the CE in Problem 1, add an unbypassed $R_E = 100\,\Omega$ (in series with the existing $R_E$, but only the 100 Ω is unbypassed). Derive the gain with the unbypassed emitter resistance. Simulate and verify. (Hint: $A_v = -g_m R_C/(1 + g_m R_E)$, approximately $-R_C/R_E$ for large $g_m R_E$.)

**Problem 4.** The CE in Problem 1 with a 1 kHz sine input of amplitude 10 mV. Simulate the transient. What is the output amplitude? Is it still small-signal (i.e. does the gain match the .ac result)? Increase the input to 100 mV and re-simulate — does the gain drop (nonlinearity)?

**Problem 5.** For the CE with $I_C = 1\,\text{mA}$, $R_C = 4.7\,\text{k}\Omega$, no load: what is $A_v$ if $V_A = \infty$ (no Early effect)? What if $V_A = 50\,\text{V}$? What if $V_A = 100\,\text{V}$? How much does the Early effect matter for a 4.7 kΩ load? Simulate at each $V_A$ and compare.

---

## Lesson 11 (Phase 4 start) — MOSFET I–V: Output and Transfer Curves

**Razavi *Fundamentals* §6.2.** S&S §5.1.

### 1. Concept

The MOSFET is a voltage-controlled device: the gate-source voltage $V_{GS}$ controls the drain current $I_D$. In the saturation region (the analog operating region), $I_D = \frac{1}{2}\mu_n C_{ox} (W/L)(V_{GS} - V_{TH})^2 (1 + \lambda V_{DS})$. The transconductance $g_m = \mu_n C_{ox}(W/L)(V_{GS} - V_{TH}) = \sqrt{2\mu_n C_{ox}(W/L) I_D}$ is the key small-signal parameter. This lesson establishes the large-signal behavior; the small-signal model (Lesson 16) linearizes it.

### 2. Hand derivation

**Regions (N-channel enhancement MOSFET):**

- **Cutoff:** $V_{GS} < V_{TH}$, $I_D = 0$.
- **Triode (linear):** $V_{GS} > V_{TH}$, $V_{DS} < V_{GS} - V_{TH}$. $I_D = \mu_n C_{ox}(W/L)[(V_{GS} - V_{TH})V_{DS} - V_{DS}^2/2]$.
- **Saturation:** $V_{GS} > V_{TH}$, $V_{DS} \ge V_{GS} - V_{TH}$. $I_D = \frac{1}{2}\mu_n C_{ox}(W/L)(V_{GS} - V_{TH})^2 (1 + \lambda V_{DS})$.

**Transconductance (saturation):**

$g_m = \frac{\partial I_D}{\partial V_{GS}} = \mu_n C_{ox}(W/L)(V_{GS} - V_{TH}) = \sqrt{2\mu_n C_{ox}(W/L) I_D}$

Note the $\sqrt{I_D}$ dependence (vs. linear for BJT). This is the main difference between MOSFET and BJT small-signal behavior.

**Output resistance:** $r_o = 1/(\lambda I_D)$ (from channel-length modulation).

**Assumptions:** long-channel (Shichman–Hodges Level 1), strong inversion, constant mobility, no short-channel effects. This is the PCB-level model (2N7000, etc.).

### 3. Worked numerical example

2N7000: $V_{TH} = 2.1\,\text{V}$, $K = \mu_n C_{ox}(W/L) \approx 0.1\,\text{A/V}^2$ (rough, from datasheet), $\lambda = 0.01\,\text{V}^{-1}$ (rough).

Bias: $V_{GS} = 4\,\text{V}$, $V_{DS} = 5\,\text{V}$.

- $V_{GS} - V_{TH} = 4 - 2.1 = 1.9\,\text{V}$ > 0 ✓
- $V_{DS} = 5 > 1.9$ ✓ → saturation
- $I_D = 0.5 \cdot 0.1 \cdot (1.9)^2 (1 + 0.01 \cdot 5) = 0.05 \cdot 3.61 \cdot 1.05 = 0.1895\,\text{A} = 189.5\,\text{mA}$
- $g_m = 0.1 \cdot 1.9 = 0.19\,\text{S} = 190\,\text{mS}$
- $r_o = 1/(0.01 \cdot 0.1895) = 528\,\Omega$

Hmm, $r_o = 528\,\Omega$ is very low for a MOSFET (real $r_o$ for a discrete 2N7000 at 190 mA is more like 10–50 kΩ). The $\lambda$ value is too large. Let me use a more realistic $\lambda = 0.001\,\text{V}^{-1}$ (which gives $r_o = 5.28\,\text{k}\Omega$ — still low, but more typical for a small-signal discrete MOSFET at high current). Actually, for the 2N7000, the datasheet doesn't specify $\lambda$; typical SPICE models use $\lambda = 0.01$–$0.1$. Let me note this and say "use the datasheet's SPICE model, not these rough numbers." For the worked example, use the model card numbers.

Let's use a cleaner example: $I_D = 10\,\text{mA}$, $g_m = 20\,\text{mA/V}$ (typical for a 2N7000 at 10 mA), $r_o = 10\,\text{k}\Omega$ (typical). Then:

- $g_m = 20\,\text{mS}$, $r_o = 10\,\text{k}\Omega$
- Small-signal gain of a CS stage with $R_D = 4.7\,\text{k}\Omega$: $A_v = -g_m(R_D \parallel r_o) = -0.02 \cdot (4.7 \parallel 10) = -0.02 \cdot 3.20 = -0.064$ (this is terrible — the 2N7000 at 10 mA has low $g_m$). At $I_D = 100\,\text{mA}$, $g_m$ is higher (maybe 100 mS), but the device dissipates 0.5 W. For a useful CS amplifier, choose a higher-$g_m$ MOSFET (BSS138, or a dedicated RF MOSFET) or operate at higher current.

This is an important lesson: the 2N7000 is a switching MOSFET, not an amplifier MOSFET. For CS amplifier lessons, use a device with higher $g_m$, or accept low gain and add a second stage.

For the lesson, use the 2N7000 and show the low gain. The point is to learn the analysis, not to design a great amplifier.

### 4. Circuit

**MOSFET I–V (`mosfet_iv.cir`):**

```
* 2N7000 I-V curves
VDS  d  0  DC 0
VGS  g  0  DC 3
M1   d  g  0  0  M2N7000
.model M2N7000 NMOS(Vto=2.1 Kp=0.1 Lambda=0.01)
.dc VDS 0 10 0.1 VGS 2 6 1
.control
run
wrdata mosfet_iv.txt v(d) i(VDS)
.endc
.end
```

![Schematic — 2N7000 I-V curves](../figures/2n7000-i-v-curves.png)

![Plot — 2N7000 I–V curves](../graphs/mosfet_iv.png)

### 5. Analysis commands

`ngspice -b mosfet_iv.cir`. Plot $I_D$ vs $V_{DS}$ for $V_{GS} = 2, 3, 4, 5, 6$ V. Identify the triode-saturation boundary. Then plot $I_D$ vs $V_{GS}$ at $V_{DS} = 5\,\text{V}$ (transfer curve), extract $V_{TH}$, $K$, $\lambda$ from the curve, and compare to the model card.

### 6. Comparison table

| Quantity                        | Predicted | Simulated | Difference |
| ------------------------------- | --------- | --------- | ---------- |
| $V_{TH}$                        | 2.1 V     |           |            |
| $K$                             | 0.1 A/V²  |           |            |
| $I_D$ at $V_{GS}=4$, $V_{DS}=5$ | 189.5 mA  |           |            |
| $g_m$ at that bias              | 190 mS    |           |            |

### 7. Numericals to solve

**Problem 1.** From the transfer curve ($I_D$ vs $V_{GS}$ at $V_{DS} = 5\,\text{V}$), extract $V_{TH}$ and $K$. Plot $\sqrt{I_D}$ vs $V_{GS}$ — it should be a straight line in saturation; the slope gives $\sqrt{K/2}$, the intercept gives $V_{TH}$. Simulate and verify.

**Problem 2.** From the output curves ($I_D$ vs $V_{DS}$ at various $V_{GS}$), extract $\lambda$ from the slope in saturation. Simulate and verify.

**Problem 3.** At $I_D = 50\,\text{mA}$, $V_{GS} = 4\,\text{V}$, calculate $g_m$ and $r_o$. Design a CS stage with $R_D = 1\,\text{k}\Omega$ and calculate $A_v$. Simulate.

**Problem 4.** Compare the 2N7000 to a BJT (2N3904) at $I_C = I_D = 10\,\text{mA}$. Which has higher $g_m$? Why? (Hint: $g_m = I_C/V_T$ for BJT, $g_m = \sqrt{2KI_D}$ for MOSFET. At 10 mA, BJT $g_m = 0.39$ S, MOSFET $g_m = \sqrt{2 \cdot 0.1 \cdot 0.01} = 0.045$ S. The BJT has ~9× higher $g_m$.) Simulate both and compare.

**Problem 5.** Design a CS amplifier with the 2N7000 at $I_D = 50\,\text{mA}$, $V_{DD} = 12\,\text{V}$, $A_v = -2$. Choose $R_D$ and the bias point. Simulate and measure the gain.

---

## Lesson 12 — MOSFET Bias Circuits

**Razavi *Fundamentals* §7.2.** S&S §5.4.

### 1. Concept

MOSFET biasing is similar to BJT biasing: set the gate voltage (via a divider or a reference), set the source voltage (via $R_S$), set the drain voltage (via $R_D$). The key difference from the BJT is that the MOSFET's gate draws no DC current (in the ideal model), so the gate divider is not loaded by base current. The bias point determines $g_m$ and $r_o$, which determine the gain. This lesson covers the three standard MOSFET bias topologies: fixed $V_{GS}$ (simple, but device-dependent), source degeneration (negative feedback, more stable), and current-source bias (the standard for ICs, but also usable at PCB level).

### 2. Hand derivation

**Fixed $V_{GS}$ bias.** $V_{GS}$ set by a divider from $V_{DD}$, $R_D$ to drain, $R_S$ to ground.

- $V_G = V_{DD} R_2/(R_1 + R_2)$
- $V_S = I_D R_S$
- $V_{GS} = V_G - V_S$
- Solve $I_D = \frac{1}{2}K(V_{GS} - V_{TH})^2$ for $I_D$. This requires iteration or the quadratic formula:
$I_D = \frac{1}{2}K(V_G - I_D R_S - V_{TH})^2$
  Let $x = V_G - V_{TH}$. Then $I_D = \frac{1}{2}K(x - I_D R_S)^2$. Expand and solve the quadratic in $I_D$:
$\frac{1}{2}K R_S^2 I_D^2 - (K R_S x + 1) I_D + \frac{1}{2}K x^2 = 0$

**Source degeneration (with $R_S$).** Same as fixed $V_{GS}$, but the $R_S$ provides negative feedback: if $I_D$ increases, $V_S$ increases, $V_{GS}$ decreases, $I_D$ decreases. The quadratic above applies.

For large $K R_S$ (strong degeneration): $I_D \approx (V_G - V_{TH})/R_S$, independent of $K$.

**Current-source bias.** A current mirror (Lesson 19) sets $I_D$ directly. The gate voltage is whatever is needed. This is the standard for ICs and is also usable at PCB level with a discrete current source (e.g., an LM334 or a matched transistor pair).

**Assumptions:** saturation region, $I_D$ independent of $V_{DS}$ (λ = 0 for bias), $V_{TH}$ constant, $K$ constant.

### 3. Worked numerical example

$V_{DD} = 12\,\text{V}$, $R_1 = 1\,\text{M}\Omega$, $R_2 = 1\,\text{M}\Omega$, $R_D = 1\,\text{k}\Omega$, $R_S = 100\,\Omega$, 2N7000: $V_{TH} = 2.1\,\text{V}$, $K = 0.1\,\text{A/V}^2$.

- $V_G = 12 \cdot 1/(1 + 1) = 6\,\text{V}$
- $x = V_G - V_{TH} = 6 - 2.1 = 3.9\,\text{V}$
- Quadratic: $0.5 \cdot 0.1 \cdot (100)^2 I_D^2 - (0.1 \cdot 100 \cdot 3.9 + 1) I_D + 0.5 \cdot 0.1 \cdot 3.9^2 = 0$
- $500 I_D^2 - 40 I_D + 0.7605 = 0$
- $I_D = [40 \pm \sqrt{1600 - 4 \cdot 500 \cdot 0.7605}]/(2 \cdot 500) = [40 \pm \sqrt{1600 - 1521}]/1000 = [40 \pm \sqrt{79}]/1000 = [40 \pm 8.89]/1000$
- Two roots: $I_D = 48.9\,\text{mA}$ (larger) or $I_D = 31.1\,\text{mA}$ (smaller). The physical root is the smaller one (the larger one is in the triode region, not saturation — check: $V_{DS} = V_{DD} - I_D(R_D + R_S) = 12 - 48.9 \cdot 1.1 = -41.8$ V, negative → not physical). So $I_D = 31.1\,\text{mA}$.
- $V_S = 31.1 \cdot 0.1 = 3.11\,\text{V}$
- $V_{GS} = 6 - 3.11 = 2.89\,\text{V}$
- $V_{DS} = 12 - 31.1 \cdot 1.1 = 12 - 34.2 = -22.2\,\text{V}$ — negative! This means the MOSFET is not in saturation with these values; the drain voltage is too low. The design is bad.

Let me redo with smaller $I_D$: choose $R_S = 1\,\text{k}\Omega$, $R_D = 1\,\text{k}\Omega$, $V_G = 4\,\text{V}$ (divider $1\,\text{M}\Omega$ / $500\,\text{k}\Omega$).

- $x = 4 - 2.1 = 1.9\,\text{V}$
- Quadratic: $0.5 \cdot 0.1 \cdot 10^6 I_D^2 - (0.1 \cdot 1000 \cdot 1.9 + 1) I_D + 0.5 \cdot 0.1 \cdot 1.9^2 = 0$
- $50000 I_D^2 - 191 I_D + 0.1805 = 0$
- Discriminant: $191^2 - 4 \cdot 50000 \cdot 0.1805 = 36481 - 36100 = 381$
- $I_D = (191 \pm \sqrt{381})/100000 = (191 \pm 19.5)/100000$
- Smaller root: $I_D = 1.715\,\text{mA}$
- $V_S = 1.715\,\text{V}$, $V_{GS} = 4 - 1.715 = 2.285\,\text{V}$
- $V_{DS} = 12 - 1.715 \cdot 2 = 12 - 3.43 = 8.57\,\text{V}$ > $V_{GS} - V_{TH} = 0.185\,\text{V}$ ✓ saturation
- $g_m = \sqrt{2 \cdot 0.1 \cdot 0.001715} = \sqrt{0.000343} = 0.0185\,\text{S} = 18.5\,\text{mS}$
- $r_o = 1/(\lambda I_D)$, with $\lambda = 0.01$: $r_o = 1/(0.01 \cdot 0.001715) = 58.3\,\text{k}\Omega$

**Predicted summary:**

| Quantity | Predicted |
| -------- | --------- |
| $I_D$    | 1.715 mA  |
| $V_{GS}$ | 2.285 V   |
| $V_{DS}$ | 8.57 V    |
| $g_m$    | 18.5 mS   |
| $r_o$    | 58.3 kΩ   |

### 4. Circuit

**MOSFET bias (`mosfet_bias.cir`):**

```
* 2N7000 voltage-divider bias
VDD  vdd  0  DC 12
R1   vdd  g  1meg
R2   g    0  500k
RD   vdd  d  1k
RS   s    0  1k
M1   d    g  s  s  M2N7000
.model M2N7000 NMOS(Vto=2.1 Kp=0.1 Lambda=0.01)
.op
.control
run
print all
.endc
.end
```

![Schematic — Lesson 12: MOSFET Bias Circuits](../figures/2n7000-voltage-divider-bias.png)

### 5. Analysis commands

`ngspice -b mosfet_bias.cir`. The `.op` prints $I_D$, $V_{GS}$, $V_{DS}$, $g_m$, $r_o$. Compare to hand calculation. Then change the model's `Kp` from 0.1 to 0.05 and 0.2, re-run, and observe the bias shift.

### 6. Comparison table

| Quantity | Predicted | Simulated | Difference |
| -------- | --------- | --------- | ---------- |
| $I_D$    | 1.715 mA  |           |            |
| $V_{GS}$ | 2.285 V   |           |            |
| $V_{DS}$ | 8.57 V    |           |            |
| $g_m$    | 18.5 mS   |           |            |

### 7. Numericals to solve

**Problem 1.** Design a MOSFET bias for $V_{DD} = 15\,\text{V}$, $I_D = 2\,\text{mA}$, $V_{DS} = 7.5\,\text{V}$, 2N7000 ($V_{TH} = 2.1$, $K = 0.1$). Choose $R_1$, $R_2$, $R_D$, $R_S$. Simulate.

**Problem 2.** For the bias in Problem 1, what is $g_m$? What is $r_o$ (with $\lambda = 0.01$)? Simulate and compare.

**Problem 3.** For the bias in Problem 1, vary $K$ from 0.05 to 0.2 (a 4:1 spread, typical of discrete MOSFETs) and plot $I_D$ vs $K$. How much does $I_D$ vary? Is the bias β-independent (like the BJT voltage divider) or K-dependent? Why?

**Problem 4.** Design a current-source bias for $I_D = 1\,\text{mA}$ using a 2N7000 and a 2N3904 current mirror (the BJT sets the current, the MOSFET is the amplifier). Simulate.

**Problem 5.** Compare the 2N7000 to a hypothetical MOSFET with $K = 1\,\text{A/V}^2$ (a higher-$g_m$ device) at the same bias point. Which gives higher gain? Why? (This motivates the choice of device for amplifier vs. switch applications.)

---

## Lesson 13 — Common-Source Amplifier

**Razavi *Fundamentals* §7.3.** S&S §7.2.

### 1. Concept

The common-source (CS) amplifier is the MOSFET counterpart of the CE. The input is at the gate, the output at the drain, the source grounded (or degenerated). The midband gain is $A_v = -g_m(R_D \parallel R_L \parallel r_o)$ — same form as the CE, but with $g_m$ from the MOSFET. Because the MOSFET's $g_m$ is lower than the BJT's at the same current (for the 2N7000), the CS gain is lower than the CE gain. The lesson is to see the parallel structure and understand why the device choice matters.

### 2. Hand derivation

**CS with $R_D$, load $R_L$, no $R_S$:**

- $A_v = -g_m(R_D \parallel R_L \parallel r_o)$
- $R_{in} = R_G$ (the gate bias resistor; the gate itself draws no current, so $R_{in}$ is the bias network's resistance)
- $R_{out} = R_D \parallel r_o$

**CS with $R_S$ (unbypassed):**

- $A_v = -g_m R_D/(1 + g_m R_S)$ (approximately $-R_D/R_S$ for large $g_m R_S$)
- $R_{in} = R_G$
- $R_{out} = R_D \parallel r_o$ (unchanged)

**With $R_S$ bypassed (large capacitor):** midband gain is the same as without $R_S$ (the capacitor shorts $R_S$ at midband).

**Assumptions:** saturation, small signal, midband (coupling/bypass caps are shorts), $r_o$ included but often neglected in hand calc.

### 3. Worked numerical example

Bias from Lesson 12: $I_D = 1.715\,\text{mA}$, $g_m = 18.5\,\text{mS}$, $r_o = 58.3\,\text{k}\Omega$. $R_D = 1\,\text{k}\Omega$, no load.

- $A_v = -0.0185 \cdot (1 \parallel 58.3) = -0.0185 \cdot 0.983 = -0.0182$

That's a gain of 0.018 — useless. The 2N7000 at 1.7 mA has terrible $g_m$. This is the lesson: the 2N7000 is a switch, not an amplifier.

Let's use a higher-$g_m$ MOSFET: BSS138, $K \approx 0.5\,\text{A/V}^2$, $V_{TH} \approx 1.5\,\text{V}$. At $I_D = 10\,\text{mA}$: $g_m = \sqrt{2 \cdot 0.5 \cdot 0.01} = 0.1\,\text{S} = 100\,\text{mS}$. $r_o$ at $10\,\text{mA}$ with $\lambda = 0.02$: $r_o = 1/(0.02 \cdot 0.01) = 5\,\text{k}\Omega$.

- $A_v = -0.1 \cdot (1 \parallel 5) = -0.1 \cdot 0.833 = -0.083$

Still low. $R_D = 10\,\text{k}\Omega$: $A_v = -0.1 \cdot (10 \parallel 5) = -0.1 \cdot 3.33 = -0.333$. Better but still low.

$I_D = 50\,\text{mA}$: $g_m = \sqrt{2 \cdot 0.5 \cdot 0.05} = 0.224\,\text{S}$, $r_o = 1/(0.02 \cdot 0.05) = 1\,\text{k}\Omega$. $A_v = -0.224 \cdot (1 \parallel 1) = -0.112$.

The fundamental issue: discrete MOSFETs have low $g_m$ compared to BJTs. A CS amplifier with a discrete MOSFET typically achieves $A_v = -1$ to $-5$ per stage, while a CE with a BJT achieves $-100$ to $-200$. This is why discrete BJT amplifiers are common and discrete MOSFET amplifiers are rare (except for power or RF, where the MOSFET's other advantages matter).

For the lesson, use the BSS138 at $I_D = 10\,\text{mA}$ and $R_D = 10\,\text{k}\Omega$ to get $A_v \approx -0.33$. Then note that a real MOSFET amplifier (e.g., an RF LNA) uses a much higher-$g_m$ device, or a cascode, or a multi-stage design.

**Predicted:**

| Quantity  | Predicted (BSS138, 10 mA, 10 kΩ)        |
| --------- | --------------------------------------- |
| $g_m$     | 100 mS                                  |
| $r_o$     | 5 kΩ                                    |
| $A_v$     | -0.333                                  |
| $R_{in}$  | $R_G$ (bias network, ~1 MΩ)             |
| $R_{out}$ | $10 \parallel 5 = 3.33\,\text{k}\Omega$ |

### 4. Circuit

```
* CS amplifier, BSS138
VDD  vdd  0  DC 12
VIN  vin  0  DC 0 AC 1
R1   vdd  g  1meg
R2   g    0  500k
RD   vdd  d  10k
RS   s    0  100
C1   vin  g  10u
C2   d    out 10u
RL   out  0  1meg
M1   d    g  s  s  MBSS138
.model MBSS138 NMOS(Vto=1.5 Kp=0.5 Lambda=0.02)
.op
.ac dec 100 10 10Meg
.control
run
print all
setplot ac1
wrdata cs_ac.txt v(out) v(g)
.endc
.end
```

![Schematic — Lesson 13: Common-Source Amplifier](../figures/cs-amplifier-bss138.png)

![Plot — CS amplifier (BSS138)](../graphs/cs_ac.png)

### 5. Analysis commands

`ngspice -b cs_amp.cir`. The `.op` gives the bias point and $g_m$. The `.ac` gives the Bode plot. Measure the midband gain; compare to the hand calc. Then increase $R_D$ to $100\,\text{k}\Omega$ (and adjust the bias to keep $V_D$ reasonable) and re-measure. The gain increases but $r_o$ limits it.

### 6. Comparison table

| Quantity  | Predicted | Simulated | Difference |
| --------- | --------- | --------- | ---------- |
| $g_m$     | 100 mS    |           |            |
| $A_v$     | -0.333    |           |            |
| $R_{out}$ | 3.33 kΩ   |           |            |

### 7. Numericals to solve

**Problem 1.** Design a CS amplifier with the BSS138 at $I_D = 20\,\text{mA}$, $V_{DD} = 12\,\text{V}$, $A_v = -1$. Choose $R_D$ and the bias. Simulate.

**Problem 2.** Compare the CS gain to the CE gain (Lesson 10) at the same $I_D = 10\,\text{mA}$ and $R_D = 10\,\text{k}\Omega$. Which is higher, and why? Simulate both.

**Problem 3.** Add a source degeneration resistor $R_S = 100\,\Omega$ (unbypassed) to the CS. Derive the new gain. Simulate and verify.

**Problem 4.** Design a two-stage CS amplifier (two BSS138s, cascaded via a coupling capacitor) with total gain $A_v = -10$. Choose $R_D$ for each stage. Simulate.

**Problem 5.** Why do discrete MOSFET amplifiers have lower gain than discrete BJT amplifiers at the same current? (Hint: compare $g_m$ expressions. $g_m = I_C/V_T$ for BJT, $g_m = \sqrt{2 K I_D}$ for MOSFET. The MOSFET's $g_m$ grows as $\sqrt{I_D}$, the BJT's as $I_D$. At low current, the BJT wins. At high current, the MOSFET catches up, but the device dissipates more power.) Simulate at $I = 1, 10, 100\,\text{mA}$ for both devices and compare $g_m$.

---

## Lesson 14 (Phase 4 continuation) — Source Degeneration and Body Effect

**Razavi *Fundamentals* §7.4.** S&S §7.3.

### 1. Concept

Source degeneration (an unbypassed $R_S$) trades gain for linearity and bandwidth, exactly as emitter degeneration does for the BJT. The body effect (the dependence of $V_{TH}$ on $V_{SB}$) adds a second transconductance $g_{mb}$, which further degenerates the gain. This lesson covers both effects and shows how the small-signal model changes.

### 2. Hand derivation

**Source degeneration.** $R_S$ between source and ground, unbypassed.

- $A_v = -g_m R_D/(1 + g_m R_S + g_{mb} R_S)$ (with body effect) or $-g_m R_D/(1 + g_m R_S)$ (without).
- For large $g_m R_S$: $A_v \approx -R_D/R_S$.
- $R_{out} = R_D \parallel [r_o(1 + g_m R_S)]$ (the output resistance is boosted by degeneration).

**Body effect.** The threshold voltage depends on $V_{SB}$:

$V_{TH} = V_{TH0} + \gamma(\sqrt{2\phi_F + V_{SB}} - \sqrt{2\phi_F})$

where $\gamma$ is the body-effect coefficient (typically 0.3–0.7 $\text{V}^{1/2}$), $2\phi_F$ is the surface potential (typically 0.6–0.7 V).

The body transconductance: $g_{mb} = \frac{\gamma g_m}{2\sqrt{2\phi_F + V_{SB}}}$. Typically $g_{mb} = (0.1\text{–}0.2) g_m$, so the body effect adds 10–20% to the degeneration.

**Assumptions:** saturation, small signal, body tied to ground (or to a negative supply).

### 3. Worked numerical example

BSS138 at $I_D = 10\,\text{mA}$, $g_m = 100\,\text{mS}$, $r_o = 5\,\text{k}\Omega$. $R_D = 10\,\text{k}\Omega$, $R_S = 100\,\Omega$, $\gamma = 0.5\,\text{V}^{1/2}$, $2\phi_F = 0.7\,\text{V}$, $V_{SB} = 0$ (body tied to source).

- $g_{mb} = 0.5 \cdot 0.1/(2\sqrt{0.7}) = 0.05/1.673 = 0.0299\,\text{S} = 29.9\,\text{mS}$
- Without body effect: $A_v = -0.1 \cdot 10/(1 + 0.1 \cdot 0.1) = -1/(1.01) = -0.990$
- With body effect: $A_v = -0.1 \cdot 10/(1 + 0.1 \cdot 0.1 + 0.0299 \cdot 0.1) = -1/(1 + 0.01 + 0.003) = -1/1.013 = -0.987$
- $R_{out}$ without degeneration: $10 \parallel 5 = 3.33\,\text{k}\Omega$
- $R_{out}$ with degeneration: $10 \parallel [5(1 + 0.1 \cdot 0.1)] = 10 \parallel [5 \cdot 1.01] = 10 \parallel 5.05 = 3.36\,\text{k}\Omega$

With $R_S = 1\,\text{k}\Omega$:

- Without body: $A_v = -0.1 \cdot 10/(1 + 0.1 \cdot 1000) = -1/101 = -0.0099$
- With body: $A_v = -1/(1 + 100 + 29.9) = -1/130.9 = -0.0076$

The body effect matters more at large $R_S$ (because $g_{mb} R_S$ is comparable to $g_m R_S$).

### 4. Circuit

Modify the Lesson 13 netlist: add $R_S = 100\,\Omega$ (and later $1\,\text{k}\Omega$), remove the bypass capacitor. Keep the body tied to ground (the body effect is active because $V_{SB} = V_S - 0 = V_S$, not zero). Run `.op` and `.ac`.

### 5. Analysis commands

`ngspice -b cs_degen.cir`. Compare the gain with and without $R_S$. Compare with and without body effect (tie body to source to eliminate it, but this requires a 4-terminal model; for simplicity, just note the difference in the model card's `Gamma`).

### 6. Comparison table

| Quantity               | Predicted (with $R_S=100$) | Simulated | Difference |
| ---------------------- | -------------------------- | --------- | ---------- |
| $A_v$ (no body)        | -0.990                     |           |            |
| $A_v$ (with body)      | -0.987                     |           |            |
| $R_{out}$ (with degen) | 3.36 kΩ                    |           |            |

### 7. Numericals to solve

**Problem 1.** For the BSS138 at $I_D = 10\,\text{mA}$, calculate $A_v$ with $R_S = 100, 500, 1000, 5000\,\Omega$. Plot $A_v$ vs $R_S$. At what $R_S$ does $A_v$ become approximately $-R_D/R_S$?

**Problem 2.** Calculate $g_{mb}$ for $V_{SB} = 0, 1, 2, 5\,\text{V}$ at $I_D = 10\,\text{mA}$, $\gamma = 0.5$, $2\phi_F = 0.7$. Plot $g_{mb}$ vs $V_{SB}$.

**Problem 3.** Design a CS with source degeneration for $A_v = -2$ using the BSS138 at $10\,\text{mA}$, $R_D = 10\,\text{k}\Omega$. Choose $R_S$. Simulate and verify.

**Problem 4.** Show that $R_{out}$ is boosted by degeneration. Calculate $R_{out}$ for $R_S = 0, 100, 1000\,\Omega$ at $I_D = 10\,\text{mA}$, $g_m = 100\,\text{mS}$, $r_o = 5\,\text{k}\Omega$. Simulate by injecting a test current at the drain and measuring the voltage.

**Problem 5.** For the CS with $R_S = 1\,\text{k}\Omega$, what is the gain if the body effect is ignored ($\gamma = 0$)? What if it is included ($\gamma = 0.5$)? How much error does ignoring the body effect introduce?

---

## Lesson 15 (Phase 4 continuation) — Common-Drain and Common-Gate

**Razavi *Fundamentals* §7.5.** S&S §7.4–7.5.

### 1. Concept

The common-drain (CD, source follower) is a voltage buffer: gain ≈ 1, high input impedance, low output impedance. The common-gate (CG) is a current buffer: low input impedance, high output impedance, good high-frequency behavior. Together with the CS, they are the three basic MOSFET amplifier configurations, just as CE, CC, and CB are for the BJT.

### 2. Hand derivation

**Common-drain (source follower).** Input at gate, output at source, drain at $V_{DD}$.

- $A_v = g_m R_S/(1 + g_m R_S + g_{mb} R_S) \approx 1$ (for large $g_m R_S$)
- $R_{in} = R_G$ (bias network)
- $R_{out} = 1/(g_m + g_{mb}) \parallel R_S \approx 1/g_m$ (for large $R_S$)

**Common-gate.** Input at source, output at drain, gate at AC ground.

- $A_v = (g_m + g_{mb}) R_D$ (non-inverting; the CG does not invert)
- $R_{in} = 1/(g_m + g_{mb}) \approx 1/g_m$ (low)
- $R_{out} = R_D \parallel [r_o(1 + (g_m + g_{mb})R_S)]$ (large)

**Assumptions:** saturation, small signal, midband.

### 3. Worked numerical example

BSS138 at $I_D = 10\,\text{mA}$, $g_m = 100\,\text{mS}$, $g_{mb} = 30\,\text{mS}$, $r_o = 5\,\text{k}\Omega$.

**CD with $R_S = 1\,\text{k}\Omega$:**

- $A_v = 0.1 \cdot 1000/(1 + 0.1 \cdot 1000 + 0.03 \cdot 1000) = 100/(1 + 100 + 30) = 100/131 = 0.763$
- $R_{out} = 1/(0.1 + 0.03) \parallel 1000 = 7.69 \parallel 1000 = 7.63\,\Omega$

**CG with $R_D = 10\,\text{k}\Omega$:**

- $A_v = (0.1 + 0.03) \cdot 10 = 1.3$
- $R_{in} = 1/(0.1 + 0.03) = 7.69\,\Omega$
- $R_{out} = 10 \parallel [5(1 + 0.13 \cdot 0)] = 10 \parallel 5 = 3.33\,\text{k}\Omega$ (for $R_S = 0$; with $R_S = 1\,\text{k}\Omega$: $R_{out} = 10 \parallel [5(1 + 0.13 \cdot 1000)] = 10 \parallel 655 = 9.85\,\text{k}\Omega$)

### 4. Circuit

**CD (`cd_amp.cir`):**

```
* Common-drain (source follower)
VDD  vdd  0  DC 12
VIN  vin  0  DC 0 AC 1
R1   vdd  g  1meg
R2   g    0  1meg
RS   s    0  1k
C1   vin  g  10u
C2   s    out 10u
RL   out  0  1meg
M1   vdd  g  s  s  MBSS138
.model MBSS138 NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.op
.ac dec 100 10 10Meg
.control
run
print all
setplot ac1
wrdata cd_ac.txt v(out) v(g)
.endc
.end
```

![Schematic — Common-drain (source follower)](../figures/common-drain-source-follower.png)

![Plot — Common-drain source follower](../graphs/cd_ac.png)

**CG (`cg_amp.cir`):** input at source (via coupling cap), gate at AC ground (large bypass cap), output at drain.

### 5. Analysis commands

`ngspice -b cd_amp.cir`, `cg_amp.cir`. For the CD, measure $A_v \approx 1$ and $R_{out}$ (by injecting a test current at the output). For the CG, measure $A_v > 1$, $R_{in}$ (by injecting a test voltage at the input), and $R_{out}$.

### 6. Comparison table

| Quantity  | Predicted (CD) | Simulated | Predicted (CG) | Simulated |
| --------- | -------------- | --------- | -------------- | --------- |
| $A_v$     | 0.763          |           | 1.3            |           |
| $R_{in}$  | high           |           | 7.69 Ω         |           |
| $R_{out}$ | 7.63 Ω         |           | 3.33 kΩ        |           |

### 7. Numericals to solve

**Problem 1.** Design a CD buffer with $R_S = 10\,\text{k}\Omega$ and the BSS138 at $10\,\text{mA}$. Calculate $A_v$ and $R_{out}$. Simulate.

**Problem 2.** Design a CG amplifier with $R_D = 10\,\text{k}\Omega$ and the BSS138 at $10\,\text{mA}$. Calculate $A_v$, $R_{in}$, $R_{out}$. Simulate.

**Problem 3.** Cascade a CS (Lesson 13) into a CD (this lesson) to make a two-stage amplifier with high gain and low output impedance. Calculate the overall gain and output impedance. Simulate.

**Problem 4.** Compare the input impedance of a CE (Lesson 10) and a CG (this lesson) at the same bias current. Which is lower, and why? What applications need low input impedance?

**Problem 5.** A CG amplifier with $R_S = 50\,\Omega$ (a source resistance) and $R_D = 1\,\text{k}\Omega$. Calculate the gain from the source voltage (not the source current) to the output. (Hint: the input is a voltage divider between $R_S$ and $R_{in} = 1/g_m$.) Simulate and verify.

---

## Lesson 16 (Phase 5 start) — Current Mirrors

**Razavi *Fundamentals* §9.1–§9.2.** S&S §8.1–8.2.

### 1. Concept

A current mirror copies a reference current from one branch to another. The simple mirror uses two matched transistors: the reference current flows through the diode-connected transistor, setting $V_{BE}$ (or $V_{GS}$), which is applied to the second transistor, which carries the same current (if matched). Current mirrors are the bias elements and active loads of every op-amp and diff pair. The simple mirror has finite output resistance and a systematic gain error; the Wilson and cascode mirrors improve both.

### 2. Hand derivation

**Simple BJT mirror.** $I_{REF}$ flows through diode-connected Q1 (base and collector tied). Q2's base is tied to Q1's base, emitter to ground. If Q1 and Q2 are matched and at the same temperature:

$I_{OUT} = I_{REF} \cdot \frac{1}{1 + 2/\beta}$

The $2/\beta$ term is the systematic error: the two base currents (Q1's and Q2's) come from $I_{REF}$, so $I_{OUT} = I_{REF} - 2I_B = I_{REF}(1 - 2/\beta)$ (approximately). For $\beta = 100$, error is 2%.

**Output resistance:** $r_o = V_A/I_{OUT}$.

**Simple MOSFET mirror.** Same topology. $I_{OUT} = I_{REF} \cdot (W_2/L_2)/(W_1/L_1)$ (the ratio of aspect ratios). For matched devices, $I_{OUT} = I_{REF}$. No systematic error from gate current (the gate draws no DC current). The error comes from channel-length modulation ($\lambda$): if $V_{DS1} \ne V_{DS2}$, the currents differ.

**Output resistance:** $r_o = 1/(\lambda I_{OUT})$.

**Wilson mirror (BJT).** Three transistors: Q1 diode-connected, Q2 in the middle, Q3 on top. The negative feedback through Q3 boosts the output resistance by a factor of $\beta$:

$R_{out} \approx \beta r_o/2$

**Cascode mirror.** Two transistors stacked. The output resistance is boosted by $(g_m r_o)$:

$R_{out} \approx g_m r_o^2 = (V_A/V_T) \cdot r_o$

**Assumptions:** matched devices, same temperature, active/saturation region, $\beta$ or $\lambda$ constant.

### 3. Worked numerical example

**BJT simple mirror.** $I_{REF} = 1\,\text{mA}$, $\beta = 100$, $V_A = 74\,\text{V}$ (2N3904).

- $I_{OUT} = 1 \cdot (1 - 2/100) = 0.98\,\text{mA}$
- Systematic error: $1 - 0.98 = 0.02\,\text{mA}$ (2%)
- $r_o = 74/0.98 = 75.5\,\text{k}\Omega$

**MOSFET simple mirror.** $I_{REF} = 1\,\text{mA}$, matched 2N7000s, $\lambda = 0.01$.

- $I_{OUT} = 1\,\text{mA}$ (matched, same $V_{DS}$)
- If $V_{DS2} = 5\,\text{V}$ and $V_{DS1} = 1\,\text{V}$: $I_{OUT} = 1 \cdot (1 + 0.01 \cdot 4) = 1.04\,\text{mA}$ (4% error from $\lambda$)
- $r_o = 1/(0.01 \cdot 1) = 100\,\text{k}\Omega$

**Cascode mirror.** Same as simple, but with a cascode transistor on top. $R_{out}$ boosted by $g_m r_o$.

### 4. Circuit

```
* Simple BJT current mirror
VCC  vcc  0  DC 12
IREF vcc  ref  1m
Q1   ref  ref  0  Q2N3904
Q2   out  ref  0  Q2N3904
VOUT out  0  DC 5
.model Q2N3904 NPN(Is=6.734f Xti=3 Eg=1.11 Vaf=74.03 Bf=416.4 Ne=1.259 Ise=6.734f Ikf=66.78m Xtb=1.5 Br=.7371 Nc=2 Isc=0 Ikr=0 Rc=1 Cjc=3.638p Mjc=.3085 Vjc=.75 Fc=.5 Cje=4.493p Mje=.2593 Vje=.75 Tr=239.5n Tf=301.2p Itf=.4 Vtf=4 Xtf=2 Rb=10)
.control
op
print all
dc VOUT 0 10 0.1
setplot dc1
wrdata mirror_dc.txt i(VOUT) v(out)
.endc
.end
```

![Schematic — Simple BJT current mirror](../figures/simple-bjt-current-mirror.png)

![Plot — Simple BJT current mirror (DC sweep)](../graphs/mirror_dc.png)

#### Wilson Mirror (BJT)

The Wilson mirror adds a third transistor that feeds the output back through negative feedback, boosting output resistance by approximately $\beta$.

```ngspice
* Wilson Current Mirror
* Three-transistor BJT Wilson mirror with boosted output resistance
V1 n1 0 DC 15
RPgm n1 n2 15k
RLoad n1 n3 5k
QPgm n2 n4 0 Q2N3904
QLoad n4 n4 0 Q2N3904
QCheck n3 n2 n4 Q2N3904

.model Q2N3904 NPN(Is=6.734f Xti=3 Eg=1.11 Vaf=74.03 Bf=416.4 Ne=1.259 Ise=6.734f Ikf=66.78m Xtb=1.5 Br=.7371 Nc=2 Isc=0 Ikr=0 Rc=1 Cjc=3.638p Mjc=.3085 Vjc=.75 Fc=.5 Cje=4.493p Mje=.2593 Vje=.75 Tr=239.5n Tf=301.2p Itf=.4 Vtf=4 Xtf=2 Rb=10)

.control
op
print all
dc V1 10 15 0.1
setplot dc1
wrdata wilson_dc.txt i(V1) v(n3) v(n2) v(n4)
.endc
.end
```

![Schematic — Lesson 16: Wilson current mirror](../figures/lesson16-wilson-mirror.png)

![Plot — Wilson current mirror](../graphs/wilson_dc.png)

**Note:** The Wilson mirror uses Q3 (QCheck) to feed the output collector voltage back to Q1's base through Q1's collector, creating negative feedback that raises output resistance by roughly $\beta$ compared to the simple mirror.

#### Cascode Mirror (BJT)

The cascode mirror stacks a cascode transistor on top of the output transistor, holding its collector voltage nearly constant and boosting output resistance by approximately $g_m r_o$.

```ngspice
* Cascode Current Mirror
* Simple cascode BJT mirror with boosted output resistance
V1 n1 0 DC 15
VBIAS n4 0 DC 3.0
RPgm n1 n2 15k
Q1 n2 n2 0 Q2N3904
Q2 mid n2 0 Q2N3904
Q3 n3 n4 mid Q2N3904
RLOAD n1 n3 5k

.model Q2N3904 NPN(Is=6.734f Xti=3 Eg=1.11 Vaf=74.03 Bf=416.4 Ne=1.259 Ise=6.734f Ikf=66.78m Xtb=1.5 Br=.7371 Nc=2 Isc=0 Ikr=0 Rc=1 Cjc=3.638p Mjc=.3085 Vjc=.75 Fc=.5 Cje=4.493p Mje=.2593 Vje=.75 Tr=239.5n Tf=301.2p Itf=.4 Vtf=4 Xtf=2 Rb=10)

.control
op
print all
dc V1 10 15 0.1
setplot dc1
wrdata cascode_dc.txt i(V1) v(n3) v(mid) v(n2) v(n4)
.endc
.end
```

![Schematic — Lesson 16: Cascode current mirror](../figures/lesson16-cascode-mirror.png)

![Plot — Cascode current mirror](../graphs/cascode_dc.png)

**Note:** Q3 is the cascode transistor. Its base is held at a fixed bias (3 V), so Q2's collector sits at a nearly constant voltage. This minimizes Early effect on Q2 and raises output resistance by roughly $g_m r_o$.

### 5. Analysis commands

`ngspice -b mirror.cir` (simple mirror), `ngspice -b wilson_mirror.cir` (Wilson), `ngspice -b cascode_mirror.cir` (cascode). The `.op` gives $I_{OUT}$ at the output node. The `.dc` sweeps the supply and gives the output characteristic: $I_{OUT}$ vs $V_{OUT}$, with the slope giving $r_o$. Compare to hand calc.

### 6. Comparison table

| Quantity               | Predicted | Simulated | Difference |
| ---------------------- | --------- | --------- | ---------- |
| $I_{OUT}$ (simple BJT) | 0.98 mA   |           |            |
| $r_o$ (simple BJT)     | 75.5 kΩ   |           |            |
| $I_{OUT}$ (simple MOS) | 1.0 mA    |           |            |
| $r_o$ (simple MOS)     | 100 kΩ    |           |            |
| $I_{OUT}$ (Wilson BJT) | ~1.0 mA   |           |            |
| $r_o$ (Wilson BJT)     | $\approx \beta \cdot r_o$ | | |
| $I_{OUT}$ (cascode BJT)| ~1.0 mA   |           |            |
| $r_o$ (cascode BJT)    | $\approx g_m \cdot r_o^2$ | | |

### 7. Numericals to solve

**Problem 1.** Design a simple BJT mirror for $I_{REF} = 2\,\text{mA}$, $\beta = 150$, $V_A = 100\,\text{V}$. Calculate $I_{OUT}$, systematic error, $r_o$. Simulate.

**Problem 2.** Design a simple MOSFET mirror for $I_{REF} = 1\,\text{mA}$, $\lambda = 0.02$. Calculate $I_{OUT}$ at $V_{DS2} = 3$ V, with $V_{DS1} = 1$ V. Simulate.

**Problem 3.** Design a Wilson mirror for $I_{REF} = 1\,\text{mA}$, $\beta = 100$, $V_A = 74\,\text{V}$. Calculate $I_{OUT}$ and $R_{out}$. Simulate.

**Problem 4.** Design a cascode mirror for $I_{REF} = 1\,\text{mA}$, $g_m = 40\,\text{mS}$, $r_o = 75\,\text{k}\Omega$. Calculate $R_{out}$. Simulate.

**Problem 5.** Compare the output resistance of the simple, Wilson, and cascode mirrors at $I_{REF} = 1\,\text{mA}$. Which is highest? Which is easiest to build? What is the trade-off?

---

## Lesson 17 (Phase 5 continuation) — Active Load

**Razavi *Fundamentals* §9.4.** S&S §8.4.

### 1. Concept

A resistor load limits the gain because the resistor's value is constrained by the bias point and the supply voltage. An active load (a current source) has high output resistance and does not drop DC voltage (within its compliance range), so it allows much higher gain and larger swing. The active-loaded CS/CE is the standard gain stage of every op-amp.

### 2. Hand derivation

**Active-loaded CS.** Replace $R_D$ with a current source (a PMOS current mirror, or an ideal current source). The bias current $I_D$ flows through both the NMOS (amplifier) and the PMOS (load). The small-signal output resistance is $r_{o,n} \parallel r_{o,p}$.

- $A_v = -g_{m,n} (r_{o,n} \parallel r_{o,p})$
- $R_{out} = r_{o,n} \parallel r_{o,p}$

For $r_{o,n} = r_{o,p} = r_o$: $A_v = -g_m r_o/2$. This is half the intrinsic gain $g_m r_o$ (because the two $r_o$'s are in parallel), but it's much higher than a resistor-loaded stage with $R_D \ll r_o$.

**Active-loaded CE.** Same idea with BJTs. $A_v = -g_m (r_{o,n} \parallel r_{o,p})$.

**Assumptions:** both transistors in saturation/active, small signal, $r_o$ from the model card.

### 3. Worked numerical example

BSS138 at $I_D = 10\,\text{mA}$, $g_m = 100\,\text{mS}$, $r_{o,n} = 5\,\text{k}\Omega$. PMOS load (e.g., BSS84) at the same current, $r_{o,p} = 5\,\text{k}\Omega$.

- $A_v = -0.1 \cdot (5 \parallel 5) = -0.1 \cdot 2.5 = -0.25$

Hmm, still low for the discrete BSS138. Use a higher-$g_m$ device (e.g., a dedicated RF MOSFET with $g_m = 500\,\text{mS}$ at $I_D = 10\,\text{mA}$) or higher current:

At $I_D = 100\,\text{mA}$, $g_m = \sqrt{2 \cdot 0.5 \cdot 0.1} = 0.316\,\text{S}$, $r_o = 1/(0.02 \cdot 0.1) = 500\,\Omega$. $A_v = -0.316 \cdot (500 \parallel 500) = -0.316 \cdot 250 = -79$. Now we have gain.

The lesson: active loads give high gain, but the gain is still $g_m r_o/2$, which is limited by the device's $g_m r_o$ product. For the 2N7000/BSS138, this is low (~10); for a dedicated RF MOSFET or a BJT, it's ~100–1000.

**Predicted:**

| Quantity     | Predicted (BSS138 at 100 mA) |
| ------------ | ---------------------------- |
| $g_m$        | 316 mS                       |
| $r_o$ (each) | 500 Ω                        |
| $A_v$        | -79                          |

### 4. Circuit

```
* Active-loaded CS (use a PMOS as the current source)
VDD  vdd  0  DC 12
VIN  vin  0  DC 2 AC 1
VBIAS vb  0  DC 3  ; PMOS gate bias for ~100 mA
M1   d    vin 0 0  MBSS138
M2   d    vb  vdd vdd  MBSS84
.model MBSS138 NMOS(Vto=1.5 Kp=0.5 Lambda=0.02)
.model MBSS84 PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02)
.op
.ac dec 100 10 10Meg
.control
run
print all
setplot ac1
wrdata aload_ac.txt v(d) v(vin)
.endc
.end
```

![Schematic — Active-loaded CS (use a PMOS as the current source)](../figures/active-loaded-cs-use-a-pmos-as-the-current-source.png)

![Plot — Active-loaded CS with PMOS current source](../graphs/aload_ac.png)

### 5. Analysis commands

`ngspice -b active_load.cir`. The `.op` gives the bias point. The `.ac` gives the gain. Compare to a resistor-loaded stage at the same current — the active load should be much higher.

### 6. Comparison table

| Quantity  | Predicted | Simulated | Difference |
| --------- | --------- | --------- | ---------- |
| $g_m$     | 316 mS    |           |            |
| $A_v$     | -79       |           |            |
| $R_{out}$ | 250 Ω     |           |            |

### 7. Numericals to solve

**Problem 1.** Design an active-loaded CS with $I_D = 50\,\text{mA}$, $g_m = 224\,\text{mS}$, $r_o = 1\,\text{k}\Omega$ (both devices). Calculate $A_v$. Simulate.

**Problem 2.** Compare the active-loaded CS gain to a resistor-loaded CS with $R_D = 100\,\Omega$ (to keep the same bias and swing). Which is higher? Why?

**Problem 3.** Design a two-stage amplifier: CS with active load (stage 1) into CD buffer (stage 2). Calculate the overall gain and output impedance. Simulate.

**Problem 4.** For the active load, what limits the output swing? (Hint: both transistors must stay in saturation. The output can swing from $V_{DS,sat}$ of the NMOS to $V_{DD} - V_{SD,sat}$ of the PMOS.) Simulate and measure the maximum swing before clipping.

**Problem 5.** Design a BJT active-loaded CE with $I_C = 1\,\text{mA}$, $\beta = 100$, $V_A = 74\,\text{V}$, and a PNP current-source load with the same specs. Calculate $A_v$. Simulate.

---

## End of batch — Lessons 2–17

That's 16 lessons (Lessons 2–17), covering Phases 1–5 in full: RC/RL, RLC, second-order, diodes, rectifiers, clippers/clampers/Zener, BJT switch, BJT bias, CE, MOSFET I–V, MOSFET bias, CS, CD/CG, current mirrors, active loads.

**What's next (Lessons 18–24):**

- Lesson 18: BJT Emitter Follower (Phase 3 completion)
- Lesson 19: BJT Cascode (Phase 3)
- Lesson 20: BJT Frequency Response and Miller Effect (Phase 3)
- Lesson 21: MOSFET Cascode (Phase 4 completion)
- Lesson 22: BJT Differential Pair (Phase 6 start)
- Lesson 23: MOSFET Differential Pair and Active-Load Diff Pair (Phase 6)
- Lesson 24: Offset, Mismatch, and CMRR (Phase 6)

Then Phase 7 (transistor-level op-amp, 6 lessons), Phase 8 (op-amp applications, 4 lessons), Phase 9 (feedback, oscillators, PLL, 4 lessons), Phase 10 (RF basics, 4 lessons).

**To request the next batch:** "Lessons 18–24" or "Lessons 18–30" (the whole op-amp track). Each batch of 16 is what I can do in one message at this quality. If you want fewer per batch (e.g., 8), say so. If you want more, it'll degrade — the numericals and derivations are the slow part.

---

## Errata — Lessons 2–17

> **Read this after attempting a lesson, not before.** The main text is intentionally left unchanged so you can see the original mistake. This section is the correction layer: each entry says where the fault is, what the correct result is, and what to learn from it. When a lesson is revised, move its entry to a **Fixed** list instead of deleting it, so the learning record stays.

### How to use this errata

1. Work the lesson and numericals first.
2. Compare your result with the prediction table.
3. If they disagree, read the matching entry below.
4. If your result matches the erratum, you found the same fault; if not, debug your own work.
5. Write one sentence in your lab notebook: “The fault was X; the tell was Y.”

### Summary

| Lesson | Fault | Correction | Lesson to learn |
|---|---|---|---|
| 2 | “RL low-pass” netlist takes the output across L, which is high-pass; the predictions are low-pass | Put L in series, R to ground, output across R | The output node defines the transfer function, not the label |
| 2–3 | `.control` writes transient data from the AC plot after `run` | `setplot tran1` before transient `wrdata` | Name the plot context explicitly |
| 3 | 10.1 dB peak is for the output across C; the −3 dB frequencies are rough | Output across R: 0 dB at $f_0$; $f_1,f_2\approx4.30,5.89\,\text{kHz}$ | Same RLC, different output node, different filter type |
| 5 | Hand calculation uses $I_S=10^{-14}$, $n=1$; netlist uses a 1N4148 card | Match the model card, or recompute with the 1N4148 card; simulated $V_D\approx0.68\,\text{V}$ | The model card is part of the circuit |
| 7 | The “positive clamper” circuit is a negative clamper | Reverse the diode or rename it | Diode polarity sets the clamp direction |
| 8–10 | Hand calculation uses $\beta=100$; 2N3904 model has `Bf=416.4` | Set `Bf=100` in the exercise model, or use 416 in the hand calculation | Hand analysis must use the same model parameters |
| 10 | $R_E=1\,\text{k}\Omega$ is unbypassed, but the gain calculation assumes it is bypassed | Add a bypass capacitor, or set $R_E=0$ for the gain measurement; loaded gain is −150.7, not −154 | Midband assumptions matter; a bypass capacitor changes the gain |
| 10 | `print all` after `.op` and `.ac` prints the AC plot | `setplot op1` before `print all` | ngspice has a current-plot context |
| 11 | Draft “Hmm…” and mid-lesson device switch; Problem 3 uses $V_{GS}=4\,\text{V}$ for $I_D=50\,\text{mA}$ | Rewrite with one device and one bias; for 50 mA, $V_{GS}\approx3.1\,\text{V}$ | Keep the example self-consistent |
| 12 | First design is nonphysical, then redone | Keep the second design; check $V_{DS}>V_{GS}-V_{TH}$ for each root | Quadratic roots need a physical check |
| 13 | $I_D=10\,\text{mA}$ through $R_D=10\,\text{k}\Omega$ from 12 V is impossible | Use $R_D\approx600\,\Omega$ for 10 mA, or $I_D\approx1\,\text{mA}$ with $R_D=10\,\text{k}\Omega$ | DC bias and small-signal gain are coupled |
| 14 | $R_D=10\,\text{k}\Omega$ was used as 10 Ω; gains are off by about 1000× | $R_S=100\,\Omega$: $A_v\approx-77$ without body, $\approx-62$ with body; $R_S=1\,\text{k}\Omega$: $\approx-9.7$ / $\approx-7.5$ | Units; include $r_o$; body effect reduces gain |
| 14 | Body effect is absent from the model and the body is tied to the source | Add `Gamma=0.5 Phi=0.7`; tie the body to ground to see $g_{mb}$ | Body effect requires $V_{SB}\neq0$ |
| 15 | CG gain is 1.3 instead of about 433; CD bias and $R_{out}$ are inconsistent | CG $A_v\approx433$ (or 333 if body is tied to source); CD gives $I_D\approx4.4\,\text{mA}$, $R_{out}\approx11.5\,\Omega$ | Same unit and headroom checks |
| 17 | Active-load bias gives amps, not 100 mA | For 100 mA, $V_{GS}=V_{SG}\approx2.13\,\text{V}$; PMOS gate bias $\approx9.87\,\text{V}$ | A current-source load must carry the same current as the amplifier |
| Plan | 44 vs 42 lessons; phase table and delivered lessons drift | Use the canonical map below | Keep the plan and the content in sync |

### Detailed notes

#### Lesson 2 — the RL output node

The lesson’s text eventually derives both cases correctly, but the netlist contradicts the predictions. With the output across L:

$H_{HP}(s)=\frac{sL}{R+sL}=\frac{sL/R}{1+sL/R}.$

That is a high-pass: at DC the inductor is a short, so $V_{out}=0$; at high frequency the inductor is an open, so $V_{out}\to V_{in}$. The lesson’s predicted step response (rising to 1 V with $\tau=L/R$) and its $f_c=15.92\,\text{kHz}$ low-pass curve belong to the output across R:

$H_{LP}(s)=\frac{R}{R+sL}=\frac{1}{1+sL/R}.$

**Corrected netlist:**

```ngspice
* RL low-pass: R=1k, L=10mH, output across R
V1  in  0  DC 0 AC 1 PULSE(0 1 0 10n 10n 10m 20m)
L1  in  out  10m
R1  out 0    1k
.tran 10n 100u
.ac dec 100 1 1Meg
.control
run
setplot tran1
wrdata rl_lp_tran.txt v(out) v(in)
setplot ac1
wrdata rl_lp_ac.txt v(out)
.endc
.end
```

![Schematic — Lesson 2: RL low-pass: R=1k, L=10mH, output across R](../figures/lesson02-rl-low-pass-r-1k-l-10mh-output-across-r.png)

![Plot — Corrected RL low-pass step response, output across R (Transient)](../graphs/rl_lp_tran.png)

![Plot — Corrected RL low-pass frequency response, output across R (AC)](../graphs/rl_lp_ac.png)

**What to learn:** the same two components give a high-pass or a low-pass depending on which node is the output. Always derive from the actual output node before choosing component values.

#### Lesson 3 — the RLC peak and the −3 dB frequencies

The lesson’s RLC output is across R, so

$H_R(s)=\frac{sR/L}{s^2+sR/L+1/(LC)}.$

At $s=j\omega_0$, the L and C voltages cancel and all the input voltage appears across R, so $|H_R(j\omega_0)|=1$ (**0 dB**). The 10.1 dB peak and the formula

$\frac{Q}{\sqrt{1-1/(4Q^2)}}$

belong to the output across C:

$H_C(s)=\frac{1/(LC)}{s^2+sR/L+1/(LC)}.$

For $Q=3.162$, that capacitor-output peak is 3.20 (10.1 dB) at 4.905 kHz, not at $f_0$. If you keep the resistor output, expect 0 dB at resonance.

The −3 dB frequencies for the bandpass (resistor output) are

$f_{1,2}=f_0\left(\sqrt{1+\frac{1}{4Q^2}}\mp\frac{1}{2Q}\right),$

which gives **4.30 kHz and 5.89 kHz** for $f_0=5.033\,\text{kHz}$, $Q=3.162$. The lesson’s 4.0/6.3 kHz is not consistent with its own $BW=1.59\,\text{kHz}$.

**What to learn:** “RLC resonance” is not one transfer function. The output node decides whether you have a band-pass, low-pass, or high-pass response.

#### Lesson 5 — the diode model card

The hand calculation uses $I_S=10^{-14}\,\text{A}$, $n=1$, $R_S=0$, while the netlist uses a 1N4148 card with $I_S=2.682\,\text{nA}$, $n=1.836$, $R_S=0.5664\,\Omega$. At $V_S=5\,\text{V}$, $R=1\,\text{k}\Omega$, the simulated diode drop is about **0.68 V**, not 0.693 V. The iteration method in the lesson is correct; the mismatch is the model.

**Correction:** either use a matched model card for the hand calculation,

```ngspice
.model DHAND D(Is=1e-14 N=1)
```

or recompute the operating point with the 1N4148 card. Do not compare a hand calculation from one model to a simulation from another and call the difference “physics.”

**What to learn:** the model card is part of the circuit. Record it next to the prediction.

#### Lesson 7 — clamper polarity

The circuit is $C$ in series, a diode from `out` to ground with the anode at `out`, and $R$ from `out` to ground. The diode conducts when `out` tries to go below $-0.7\,\text{V}$, so it clamps the **negative** peak. The output is +0.7 V / −9.3 V: that is a **negative clamper**, not a positive one.

To make a positive clamper, reverse the diode (anode at ground, cathode at `out`). The output then clamps at +0.7 V and becomes −0.7 V / +9.3 V.

The lesson’s Problem 2 asks for a positive peak at 0 V and a negative peak at −10 V, which is a negative clamper. So the worked example and the problem are consistent with negative clamping; only the label is wrong.

**What to learn:** the diode’s direction decides whether the capacitor charges on the positive or negative peak, and therefore which peak is clamped.

#### Lessons 8–10 — the β mismatch

The hand calculations use $\beta=100$, but the 2N3904 model card has `Bf=416.4`. For the Lesson 9 voltage divider, that changes the base current and shifts $I_C$ by several percent (roughly 1.29 mA in the hand calculation versus 1.37 mA in simulation). The Lesson 10 $g_m$ and gain shift with it.

**Correction:** for exercises where the hand calculation assumes $\beta=100$, set `Bf=100` in the model card. Alternatively, use `Bf=416.4` in the hand calculation. Keep the two consistent.

**What to learn:** a model-card parameter is not a detail. The same circuit with a different `Bf` is a different circuit.

#### Lesson 10 — the unbypassed emitter resistor

The netlist includes $R_E=1\,\text{k}\Omega$ and no bypass capacitor, but the gain calculation assumes the emitter is at AC ground. With $R_E$ unbypassed, the midband gain is approximately

$A_v\approx-\frac{g_mR_C}{1+g_mR_E}\approx-4.6,$

not −216. The lesson even says “the bypass capacitor on $R_E$ is omitted — the emitter degeneration is unbypassed,” so the text knows the difference; the comparison table does not.

**Correction:** add a large bypass capacitor from emitter to ground:

```ngspice
CE  e  0  100u
```

Then the DC bias is unchanged and the midband gain matches the bypassed calculation. With the 10 kΩ load, the gain is **−150.7**, not −154 (a small rounding difference in the parallel combination).

**What to learn:** “midband” is a set of assumptions. A bypass capacitor is what makes $R_E$ disappear at signal frequencies.

#### Lesson 10 — `.op` and `.ac` in one control block

After `run`, the current plot is `ac1`, so `print all` prints AC vectors, not the operating point. Use:

```ngspice
setplot op1
print all
setplot ac1
```

**What to learn:** the same plot-context rule as Lessons 1–3.

#### Lesson 11 — draft artifacts and an inconsistent problem

The lesson contains “Hmm, $r_o=528\,\Omega$ is very low… Let me use a more realistic $\lambda$” and then switches to a generic high-$g_m$ device. The arithmetic for the 2N7000 model is correct, but the lesson reads like a draft. Rewrite it with one device, one model card, and one bias point.

Problem 3 says “At $I_D=50\,\text{mA}$, $V_{GS}=4\,\text{V}$, calculate $g_m$ and $r_o$.” With the lesson’s model ($V_{TH}=2.1$, $K=0.1$), $V_{GS}=4\,\text{V}$ gives $I_D=189.5\,\text{mA}$, not 50 mA. For 50 mA,

$V_{GS}=V_{TH}+\sqrt{\frac{2I_D}{K}}=2.1+\sqrt{1}=3.1\,\text{V}.$

**What to learn:** don’t change the device or model in the middle of a worked example; check that the bias point and the device equation agree.

#### Lesson 12 — the nonphysical first design

The first attempt ($V_G=6\,\text{V}$, $R_S=100\,\Omega$, $R_D=1\,\text{k}\Omega$) gives quadratic roots of 48.9 mA and 31.1 mA, but both produce a negative $V_{DS}$. The design is not in saturation. The second attempt ($V_G=4\,\text{V}$, $R_S=1\,\text{k}\Omega$, $R_D=1\,\text{k}\Omega$) is the one to keep: $I_D=1.715\,\text{mA}$, $V_{GS}=2.285\,\text{V}$, $V_{DS}=8.57\,\text{V}$, $g_m=18.5\,\text{mS}$, $r_o=58.3\,\text{k}\Omega$.

**What to learn:** after solving the quadratic, check both roots against $V_{GS}>V_{TH}$ and $V_{DS}>V_{GS}-V_{TH}$. A mathematically valid root can be a physically impossible bias.

#### Lesson 13 — the impossible CS bias

The intended bias is $I_D=10\,\text{mA}$ with $R_D=10\,\text{k}\Omega$ and $V_{DD}=12\,\text{V}$. That would drop 100 V across $R_D$, which is impossible. The actual bias with $V_G=4\,\text{V}$, $R_S=100\,\Omega$ gives about 22 mA (the physical root), and the drain voltage is negative. The hand gain of −0.333 is therefore not a simulation of the drawn circuit.

**Correction:** choose a feasible operating point. Two clean options:

- **10 mA, useful gain:** $R_S=0$, $V_G\approx1.7\,\text{V}$, $R_D\approx600\,\Omega$. Then $V_D=6\,\text{V}$, $g_m=0.1\,\text{S}$, $r_o=5\,\text{k}\Omega$, and $A_v\approx-54$.
- **Keep $R_D=10\,\text{k}\Omega$:** use $I_D\approx1\,\text{mA}$, $V_G\approx1.56\,\text{V}$, $R_S=0$. Then $V_D=2\,\text{V}$, $g_m=31.6\,\text{mS}$, $r_o=50\,\text{k}\Omega$, and $A_v\approx-0.26$.

The second option preserves the lesson’s point: a discrete MOSFET at low current has low $g_m$ and therefore low gain. The first option shows how to get a usable gain by choosing a small $R_D$ and a higher current.

**What to learn:** DC bias and small-signal gain are coupled through the supply voltage. Check the DC drop before trusting a gain formula.

#### Lesson 14 — the 1000× unit slip and the body effect

The gain calculation uses $R_D=10$ (ohms) where the design says $R_D=10\,\text{k}\Omega$:

$-0.1\cdot\frac{10}{1+0.1\cdot0.1}\approx-0.99.$

The correct calculation, ignoring $r_o$, is

$A_v=-\frac{g_mR_D}{1+(g_m+g_{mb})R_S}.$

With $R_D=10\,\text{k}\Omega$, $R_S=100\,\Omega$, $g_m=0.1\,\text{S}$, $g_{mb}=0.0299\,\text{S}$:

- no body effect: $-1000/(1+10)\approx-90.9$;
- with body effect: $-1000/(1+12.99)\approx-71.5$.

Including $r_o=5\,\text{k}\Omega$ gives about **−76.8** without body effect and **−62.5** with it. With $R_S=1\,\text{k}\Omega$, the exact values are about **−9.7** and **−7.5**.

The output resistance with degeneration is

$R_{out}=R_D\parallel\left[r_o\left(1+(g_m+g_{mb})R_S\right)\right].$

For $R_S=100\,\Omega$, that is about **8.75 kΩ** with body effect and **8.46 kΩ** without it, not 3.36 kΩ. The 3.36 kΩ value is simply $R_D\parallel r_o$ with no degeneration.

The body effect also requires $V_{SB}\neq0$. The Lesson 13 netlist ties the body to the source (`M1 d g s s`), so $V_{SB}=0$ and the $g_{mb}$ current is zero; the model card also lacks `Gamma`/`Phi`. To see the body effect, add `Gamma=0.5 Phi=0.7` and tie the body to ground (or another body node), not to the source.

**What to learn:** units are part of the physics. A 1000× slip turns a useful gain into an absurd one. Also, $g_{mb}$ is a small-signal parameter, but it only acts when the body-source voltage moves.

#### Lesson 15 — the CG gain and the CD bias

The CG gain is

$A_v=(g_m+g_{mb})(R_D\parallel r_o).$

With $R_D=10\,\text{k}\Omega$, $r_o=5\,\text{k}\Omega$, $g_m=0.1\,\text{S}$, $g_{mb}=0.03\,\text{S}$:

$A_v=0.13\cdot3.333\,\text{k}\Omega\approx433.$

The lesson’s 1.3 comes from using 10 Ω instead of 10 kΩ. If the body is tied to the source, the $g_{mb}$ contribution vanishes and the gain is about 333.

For the CD, the netlist uses $V_G=6\,\text{V}$, $R_S=1\,\text{k}\Omega$, $V_{TH}=1.5\,\text{V}$, $K=0.5$. The actual bias is $I_D\approx4.37\,\text{mA}$, $g_m\approx66\,\text{mS}$, and $g_{mb}\approx19.8\,\text{mS}$ with the body tied to the source. Then $A_v\approx0.761$ (close to the lesson’s 0.763) and $R_{out}\approx11.5\,\Omega$, not 7.63 Ω. If you want $I_D=10\,\text{mA}$ with $R_S=1\,\text{k}\Omega$, set $V_G\approx11.7\,\text{V}$; otherwise use $R_S=100\,\Omega$ and $V_G\approx2.7\,\text{V}$.

Problems 1 and 2 ask for 10 mA with $R_S=10\,\text{k}\Omega$ or $R_D=10\,\text{k}\Omega$ at 12 V. Those operating points are infeasible for the same reason as Lesson 13.

**What to learn:** the same unit and headroom checks apply to every MOSFET stage. The CD output resistance is $1/(g_m+g_{mb})$ in parallel with $R_S$, not just $1/g_m$.

#### Lesson 17 — the active-load bias

The netlist sets the NMOS gate at $V_{IN}=2\,\text{V}$ and the PMOS gate at $V_{BIAS}=3\,\text{V}$. With $V_{TH}=1.5\,\text{V}$ and $K=0.5$:

- NMOS: $I_D=0.5\cdot0.5\cdot(2-1.5)^2=62.5\,\text{mA}$;
- PMOS: $V_{SG}=12-3=9\,\text{V}$, so $I_D=0.5\cdot0.5\cdot(9-1.5)^2\approx14\,\text{A}$.

The two currents do not match, and neither is 100 mA. For 100 mA,

$V_{ov}=\sqrt{\frac{2I_D}{K}}=\sqrt{0.4}=0.632\,\text{V},$

so $V_{GS}=V_{SG}=2.132\,\text{V}$. Set the NMOS gate to about **2.13 V** and the PMOS gate to about $12-2.132=9.87\,\text{V}$. Then both devices are biased for 100 mA, and the output operating point is set by the $r_o$ mismatch.

**What to learn:** an active load is a current source, not a resistor. Its gate bias must be chosen to carry the same current as the amplifier; an arbitrary gate voltage will slam the output to a rail.

### Canonical lesson map (actual delivered order)

| Lessons | Topic |
|---|---|
| 1–4 | Linear basics: RC, RL, RLC, second-order systems |
| 5–7 | Diodes: I–V, rectifiers, clippers/clampers/Zener |
| 8–10 | BJT: switch, bias, common-emitter |
| 11–15 | MOSFET: I–V, bias, common-source, degeneration/body effect, common-drain/common-gate |
| 16–17 | Current mirrors, active load |
| 18–20 | BJT emitter follower, cascode, frequency response and Miller effect |
| 21–24 | MOSFET cascode, BJT and MOSFET differential pairs, offset/mismatch/CMRR |
| 25–29 | Two-stage op-amp, folded-cascode OTA, output stages, stability, characterization |
| 30–33 | Behavioral op-amp macromodel, amplifier applications, integrators/differentiators, active filters (complete) |
| 34–38 | Comparators, PLL basics and design, feedback fundamentals, oscillators (complete) |
| 39–42 | Mixers, LNA, AM, superheterodyne receiver (complete) |

This map differs from the original phase table in `LESSON1-17.md`. Use this map until the table is revised, so you do not look for a lesson number that was never written.

### Status

These entries are **open** in the first draft. The main lesson text is intentionally unchanged. When a lesson is revised, move its entry to a **Fixed** subsection and keep the explanation, so the errata remains a record of what was wrong and why it mattered.

