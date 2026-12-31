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

> **Status:** **All of Lessons 26–42 complete.** Every reference number in Lessons 31–42 was checked with **ngspice 36** at 27 °C. If you find a mismatch, record it in the errata section at the end before changing a netlist.

**Scope of Part 1:** folded-cascode OTA, class A/B/AB output stages, frequency response and stability, op-amp characterization, and a reusable behavioral macromodel.

**Where this fits:** Lessons 26–29 finish the transistor-level op-amp track. Lesson 30 turns the measured behavior into a macromodel. Lessons 31–33 will use that macromodel as the building block for application circuits and filters. The macromodel is a teaching model, not a product model; the differences from the transistor op-amp are part of the lesson.

---

## How to use this batch

1. Read the concept and derivation with the netlist closed.
2. Write your predicted numbers on paper **before** running ngspice.
3. Run the netlist exactly as written.
4. Compare with the **Reference sim** column. If you disagree, check the **Trap** box at the end of the lesson before blaming the simulator.
5. Do the numericals. At least one problem in each lesson is a design problem, not a calculation.
6. Keep a one-page lab card: prediction, measured value, discrepancy, one sentence on why.

The reference values are not a substitute for your own run. They are a known-good checkpoint so you can tell a real mistake from a model difference.

---

## Model cards used in Lessons 26–33

The hand calculations and the netlists must use the same model. These are **lesson models**, simplified from vendor cards so the arithmetic is checkable. They are not the exact 2N3904, 2N3906, or BSS138 cards.

```ngspice
* BJT lesson model: beta = 100, V_A = 100 V, constant junction capacitances
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)

* PNP complement for the output-stage lesson
.model QP3906 PNP(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)

* NMOS lesson model: BSS138-like
.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)

* PMOS lesson model: BSS84-like
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
```

**Why these models?** The vendor cards have `Bf` around 400, voltage-dependent junction capacitances, and a wide MOSFET spread. Those are the right models for a real design, but they make a first hand calculation disagree with simulation for reasons that are not the lesson. Here the lesson model is the contract. When you move to a real design, swap in the vendor card and redo the bias — do not mix a hand calculation from one model with a simulation from another.

**Temperature:** 27 °C, so $V_T = 25.85\,\text{mV}$.

---

## Netlist conventions for this batch

- Analyses are written inside `.control` as `op`, `ac`, `dc`, or `tran`. This avoids the “which plot is active after `run`?” problem from the early lessons.
- Always `setplot ac1` (or `dc1`, `tran1`) before `wrdata`.
- When `wrdata` writes more than one vector, **each vector gets its own scale column**. A file written with `v(out) v(in)` has the columns `f, out_re, out_im, f, in_re, in_im`. Do not assume a single frequency column.
- For a DC sweep written with two vectors, the columns are `sweep, v1, sweep, v2`, not `sweep, v1, v2`.
- Use `i(VTEST)` to measure output resistance by a DC sweep. The slope of the current versus the test voltage is $1/R_{out}$.
- `i(RL)` is unreliable in these transient plots. Use `v(out)/R` or a 0 V sense source with a branch current, and compute efficiency from the supply currents.
- Ngspice's `four` command is not available in this build. Compute THD with an FFT in Python using an integer number of cycles and no window.
- For an inverting op-amp, the DC open-loop phase is 180°. The phase margin is the absolute phase at the unity-gain frequency (for example, 94.5° means a 94.5° margin and an 85.5° phase lag). State the convention whenever you quote a margin.

---

## Lesson map

| Lesson | Topic | Track | Status |
|---|---|---|---|
| 26 | Folded-cascode OTA | Op-amp internals | complete |
| 27 | Output stages: class A, B, AB | Op-amp internals | complete |
| 28 | Frequency response and stability | Op-amp internals | complete |
| 29 | Op-amp characterization | Op-amp internals | complete |
| 30 | Behavioral op-amp macromodel | Modeling | complete |
| 31 | Inverting, non-inverting, difference amplifiers | Applications | complete |
| 32 | Integrators and differentiators | Applications | complete |
| 33 | Active filters: Sallen–Key and MFB | Applications | complete |
| 34 | Comparators and op-amp non-idealities | Applications | complete |
| 35 | Phase-locked loop basics: PD, charge pump, loop filter, VCO | Applications | complete |
| 36 | PLL design: LC VCO, complete PLL, lock and capture | Applications | complete |
| 37 | Feedback fundamentals: loop gain, stability, bandwidth | Applications | complete |
| 38 | Oscillators: Barkhausen, Wien bridge, phase-shift, Colpitts | Applications | complete |
| 39 | Mixers: diode ring, Gilbert cell, frequency conversion | RF basics | complete |
| 40 | LNA: low noise amplifier | RF basics | complete |
| 41 | AM: amplitude modulation and demodulation | RF basics | complete |
| 42 | Superheterodyne receiver | RF basics | complete |

---

# Lesson 26 — Folded-Cascode OTA: Gain Without a Second Stage

**Razavi *Fundamentals* §9.6; S&S §9.4.** The folded cascode is the next step after the two-stage op-amp: it gets high gain from one stage by stacking cascodes, so it does not need Miller compensation. The price is a high-impedance output that needs common-mode feedback, and an output swing that is smaller than a two-stage design.

### 1. Concept

The two-stage op-amp from Lesson 25 uses a differential pair, a common-source second stage, and a Miller capacitor. The Miller capacitor creates a dominant pole and a right-half-plane zero; the nulling resistor fixes the zero, but the compensation capacitor still limits the slew rate and the bandwidth.

A **folded cascode** moves the gain into the output resistance instead of a second gain stage. The input differential pair converts the input voltage to a current. A PMOS current mirror folds that current into a cascode branch. The cascode devices multiply the output resistance by $g_m r_o$, so a single stage can have an intrinsic gain of 100 dB or more. The load capacitor sets the dominant pole; there is no Miller capacitor and no RHP zero.

The name “folded” comes from the bias current path: the input pair current flows down through M1/M2, while the cascode current flows up through M5/M6. The PMOS mirror M3/M4 supplies the sum of the two currents. The output is taken at the drain of the NMOS cascode M10 (or the PMOS cascode M5), which is a very high-impedance node.

**What the folded cascode is good for:** high DC gain in one stage, a wide input common-mode range (with a suitable input pair), no Miller compensation, and a bandwidth set by the load. **What it is not good for:** driving a heavy load, swinging close to both rails, or operating without common-mode feedback. The output bias is undefined unless something sets it; the 10 MΩ resistor in the lesson netlist is a simulation helper, not a product solution.

### 2. Hand derivation

**Bias.** Let the tail current source M0 carry $I_{SS}$. The matched input pair splits it:

$I_{D1}=I_{D2}=\frac{I_{SS}}{2}.$

The cascode current $I_{cas}$ is set by the NMOS bias mirror M7/M8 and the cascode bias M9/M10. At node $x$, M1 sinks $I_{D1}$ and M5 sources $I_{cas}$, so the PMOS mirror device M3 must supply

$I_{M3}=I_{D1}+I_{cas}.$

This is the “folding” current. Do not assume the PMOS current equals the input-pair current; it is the sum of the input-pair and cascode currents. In the reference run, $I_{D1}=1.030\,\text{mA}$, $I_{cas}=1.125\,\text{mA}$, so $I_{M3}=2.156\,\text{mA}$.

**Small-signal parameters.** For a saturated MOSFET with the lesson model,

$g_m=\frac{2I_D}{V_{ov}}=\sqrt{2K I_D}, \qquad r_o=\frac{1}{\lambda I_D}.$

Use the simulated $g_m$ and $r_o$ when you compare, because the body effect and the exact bias change them.

**Output resistance.** The PMOS cascode M5 looks into its drain with a source resistance

$R_x=r_{o1}\parallel r_{o3}.$

Its output resistance is

$R_{op}\approx g_{m5}r_{o5}R_x + r_{o5}+R_x \approx g_{m5}r_{o5}R_x.$

The NMOS cascode M9/M10 looks into its drain with the diode-connected M7 as the source resistance:

$R_{on}\approx g_{m9}r_{o9}r_{o7} + r_{o9}+r_{o7} \approx g_{m9}r_{o9}r_{o7}.$

The two branches are in parallel:

$R_{out}=R_{op}\parallel R_{on}.$

The PMOS branch usually dominates because $R_x$ is lower than $r_{o7}$: the input pair and the PMOS mirror load the PMOS cascode's source, while the NMOS cascode's source sees only the diode-connected M7.

**Gain.** The differential pair converts $v_{id}$ to a current $g_{m1}v_{id}$; the mirror folds that current into the output branch, and the cascode transfers it to the high-impedance output. The transconductance is therefore $G_m\approx g_{m1}$, and

$A_0=G_mR_{out}\approx g_{m1}R_{out}.$

This is the intrinsic gain, with no external load. If a bias resistor $R_B$ sets the output common mode, it loads the output:

$A_{loaded}=g_{m1}\left(R_{out}\parallel R_B\right).$

The bias resistor is not free: it lowers the gain and moves the dominant pole.

**Dominant pole.** The output node sees $R_{out}\parallel R_B$ and the load capacitance $C_L$:

$f_p=\frac{1}{2\pi\left(R_{out}\parallel R_B\right)C_L}.$

Without the bias resistor, $f_p=1/(2\pi R_{out}C_L)$, but the DC output is undefined. The external $R_BC_L$ product alone gives $1/(2\pi R_BC_L)$; the op-amp's own $R_{out}$ is in parallel, so the real pole is higher than the external RC predicts. This is a common hand-calculation slip and is the subject of the erratum at the end of the lesson.

**Input common-mode range.** The lower limit is set by the input pair and the tail current source: as $V_{CM}$ falls, the source node $s$ falls, and M0 leaves saturation. The upper limit is set by the PMOS mirror and the PMOS cascode: as $V_{CM}$ rises, the drain nodes $x/y$ rise, and M3/M4 or M5/M6 leave saturation. In the reference run the usable range is about **3.5 V to 8 V**; below 3.5 V the input pair is weak and the output offset moves, and above 8 V the PMOS cascode runs out of headroom.

**Output swing.** The output can swing between the NMOS cascode's saturation voltage above ground and the PMOS cascode's saturation voltage below $V_{DD}$:

$V_{out,min}\approx V_{DS,sat9}+V_{DS,sat7}, \qquad V_{out,max}\approx V_{DD}-V_{SD,sat5}-V_{SD,sat3}.$

In a unity-gain buffer with this bias, the measured usable swing is **1.6 V to 11.0 V** with less than 0.15 mV of error. The low end is limited by the input common-mode range as much as by the output stage; below about 1.6 V the input pair is out of range even if the output devices could go lower.

**Assumptions:** all devices saturated, matched input pair and mirror, $\lambda$ constant, the cascode source resistance dominates, $C_L$ is the only significant capacitance, and the bias resistor is large compared with $R_{out}$. The body effect is included in the simulated $g_m$ and $r_o$; the cascode bodies in the lesson netlist are tied to their sources, which removes the cascode body effect. A real IC ties those bodies to the rails, so the real gain is lower.

### 3. Worked numerical example

Use the reference netlist `fc_ac10m.cir`: $V_{DD}=12\,\text{V}$, $V_{CM}=4\,\text{V}$, $I_{SS}=2.06\,\text{mA}$, $I_{cas}=1.125\,\text{mA}$, $C_L=10\,\text{pF}$, and a 10 MΩ bias resistor from the output to 7 V.

**Operating point from the reference run:**

- $V_S=2.031\,\text{V}$
- $V_X=V_Y=7.567\,\text{V}$
- $V_Z=6.880\,\text{V}$
- $V_P=V_Q=1.566\,\text{V}$
- $I_{D1}=I_{D2}=1.030\,\text{mA}$
- $I_{M3}=I_{M4}=2.156\,\text{mA}$
- $I_{M5}=I_{M6}=I_{M9}=I_{M10}=1.125\,\text{mA}$

**Small-signal values from the operating point:**

| Device | $g_m$ | $r_o=1/g_{ds}$ |
|---|---|---|
| M1/M2 | 33.83 mS | 53.9 kΩ |
| M3/M4 | 48.45 mS | 25.25 kΩ |
| M5/M6 | 33.78 mS | 45.04 kΩ |
| M7/M8 | 34.07 mS | 45.82 kΩ |
| M9/M10 | 35.21 mS | 48.94 kΩ |

**Output resistance:**

$R_x=r_{o1}\parallel r_{o3}=53.9\,\text{k}\parallel25.25\,\text{k}=17.15\,\text{k}\Omega.$

$R_{op}=g_{m5}r_{o5}R_x=(33.78\,\text{m})(45.04\,\text{k})(17.15\,\text{k})=26.1\,\text{M}\Omega.$

$R_{on}=g_{m9}r_{o9}r_{o7}=(35.21\,\text{m})(48.94\,\text{k})(45.82\,\text{k})=78.9\,\text{M}\Omega.$

$R_{out}=26.1\,\text{M}\parallel78.9\,\text{M}=19.6\,\text{M}\Omega.$

The DC sweep `fc_rout.cir` gives $19.69\,\text{M}\Omega$, within 0.5% of the hand value. That is a good check: the cascode formula is doing what it should.

**Intrinsic gain:**

$A_0=g_{m1}R_{out}=(33.83\,\text{m})(19.6\,\text{M})=663\,\text{k}\quad(116.4\,\text{dB}).$

The loaded gain with $R_B=10\,\text{M}\Omega$ is

$A_{loaded}=663\,\text{k}\cdot\frac{10\,\text{M}}{10\,\text{M}+19.6\,\text{M}}=224\,\text{k}\quad(107.0\,\text{dB}).$

The AC run gives $223.6\,\text{k}$ (107.0 dB). The intrinsic gain inferred from the loaded gain and the measured $R_{out}$ is

$A_0=A_{loaded}\frac{R_B+R_{out}}{R_B}=223.6\,\text{k}\cdot\frac{10+19.69}{10}=664\,\text{k},$

which rounds to the same 116.4 dB.

**Dominant pole.** The output resistance and the 10 MΩ bias resistor are in parallel:

$R_{eff}=10\,\text{M}\parallel19.69\,\text{M}=6.63\,\text{M}\Omega,$

$f_p=\frac{1}{2\pi(6.63\,\text{M})(10\,\text{p})}=2.40\,\text{kHz}.$

The AC run gives a −3 dB frequency of **2.51 kHz**. The difference is the exact output resistance and the phase shift of the gain roll-off. If you use the 10 MΩ resistor alone, you get 1.59 kHz; if you use $R_{out}$ alone, you get 808 Hz. The measured 2.51 kHz is the parallel combination, which is the correct loaded pole.

**Input common-mode sweep.** The reference `fc_icmr.cir` sweeps $V_{CM}$ from 2 V to 8 V with the output biased at 7 V. The output $V_Z$ and the source $V_S$ are:

| $V_{CM}$ | $V_Z$ | $V_S$ | Comment |
|---|---|---|---|
| 2.0 V | 8.03 V | 0.35 V | input pair weak, output offset large |
| 2.5 V | 7.87 V | 0.76 V | still marginal |
| 3.0 V | 7.70 V | 1.17 V | approaching usable |
| 3.5 V | 7.02 V | 1.60 V | usable |
| 4.0 V | 6.98 V | 2.03 V | reference bias |
| 5.0 V | 6.90 V | 2.91 V | usable |
| 6.0 V | 6.83 V | 3.80 V | usable |
| 7.0 V | 6.75 V | 4.69 V | usable |
| 8.0 V | 6.73 V | 5.60 V | upper end of the test |

The slope $dV_Z/dV_{CM}$ is −0.33 V/V at 2–3 V, −0.90 V/V around 3–4 V (a bias transition), and only −0.08 V/V from 4 V to 6 V. The small slope is the common-mode rejection; the large slope at the low end is the input pair losing its bias. Use **3.5–8 V** as the usable input common-mode range for this bias, not the full 2–8 V sweep.

**Output swing in unity gain.** A separate DC sweep of the unity-gain buffer (`char_swing2.cir`, input 1.6 V to 11 V) gives less than 0.14 mV of error across **1.6–11.0 V**. The earlier 1–11 V sweep showed a discontinuity near 1.5 V; that was a convergence artifact at the edge of the input common-mode range, not a clean output-swing limit. The high end is the PMOS cascode headroom; the low end is the input pair and the NMOS cascode.

**Predicted summary:**

| Quantity | Hand | Reference sim | Difference |
|---|---|---|---|
| $I_{SS}$ | 2.06 mA | 2.0607 mA | <1% |
| $I_{D1}$ | 1.03 mA | 1.0303 mA | <1% |
| $I_{M3}$ | 2.16 mA | 2.1558 mA | <1% |
| $I_{cas}$ | 1.13 mA | 1.1255 mA | <1% |
| $R_{op}$ | 26.1 MΩ | — | — |
| $R_{on}$ | 78.9 MΩ | — | — |
| $R_{out}$ | 19.6 MΩ | 19.69 MΩ | 0.5% |
| $A_0$ | 663k (116.4 dB) | 664k (116.4 dB) | <1% |
| $A_{loaded}$ (10 MΩ) | 224k (107.0 dB) | 223.6k (107.0 dB) | <1% |
| $f_p$ | 2.40 kHz | 2.51 kHz | 4% |
| $V_Z$ | — | 6.880 V | — |
| $V_X$ | — | 7.567 V | — |
| $V_S$ | — | 2.031 V | — |
| ICMR | 3.5–8 V | 3.5–8 V | — |
| Unity-gain swing | — | 1.6–11.0 V | — |

### 4. Circuit

**AC gain and output resistance (`fc_ac10m.cir` and `fc_rout.cir`):**

```ngspice
* Lesson 26 folded-cascode OTA, AC gain
VDD vdd 0 DC 12
VINP inp 0 DC 4 AC 0.5
VINN inn 0 DC 4 AC -0.5
M0 s nb0 0 0 MNMOS
VBN0 nb0 0 DC 1.589
M1 x inp s 0 MNMOS
M2 y inn s 0 MNMOS
M3 x bp vdd vdd MPPMOS
M4 y bp vdd vdd MPPMOS
VBP bp 0 DC 10.411
M5 z bpc x x MPPMOS
M6 w bpc y y MPPMOS
VBPC bpc 0 DC 6.0
M7 p p 0 0 MNMOS
M8 q p 0 0 MNMOS
M9 w bnc p p MNMOS
M10 z bnc q q MNMOS
VBNC bnc 0 DC 3.13
VREF ref 0 DC 7
RBIAS z ref 10Meg
CL z 0 10p
.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.control
op
print all
ac dec 20 0.1 100Meg
setplot ac1
wrdata fc_ac10m.txt v(z)
.endc
.end
```

![Schematic — Lesson 26: folded-cascode OTA, AC gain](../figures/lesson26-folded-cascode-ota-ac-gain.png)

![Plot — Folded-cascode OTA, AC gain](../graphs/fc_ac10m.png)

The output-resistance bench replaces the AC source and the 10 MΩ bias resistor with a DC test source:

```ngspice
* Lesson 26 output resistance
VDD vdd 0 DC 12
VINP inp 0 DC 4
VINN inn 0 DC 4
M0 s nb0 0 0 MNMOS
VBN0 nb0 0 DC 1.589
M1 x inp s 0 MNMOS
M2 y inn s 0 MNMOS
M3 x bp vdd vdd MPPMOS
M4 y bp vdd vdd MPPMOS
VBP bp 0 DC 10.411
M5 z bpc x x MPPMOS
M6 w bpc y y MPPMOS
VBPC bpc 0 DC 6.0
M7 p p 0 0 MNMOS
M8 q p 0 0 MNMOS
M9 w bnc p p MNMOS
M10 z bnc q q MNMOS
VBNC bnc 0 DC 3.13
VREF ref 0 DC 7
VTEST z 0 DC 7
.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.control
dc VTEST 6.9 7.1 0.001
setplot dc1
wrdata fc_rout.txt i(VTEST)
.endc
.end
```

**Device-current and $g_m/r_o$ printout (`fc_op.cir`):**

```ngspice
* Lesson 26 device currents and small-signal parameters
VDD vdd 0 DC 12
VINP inp 0 DC 4
VINN inn 0 DC 4
VDD vdd 0 DC 12
M0 s nb0 0 0 MNMOS
VBN0 nb0 0 DC 1.589
M1 x inp s 0 MNMOS
M2 y inn s 0 MNMOS
M3 x bp vdd vdd MPPMOS
M4 y bp vdd vdd MPPMOS
VBP bp 0 DC 10.411
M5 z bpc x x MPPMOS
M6 w bpc y y MPPMOS
VBPC bpc 0 DC 6.0
M7 p p 0 0 MNMOS
M8 q p 0 0 MNMOS
M9 w bnc p p MNMOS
M10 z bnc q q MNMOS
VBNC bnc 0 DC 3.13
VREF ref 0 DC 7
RBIAS z ref 10Meg
CL z 0 10p
.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.control
op
print @m0[id] @m1[id] @m2[id] @m3[id] @m4[id]
print @m5[id] @m6[id] @m7[id] @m8[id] @m9[id] @m10[id]
print @m1[gm] @m3[gm] @m5[gm] @m9[gm]
print @m1[gds] @m3[gds] @m5[gds] @m7[gds] @m9[gds]
.endc
.end
```

**Input common-mode sweep (`fc_icmr.cir`):**

```ngspice
* Lesson 26 input common-mode sweep, VINP and VINN driven by VCM
VDD vdd 0 DC 12
M0 s nb0 0 0 MNMOS
VBN0 nb0 0 DC 1.589
M1 x inp s 0 MNMOS
M2 y inn s 0 MNMOS
M3 x bp vdd vdd MPPMOS
M4 y bp vdd vdd MPPMOS
VBP bp 0 DC 10.411
M5 z bpc x x MPPMOS
M6 w bpc y y MPPMOS
VBPC bpc 0 DC 6.0
M7 p p 0 0 MNMOS
M8 q p 0 0 MNMOS
M9 w bnc p p MNMOS
M10 z bnc q q MNMOS
VBNC bnc 0 DC 3.13
VREF ref 0 DC 7
VCM cm 0 DC 4
VINP inp cm DC 0
VINN inn cm DC 0
.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.control
dc VCM 2 8 0.1
setplot dc1
wrdata fc_icmr.txt v(z) v(s) v(x)
.endc
.end
```

**Notes on the connections:**

- The cascode bodies (the fourth node of M5, M6, M9, M10) are tied to their sources (`x`, `y`, `p`, `q`). This is a bench simplification that removes the cascode body effect and makes the hand $g_m r_o$ estimate match the model. A real IC ties the NMOS bodies to the substrate and the PMOS bodies to the n-well, so the cascode $g_m$ is lower and the gain is lower. Record that in the errata.
- The input pair bodies are at ground; the PMOS load bodies are at $V_{DD}$. Those body effects are present and are included in the simulated $g_m$ and $r_o$.
- The 10 MΩ resistor from `z` to the 7 V reference is the output common-mode bias. Without it, the DC output is undefined. A real op-amp needs common-mode feedback (CMFB) or a bias servo.
- The 10 pF capacitor is the load. It sets the dominant pole; it is not a compensation capacitor.

### 5. Analysis commands

Run the AC bench:

```bash
ngspice -b fc_ac10m.cir > fc_ac10m.log 2>&1
```

Check the operating point first: `s≈2.03 V`, `x≈7.57 V`, `z≈6.88 V`, and the supply current about 4.31 mA. Then plot or extract `v(z)`. The low-frequency magnitude should be about 224k (107 dB). The gain rolls off at 20 dB/decade and reaches −3 dB at about 2.5 kHz. If the gain is much lower, check the output bias: a 10 MΩ resistor to the wrong voltage, or a forgotten resistor, will move `z` and change the gain.

Run the output-resistance bench:

```bash
ngspice -b fc_rout.cir > fc_rout.log 2>&1
```

The current through `VTEST` is negative because the source is pushing current into the output. Fit the slope of `i(VTEST)` versus `VTEST`; the reciprocal of the slope magnitude is $R_{out}$. The reference fit gives $19.69\,\text{M}\Omega$.

Print the device currents and small-signal parameters:

```bash
ngspice -b fc_op.cir 2>&1 | sed -n '/No. of Data Rows/,/Doing analysis/p'
```

You should see `@m0[id]≈2.06 mA`, `@m1[id]≈1.03 mA`, `@m3[id]≈2.16 mA`, and `@m5[id]≈1.13 mA`. If the PMOS current is about 1.03 mA instead of 2.16 mA, you have forgotten the cascode current in the folding node.

Sweep the input common mode:

```bash
ngspice -b fc_icmr.cir > fc_icmr.log 2>&1
```

Plot `v(z)` versus `v(cm)`, and also plot `v(s)`. The flat region of `v(z)` is the usable input common-mode range. Do not quote the full sweep range as the ICMR; the endpoints are where the input pair or the cascode leaves saturation.

For a quick pole check, change `CL` to 100 pF and re-run the AC. The pole should move down by about 10×, to roughly 250 Hz. If it does not, the output node is not the dominant pole and something else is limiting the bandwidth.

### 6. Comparison table

| Quantity | Hand | Reference sim | Your sim |
|---|---|---|---|
| $I_{SS}$ | 2.06 mA | 2.0607 mA | |
| $I_{D1}=I_{D2}$ | 1.03 mA | 1.0303 mA | |
| $I_{M3}=I_{M4}$ | 2.16 mA | 2.1558 mA | |
| $I_{M5}=I_{M6}$ | 1.13 mA | 1.1255 mA | |
| $g_{m1}$ | 33.8 mS | 33.83 mS | |
| $r_{o1}$ | 53.9 kΩ | 53.9 kΩ | |
| $r_{o3}$ | 25.3 kΩ | 25.25 kΩ | |
| $r_{o5}$ | 45.0 kΩ | 45.04 kΩ | |
| $r_{o7}$ | 45.8 kΩ | 45.82 kΩ | |
| $r_{o9}$ | 48.9 kΩ | 48.94 kΩ | |
| $R_{op}$ | 26.1 MΩ | — | |
| $R_{on}$ | 78.9 MΩ | — | |
| $R_{out}$ | 19.6 MΩ | 19.69 MΩ | |
| $A_0$ | 663k (116.4 dB) | 664k (116.4 dB) | |
| $A_{loaded}$ (10 MΩ) | 224k (107.0 dB) | 223.6k (107.0 dB) | |
| $f_p$ | 2.40 kHz | 2.51 kHz | |
| $V_S$ | — | 2.031 V | |
| $V_X$ | — | 7.567 V | |
| $V_Z$ | — | 6.880 V | |
| ICMR | 3.5–8 V | 3.5–8 V | |
| Unity-gain swing | — | 1.6–11.0 V | |

**Branch comparison.** The PMOS cascode branch is $26.1\,\text{M}\Omega$ and the NMOS branch is $78.9\,\text{M}\Omega$. The parallel result is dominated by the PMOS branch. The reason is $R_x=r_{o1}\parallel r_{o3}=17.15\,\text{k}\Omega$, which is much smaller than the NMOS cascode's source resistance $r_{o7}=45.8\,\text{k}\Omega$. If you want more gain, the first thing to fix is the PMOS cascode's source node: increase $r_{o1}$ and $r_{o3}$ (longer devices, cascoded load, or a higher-gain mirror), not the NMOS cascode.

### 7. Numericals

**Problem 1.** Design a folded cascode with $A_0>100\,\text{dB}$ and $R_{out}>10\,\text{M}\Omega$ at $I_{D1}=1\,\text{mA}$. Use the lesson model and choose the device lengths (or $\lambda$) and the cascode currents. Verify with ngspice.

**Problem 2.** The bias resistor is changed from 10 MΩ to 1 MΩ. Predict the loaded gain and the −3 dB pole before simulating. *Check:* $R_{eff}=1\,\text{M}\parallel19.69\,\text{M}=0.951\,\text{M}\Omega$, $A_{loaded}=664\,\text{k}\cdot1/(1+19.69)=32.1\,\text{k}$ (90.1 dB), and $f_p=1/(2\pi\cdot0.951\,\text{M}\cdot10\,\text{p})=16.7\,\text{kHz}$. The gain collapses and the pole moves up; a real CMFB circuit would not load the output this heavily.

**Problem 3.** Change $C_L$ from 10 pF to 100 pF. Predict the new pole. *Check:* $2.40\,\text{kHz}/10=240\,\text{Hz}$. Simulate and compare.

**Problem 4.** Tie the cascode bodies to the rails instead of their sources. Predict whether the gain rises or falls, and by roughly how much. *Hint:* the body effect reduces $g_{m5}$ and $g_{m9}$; the output resistance is proportional to those $g_m$ values. The gain falls. This is the real-IC case, and it is why the lesson's source-tied bodies are a bench simplification.

**Problem 5.** Find the output swing for a cascode saturation voltage of 0.2 V and a PMOS cascode saturation voltage of 0.3 V. *Check:* $V_{out,min}\approx0.2+0.2=0.4\,\text{V}$ and $V_{out,max}\approx12-0.3-0.3=11.4\,\text{V}$, before the input common-mode limit is considered. The measured buffer swing is smaller at the low end because the input pair runs out of range first.

**Problem 6.** The output bias resistor is removed and the output is left floating. What happens in the simulation, and what would happen on a real chip? *Answer:* the DC operating point is undefined; the simulator may find a rail or a meaningless high-impedance solution, and a real op-amp would drift. This is why a folded cascode needs CMFB.

> **Trap to avoid:** do not confuse the first-stage node resistance with the output resistance. The node $x$ sees $r_{o1}\parallel r_{o3}\approx17\,\text{k}\Omega$; the output sees the cascode-multiplied resistance, about 19.6 MΩ. The gain is $g_{m1}R_{out}$, not $g_{m1}(r_{o1}\parallel r_{o3})$. The latter is only about 580, which is the gain to the internal node, not the op-amp gain.

> **Trap to avoid:** the PMOS mirror current is $I_{D1}+I_{cas}$, not $I_{D1}$. If you bias M3 for 1 mA and the cascode pulls 1.1 mA, the mirror will force the input pair current to change, and the operating point will not match the hand calculation.

> **Trap to avoid:** the 10 MΩ bias resistor is not a generic “large resistor.” It is in parallel with a 19.7 MΩ output resistance, so it changes the gain by a factor of 2.97 and the pole by 1.6×. In a real design, the CMFB network has to be high impedance or the gain will be lost.

### Errata for Lesson 26

- **The 1.6 kHz pole was the external RC, not the loaded pole.** The earlier note used $1/(2\pi\cdot10\,\text{M}\cdot10\,\text{p})=1.59\,\text{kHz}$. The output resistance $R_{out}=19.69\,\text{M}\Omega$ is in parallel with the 10 MΩ bias resistor, so the correct loaded pole is **2.51 kHz** (hand 2.40 kHz). The 1.6 kHz figure is still useful as the “bias resistor alone” pole, but do not quote it as the op-amp's loaded −3 dB frequency. The intrinsic pole, with no bias resistor, is about 808 Hz.
- **The intrinsic gain estimate was 632k; the measured value is 664k.** The earlier estimate used a slightly different bias and a rounded $R_{out}$. The reference values here are $R_{out}=19.69\,\text{M}\Omega$, $g_{m1}=33.83\,\text{mS}$, and $A_0=664\,\text{k}$ (116.4 dB). The 632k number is within 5%, but use 664k for the comparison table.
- **Body effect.** The cascode bodies in the lesson netlist are tied to their sources. A real IC ties the NMOS cascode bodies to the substrate and the PMOS cascode bodies to the n-well. That reintroduces the body effect, lowers $g_{m5}$ and $g_{m9}$, and lowers the gain. If you build a transistor-level version on a real process, expect less gain than this lesson's 116 dB.
- **Output swing low end.** The 1.53 V low end from the 1–11 V DC sweep was a convergence artifact at the edge of the input common-mode range. The clean sweep starts at 1.6 V and gives less than 0.15 mV of error to 11.0 V. Do not use the 1.53 V endpoint as a hard output-stage limit.

---

# Lesson 27 — Output Stages: Class A, B, and AB

**Razavi *Fundamentals* §9.2; S&S §5.4 and §9.2.** The output stage is where the op-amp meets the load. It has to deliver current, swing close to the rails, and stay linear, all without wasting too much power. There is no single circuit that does all three well; class A, B, and AB are the three standard compromises.

### 1. Concept

An **emitter follower** (or source follower) is the usual output stage: it has a voltage gain near one and a current gain of $\beta+1$, so it transforms a high-impedance gain node into a low-impedance output. The question is how the output devices are biased.

- **Class A:** the output device conducts for the whole signal cycle. It is the most linear, but it burns the full bias current even with no signal. Efficiency is low (a few percent to about 25% for a resistively loaded stage, and up to 50% for a transformer-coupled stage).
- **Class B:** two complementary devices, each conducting for half the cycle. The quiescent current is zero, so the efficiency is high (up to 78.5% for a full sine), but the handoff at the zero crossing creates **crossover distortion**.
- **Class AB:** a small quiescent bias keeps both devices slightly on, so the handoff is smooth. The efficiency is close to class B, and the distortion is much lower. This is the standard audio power stage.

The lesson builds one of each and measures the same three things: output swing, distortion, and efficiency. The comparison is the point. A class A stage that looks clean on the scope may be wasting 96% of its supply power; a class B stage that looks efficient may have 12% THD; the class AB stage is the compromise that makes audio possible.

The output stage also has a **driver** problem. The bases of the output transistors draw current, and that current has to come from somewhere. In the lesson's class AB stage, the bias network is a pair of 1.1 kΩ resistors and two diodes. At 4 V peak the base current is about 4.6 mA, which is a large fraction of the 10 mA bias current; at 6 V peak it is 7.5 mA, the bias collapses, and the output clips. The output devices could deliver more; the driver cannot. This is the most important practical lesson in the chapter.

### 2. Hand derivation

**Quiescent bias (class AB).** Let the diode string have two drops $V_D$ and the output devices have base-emitter drops $V_{BE}$. The base-base voltage is

$V_{B1}-V_{B2}=2V_D.$

The emitter resistors carry the quiescent current:

$2V_D=V_{BE1}+V_{BE2}+I_Q(R_{E1}+R_{E2}).$

If $V_D\approx V_{BE}$, the emitter-resistor drop is small and the quiescent current is set by the small difference between the diode and transistor drops. That difference is exponentially sensitive to temperature and device matching, which is why a real class AB stage uses a $V_{BE}$ multiplier or a bias servo rather than two fixed diodes.

The bias resistors supply the diode current plus the base current:

$I_{R1}=\frac{V_{CC}-V_{B1}}{R_1}, \qquad I_{D}=I_{R1}-I_{B1}.$

At the quiescent point, $I_{B1}=I_{C1}/\beta$, so a high-beta device draws less base current and leaves more diode current. At the signal peak, the base current rises, the diode current falls, and the base-base voltage collapses. The maximum output current is therefore limited by the bias network, not just by the transistors.

**Output swing and gain.** For an emitter follower with emitter resistance $R_E$ and load $R_L$,

$A_v=\frac{(\beta+1)(R_E\parallel R_L)}{r_\pi+(\beta+1)(R_E\parallel R_L)}\approx1.$

The output sits one $V_{BE}$ below the base, and the emitter resistor drops $I_LR_E$. At a peak load current $I_{L,pk}$,

$V_{out,pk}\approx V_{in,pk}-V_{BE}-I_{L,pk}R_E.$

The base current at the peak is $I_{B,pk}=I_{L,pk}/(\beta+1)$. This is the current the driver must supply.

**Efficiency.** For a sine of peak amplitude $V_{pk}$ into $R_L$:

$P_L=\frac{V_{pk}^2}{2R_L}.$

The supply power depends on the topology:

- **Class A:** the bias current $I_Q$ flows from both rails (or from one rail through the device and the sink). With a split supply and a current sink,

$P_{supply}\approx2V_{CC}I_Q, \qquad \eta_A=\frac{V_{pk}^2}{4R_LV_{CC}I_Q}.$

The maximum efficiency for a sine is reached when $V_{pk}=V_{CC}$ and $I_Q=V_{CC}/R_L$, giving $\eta_{A,max}=25\%$ for a resistively loaded emitter follower (50% for a transformer-coupled stage).

- **Class B:** each device conducts for half the cycle. The average supply current is $2V_{pk}/(\pi R_L)$, so

$P_{supply}=\frac{2V_{CC}V_{pk}}{\pi R_L}, \qquad \eta_B=\frac{\pi}{4}\frac{V_{pk}}{V_{CC}}.$

The maximum is $\pi/4=78.5\%$ at $V_{pk}=V_{CC}$.

- **Class AB:** the efficiency is close to class B, with a small extra quiescent term:

$P_{supply}\approx\frac{2V_{CC}V_{pk}}{\pi R_L}+2V_{CC}I_Q.$

At small output the quiescent term dominates and the efficiency is poor; at large output the class B term dominates.

**Distortion.** Crossover distortion in class B is a dead zone around $v_{in}=0$: neither device conducts until the input exceeds a $V_{BE}$. The result is a flat spot in the output waveform and a train of odd harmonics. Class AB biases both devices on, so the handoff is smooth; the residual distortion comes from the nonlinear $g_m$ and the bias collapse at large signal. In a SPICE transient, compute THD with an FFT over an integer number of cycles. Do not trust a visual “looks like a sine” judgment.

**Thermal.** The instantaneous device dissipation is $v_{CE}i_C$. For a class B stage, the worst case is not at the peak; it is at $V_{pk}=2V_{CC}/\pi$, where the device dissipation is

$P_{D,max}\approx\frac{V_{CC}^2}{\pi^2R_L}.$

For $V_{CC}=12\,\text{V}$ and $R_L=8\,\Omega$, that is about 1.8 W per device. Add the class AB bias and a safety factor. A 250 mA class A stage with 12 V across the output device dissipates 3 W at idle; it needs a heat sink even before it produces any audio.

**Assumptions:** active region, matched complementary devices, negligible switching time, resistive load, and a driver that can supply the peak base current. The lesson's 1 kHz sine is slow compared with the transistor $f_T$, so the capacitances are not the limit; the bias network and the thermal design are.

### 3. Worked numerical example

Use the three reference netlists: `ab4.cir` (class AB, 1.1 kΩ bias resistors, 4 V peak input), `b1.cir` (class B, no bias diodes), and `a1.cir` (class A, 250 mA current sink, 2 V peak input). All use $\pm12\,\text{V}$ supplies and an 8 Ω load.

**Class AB operating point:**

- Quiescent supply current: $20.286\,\text{mA}$ total, so about $10.14\,\text{mA}$ per output device.
- Bias resistor current: $(12-0.70)/1.1\,\text{k}\approx10.3\,\text{mA}$.
- Base current at idle: $10.14\,\text{mA}/100\approx0.10\,\text{mA}$.
- Diode current: about $10.2\,\text{mA}$.
- Quiescent device dissipation: about $12\,\text{V}\cdot10.14\,\text{mA}=0.12\,\text{W}$ per device.

**Class AB large signal (4 V peak input, 1 kHz):**

- Output peak: **3.720 V**
- Load current peak: $3.720/8=465\,\text{mA}$
- Base current peak: $465\,\text{mA}/101=4.6\,\text{mA}$
- Load power: $3.720^2/(2\cdot8)=0.860\,\text{W}$
- Supply power: $3.754\,\text{W}$
- Efficiency: $0.860/3.754=22.9\%$
- THD: **0.55%**

The output is 3.72 V for a 4 V input: the 0.28 V difference is the base-emitter drop plus the emitter-resistor drop plus the bias-network compression. The base current at the peak is 4.6 mA, which is 45% of the 10.14 mA quiescent current. The bias network is already working hard at 4 V peak. At 6 V peak the base current is about 7.5 mA, the diode current collapses, and the output clips; that is a driver limitation, not an output-device limitation.

**Class B large signal (4 V peak input, 1 kHz):**

- Output peak: **3.073 V**
- Load current peak: $3.073/8=384\,\text{mA}$
- Load power: $3.073^2/(2\cdot8)=0.590\,\text{W}$ by the sine formula; the measured RMS power is **0.526 W** because the waveform is distorted.
- Supply power: $2.584\,\text{W}$
- Efficiency: **20.3%**
- THD: **11.91%**

The class B output is lower than the class AB output because the crossover dead zone loses part of the cycle. The efficiency is slightly lower than the class AB value at this amplitude, even though the quiescent current is zero, because the distorted waveform has less fundamental content and the supply current is not a clean half-sine. At a higher amplitude the class B efficiency would approach the class AB value; at this amplitude the distortion is the dominant problem.

**Class A large signal (2 V peak input, 1 kHz, 250 mA bias):**

- Output peak at the load: **1.928 V** (the emitter waveform is 1.945 V peak; the coupling capacitor and the load set the load waveform).
- Load current peak: $1.928/8=241\,\text{mA}$, just below the 250 mA bias.
- Load power: $1.928^2/(2\cdot8)=0.232\,\text{W}$; measured **0.234 W**.
- Supply power: **5.969 W** (the quiescent value is $24\,\text{V}\cdot250\,\text{mA}=6.0\,\text{W}$).
- Efficiency: **3.9%**
- THD: **0.86%**

The class A stage is the cleanest of the three at this amplitude, but it wastes about 96% of the supply power. The maximum sine efficiency for this bias is only about 4.2%: the 250 mA bias sets a 2 V peak into 8 Ω, and the quiescent supply power is 6 W. A class A stage is useful for small-signal or low-power work, not for a loudspeaker.

**Theoretical efficiency checks:**

| Stage | Formula | Predicted | Measured |
|---|---|---|---|
| Class AB | $(\pi/4)(V_{pk}/V_{CC})$ | $0.785(3.720/12)=24.3\%$ | 22.9% |
| Class B | $(\pi/4)(V_{pk}/V_{CC})$ | $0.785(3.073/12)=20.1\%$ | 20.3% |
| Class A | $V_{pk}^2/(4R_LV_{CC}I_Q)$ | $1.928^2/(4\cdot8\cdot12\cdot0.25)=3.87\%$ | 3.9% |

The class AB measurement is below the ideal class B formula because the quiescent current adds supply power and the waveform is not a perfect sine. The class B measurement is close to the formula because the stage is truly class B at this amplitude. The class A measurement matches the bias-limited formula almost exactly.

**Predicted summary:**

| Quantity | Class A | Class B | Class AB |
|---|---|---|---|
| Bias current | 250 mA | 0 | 20.3 mA total |
| Input peak | 2 V | 4 V | 4 V |
| Output peak | 1.93 V | 3.07 V | 3.72 V |
| Load power | 0.234 W | 0.526 W | 0.860 W |
| Supply power | 5.969 W | 2.584 W | 3.754 W |
| Efficiency | 3.9% | 20.3% | 22.9% |
| THD | 0.86% | 11.91% | 0.55% |

### 4. Circuit

**Class AB (`ab4.cir`):**

```ngspice
* Lesson 27 class AB output stage, 10 mA bias
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN mid 0 SIN(0 4 1k)
Q1 vcc b1 e1 QN3904
Q2 vee b2 e2 QP3906
RE1 e1 out 0.22
RE2 e2 out 0.22
VSENSE out outl DC 0
RL outl 0 8
D1 b1 mid DAB
D2 mid b2 DAB
R1 vcc b1 1.1k
R2 b2 vee 1.1k
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
.model QP3906 PNP(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
.model DAB D(Is=1e-14 N=1)
.control
op
print all
tran 1u 4m 0 1u
setplot tran1
wrdata ab4_tran.txt v(out) v(mid) i(VCC) i(VEE)
.endc
.end
```

![Schematic — Lesson 27: class AB output stage, 10 mA bias](../figures/lesson27-class-ab-output-stage-10-ma-bias.png)

![Plot — Class AB output stage, 10 mA bias](../graphs/ab4_tran.png)

**Class B (`b1.cir`):** the same output devices and emitter resistors, but the bases are tied directly to the input; the diodes and bias resistors are removed:

```ngspice
* Lesson 27 class B output stage
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN mid 0 SIN(0 4 1k)
Q1 vcc mid e1 QN3904
Q2 vee mid e2 QP3906
RE1 e1 out 0.22
RE2 e2 out 0.22
VSENSE out outl DC 0
RL outl 0 8
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
.model QP3906 PNP(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
.model DAB D(Is=1e-14 N=1)
.control
op
tran 1u 4m 0 1u
setplot tran1
wrdata b_tran.txt v(out) v(mid) i(VCC) i(VEE)
.endc
.end
```

![Schematic — Lesson 27: class B output stage](../figures/lesson27-class-b-output-stage.png)

![Plot — Class B output stage](../graphs/b_tran.png)

**Class A (`a1.cir`):**

```ngspice
* Lesson 27 class A emitter follower, 250 mA bias
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN base 0 SIN(0 2 1k)
Q1 vcc base out QN3904
ISINK out vee DC 250m
CCOUP out load 1000u
RL load 0 8
VSENSE load loadl DC 0
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
.control
op
print all
tran 5u 20m 0 5u
setplot tran1
wrdata a_tran.txt v(out) v(base) v(load) i(VCC) i(VEE)
.endc
.end
```

![Schematic — Lesson 27: class A emitter follower, 250 mA bias](../figures/lesson27-class-a-emitter-follower-250-ma-bias.png)

![Plot — Class A emitter follower, 250 mA bias](../graphs/a_tran.png)

**Notes on the connections:**

- The class AB bias diodes are between the two bases, with the input at the midpoint. The diodes are the “bias spreader”; they set the base-base voltage to about two diode drops. A real amplifier replaces them with a $V_{BE}$ multiplier so the bias can be adjusted and temperature-compensated.
- The 0.22 Ω emitter resistors are current-sharing and thermal-stability resistors. They also set the quiescent current in combination with the diode string. Do not remove them in a real build; the transistor $V_{BE}$ mismatch will otherwise cause one device to hog the current.
- The 0 V source `VSENSE` is a current-sense helper. In these transient runs, `i(VSENSE)` is unreliable; compute the load current as $v(out)/8$ or use the supply currents. The lesson uses the supply currents for efficiency.
- The class A stage is AC-coupled through a 1000 µF capacitor. The capacitor is large enough that its impedance at 1 kHz (0.16 Ω) is negligible compared with 8 Ω, but it blocks the DC emitter voltage. In a real build, the capacitor also sets a low-frequency pole with the load.

### 5. Analysis commands

Run the class AB bench:

```bash
ngspice -b ab4.cir > ab4.log 2>&1
```

Check the operating point: `out≈0 V`, `vcc#branch≈-20.3 mA`, `vee#branch≈+20.3 mA`. The total quiescent current is 20.3 mA, so each output device carries about 10.1 mA. Then look at the transient: the output should be a 3.72 V peak sine at 1 kHz. If the output is clipped or flat-topped, check the bias resistors and the diode string.

Compute the THD and efficiency with Python. The `wrdata` file has the columns `time, v(out), time, v(mid), time, i(VCC), time, i(VEE)`:

```python
import numpy as np

D = np.loadtxt("ab4_tran.txt")
t = D[:, 0]
vout = D[:, 1]
ivcc = D[:, 5]
ivee = D[:, 7]

# last two cycles, 1 kHz
m = (t >= 2e-3) & (t <= 4e-3)
tt, vv = t[m], vout[m]
N = 8192
tu = np.linspace(tt[0], tt[-1], N, endpoint=False)
vu = np.interp(tu, tt, vv)
x = vu - vu.mean()
X = np.fft.rfft(x)
f = np.fft.rfftfreq(N, tu[1] - tu[0])
mag = np.abs(X)
k0 = np.argmin(abs(f - 1e3))
fund = mag[k0]
thd = np.sqrt(sum(mag[np.argmin(abs(f - h*1e3))]**2
                  for h in range(2, 21))) / fund
p_load = np.mean(vv**2) / 8
p_supply = np.mean(12*np.abs(ivcc[m]) + 12*np.abs(ivee[m]))
print(thd*100, p_load, p_supply, 100*p_load/p_supply)
```

The reference values are THD 0.55%, $P_L=0.860\,\text{W}$, $P_{supply}=3.754\,\text{W}$, and efficiency 22.9%. If your THD is very different, check that you are using an integer number of cycles and no window. If your efficiency is off by a factor of two, check the sign of the supply currents and whether you are averaging $|i|$ or $i$.

Run the class B and class A benches the same way. The class B output should be about 3.07 V peak with visible crossover distortion; the class A output should be about 1.93 V peak at the load, with a clean sine and a large supply current.

**Bias sweep.** Change the class AB bias resistors from 1.1 kΩ to 2.2 kΩ and re-run. Predict what happens to the quiescent current and the distortion. *Check:* the bias current falls, the output devices are closer to class B, and the THD rises. Then change the input amplitude from 4 V to 6 V and re-run: the output clips because the base current collapses the bias. This is the driver limitation, not a transistor limitation.

**Thermal check.** In the class A run, the supply power is about 6 W at idle. The output device carries 250 mA with about 12 V across it, so it dissipates about 3 W. A TO-92 package without a heat sink has a thermal resistance of roughly 200 °C/W, so 3 W would destroy it. The lesson is simulation-only for a reason; a real class A stage needs a power package and a heat sink.

### 6. Comparison table

| Quantity | Class A | Class B | Class AB |
|---|---|---|---|
| Quiescent current | 250 mA | 0 | 20.3 mA total |
| Output peak (4 V or 2 V input) | 1.93 V | 3.07 V | 3.72 V |
| Load power | 0.234 W | 0.526 W | 0.860 W |
| Supply power | 5.969 W | 2.584 W | 3.754 W |
| Efficiency | 3.9% | 20.3% | 22.9% |
| THD (1 kHz) | 0.86% | 11.91% | 0.55% |
| Conduction angle | 360° | 180° | slightly more than 180° |
| Main problem | waste heat | crossover distortion | bias/driver limit |
| Best use | small-signal, low power | cheap, high efficiency | audio power |

**What the table says.** The class A stage is the most linear but the least efficient. The class B stage is the most efficient at this amplitude but has unacceptable distortion for audio. The class AB stage gets most of the class B efficiency with a small fraction of the distortion. The 0.55% THD is not “perfect,” but it is a useful audio level; the 11.91% class B distortion is not.

**The driver is the hidden limit.** The class AB output devices could deliver more than 3.72 V peak, but the 1.1 kΩ bias network cannot supply the base current at 6 V peak. A real design uses a $V_{BE}$ multiplier with a buffer, or a driver stage that can source the peak base current. If you increase the bias resistors to 2.2 kΩ, the quiescent current falls and the distortion rises; if you decrease them, the bias current rises and the devices run hotter. The 1.1 kΩ value is a compromise for this 8 Ω, 4 V peak bench.

**Thermal numbers.** At full class B output, the worst-case device dissipation is about $V_{CC}^2/(\pi^2R_L)=144/(\pi^2\cdot8)=1.82\,\text{W}$ per device. The class AB bias adds about 0.12 W at idle. A 2 W per device design needs a heat sink; a 3 W class A device needs a bigger one. The lesson's simulation does not model thermal runaway, but the real class AB bias network does: as the output devices heat up, their $V_{BE}$ falls, the quiescent current rises, and the devices heat further. The emitter resistors and a temperature-compensated bias network are the fix.

### 7. Numericals

**Problem 1.** Design a class AB output stage that delivers 10 W into 8 Ω with $\pm18\,\text{V}$ supplies. Choose the output devices, the emitter resistors, and the quiescent current. Estimate the peak base current and the bias-network current. *Check:* $V_{pk}=\sqrt{2\cdot10\cdot8}=12.65\,\text{V}$, $I_{pk}=1.58\,\text{A}$, $I_{B,pk}\approx15.8\,\text{mA}$ for $\beta=100$. The bias network must supply at least 20–30 mA, not 10 mA. The worst-case device dissipation is $18^2/(\pi^2\cdot8)=4.1\,\text{W}$ per device; use a heat sink.

**Problem 2.** For the lesson's class AB stage, find the maximum input peak before the bias network collapses. *Hint:* the base current at the peak is $V_{pk}/(8\cdot101)$; the bias resistor current is about 10.3 mA; the diode current must stay positive. Set $I_{B,pk}\approx10\,\text{mA}$ and solve. *Check:* $V_{pk}\approx10\,\text{mA}\cdot8\cdot101=8.1\,\text{V}$, but the output cannot reach that because the input is only 4 V and the supply is 12 V. The real limit in the lesson is the 4 V input and the 0.28 V drop; the 6 V clipping test shows the bias collapsing before the output devices saturate.

**Problem 3.** A class A stage has a 500 mA bias and $\pm15\,\text{V}$ supplies. What is the maximum sine power into 8 Ω, and the efficiency at that power? *Check:* $V_{pk}=I_Q R_L=4\,\text{V}$, $P_L=4^2/16=1\,\text{W}$, $P_{supply}=30\cdot0.5=15\,\text{W}$, $\eta=6.7\%$.

**Problem 4.** A class B stage delivers a 10 V peak into 8 Ω from $\pm15\,\text{V}$ supplies. Find the load power, the supply power, the efficiency, and the worst-case device dissipation. *Check:* $P_L=100/16=6.25\,\text{W}$, $P_{supply}=2\cdot15\cdot10/(\pi\cdot8)=11.94\,\text{W}$, $\eta=52.3\%$, $P_{D,max}=15^2/(\pi^2\cdot8)=2.85\,\text{W}$ per device.

**Problem 5.** The class AB bias diodes are replaced by a $V_{BE}$ multiplier with a adjustable ratio. What is the advantage, and what new failure mode does it introduce? *Answer:* the multiplier lets you set the quiescent current and compensate temperature; the failure mode is a bad wiper/open pot that turns the bias too high and destroys the output devices. Use a fixed resistor network with a small trim, not a bare potentiometer.

> **Trap to avoid:** the class AB quiescent current is not set by the 1.1 kΩ resistors alone. It is set by the difference between the diode drops and the transistor $V_{BE}$ drops, which is exponentially sensitive. A small change in temperature or a different diode model can change the quiescent current by a large factor. In a real build, measure the quiescent current and adjust the bias; do not assume the simulation's 20.3 mA will repeat.

> **Trap to avoid:** the output peak is not the input peak minus one $V_{BE}$ only. The emitter resistor, the base current, and the bias-network compression all subtract. At 4 V input the output is 3.72 V; at 6 V input the bias collapses and the output clips. If you use a stiff voltage source at the input and a weak bias network, the driver, not the output device, sets the limit.

> **Trap to avoid:** do not compute efficiency from `i(RL)`. In these transient plots the current through the load resistor is not reliably available. Use $v(out)^2/R$ for the load power and the supply currents for the input power. If you use the wrong sign or forget the absolute value, you can get an efficiency greater than 100%.

### Errata for Lesson 27

- **THD values were rounded.** The earlier note quoted about 0.6% for the class AB stage and about 0.83% for the class A stage. The FFT over two cycles gives **0.55%** for class AB, **0.86%** for class A, and **11.91%** for class B. The differences are small, but the comparison table should use the same FFT method for all three.
- **The class AB quiescent current is a total, not per device.** The 20.3 mA is the total supply current; each output device carries about 10.1 mA. If you compare it with a datasheet “quiescent current per channel,” read the definition carefully.
- **The 6 V peak clipping is a driver limitation.** The output devices and the ±12 V supplies could deliver more than 3.72 V peak, but the 1.1 kΩ bias network cannot supply the peak base current at 6 V. Do not “fix” this by increasing the supply or changing the output devices; fix the driver/bias network.
- **The class A output is measured at the load, not the emitter.** The emitter waveform is about 1.945 V peak, and the AC-coupled load waveform is about 1.928 V peak. The difference is the coupling capacitor and the load divider. Use the load waveform for the load power and efficiency.
- **Thermal runaway is not modeled.** The lesson's BJT model has a fixed $V_{BE}$ and no self-heating. A real class AB stage’s quiescent current rises with temperature unless the bias network is compensated. The 0.22 Ω emitter resistors help, but they are not a complete thermal design.

---

# Lesson 28 — Frequency Response and Stability: Poles, Phase Margin, and Capacitive Loads

**Razavi *Fundamentals* §12.1–§12.4; S&S §9.2–9.4 and §10.1–10.3.** An op-amp with 118 dB of DC gain is useless if it oscillates when you connect feedback. This lesson measures the open-loop gain, finds the unity-gain frequency and phase margin, closes the loop at gain 10 and unity gain, and then loads the output with 10 pF, 10 nF, and 100 nF. The small-signal AC response and the large-signal step response tell different stories, and both matter.

### 1. Concept

An op-amp is a high-gain amplifier with a dominant pole. The open-loop gain is approximately

$A(s)=\frac{A_0}{1+s/\omega_{p1}}.$

At low frequency the gain is $A_0$; above the dominant pole it falls at 20 dB/decade. The **unity-gain frequency** (UGF, also called the gain-bandwidth product) is where $|A|=1$. For a single-pole op-amp, $\text{UGF}=A_0f_{p1}$.

When you close the loop with a feedback factor $\beta$, the loop gain is $A\beta$. The closed-loop gain is $1/\beta$ at low frequency, and the closed-loop bandwidth is approximately $\text{UGF}\cdot\beta=\text{UGF}/(1+R_F/R_G)$. A gain-10 stage therefore has about one-tenth the UGF, and a unity-gain buffer has the full UGF.

**Phase margin** is the safety margin against oscillation. For a negative-feedback loop, the loop gain must not reach 0 dB with 360° of phase shift (or, in the inverting-op-amp convention, the open-loop phase must not reach 0° at the UGF). The phase margin is

$\text{PM}=180^\circ-\text{phase lag at the UGF}.$

For the inverting op-amp used in this lesson, the open-loop gain has a DC phase of 180°. At the UGF the absolute phase is 94.5°, so the loop phase is $94.5^\circ-180^\circ=-85.5^\circ$, and the phase margin is $180^\circ-85.5^\circ=94.5^\circ$. The **85.5° is the phase lag, not the margin**. This is the convention used throughout the batch; state it explicitly whenever you quote a margin.

The second pole, the right-half-plane (RHP) zero, and the load capacitance all add phase lag and reduce the margin. The RHP zero comes from the Miller capacitor: it feeds the input signal forward to the output, and its phase lag is unavoidable. A nulling resistor $R_Z$ in series with the Miller capacitor moves the zero to the left half-plane or to infinity; choosing $R_Z\approx1/g_{m2}$ is the usual fix.

A capacitive load adds another pole at the output:

$f_{p,out}\approx\frac{1}{2\pi R_{out}C_L}.$

The output resistance of the two-stage op-amp is roughly $1/(g_{m5}+g_{m6})$, which is small (tens of ohms), so the load pole is high for 10 pF and low for 100 nF. The load pole reduces the phase margin, increases the closed-loop peaking, and can make a unity-gain buffer ring or oscillate. The large-signal effect is even worse: the output stage's current sink has to discharge $C_L$, and a 1 mA sink into 100 nF gives a falling slew rate of only $1\,\text{mA}/100\,\text{nF}=0.01\,\text{V}/\mu\text{s}$, so a 1 V fall takes about 100 µs. The AC peaking at 166 kHz does not tell you that; the step response does.

**What to measure:** open-loop gain and phase, UGF, phase margin, closed-loop −3 dB and peaking at gain 10, unity-gain buffer peaking, and the step response with a slow edge (so the slew rate does not mask the small-signal settling). Compare the AC and transient results; if they disagree, find the large-signal limit.

### 2. Hand derivation

**Open-loop gain.** From Lesson 25, the first stage has $A_1=g_{m1}R_1$ and the second stage has $A_2=g_{m2}R_2$, with $R_1=r_{o1}\parallel r_{o3}$ and $R_2=r_{o5}\parallel r_{o6}$. The DC gain is

$A_0=A_1A_2=g_{m1}R_1g_{m2}R_2.$

**Dominant pole and UGF.** The Miller capacitor $C_C$ makes the first-stage pole

$f_{p1}\approx\frac{1}{2\pi R_1C_CA_2}.$

The unity-gain frequency is

$\text{UGF}\approx\frac{g_{m1}}{2\pi C_C}.$

The approximation assumes the second pole is well above the UGF and the zero is negligible. The reference values are $g_{m1}=34.46\,\text{mS}$, $C_C=1\,\text{nF}$, so $\text{UGF}=5.48\,\text{MHz}$; the simulated value is 5.49 MHz.

**Second pole.** The second stage's output pole is

$f_{p2}\approx\frac{g_{m2}}{2\pi C_L}.$

For $g_{m2}=32.38\,\text{mS}$ and $C_L=10\,\text{pF}$, this is 515 MHz. The actual phase at the UGF is not set by this ideal pole alone; the output resistance, the pad capacitance, and the Miller loop all contribute. The measured phase at the UGF is 94.5°, which is the number to use.

**RHP zero and nulling resistor.** The Miller capacitor creates a zero at

$f_z=\frac{g_{m2}}{2\pi C_C}.$

For $g_{m2}=32.38\,\text{mS}$ and $C_C=1\,\text{nF}$, $f_z=5.15\,\text{MHz}$, close to the UGF. Without a nulling resistor, this zero adds phase lag and reduces the margin. A resistor $R_Z$ in series with $C_C$ moves the zero to

$f_z=\frac{1}{2\pi C_C\left(R_Z-1/g_{m2}\right)}.$

The series resistor cancels the feedforward path when $R_Z=1/g_{m2}\approx31\,\Omega$: the numerator $1-sC_C/g_{m2}$ cancels and the zero is pushed to infinity (it does not become a 5.13 MHz LHP zero). With the practical $R_Z=31\,\Omega$ the zero is nearly cancelled; any small residual is far above the UGF, leaving the measured 94.5° phase margin. Do not use $1/(2\pi R_ZC_C)$ here — that is the formula for a different (lead) network, not for a nulling resistor in series with a Miller capacitor.

**Closed-loop bandwidth.** For a non-inverting gain $K=1+R_F/R_G$, the feedback factor is $\beta=1/K$, and the closed-loop −3 dB frequency is approximately

$f_{-3\,\text{dB}}\approx\frac{\text{UGF}}{K}=\text{UGF}\cdot\beta.$

For $K=10$ and UGF 5.49 MHz, this is 549 kHz. The measured value is 549.5 kHz. The gain-10 phase margin is evaluated at the loop crossover, where $|A\beta|=1$; for a single-pole op-amp this is the same as the closed-loop −3 dB, but with a second pole and a zero the two are close, not identical. The reference gain-10 PM is 90.8°.

**Capacitive load.** The output pole is

$f_{p,out}=\frac{1}{2\pi R_{out}C_L}.$

The two-stage op-amp's output resistance is about $1/(g_{m5}+g_{m6})\approx1/(32\,\text{mS}+32\,\text{mS})=15.6\,\Omega$. For $C_L=10\,\text{nF}$, $f_{p,out}=1.02\,\text{MHz}$; for $100\,\text{nF}$, $102\,\text{kHz}$. The pole moves down as the load capacitor grows, and the loop phase at the crossover falls. The closed-loop peaking grows from 0 dB at 10 pF to 1.07 dB at 10 nF to 9.05 dB at 100 nF (gain 10); the unity-gain buffer with 100 nF peaks at 18.37 dB.

**Large-signal fall.** The output stage's NMOS sink current is about 1 mA. Discharging a capacitor $C_L$ at a fixed current gives

$\frac{dV}{dt}=\frac{I}{C_L}.$

For 100 nF and 1 mA, the falling slew rate is 0.01 V/µs, so a 1 V fall takes 100 µs. For 10 nF it is 0.1 V/µs (10 µs for 1 V), and for 10 pF it is 100 V/µs (10 ns for 1 V). The positive edge is usually faster because the PMOS output device can source more current, but it is also limited by the input stage and the compensation. This asymmetry is why a step response can look clean on the rising edge and terrible on the falling edge.

**Assumptions:** the op-amp is in negative feedback, the input is small enough that the slew rate is not the limit for the AC measurement, the load is purely capacitive, and the output stage's quiescent current is the sink current. The lesson's step uses a 0.1 V input (1 V output) to stay in the small-signal region for the 10 pF and 10 nF cases; the 100 nF case is large-signal because the sink current cannot keep up.

### 3. Worked numerical example

Use the Lesson 25 two-stage op-amp: $g_{m1}=34.46\,\text{mS}$, $R_1=26.9\,\text{k}\Omega$, $A_1=927$, $g_{m2}=32.38\,\text{mS}$, $R_2=26.9\,\text{k}\Omega$, $A_2=872$, $C_C=1\,\text{nF}$, $R_Z=31\,\Omega$.

**Open-loop:**

- $A_0=927\cdot872=808\,\text{k}$ (118.1 dB) by hand; the reference simulation gives **827.6 k** (118.36 dB).
- $f_{p1}=1/(2\pi\cdot26.9\,\text{k}\cdot1\,\text{n}\cdot872)=6.8\,\text{Hz}$.
- $\text{UGF}=34.46\,\text{m}/(2\pi\cdot1\,\text{n})=5.48\,\text{MHz}$; measured **5.49 MHz**.
- Phase at the UGF: **94.5° absolute**. The loop phase is $-85.5°$, so the phase margin is **94.5°**; the phase lag is **85.5°**.
- RHP zero without $R_Z$: $32.38\,\text{m}/(2\pi\cdot1\,\text{n})=5.15\,\text{MHz}$.
- Nulling resistor $R_Z=31\,\Omega\approx1/g_{m2}$: zero pushed toward infinity (near-cancelled), not a 5.13 MHz LHP zero.

**Gain-10 closed loop, $C_L=10\,\text{pF}$:**

- $K=1+90\,\text{k}/10\,\text{k}=10$.
- Closed-loop −3 dB: **549.5 kHz** (hand: 5.49 MHz/10 = 549 kHz).
- Peaking: **0 dB** (no peaking).
- Phase margin: **90.8°**.

**Gain-10 closed loop, $C_L=10\,\text{nF}$:**

- Closed-loop −3 dB: **724.4 kHz**.
- Peaking: **1.07 dB at 380 kHz**.
- Phase margin: **52.8°**.

**Gain-10 closed loop, $C_L=100\,\text{nF}$:**

- Closed-loop −3 dB: **275.4 kHz**.
- Peaking: **9.05 dB at 166 kHz**.
- Phase margin: **19.8°**.

**Unity-gain buffer, $C_L=100\,\text{nF}$:**

- Peaking: **18.37 dB at 549.5 kHz**.
- Phase at the peak: −82.9°.
- Open-loop $C_L=100\,\text{nF}$ UGF: 551.8 kHz; phase at that UGF: 6.9°. The unity-gain buffer's phase margin is about **6.9°**, consistent with the 18.37 dB peaking. The 6.7° in the earlier note is the same result rounded.

**Open-loop capacitive-load trend:**

| $C_L$ | UGF | Phase at UGF | PM (unity-gain loop) |
|---|---|---|---|
| 10 pF | 5.49 MHz | 94.5° | 94.5° |
| 1 nF | 4.33 MHz | 56.3° | 56.3° |
| 10 nF | 1.71 MHz | 19.9° | 19.9° |
| 100 nF | 552 kHz | 6.9° | 6.9° |

This table is the cleanest way to see the load effect: the UGF falls and the phase at the UGF collapses as the capacitor grows. The gain-10 closed-loop table is a different feedback configuration; do not mix the two PM columns.

**Step response.** The step bench uses a 0.1 V input step with a 1 µs edge and a gain of 10, so the output step is 1 V. The output starts at 4 V and steps to 5 V. The measured values are:

| $C_L$ | Rise overshoot | Fall undershoot | 1% settling |
|---|---|---|---|
| 10 pF | 0% | 0% | about 2 µs |
| 10 nF | 1.47% | 33.1% | 2.2 µs rise, 15.1 µs fall |
| 100 nF | 14.3% | not reached | >17 µs; still 0.878 V high |

The 100 nF case needs explanation. The output peaks at 5.143 V, not 5.0 V; that is a **14.3% overshoot** relative to the true 1 V step. The earlier note's 4.96% used the still-settling 9–12 µs average (5.089 V) as the final value, which understates the overshoot. The falling edge starts at 13 µs; the output is still 4.878 V at 30 µs, which is **0.878 V above the 4.0 V final**. It has not reached the low state at all in the 17 µs after the edge. The 1 mA sink current into 100 nF predicts a 0.01 V/µs fall, or about 100 µs for 1 V; the 30 µs simulation window is far too short. The 100 nF “9 µs settling” in the earlier note is not supported by the waveform.

For 10 nF, the sink current predicts 0.1 V/µs, or 10 µs for 1 V. The measured 15.1 µs fall settling is consistent with the slew limit plus the loop ringing. The 33.1% undershoot is a large-signal effect; the small-signal AC peaking at 380 kHz is only 1.07 dB, but the falling edge drives the output stage into its current limit and the loop overshoots on the way back.

For 10 pF, the sink current is fast compared with the loop, and the step is clean: no overshoot, about 2 µs settling. This is the “textbook” case.

**Predicted summary:**

| Quantity | Hand | Reference sim | Difference |
|---|---|---|---|
| $A_0$ | 808k (118.1 dB) | 827.6k (118.36 dB) | 2% |
| $f_{p1}$ | 6.8 Hz | — | — |
| UGF | 5.48 MHz | 5.49 MHz | <1% |
| Phase at UGF | — | 94.5° | — |
| Phase margin (inverting convention) | — | 94.5° | — |
| Phase lag | — | 85.5° | — |
| Gain-10 −3 dB, 10 pF | 549 kHz | 549.5 kHz | <1% |
| Gain-10 PM, 10 pF | — | 90.8° | — |
| Gain-10 peaking, 10 nF | — | 1.07 dB | — |
| Gain-10 PM, 10 nF | — | 52.8° | — |
| Gain-10 peaking, 100 nF | — | 9.05 dB | — |
| Gain-10 PM, 100 nF | — | 19.8° | — |
| Unity-gain peaking, 100 nF | — | 18.37 dB | — |
| Unity-gain PM, 100 nF | — | ~6.9° | — |

### 4. Circuit

**Open-loop AC (`ol10p.cir`):**

```ngspice
* Lesson 28 open-loop op-amp with CL=10p
VDD vdd 0 DC 12
V1  in1 0 DC 4 AC 0.5
V2  in2 0 DC 4 AC -0.5
M1  d1 in1 s 0 MNMOS
M2  d2 in2 s 0 MNMOS
M3  d1 d1 vdd vdd MPPMOS
M4  d2 d1 vdd vdd MPPMOS
M5  out d2 vdd vdd MPPMOS
M6  out nb 0 0 MNMOS
VBIAS nb 0 DC 1.5628
RTAIL s 0 1k
RBIAS out 0 1G
RZ  d2 nz 31
CC  nz out 1n
CL  out 0 10p
.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.control
op
ac dec 50 0.1 100Meg
setplot ac1
wrdata ol10p_ac.txt v(out)
.endc
.end
```

![Schematic — Lesson 28: open-loop op-amp with CL=10p](../figures/lesson28-open-loop-op-amp-with-cl-10p.png)

![Plot — Open-loop op-amp with CL = 10 pF](../graphs/ol10p_ac.png)

The 1 GΩ resistor is a simulation helper that defines the open-loop output DC point. Without it, the output is a high-impedance node and the operating point is undefined. A real op-amp uses its own bias/CMFB network.

**Gain-10 closed loop (`cl_ac.cir`):**

```ngspice
* Lesson 28 two-stage op-amp, non-inverting gain 10
VDD vdd 0 DC 12
VIN in2 0 DC 4 AC 1m
VREF ref 0 DC 4
M1 d1 in1 s 0 MNMOS
M2 d2 in2 s 0 MNMOS
M3 d1 d1 vdd vdd MPPMOS
M4 d2 d1 vdd vdd MPPMOS
M5 out d2 vdd vdd MPPMOS
M6 out nb 0 0 MNMOS
VBIAS nb 0 DC 1.5628
RTAIL s 0 1k
RF out in1 90k
RG in1 ref 10k
RZ d2 nz 31
CC nz out 1n
CL out 0 10p
.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.control
op
print all
ac dec 50 0.1 100Meg
setplot ac1
wrdata cl_ac_10p.txt v(out) v(in1)
.endc
.end
```

![Schematic — Lesson 28: two-stage op-amp, non-inverting gain 10](../figures/lesson28-two-stage-op-amp-non-inverting-gain-10.png)

![Plot — Two-stage op-amp, non-inverting gain 10, AC](../graphs/cl_ac_10p.png)

Change `CL` to 10 nF or 100 nF and change the output filename to get the other two cases.

**Unity-gain buffer (`buf100n_ac.cir`):**

```ngspice
* Lesson 28 unity-gain buffer, AC, CL=100n
VDD vdd 0 DC 12
VIN in2 0 DC 4 AC 1m
VREF ref 0 DC 4
M1 d1 out s 0 MNMOS
M2 d2 in2 s 0 MNMOS
M3 d1 d1 vdd vdd MPPMOS
M4 d2 d1 vdd vdd MPPMOS
M5 out d2 vdd vdd MPPMOS
M6 out nb 0 0 MNMOS
VBIAS nb 0 DC 1.5628
RTAIL s 0 1k
RSTART out ref 1meg
RZ d2 nz 31
CC nz out 1n
CL out 0 100n
.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.control
op
ac dec 50 0.1 100Meg
setplot ac1
wrdata buf100n_ac.txt v(out)
.endc
.end
```

![Schematic — Lesson 28: unity-gain buffer, AC, CL=100n](../figures/lesson28-unity-gain-buffer-ac-cl-100n.png)

![Plot — Unity-gain buffer, AC, CL = 100 nF](../graphs/buf100n_ac.png)

**Slow-edge step (`cl_step_slow_*.cir`):**

```ngspice
* Lesson 28 two-stage op-amp, non-inverting gain 10, step
VDD vdd 0 DC 12
VIN in2 0 PULSE(4 4.1 2u 1u 1u 10u 30u)
VREF ref 0 DC 4
M1 d1 in1 s 0 MNMOS
M2 d2 in2 s 0 MNMOS
M3 d1 d1 vdd vdd MPPMOS
M4 d2 d1 vdd vdd MPPMOS
M5 out d2 vdd vdd MPPMOS
M6 out nb 0 0 MNMOS
VBIAS nb 0 DC 1.5628
RTAIL s 0 1k
RF out in1 90k
RG in1 ref 10k
RZ d2 nz 31
CC nz out 1n
CL out 0 10p
.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.control
tran 5n 30u
setplot tran1
wrdata cl_step_slow_10p.txt v(out) v(in2)
.endc
.end
```

![Schematic — Lesson 28: Frequency Response and Stability: Poles, Phase Margin, and Capacitive Loads](../figures/lesson-28-two-stage-op-amp-non-inverting-gain-10-step.png)

![Plot — Two-stage op-amp, non-inverting gain 10, step](../graphs/cl_step_slow_10p.png)

The pulse is high from 2 µs to 13 µs, so the rising edge is at 2 µs and the falling edge at 13 µs. The 1 µs edge is slow enough that the input step itself does not dominate the output slew. Change `CL` and the filename for the 10 nF and 100 nF runs.

### 5. Analysis commands

Run the open-loop AC:

```bash
ngspice -b ol10p.cir > ol10p.log 2>&1
```

Extract the gain and phase from `ol10p_ac.txt`. The file has `f, re, im` for `v(out)`. Compute $|H|$, $20\log_{10}|H|$, and the phase in degrees. Find the UGF by interpolating $|H|=1$ in log frequency, and read the phase there. The reference values are $A_0=827.6\,\text{k}$, UGF 5.49 MHz, and phase 94.5°. If your phase is near 0° at the UGF, the loop is unstable; check the compensation capacitor and the nulling resistor.

Run the gain-10 closed-loop AC:

```bash
ngspice -b cl_ac.cir > cl_ac.log 2>&1
```

The low-frequency gain should be 10. Find the −3 dB point and the peak. The reference values for 10 pF are −3 dB at 549.5 kHz and no peaking. For 10 nF, the −3 dB is 724.4 kHz and the peak is 1.07 dB at 380 kHz; for 100 nF, 275.4 kHz and 9.05 dB at 166 kHz. If the peak is much larger than the reference, check that the load capacitor is connected to the output and that the feedback resistor is 90 kΩ, not 100 kΩ.

Run the unity-gain buffer:

```bash
ngspice -b buf100n_ac.cir > buf100n_ac.log 2>&1
```

The output should peak at 18.37 dB at 549.5 kHz. The phase at the peak is −82.9°; the open-loop phase at the same frequency is 6.9°, which is the phase margin. This is the worst case in the lesson: a unity-gain buffer with a 100 nF load is only 6.9° from oscillation.

Run the step:

```bash
ngspice -b cl_step_slow_10p.cir > cl_step_slow_10p.log 2>&1
```

The output should step from 4 V to 5 V. Measure the peak, the final value, the overshoot, and the 1% settling time. For 10 pF, the overshoot is 0% and the settling is about 2 µs. For 10 nF, the rise overshoot is 1.47% and the fall undershoot is 33.1%; the fall settles in about 15 µs. For 100 nF, the rise peaks at 5.143 V (14.3% overshoot), and the fall is still 4.878 V at 30 µs, 0.878 V above the final. Do not quote a settling time for the 100 nF case from this 30 µs window; the sink current needs about 100 µs to discharge the capacitor.

**Phase-margin convention check.** For the inverting op-amp, the open-loop DC phase is 180°. At the UGF the absolute phase is 94.5°. The loop phase is $94.5°-180°=-85.5°$, and the margin is $180°-85.5°=94.5°$. If you instead subtract the phase from 180° twice, you get 85.5° and a contradictory table. Pick one convention and stick to it. This batch uses “phase margin = absolute phase at the UGF for the inverting op-amp.”

**Load sweep.** Change `CL` from 10 pF to 1 nF, 10 nF, and 100 nF in the open-loop bench. The UGF and phase should follow the table in Section 3: 5.49 MHz/94.5°, 4.33 MHz/56.3°, 1.71 MHz/19.9°, 552 kHz/6.9°. If your UGF does not move, the load capacitor is not connected to the output node.

**Compensation sweep.** Change `CC` from 1 nF to 100 pF and 10 nF. The UGF should scale as $1/C_C$: about 55 MHz at 100 pF, 5.5 MHz at 1 nF, and 0.55 MHz at 10 nF. The slew rate should scale the same way if the tail current is fixed. At 100 pF the second pole and the pad capacitance may dominate; at 10 nF the op-amp is slow but stable. This is the compensation trade-off from Lesson 25, now measured.

### 6. Comparison table

| Quantity | Hand | Reference sim | Your sim |
|---|---|---|---|
| $A_0$ | 808k (118.1 dB) | 827.6k (118.36 dB) | |
| $f_{p1}$ | 6.8 Hz | — | |
| UGF | 5.48 MHz | 5.49 MHz | |
| Phase at UGF | — | 94.5° | |
| Phase margin (inverting convention) | — | 94.5° | |
| Phase lag | — | 85.5° | |
| Gain-10 −3 dB, 10 pF | 549 kHz | 549.5 kHz | |
| Gain-10 peaking, 10 pF | 0 dB | 0 dB | |
| Gain-10 PM, 10 pF | — | 90.8° | |
| Gain-10 −3 dB, 10 nF | — | 724.4 kHz | |
| Gain-10 peaking, 10 nF | — | 1.07 dB at 380 kHz | |
| Gain-10 PM, 10 nF | — | 52.8° | |
| Gain-10 −3 dB, 100 nF | — | 275.4 kHz | |
| Gain-10 peaking, 100 nF | — | 9.05 dB at 166 kHz | |
| Gain-10 PM, 100 nF | — | 19.8° | |
| Unity-gain peaking, 100 nF | — | 18.37 dB at 549.5 kHz | |
| Unity-gain PM, 100 nF | — | ~6.9° | |
| Open-loop UGF, 1 nF | — | 4.33 MHz / 56.3° | |
| Open-loop UGF, 10 nF | — | 1.71 MHz / 19.9° | |
| Open-loop UGF, 100 nF | — | 552 kHz / 6.9° | |

**Step response table:**

| $C_L$ | Rise overshoot | Fall undershoot | 1% settling |
|---|---|---|---|
| 10 pF | 0% | 0% | about 2 µs |
| 10 nF | 1.47% | 33.1% | 2.2 µs rise, 15.1 µs fall |
| 100 nF | 14.3% | not reached | >17 µs; 0.878 V high at 30 µs |

**What the tables say.** The small-signal AC peaking grows from 0 dB to 1.07 dB to 9.05 dB as the load capacitor grows. The gain-10 phase margin falls from 90.8° to 52.8° to 19.8°. The unity-gain buffer is worse because the feedback factor is 1, so the loop crossover is at the open-loop UGF; with 100 nF the margin is only about 6.9° and the peaking is 18.37 dB. The step response adds the large-signal limit: the 100 nF fall is set by the 1 mA output sink current, not by the small-signal loop, so the settling is much longer than the AC peaking would suggest.

### 7. Numericals

**Problem 1.** Design the compensation for a two-stage op-amp with $g_{m1}=30\,\text{mS}$, $g_{m2}=30\,\text{mS}$, $C_L=10\,\text{pF}$, and a target UGF of 2 MHz. Choose $C_C$ and $R_Z$, and estimate the phase margin. *Check:* $C_C=g_{m1}/(2\pi\text{UGF})=30\,\text{m}/(2\pi\cdot2\,\text{M})=2.39\,\text{nF}$; $R_Z\approx1/g_{m2}=33\,\Omega$.

**Problem 2.** The op-amp drives a 10 nF load. Find the output pole if $R_{out}=16\,\Omega$. Then estimate the falling slew rate if the output sink current is 1 mA. *Check:* $f_{p,out}=1/(2\pi\cdot16\cdot10\,\text{n})=995\,\text{kHz}$; $dV/dt=1\,\text{mA}/10\,\text{nF}=0.1\,\text{V}/\mu\text{s}$, so a 1 V fall takes 10 µs.

**Problem 3.** For the lesson op-amp, find the largest $C_L$ that keeps the unity-gain phase margin above 45°. Use the open-loop CL sweep and interpolate. *Hint:* the margin is between 56.3° at 1 nF and 19.9° at 10 nF; the 45° point is roughly 1.6 nF. Simulate to confirm. The exact value depends on the output resistance and the pad capacitance.

**Problem 4.** Change $C_C$ to 10 nF. Predict the UGF, the slew rate, and the phase margin. *Check:* UGF ≈ 0.55 MHz; the slew rate falls by 10× if the tail current is fixed; the phase margin improves because the UGF is lower and the second pole is farther away in relative terms, but the op-amp is much slower.

**Problem 5.** Remove $R_Z$ (set it to 0). Predict the phase margin and the closed-loop peaking at 10 pF. *Hint:* the RHP zero at 5.15 MHz adds phase lag near the UGF; the margin falls and the peaking rises. Simulate and compare with the $R_Z=31\,\Omega$ case.

**Problem 6.** The 100 nF step is still 0.878 V high at 30 µs. Estimate how long it would take to reach the 1% band if the sink current stays at 1 mA. *Check:* the remaining error is 0.878 V; at 0.01 V/µs, that is about 88 µs more, so the total is over 100 µs. The exact loop response will be faster near the end, but the order of magnitude is set by $I/C$.

> **Trap to avoid:** the phase at the UGF is 94.5° absolute, and the phase margin is also 94.5° for this inverting op-amp. The 85.5° is the phase lag, not the margin. If your table says “PM 85°” while the phase plot says 94.5°, you have subtracted 180° twice. The convention is stated at the top of the lesson; use it everywhere.

> **Trap to avoid:** do not judge stability from the closed-loop AC peaking alone. The 10 nF case has only 1.07 dB of AC peaking at 380 kHz, but its falling step response undershoots by 33.1% and takes 15 µs to settle. The output stage's current limit is a large-signal effect that the small-signal AC analysis does not see.

> **Trap to avoid:** the 100 nF step response is not settled in 30 µs. The output is still 0.878 V above the final value at the end of the run. If you quote a 9 µs settling time from a partial waveform, you are measuring the rising edge's early decay, not the fall. Extend the transient to at least 200 µs if you want to see the full settling.

> **Trap to avoid:** the 1 GΩ resistor in the open-loop bench is a simulation helper. It sets the DC output but it also loads the output very lightly; do not replace it with a 10 kΩ resistor and expect the same open-loop gain. The gain-10 closed-loop bench has a real feedback network and does not need the helper.

### Errata for Lesson 28

- **Lesson 25 phase margin (cross-reference).** The open-loop phase at the 5.49 MHz UGF is 94.5° absolute. The phase margin is 94.5°, and the 85.5° is the phase lag. The earlier Lesson 25 text and table said “~85° PM”; that was the lag, not the margin. The correction is also recorded in `LESSON18-25.md`.
- **Step-response overshoot and settling were wrong in the earlier note.** The earlier note quoted 0.29% for 10 nF and 2.86% for 100 nF, with settling of 3.5 µs and 9 µs. The actual waveforms give **1.47%** rise overshoot for 10 nF, **33.1%** fall undershoot for 10 nF, and **14.3%** rise overshoot for 100 nF. The 100 nF fall is still **0.878 V high at 30 µs**; it is not settled in 9 µs. The 10 pF case is clean (0% overshoot, about 2 µs settling), so the earlier 3.5 µs figure was close for that case but not for the others.
- **The 100 nF “9 µs” figure came from a partial waveform.** The output at 9–12 µs is still decaying from its overshoot; using that average as the final value makes the overshoot look like 4.96% and the settling look short. The true final is 5.0 V (high) and 4.0 V (low), and the true overshoot is 14.3%. The sink-current estimate, $1\,\text{mA}/100\,\text{nF}=0.01\,\text{V}/\mu\text{s}$, explains why the fall takes about 100 µs.
- **The unity-gain 100 nF PM is 6.9°, not 6.7°.** The difference is rounding; the open-loop phase at 551.8 kHz is 6.9°, and the peaking is 18.37 dB. Use 6.9° for consistency with the open-loop table.
- **The 10 nF gain-10 PM is 52.8°, and the 100 nF gain-10 PM is 19.8°.** These are the loop-gain margins at the gain-10 crossover, not the open-loop unity-gain margins in the CL sweep. The two sets are different because the feedback factor is different; do not compare them directly.
- **The gain-10 −3 dB values are sweep-bin values.** The table quotes 549.5 kHz, 724.4 kHz, and 275.4 kHz, which are the first bins below the −3 dB level. Interpolating between bins gives **542.4 kHz, 693.8 kHz, and 265.8 kHz**. The difference is 1–4%; use the interpolated values when comparing with a hand calculation, and state which you used. The peaking values (1.07 dB at 380 kHz, 9.05 dB at 166 kHz) are unaffected because they are at a peak, not a threshold crossing.

---

# Lesson 29 — Op-Amp Characterization: Offset, CMRR, PSRR, Swing, Slew, and Settling

**Razavi *Fundamentals* §9.8 and §12.6; S&S §9.5 and §10.6.** A datasheet is a list of ways the op-amp is not ideal. This lesson measures the list on the Lesson 25 two-stage op-amp: input offset, input bias current, common-mode rejection, power-supply rejection, output swing, slew rate, and settling. The bench is deliberately plain, because the point is to learn what each measurement actually measures — and where the test circuit changes the answer.

### 1. Concept

An ideal op-amp has infinite gain, infinite input impedance, zero output impedance, zero offset, infinite bandwidth, and perfect rejection of common-mode and supply disturbances. A real one misses all of these by some amount. The important DC parameters are:

- **Input offset voltage $V_{OS}$:** the differential input required to make the output zero (or, in unity gain, the output error with the input grounded).
- **Input bias current $I_B$:** the current flowing into each input. For a MOS input it is gate leakage (pA); for a BJT input it is base current (nA to µA).
- **Common-mode rejection ratio (CMRR):** $A_{dm}/A_{cm}$. It says how much of a common-mode input change appears as a differential error.
- **Power-supply rejection ratio (PSRR):** $A_{dm}/A_{supply}$. It says how much supply ripple reaches the output.
- **Output swing:** how close the output can come to the rails while still behaving linearly.
- **Input common-mode range (ICMR):** the range over which the input pair stays biased.

The large-signal parameters are:

- **Slew rate (SR):** the maximum $dV_{out}/dt$, usually set by the current available to charge the compensation capacitor.
- **Settling time:** the time to reach a specified error band after a step. It includes the slew-limited part and the linear part.
- **Overload recovery:** the time to recover after the output has been driven into a rail.

There is no noise measurement in this lesson. Noise is a separate topic and needs a different bench (a low-noise amplifier and a spectrum analyzer, or a noise analysis in SPICE). Do not confuse “quiet on the scope” with “low noise.”

**The most important idea:** a parameter is only meaningful with its test condition. “CMRR = 96 dB” in a unity-gain buffer is a *closed-loop* number; the open-loop CMRR of the same op-amp can be 7 dB different. “Slew rate = 3.7 V/µs” for a 1 V step and “4.6 V/µs” for a 2 V step are both true; the tail current changes during the step. “Input bias current = 17 pA” may be the current in the feedback resistor, not the gate current. Always write down the configuration, the input amplitude, the supply, the temperature, and the load.

### 2. Hand derivation

**Input offset.** For a MOS differential pair, the offset comes from threshold mismatch, transconductance mismatch, and load mismatch. To first order,

$V_{OS}\approx \Delta V_{TH}+\frac{V_{ov}}{2}\frac{\Delta K}{K}+\frac{V_{ov}}{2}\frac{\Delta R_L}{R_L}.$

The threshold term is the largest for a modern process: a few millivolts of $V_{TH}$ mismatch is normal, and it appears almost one-for-one at the input. The width mismatch term is smaller because the tail current and the mirror rebalance the pair. A 2% width mismatch with $V_{ov}=0.6\,\text{V}$ gives about $6\,\text{mV}$ by this formula; the simulated value in this lesson is lower (0.58 mV), because the mirror and the feedback loop correct most of the current imbalance. Treat the formula as a worst-case estimate, not an exact prediction.

For a BJT pair, the offset is

$V_{OS}\approx V_T\left(\frac{\Delta R_L}{R_L}+\frac{\Delta I_S}{I_S}\right),$

which is why BJT op-amps can be trimmed to a few microvolts but drift with temperature.

**Input bias current.** The gate current of a MOSFET is essentially zero in the lesson model. The base current of a BJT is $I_C/\beta$, and it flows *out of* the input for an NPN pair (or *into* it for a PNP pair). In a unity-gain buffer with a feedback resistor $R_F$, the bias current creates an output error

$V_{out,error}=I_B R_F.$

For $I_B=100\,\text{nA}$ and $R_F=1\,\text{M}\Omega$, that is 0.1 V. This is why a bipolar op-amp with a large feedback resistor is a bad combination. A FET-input op-amp with pA bias current gives microvolts.

**CMRR.** For a differential pair with a tail resistance $R_{tail}$, a simple resistor-loaded stage has

$A_{dm}\approx g_m R_D, \qquad A_{cm}\approx \frac{R_D}{2R_{tail}}, \qquad \text{CMRR}\approx g_mR_{tail}.$

With $g_m=33.8\,\text{mS}$ and $R_{tail}=1\,\text{k}\Omega$, that is only 33.8 (30.6 dB). The measured open-loop CMRR of this op-amp is much higher (about 103 dB) because the active mirror load rejects the common-mode current: the mirror forces the two branches to carry the same CM current, and the second stage amplifies only the difference. The simple formula is a lower bound for a resistor-loaded pair, not a prediction for an active-load op-amp.

In closed-loop unity gain, the output error for a common-mode change is the input offset variation:

$\Delta V_{out}\approx \frac{\Delta V_{cm}}{\text{CMRR}_{open}}.$

The feedback does not “improve” the device CMRR; it forces the output to follow the input, and the residual error is the input-referred CM gain. The measured closed-loop slope is about $1.6\times10^{-5}$, or 96 dB. The open-loop measurement at 4 V gives 103 dB. The difference is the test method and the finite loop gain; both are real numbers, but they answer different questions.

**PSRR.** Supply ripple reaches the output through the bias currents, the output stage, and the input pair. The rejection is frequency-dependent because the loop gain falls with frequency:

$\text{PSRR}(f)=\frac{A_{dm}(f)}{A_{supply}(f)}.$

At low frequency, the loop gain is high and the PSRR is high. Above the dominant pole, the loop gain falls at 20 dB/decade, and the PSRR falls at the same rate. The measured values are −126.9 dB at 1 Hz, −96.2 dB at 100 Hz, −76.2 dB at 1 kHz, and −36.2 dB at 100 kHz. The slope from 100 Hz to 100 kHz is almost exactly 20 dB/decade.

**Output swing.** The output can swing until the output device leaves saturation or the input pair runs out of common-mode range. For the two-stage op-amp, the measured unity-gain swing is **1.6 V to 11.0 V** with less than 0.14 mV of error. The high end is the PMOS output device approaching $V_{DD}$; the low end is the NMOS output device and the input pair. The error grows as the output approaches the rail because the finite output resistance and the reduced loop gain.

**Slew rate.** The compensation capacitor is charged by the tail current:

$\text{SR}=\frac{I_{tail}}{C_C}.$

For $I_{tail}=2.03\,\text{mA}$ and $C_C=1\,\text{nF}$, this is 2.03 V/µs. The measured value is 3.73 V/µs for a 1 V step and 4.63 V/µs for a 2 V step. The tail current is not constant: during a large differential input, the tail resistor's current increases, so the slew rate is larger for a larger step. This is a property of the resistively biased tail, not a measurement error. A real op-amp with a current-source tail would have a more constant slew rate.

**Settling.** The settling time has two parts: the slew-limited part, $t_{slew}=\Delta V/\text{SR}$, and the linear part, which is set by the loop's phase margin. For a 1 V step at 3.73 V/µs, the slew time is 0.268 µs; the measured 1% settling is 0.306 µs, so the linear part is only about 0.04 µs. For a 2 V step, the slew time is 0.432 µs and the 1% settling is 0.454 µs. The 0.1% settling is slightly longer: 0.365 µs and 0.513 µs.

**Assumptions:** the op-amp is in unity-gain feedback, the input common mode is 5 V, the load is 10 pF, and the supply is ±12 V. The offset and CMRR measurements are at DC; the PSRR is a small-signal AC measurement; the slew and settling are large-signal transient measurements. Do not mix them.

### 3. Worked numerical example

Use the Lesson 25 two-stage op-amp in unity gain, with a 1 MΩ start resistor from the output to the non-inverting input. The operating point at $V_{IN}=5\,\text{V}$ is:

- $V_{D1}=10.425\,\text{V}$
- $V_{D2}=10.438\,\text{V}$
- $V_{out}=5.000017\,\text{V}$
- $V_S=2.899\,\text{V}$
- $V_{NB}=1.5628\,\text{V}$
- Supply current: $3.983\,\text{mA}$

**Input offset.** The output is 17.34 µV above the 5 V input, so $V_{OS}=17.3\,\mu\text{V}$. This is a deliberately matched pair; a real pair would be millivolts. If you inject 1 mV in series with the non-inverting input, the output moves by **0.983 mV**, not 1.000 mV, because the offset source is inside the feedback loop and the loop gain is finite.

**Input bias current.** The current in the 1 MΩ feedback resistor is

$I=\frac{V_{out}-V_{in}}{1\,\text{M}\Omega}=\frac{17.34\,\mu\text{V}}{1\,\text{M}\Omega}=17.3\,\text{pA}.$

This is **not** the gate current. The MOSFET gate current in this model is zero. The 17.3 pA is the current needed to sustain the 17.3 µV offset across the feedback resistor. A real FET-input op-amp would have a pA-level gate leakage plus this offset current; a BJT op-amp would have a much larger base current. Do not quote 17.3 pA as the op-amp's input bias current without saying what it is.

**CMRR.** Sweeping the common mode from 4.5 V to 5.5 V and fitting the output error gives a slope of $1.61\times10^{-5}$. The closed-loop CMRR is

$\text{CMRR}=20\log_{10}\frac{1}{1.61\times10^{-5}}=95.8\,\text{dB}.$

The earlier single-point fit at 5 V gave 96.6 dB; the difference is the fit range. Use “about 96 dB” and state the range. The open-loop CMRR at 4 V, measured with both inputs driven together and the output biased by a 1 GΩ resistor, is **102.9 dB**. The open-loop number is the device parameter; the closed-loop number is what the application sees.

**Mismatch.** A 2% width mismatch in the input pair (M2 $W=102\,\mu\text{m}$ instead of $100\,\mu\text{m}$) gives an offset of **0.58 mV** and a closed-loop CMRR of **77.0 dB**. A 60 mV threshold mismatch ($V_{TH}=1.56\,\text{V}$ instead of 1.5 V) gives an offset of **60.0 mV**, but the CMRR stays at **95.9 dB**, because a fixed offset does not necessarily create a common-mode gain. The width mismatch is more damaging to CMRR; the threshold mismatch is more damaging to offset. This is the kind of trade-off a real trim or auto-zero circuit has to handle.

**PSRR.** With a 1 V AC ripple on $V_{DD}$ and the input AC-grounded, the output ripple is:

| Frequency | Output/Supply | PSRR |
|---|---|---|
| 1 Hz | $4.51\times10^{-7}$ | −126.9 dB |
| 100 Hz | $1.54\times10^{-5}$ | −96.2 dB |
| 1 kHz | $1.54\times10^{-4}$ | −76.2 dB |
| 10 kHz | $1.54\times10^{-3}$ | −56.2 dB |
| 100 kHz | $1.54\times10^{-2}$ | −36.2 dB |
| 1 MHz | 0.152 | −16.4 dB |
| 10 MHz | 0.786 | −2.1 dB |

The negative sign is the dB convention for a transfer ratio below one; the rejection is the magnitude. Above 100 Hz, the PSRR falls at almost exactly 20 dB/decade, which is the open-loop gain roll-off. At 10 MHz, the loop gain is essentially zero and the supply feeds through almost unattenuated.

**Output swing.** A unity-gain DC sweep from 1.6 V to 11.0 V gives:

| $V_{in}$ | $V_{out}$ | Error |
|---|---|---|
| 1.6 V | 1.599991 V | −9 µV |
| 2.0 V | 1.999986 V | −14 µV |
| 4.0 V | 4.000002 V | +2 µV |
| 5.0 V | 5.000017 V | +17 µV |
| 8.0 V | 8.000074 V | +73 µV |
| 10.0 V | 10.000118 V | +118 µV |
| 11.0 V | 11.000141 V | +141 µV |

The maximum error is 0.141 mV at 11.0 V. The swing is not symmetric: the low end is limited by the input pair and the NMOS output device, the high end by the PMOS output device. The 1.6 V low end is an input-common-mode limit as much as an output limit.

**Slew rate and settling.** Two step benches: 5 V to 6 V (1 V step) and 5 V to 7 V (2 V step), both with a 10 ns edge and a 10 pF load.

| Step | 10–90% slew | 1% settling | 0.1% settling |
|---|---|---|---|
| 1 V | 3.73 V/µs | 0.306 µs | 0.365 µs |
| 2 V | 4.63 V/µs | 0.454 µs | 0.513 µs |

The hand estimate $I_{tail}/C_C=2.03\,\text{V}/\mu\text{s}$ is 45–56% low because the tail current rises during the step. The 1 V step's slew-limited time is $1/3.73=0.268\,\mu\text{s}$; the measured 1% settling is 0.306 µs, so the linear settling adds only 0.038 µs. The 2 V step's slew-limited time is $2/4.63=0.432\,\mu\text{s}$; the 1% settling is 0.454 µs. The 0.1% band takes about 0.06 µs longer in both cases.

**Predicted summary:**

| Quantity | Hand | Reference sim | Difference |
|---|---|---|---|
| $V_{OS}$ | 0 (matched) | 17.3 µV | — |
| 1 mV injected error | 1.000 mV | 0.983 mV | 1.7% |
| CMRR (closed loop) | — | 95.8 dB (96.6 at 5 V) | — |
| CMRR (open loop, 4 V) | — | 102.9 dB | — |
| 2% width mismatch offset | ~6 mV | 0.58 mV | model-dependent |
| 2% width mismatch CMRR | — | 77.0 dB | — |
| 60 mV $V_{TH}$ mismatch offset | 60 mV | 60.0 mV | <1% |
| $I_B$ (feedback resistor) | — | 17.3 pA | — |
| PSRR at 1 kHz | — | −76.2 dB | — |
| Output swing | — | 1.6–11.0 V | — |
| Max swing error | — | 0.141 mV | — |
| Slew rate, 1 V step | 2.03 V/µs | 3.73 V/µs | 84% |
| Slew rate, 2 V step | 2.03 V/µs | 4.63 V/µs | 128% |
| 1% settling, 1 V | 0.268 µs (slew only) | 0.306 µs | 14% |
| 1% settling, 2 V | 0.432 µs (slew only) | 0.454 µs | 5% |

The slew-rate “difference” is not a model error; it is the tail-resistor bias changing with the input step. The hand formula assumes a constant tail current.

### 4. Circuit

**Unity-gain DC sweep (`char_dc_5v.cir` and `char_swing2.cir`):**

```ngspice
* Lesson 29 op-amp characterization: unity-gain DC sweep
VDD vdd 0 DC 12
VIN in2 0 DC 5
M1 d1 out s 0 MNMOS
M2 d2 in2 s 0 MNMOS
M3 d1 d1 vdd vdd MPPMOS
M4 d2 d1 vdd vdd MPPMOS
M5 out d2 vdd vdd MPPMOS
M6 out nb 0 0 MNMOS
VBIAS nb 0 DC 1.5628
RTAIL s 0 1k
RSTART out in2 1meg
RZ d2 nz 31
CC nz out 1n
CL out 0 10p
.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.control
op
print all
dc VIN 2 10 0.01
setplot dc1
wrdata char_dc_5v.txt v(out)
.endc
.end
```

![Schematic — Lesson 29: op-amp characterization: unity-gain DC sweep](../figures/lesson29-op-amp-characterization-unity-gain-dc-sweep.png)

![Plot — Op-amp characterization: unity-gain DC sweep](../graphs/char_dc_5v.png)

For the output-swing run, change the sweep to `dc VIN 1.6 11 0.01` and the output file to `char_swing2.txt`.

**Input offset with 1 mV injected (`offset.cir`):**

```ngspice
* Lesson 29 input offset test, 1 mV injected
VDD vdd 0 DC 12
VIN in2 0 DC 5
VOS in2 in2x DC 1m
M1 d1 out s 0 MNMOS
M2 d2 in2x s 0 MNMOS
M3 d1 d1 vdd vdd MPPMOS
M4 d2 d1 vdd vdd MPPMOS
M5 out d2 vdd vdd MPPMOS
M6 out nb 0 0 MNMOS
VBIAS nb 0 DC 1.5628
RTAIL s 0 1k
RSTART out in2x 1meg
RZ d2 nz 31
CC nz out 1n
CL out 0 10p

.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)

.control
op
print all
.endc
.end
```

![Schematic — Lesson 29: input offset test, 1 mV injected](../figures/lesson29-input-offset-test-1-mv-injected.png)

The 1 mV source is between `in2` and `in2x`; the feedback resistor goes to `in2x`, so the offset source is inside the loop. If you put it outside the loop, you measure the source directly, not the op-amp's response.

**CMRR, closed loop (`cmrr.cir`):**

```ngspice
* Lesson 29 CMRR, unity gain, common-mode sweep
VDD vdd 0 DC 12
VCM cm 0 DC 5
M1 d1 out s 0 MNMOS
M2 d2 cm s 0 MNMOS
M3 d1 d1 vdd vdd MPPMOS
M4 d2 d1 vdd vdd MPPMOS
M5 out d2 vdd vdd MPPMOS
M6 out nb 0 0 MNMOS
VBIAS nb 0 DC 1.5628
RTAIL s 0 1k
RSTART out cm 1meg
RZ d2 nz 31
CC nz out 1n
CL out 0 10p

.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)

.control
op
dc VCM 4.5 5.5 0.001
setplot dc1
wrdata cmrr.txt v(out) v(cm)
.endc
.end
```

![Schematic — Lesson 29: CMRR, unity gain, common-mode sweep](../figures/lesson29-cmrr-unity-gain-common-mode-sweep.png)

![Plot — CMRR, unity gain, common-mode sweep](../graphs/cmrr.png)

**Open-loop CMRR (`cmrr_open2.cir`):** drive both inputs from the same AC source and bias the output with 1 GΩ:

```ngspice
* Lesson 29 open-loop CMRR at 4 V CM
VDD vdd 0 DC 12
V1 in1 0 DC 4 AC 0.5
V2 in2 0 DC 4 AC 0.5
M1 d1 in1 s 0 MNMOS
M2 d2 in2 s 0 MNMOS
M3 d1 d1 vdd vdd MPPMOS
M4 d2 d1 vdd vdd MPPMOS
M5 out d2 vdd vdd MPPMOS
M6 out nb 0 0 MNMOS
VBIAS nb 0 DC 1.5628
RTAIL s 0 1k
RBIAS out 0 1G
RZ d2 nz 31
CC nz out 1n
CL out 0 10p

.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)

.control
op
ac dec 20 0.1 10k
setplot ac1
wrdata cmrr_open2_cm.txt v(out)
.endc
.end
```

![Schematic — Lesson 29: Op-Amp Characterization: Offset, CMRR, PSRR, Swing, Slew, and Settling](../figures/lesson-29-open-loop-cmrr-at-4-v-cm.png)

![Plot — Open-loop CMRR at 4 V common mode](../graphs/cmrr_open2_cm.png)

The differential gain is measured with `V1` at `AC 0.5` and `V2` at `AC -0.5`; the CMRR is the ratio of the two output magnitudes.

**Mismatch (`mismatch_cm.cir`):**

```ngspice
* Lesson 29 2% input-pair width mismatch, common-mode sweep
VDD vdd 0 DC 12
VCM cm 0 DC 5
M1 d1 out s 0 MNMOS W=100u L=100u
M2 d2 cm s 0 MNMOS W=102u L=100u
M3 d1 d1 vdd vdd MPPMOS
M4 d2 d1 vdd vdd MPPMOS
M5 out d2 vdd vdd MPPMOS
M6 out nb 0 0 MNMOS
VBIAS nb 0 DC 1.5628
RTAIL s 0 1k
RSTART out cm 1meg
RZ d2 nz 31
CC nz out 1n
CL out 0 10p

.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)

.control
op
dc VCM 3.5 4.5 0.001
setplot dc1
wrdata mismatch_cm.txt v(out) v(cm)
.endc
.end
```

![Schematic — Lesson 29: Op-Amp Characterization: Offset, CMRR, PSRR, Swing, Slew, and Settling](../figures/lesson-29-2-input-pair-width-mismatch-common-mode-sweep.png)

![Plot — 2% input-pair width mismatch, common-mode sweep](../graphs/mismatch_cm.png)

For the threshold-mismatch run, use two model cards with `Vto=1.5` and `Vto=1.56`, and leave the widths equal.

**PSRR (`psrr.cir`):**

```ngspice
* Lesson 29 PSRR test, unity gain, VDD AC 1
VDD vdd 0 DC 12 AC 1
VIN in2 0 DC 5
M1 d1 out s 0 MNMOS
M2 d2 in2 s 0 MNMOS
M3 d1 d1 vdd vdd MPPMOS
M4 d2 d1 vdd vdd MPPMOS
M5 out d2 vdd vdd MPPMOS
M6 out nb 0 0 MNMOS
VBIAS nb 0 DC 1.5628
RTAIL s 0 1k
RSTART out in2 1meg
RZ d2 nz 31
CC nz out 1n
CL out 0 10p

.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)

.control
op
ac dec 50 0.1 100Meg
setplot ac1
wrdata psrr_ac.txt v(out)
.endc
.end
```

![Schematic — Lesson 29: Op-Amp Characterization: Offset, CMRR, PSRR, Swing, Slew, and Settling](../figures/lesson-29-psrr-test-unity-gain-vdd-ac-1.png)

![Plot — PSRR test, unity gain, VDD AC 1 V](../graphs/psrr_ac.png)

The AC source is in series with the DC supply. The output magnitude divided by 1 V is the supply-to-output transfer; its reciprocal is the PSRR.

**Slew and settling (`step.cir` and `step2.cir`):**

```ngspice
* Lesson 29 slew rate and settling, unity gain, 1 V step
VDD vdd 0 DC 12
VIN in2 0 PULSE(5 6 2u 10n 10n 10u 30u)
M1 d1 out s 0 MNMOS
M2 d2 in2 s 0 MNMOS
M3 d1 d1 vdd vdd MPPMOS
M4 d2 d1 vdd vdd MPPMOS
M5 out d2 vdd vdd MPPMOS
M6 out nb 0 0 MNMOS
VBIAS nb 0 DC 1.5628
RTAIL s 0 1k
RSTART out in2 1meg
RZ d2 nz 31
CC nz out 1n
CL out 0 10p

.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)

.control
tran 1n 12u
setplot tran1
wrdata step_tran.txt v(out) v(in2)
.endc
.end
```

![Schematic — Lesson 29: Op-Amp Characterization: Offset, CMRR, PSRR, Swing, Slew, and Settling](../figures/lesson-29-slew-rate-and-settling-unity-gain-1-v-step.png)

![Plot — Slew rate and settling, unity gain, 1 V step](../graphs/step_tran.png)

For the 2 V step, change the pulse to `PULSE(5 7 2u 10n 10n 10u 30u)` and the output file to `step2_tran.txt`.

**Notes on the connections:**

- The 1 MΩ `RSTART` is a simulation helper that defines the unity-gain DC point. In a real op-amp, the feedback network does this; the 1 MΩ is not part of the op-amp.
- The 1 GΩ `RBIAS` in the open-loop bench is also a helper. Without it, the output is a high-impedance node and the operating point is undefined.
- The input common mode is 5 V, not 4 V, because the 1 kΩ tail resistor and the body effect make the input pair marginal at 4 V. At 5 V, the pair is clean and the offset is small. This is a bench choice, not a claim that the op-amp only works at 5 V.
- The 10 pF load is the same as the Lesson 25 compensation bench. Do not add a heavy capacitive load here; that is Lesson 28's subject.

### 5. Analysis commands

Run the DC sweep:

```bash
ngspice -b char_dc_5v.cir > char_dc_5v.log 2>&1
```

Check the operating point first: `out≈5.000017 V`, `d1≈10.425 V`, `d2≈10.438 V`, `s≈2.899 V`. The offset is the difference between `out` and 5 V. Then sweep and plot `v(out)`. The slope should be 1.000; the error should stay below 0.15 mV over 1.6–11.0 V.

Run the offset test:

```bash
ngspice -b offset.cir > offset.log 2>&1
```

The output should be 4.999017 V, which is 0.983 mV below the 5 V input. The current in the 1 MΩ feedback resistor is 17.3 pA; the gate current is zero. If you measure 0.983 µA instead of 0.983 mV, you have the decimal point wrong.

Run the CMRR sweep:

```bash
ngspice -b cmrr.cir > cmrr.log 2>&1
```

Fit the error `v(out)-v(cm)` versus `v(cm)`. The slope is about $1.6\times10^{-5}$; the CMRR is $20\log_{10}(1/|slope|)\approx96\,\text{dB}$. If the slope is near 0.1, the feedback is not connected or the input pair is out of range. Check that the output is near 5 V, not railed.

Run the PSRR sweep:

```bash
ngspice -b psrr.cir > psrr.log 2>&1
```

Plot $20\log_{10}|v(out)|$. The values should be −126.9 dB at 1 Hz, −96.2 dB at 100 Hz, −76.2 dB at 1 kHz, and −36.2 dB at 100 kHz. If the curve is flat, the supply AC source is not connected; if it rises at high frequency, the output stage feedthrough dominates.

Run the steps:

```bash
ngspice -b step.cir > step.log 2>&1
ngspice -b step2.cir > step2.log 2>&1
```

Measure the 10–90% slew rate from the steepest part of the edge, and the settling time to 1% and 0.1% of the step. The reference values are 3.73 V/µs and 4.63 V/µs, with 1% settling of 0.306 µs and 0.454 µs. If your slew rate is about 2 V/µs, you are seeing the constant-tail estimate, not the simulation.

**A word on test benches.** A unity-gain buffer is the easiest way to measure offset and CMRR, but it hides the open-loop CMRR. A difference amplifier is the easiest way to measure CMRR, but its resistor mismatch limits the measurement. An open-loop AC test is the cleanest way to measure the device CMRR, but it needs an output bias helper. Use at least two methods and explain the difference; do not quote one number as “the” CMRR.

### 6. Comparison table

| Quantity | Hand | Reference sim | Your sim |
|---|---|---|---|
| $V_{OS}$ (matched) | 0 | 17.3 µV | |
| 1 mV injected error | 1.000 mV | 0.983 mV | |
| CMRR, closed loop | — | 95.8 dB (96.6 at 5 V) | |
| CMRR, open loop 4 V | — | 102.9 dB | |
| 2% width mismatch offset | ~6 mV | 0.58 mV | |
| 2% width mismatch CMRR | — | 77.0 dB | |
| 60 mV $V_{TH}$ mismatch offset | 60 mV | 60.0 mV | |
| 60 mV $V_{TH}$ mismatch CMRR | — | 95.9 dB | |
| $I_B$ (feedback resistor) | — | 17.3 pA | |
| Gate current | 0 | 0 | |
| PSRR at 1 Hz | — | −126.9 dB | |
| PSRR at 100 Hz | — | −96.2 dB | |
| PSRR at 1 kHz | — | −76.2 dB | |
| PSRR at 10 kHz | — | −56.2 dB | |
| PSRR at 100 kHz | — | −36.2 dB | |
| PSRR at 1 MHz | — | −16.4 dB | |
| PSRR at 10 MHz | — | −2.1 dB | |
| Output swing | — | 1.6–11.0 V | |
| Max swing error | — | 0.141 mV | |
| Slew rate, 1 V | 2.03 V/µs | 3.73 V/µs | |
| Slew rate, 2 V | 2.03 V/µs | 4.63 V/µs | |
| 1% settling, 1 V | 0.268 µs (slew only) | 0.306 µs | |
| 1% settling, 2 V | 0.432 µs (slew only) | 0.454 µs | |
| 0.1% settling, 1 V | — | 0.365 µs | |
| 0.1% settling, 2 V | — | 0.513 µs | |

**What the table says.** The DC parameters are good: microvolt offset, 96 dB closed-loop CMRR, 1.6–11 V swing. The large-signal parameters are limited by the bias: the slew rate is 3.7–4.6 V/µs, not the 2 V/µs that the constant-tail formula predicts. The PSRR is excellent at low frequency and poor at high frequency, as expected from the loop-gain roll-off. The mismatch table shows that offset and CMRR are different problems: a threshold mismatch creates offset, a width mismatch creates offset *and* CMRR degradation.

### 7. Numericals

**Problem 1.** An op-amp has $V_{OS}=2\,\text{mV}$, $I_B=50\,\text{nA}$, and is used in a non-inverting gain of 100 with $R_F=99\,\text{k}\Omega$ and $R_G=1\,\text{k}\Omega$. Find the output DC error from $V_{OS}$ and $I_B$. *Check:* the offset gain is 100, so $V_{OS}$ gives 200 mV. The bias current flows through the parallel combination of $R_F$ and $R_G$ (about 990 Ω), giving $50\,\text{nA}\cdot990=49.5\,\mu\text{V}$ at the input, or 4.95 mV at the output. The offset dominates.

**Problem 2.** The same op-amp is used in a unity-gain buffer with a 10 MΩ feedback resistor. Find the output error from $I_B$. *Check:* $50\,\text{nA}\cdot10\,\text{M}\Omega=0.5\,\text{V}$. This is why a bipolar op-amp needs a low feedback resistance or a bias-current compensation resistor.

**Problem 3.** A differential pair has $g_m=2\,\text{mS}$ and a 10 kΩ tail. Estimate the CMRR of a resistor-loaded version. *Check:* $g_mR_{tail}=20$, or 26 dB. The active-load op-amp in this lesson does much better because the mirror rejects the common-mode current. Explain why the simple formula is a lower bound.

**Problem 4.** The op-amp's PSRR is −80 dB at 1 kHz and falls at 20 dB/decade. What is it at 100 kHz? *Check:* two decades, so −80 − 40 = −120 dB. Wait, the PSRR *falls* with frequency, so the rejection gets worse: −80 dB at 1 kHz, −100 dB at 10 kHz, −120 dB at 100 kHz. The number becomes more negative, which means less rejection. State the sign convention carefully.

**Problem 5.** A 2 V step takes 0.45 µs to settle to 1%. What is the average slew rate over the step? *Check:* $2/0.45=4.44\,\text{V}/\mu\text{s}$. The measured 10–90% slew rate is 4.63 V/µs; the difference is the linear settling tail.

**Problem 6.** Design a test bench to measure the input bias current of a BJT op-amp with $I_B=100\,\text{nA}$. What resistor do you use, and what error do you expect? *Hint:* use a 1 MΩ resistor from each input to ground and measure the voltage; 100 nA × 1 MΩ = 0.1 V. Match the source resistances to cancel the bias-current error, and keep the resistor tolerance better than the expected offset.

> **Trap to avoid:** the current in the 1 MΩ feedback resistor is not the input bias current. In this MOSFET op-amp, the gate current is zero; the 17.3 pA is the offset voltage divided by 1 MΩ. A real op-amp's bias current flows *into* the input pin, not through the feedback resistor only. Read the datasheet's test condition.

> **Trap to avoid:** the closed-loop CMRR and the open-loop CMRR are different measurements. The closed-loop value includes the loop gain and the test configuration; the open-loop value is the device parameter. The 96 dB and 103 dB numbers in this lesson are both correct for their benches. Do not average them or quote one as “the” CMRR.

> **Trap to avoid:** the slew rate is not a constant. The 1 V step gives 3.73 V/µs and the 2 V step gives 4.63 V/µs because the tail current rises with the input step. A current-source tail would give a more constant value. Quote the test condition with the number.

> **Trap to avoid:** a 2% width mismatch does not give 59 mV of offset in this model; it gives 0.58 mV. A 60 mV threshold mismatch gives 60 mV. The earlier note's “59 mV from 2% width mismatch” was a mislabeled threshold-mismatch run. The CMRR degradation is also different: width mismatch hurts CMRR (77 dB), threshold mismatch does not (96 dB). Record this in the errata.

### Errata for Lesson 29

- **The 2% width mismatch numbers were mislabeled.** A 2% input-pair width mismatch (M2 $W=102\,\mu\text{m}$) gives **0.58 mV** offset and **77.0 dB** closed-loop CMRR, not 59 mV and 38.4 dB. The 59–60 mV offset is reproduced by a **60 mV threshold mismatch** ($V_{TH}=1.56\,\text{V}$), and that case keeps a **95.9 dB** CMRR. The 38.4 dB figure is not reproducible from this bench; do not use it. If you need a 38 dB CMRR, look for a resistor-ratio mismatch in a difference amplifier, not an input-pair width mismatch.
- **The input bias current is not 17.3 pA.** The MOSFET gate current in the lesson model is zero. The 17.3 pA is the current in the 1 MΩ feedback resistor due to the 17.3 µV offset. A real FET-input op-amp has pA-level gate leakage; a BJT op-amp has nA to µA base current. The distinction matters when you choose the feedback resistor.
- **The closed-loop and open-loop CMRR differ.** The closed-loop sweep gives 95.8–96.6 dB; the open-loop AC test at 4 V gives 102.9 dB. The closed-loop value is what the unity-gain application sees; the open-loop value is the device parameter. Both are valid, but they are not interchangeable.
- **The slew rate is step-dependent.** The hand formula $I_{tail}/C_C=2.03\,\text{V}/\mu\text{s}$ assumes a constant tail current. The measured values are 3.73 V/µs (1 V step) and 4.63 V/µs (2 V step) because the 1 kΩ tail resistor delivers more current during a large differential input. A current-source tail would make the slew rate more constant.
- **The output swing low end is an input-mode limit.** The 1.6 V low end is set by the input pair and the NMOS output device together. Do not infer a 1.6 V output-stage saturation limit from it; the input common-mode range is part of the measurement.
- **The 1 mV injected error is 0.983 mV, not 1.000 mV.** The offset source is inside the feedback loop, so the finite loop gain reduces the output by 1.7%. This is a useful check on the loop gain, not a measurement error.

---

# Lesson 30 — Behavioral Op-Amp Macromodel: Turning Measurements into a Usable Model

**Razavi *Fundamentals* §12.7; S&S §9.6 and Appendix A.** The transistor-level op-amp from Lessons 25–29 is the right circuit for understanding bias, gain, and stability. It is the wrong circuit for building twenty application benches: it has a dozen nodes, its output bias is fragile, and a single wrong resistor sends it to a rail. This lesson turns the measured behavior into a **behavioral macromodel**: a small subcircuit that reproduces the DC gain, dominant pole, second pole, slew rate, rails, output resistance, input resistance, and offset, without pretending to be a transistor-level op-amp.

### 1. Concept

A macromodel is a contract. It says: “for the tests listed here, this model behaves like the real op-amp.” It does not say the model is the real op-amp. The contract is useful only if you know what is inside it.

The Lesson 30 model has five stages:

1. **Input resistance** $R_{in}=1\,\text{M}\Omega$ between the two inputs.
2. **Offset voltage** $V_{OS}=1\,\text{mV}$ in series with the non-inverting input.
3. **Transconductance stage** $g_m=1\,\text{mA/V}$, with a hard current limit of ±159 µA, driving $R_1=1\,\text{G}\Omega$ in parallel with $C_1=159.155\,\text{pF}$.
4. **Second stage** a unity-gain buffer, then $R_2=1\,\text{k}\Omega$ and $C_2=79.577\,\text{pF}$ low-pass, then a rail clamp at ±11.5 V.
5. **Output resistance** $R_{out}=75\,\Omega$.

The first stage sets the DC gain and the dominant pole; the second stage sets the second pole; the current limit sets the slew rate; the rail clamp sets the output swing; the 75 Ω resistor sets the output impedance. Every element has a job, and every job is a measurement from Lesson 29 or Lesson 28.

**What the model includes:** finite DC gain, two poles, a hard slew limit, output rails, finite output resistance, finite input resistance, and a DC offset.

**What the model does not include:** common-mode rejection (it is infinite), power-supply rejection (it is infinite), input bias current (it is zero), noise, distortion, thermal drift, overload recovery, and any nonlinearity other than the rail and slew clamps. Those omissions are acceptable for Lessons 31–33, which are about topology and design equations. They are not acceptable for a precision instrumentation amplifier or an audio power amplifier; for those, use the transistor-level model or a vendor macromodel.

**Why not use the transistor op-amp for the application lessons?** Because the application lesson should fail for application reasons, not because the op-amp's bias drifted. If the inverting amplifier has the wrong gain, you want to blame the resistor ratio, not the 1 kΩ tail. The macromodel removes the transistor-level distractions and keeps the behavior that matters: gain, bandwidth, slew, and rails.

### 2. Hand derivation

**DC gain.** The first stage is a transconductance into a resistance:

$A_1=g_mR_1=(1\,\text{mA/V})(1\,\text{G}\Omega)=10^6\quad(120\,\text{dB}).$

The second stage is a unity-gain buffer with a passive RC, so its DC gain is 1. The total DC gain is $A_0=10^6$.

**Dominant pole.** The first-stage node sees $R_1\parallel C_1$:

$f_{p1}=\frac{1}{2\pi R_1C_1}=\frac{1}{2\pi(10^9)(159.155\times10^{-12})}=1\,\text{Hz}.$

**Unity-gain frequency.** Above the dominant pole, the first stage is an integrator:

$|A_1(f)|=\frac{g_m}{2\pi fC_1}, \qquad \text{UGF}=\frac{g_m}{2\pi C_1}=\frac{10^{-3}}{2\pi(159.155\times10^{-12})}=1\,\text{MHz}.$

**Second pole.** The second stage:

$f_{p2}=\frac{1}{2\pi R_2C_2}=\frac{1}{2\pi(10^3)(79.577\times10^{-12})}=2\,\text{MHz}.$

**Phase margin.** At the unity-gain frequency, the first pole contributes 90° and the second contributes $\arctan(1/2)=26.6°$:

$\text{PM}=180°-90°-26.6°=63.4°.$

The exact open-loop simulation gives a UGF of 910 kHz and a phase margin of 65.5°, because the second pole also lowers the UGF slightly. The hand estimate is close enough to predict “about 60°.”

**Slew rate.** The current limit charges $C_1$:

$\text{SR}=\frac{I_{max}}{C_1}=\frac{159\,\mu\text{A}}{159.155\,\text{pF}}=0.999\,\text{V}/\mu\text{s}.$

This is the large-signal limit. The first-stage transconductance can deliver 1 mA/V × the differential input; for a 1 V differential input it would want 1 mA, but the clamp holds it to 159 µA. That is why the model slews at about 1 V/µs instead of 6.3 V/µs.

**Output rails.** The behavioral source clips at ±11.5 V. With a 10 kΩ load and a 75 Ω output resistor, the divider gives

$V_{rail,loaded}=11.5\frac{10\,\text{k}}{10\,\text{k}+75}=11.414\,\text{V}.$

The unloaded rail is 11.5 V; the loaded rail is 11.414 V. This is a useful reminder that “rail-to-rail” is a marketing phrase, not a device characteristic.

**Closed-loop bandwidth.** For a single-pole op-amp with feedback factor $\beta$,

$f_{-3\,\text{dB}}\approx \text{UGF}\cdot\beta.$

For non-inverting gain 10, $\beta=1/10$, so 100 kHz. For unity gain, $\beta=1$, so 1 MHz. The second pole pushes the actual unity-gain −3 dB to about 1.4 MHz and adds a small peak; the gain-10 −3 dB is about 103 kHz. The single-pole formula is the design estimate, not the final answer.

**Offset.** The 1 mV source is in series with the non-inverting input. In unity gain, the output sits 1 mV above the input: a 1 V step ends at 1.001 V. In gain 10, the offset is amplified by 10: 10 mV at the output. A real op-amp's offset is also input-referred, so this scaling is correct.

**Assumptions:** the model is used in negative feedback, the supplies are ±12 V, the load is 10 kΩ or higher, and the signal is within the rails. The model has no common-mode range limit; it will happily accept an input at 100 V and produce a clipped output. Do not use it to test input common-mode range or CMRR.

### 3. Worked numerical example

The reference benches are `mac_ac.cir` (unity gain, AC), `mac_g10.cir` (non-inverting gain 10, AC), `mac_step.cir` (unity-gain 1 V step), `mac_step_100m.cir` (0.1 V step), and `mac_dc2.cir` (DC transfer).

**Unity-gain AC.** With a 1 mV AC input, the output at low frequency is 1.000 mV, so the gain is 1.000. The −3 dB frequency is:

- **1.403 MHz** by interpolation between sweep points;
- **1.445 MHz** at the first sweep bin below $1/\sqrt{2}$.

The difference is the 50-points-per-decade grid. Quote “about 1.4 MHz” and say which number you used. For reference, the closed-loop gain at 1 MHz is 0.890 (relative to 1) and its phase is −63.8°; the open-loop gain there is 0.888 and its phase is −116.6°. The two phases are different because the feedback adds the input signal to the output.

**Open-loop UGF and phase margin.** From a separate open-loop AC run with the offset zeroed and a 1 GΩ output bias:

- UGF: **910 kHz**
- Phase at UGF: **−114.5°**
- Phase margin: **65.5°**

The hand estimate was 1 MHz and 63.4°. The 10% UGF difference is the second pole; the 2° phase difference is the exact device behavior.

**Gain-10 AC.** With $R_F=90\,\text{k}\Omega$ and $R_G=10\,\text{k}\Omega$, the DC gain is 10.00. The −3 dB frequency is:

- **103.3 kHz** by interpolation;
- **104.7 kHz** at the sweep bin.

The single-pole estimate is 100 kHz. The second pole adds a small amount of phase lag, and the closed-loop response is very slightly peaked, so the −3 dB point is a few percent high.

**Unity-gain step, 1 V.** Input: 0 V to 1 V at 1 µs, 100 ns edge, 5 µs high, 10 µs period. Output:

- Final value: **1.001 V** (the 1 mV offset).
- Peak: **1.0114 V**.
- Overshoot: **1.04%**.
- 10–90% slew rate: **0.976 V/µs**.
- 1% settling: **1.345 µs**.
- 0.1% settling: **1.615 µs**.

**Unity-gain step, 0.1 V.** Same edge, smaller amplitude:

- Final value: **0.101 V**.
- Peak: **0.1051 V**.
- Overshoot: **4.10%**.
- 1% settling: **0.795 µs**.
- 0.1% settling: **1.205 µs**.

The 0.1 V step is the small-signal case: its 4.10% overshoot is close to the 4.3% predicted by the two-pole model with a 65.5° phase margin. The 1 V step is slew-limited: the output cannot follow the input edge, so the loop never sees the full error, and the overshoot is only 1.04%. **A larger step can have less overshoot than a smaller one** when the slew limit dominates. This is a common surprise in the lab.

**DC transfer.** Sweeping the input from −12 V to +12 V:

- Slope: **0.999999**.
- Offset at $V_{in}=0$: **1.000 mV**.
- Positive rail with 10 kΩ load: **+11.414 V**.
- Negative rail with 10 kΩ load: **−11.414 V**.
- Unloaded rails: **±11.5 V**.

**Predicted summary:**

| Quantity | Hand | Reference sim | Difference |
|---|---|---|---|
| $A_0$ | $10^6$ (120 dB) | $10^6$ | <1% |
| $f_{p1}$ | 1 Hz | 1 Hz | — |
| UGF | 1 MHz | 910 kHz | 9% |
| $f_{p2}$ | 2 MHz | 2 MHz | — |
| Phase margin | 63.4° | 65.5° | 2.1° |
| Slew rate | 0.999 V/µs | 0.976 V/µs | 2.3% |
| Unity-gain −3 dB | 1 MHz | 1.403 MHz (interp.) | 40% |
| Gain-10 −3 dB | 100 kHz | 103.3 kHz (interp.) | 3.3% |
| Offset | 1 mV | 1.000 mV | <1% |
| Positive rail (10 kΩ) | 11.414 V | 11.414 V | <1% |
| Negative rail (10 kΩ) | −11.414 V | −11.414 V | <1% |
| 1 V step overshoot | ~4% (linear) | 1.04% (slew-limited) | large |
| 0.1 V step overshoot | ~4.3% (linear) | 4.10% | 5% |

The unity-gain −3 dB is the one large “difference”: the single-pole estimate is 1 MHz, but the second pole and the closed-loop peaking push the actual −3 dB to 1.4 MHz. This is not a model error; it is the difference between the unity-gain frequency and the closed-loop −3 dB frequency. Do not use them interchangeably.

### 4. Circuit

**The macromodel subcircuit:**

```ngspice
.subckt OPAMP inp inn out vcc vee
Rin inp inn 1Meg
Vos ip inp DC 1m
Bgm 0 n1 I = min(max(1m*V(ip,inn), -159u), 159u)
R1 n1 0 1G
C1 n1 0 159.155p
Bclamp n1 0 I = (V(n1)>11.5 ? (V(n1)-11.5)*1 : 0) + (V(n1)<-11.5 ? (V(n1)+11.5)*1 : 0)
E2 n2 0 n1 0 1
R2 n2 n3 1k
C2 n3 0 79.577p
Bout out_int 0 V = min(max(V(n3), -11.5), 11.5)
Rout out_int out 75
.ends
```

**Unity-gain AC (`mac_ac.cir`):**

```ngspice
* Lesson 30 behavioral op-amp macromodel test
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN inp 0 DC 0 AC 1m
X1 inp out out vcc vee OPAMP
RL out 0 10k
.control
op
print all
ac dec 50 0.1 100Meg
setplot ac1
wrdata mac_ac.txt v(out)
.endc
.end
```

![Schematic — Lesson 30: behavioral op-amp macromodel test](../figures/lesson30-behavioral-op-amp-macromodel-test.png)

![Plot — Behavioral op-amp macromodel test](../graphs/mac_ac.png)

**Non-inverting gain 10 (`mac_g10.cir`):**

```ngspice
* Lesson 30 macromodel non-inverting gain 10
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN inp 0 DC 0 AC 1m
X1 inp fb out vcc vee OPAMP
RF out fb 90k
RG fb 0 10k
RL out 0 10k
.control
op
print all
ac dec 50 0.1 100Meg
setplot ac1
wrdata mac_g10_ac.txt v(out)
.endc
.end
```

![Schematic — Lesson 30: macromodel non-inverting gain 10](../figures/lesson30-macromodel-non-inverting-gain-10.png)

![Plot — Macromodel, non-inverting gain 10](../graphs/mac_g10_ac.png)

**Unity-gain step (`mac_step.cir`):**

```ngspice
* Lesson 30 macromodel unity-gain step
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN inp 0 PULSE(0 1 1u 100n 100n 5u 10u)
X1 inp out out vcc vee OPAMP
RL out 0 10k
.control
tran 10n 8u
setplot tran1
wrdata mac_step.txt v(out) v(inp)
.endc
.end
```

![Schematic — Lesson 30: macromodel unity-gain step](../figures/lesson30-macromodel-unity-gain-step.png)

![Plot — Macromodel, unity-gain step](../graphs/mac_step.png)

For the small-signal step, change the pulse to `PULSE(0 0.1 1u 100n 100n 5u 10u)` and the output file to `mac_step_100m.txt`.

**DC transfer (`mac_dc2.cir`):**

```ngspice
* Lesson 30 macromodel DC transfer and rails
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN inp 0 DC 0
X1 inp out out vcc vee OPAMP
RL out 0 10k
.control
dc VIN -12 12 0.01
setplot dc1
wrdata mac_dc2.txt v(out)
.endc
.end
```

![Schematic — Lesson 30: macromodel DC transfer and rails](../figures/lesson30-macromodel-dc-transfer-and-rails.png)

![Plot — Macromodel DC transfer and rails](../graphs/mac_dc2.png)

**Open-loop AC (`mac_ol2.cir`):**

```ngspice
* Lesson 30 macromodel open-loop AC
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN inp 0 DC 0 AC 1
X1 inp 0 out vcc vee OPAMP
RL out 0 10k
RBIAS out 0 1G
.control
op
ac dec 50 0.1 10Meg
setplot ac1
wrdata mac_ol2.txt v(out)
.endc
.end
```

![Schematic — Lesson 30: macromodel open-loop AC](../figures/lesson30-macromodel-open-loop-ac.png)

![Plot — Macromodel, open-loop AC](../graphs/mac_ol2.png)

The open-loop bench needs the offset zeroed and the 1 GΩ output bias; without them, the output saturates at a rail and the AC analysis is meaningless.

**Notes on the connections:**

- The `Bgm` source is a nonlinear behavioral current source. The `min(max(...))` is the slew limit. At small differential input it is linear with $g_m=1\,\text{mA/V}$; at large input it clamps at ±159 µA.
- `R1` and `C1` are in parallel from `n1` to ground. The current from `Bgm` flows into this impedance, producing the first-stage voltage.
- `E2` is a unity-gain voltage-controlled voltage source. It isolates the high-impedance `n1` node from the second-stage RC.
- `Bout` is a behavioral voltage source that clamps `n3` to ±11.5 V. The 75 Ω `Rout` is the output resistance.
- The 1 mV offset source is in series with the non-inverting input (`ip` to `inp`). The feedback must connect to `inn`, not `ip`.
- The model has no common-mode input range, no CMRR, and no PSRR. Do not use it for those tests.

### 5. Analysis commands

Run the unity-gain AC:

```bash
ngspice -b mac_ac.cir > mac_ac.log 2>&1
```

The low-frequency output should be 1.000 mV for a 1 mV input, so the gain is 1.000. The −3 dB point is about 1.4 MHz. If the output is 0 V, the feedback is connected to the wrong input or the offset has railed the output.

Run the gain-10 AC:

```bash
ngspice -b mac_g10.cir > mac_g10.log 2>&1
```

The DC gain should be 10.00 and the −3 dB about 103 kHz. If the gain is 11, $R_F$ is 100 kΩ instead of 90 kΩ. If the gain is 1, the feedback is open.

Run the step:

```bash
ngspice -b mac_step.cir > mac_step.log 2>&1
```

Measure the final value (1.001 V), the overshoot, the 10–90% slew rate, and the settling. The reference values are 1.04% overshoot and 0.976 V/µs. For the 0.1 V step, the overshoot is 4.10%, which is the small-signal value.

Run the DC transfer:

```bash
ngspice -b mac_dc2.cir > mac_dc2.log 2>&1
```

The slope should be 1.000, the offset 1 mV, and the rails ±11.414 V with a 10 kΩ load. If the rails are ±12 V, the clamp is not working; if they are ±11.5 V, the load resistor is missing or open.

**How to adapt the model.** To model a different op-amp, change five things:

1. $A_0$ and UGF: choose $g_m$ and $C_1$ from $\text{UGF}=g_m/(2\pi C_1)$, then $R_1=A_0/g_m$.
2. Second pole: choose $R_2C_2=1/(2\pi f_{p2})$.
3. Slew rate: choose $I_{max}=\text{SR}\cdot C_1$.
4. Rails: change the clamp voltages.
5. $R_{out}$, $R_{in}$, $V_{OS}$: change the corresponding elements.

Do not change the model to “fix” a circuit. If the application is wrong, the model should show it.

**A check on the model's own consistency.** The unity-gain −3 dB (1.4 MHz) is higher than the open-loop UGF (910 kHz). That is not a contradiction: the closed-loop −3 dB is not the unity-gain frequency. The loop gain crosses 0 dB at 910 kHz; the closed-loop response peaks slightly and stays within 3 dB until 1.4 MHz. If you use “−3 dB = UGF” for a unity-gain buffer, you will underestimate the bandwidth by 40% in this model. For gain 10, the estimate is much better (103 kHz vs 100 kHz) because the loop gain at the crossover is lower and the peaking is smaller.

### 6. Comparison table

| Quantity | Hand | Reference sim | Your sim |
|---|---|---|---|
| $A_0$ | $10^6$ (120 dB) | $10^6$ | |
| $f_{p1}$ | 1 Hz | 1 Hz | |
| UGF | 1 MHz | 910 kHz | |
| $f_{p2}$ | 2 MHz | 2 MHz | |
| Phase margin | 63.4° | 65.5° | |
| Slew rate | 0.999 V/µs | 0.976 V/µs | |
| Unity-gain −3 dB | 1 MHz | 1.403 MHz (interp.) | |
| Unity-gain −3 dB, bin | — | 1.445 MHz | |
| Gain-10 −3 dB | 100 kHz | 103.3 kHz (interp.) | |
| Gain-10 −3 dB, bin | — | 104.7 kHz | |
| Offset | 1 mV | 1.000 mV | |
| Positive rail, 10 kΩ | 11.414 V | 11.414 V | |
| Negative rail, 10 kΩ | −11.414 V | −11.414 V | |
| Unloaded rails | ±11.5 V | ±11.5 V | |
| 1 V step overshoot | ~4% (linear) | 1.04% | |
| 1 V step slew | ~1 V/µs | 0.976 V/µs | |
| 1 V step 1% settling | — | 1.345 µs | |
| 1 V step 0.1% settling | — | 1.615 µs | |
| 0.1 V step overshoot | ~4.3% (linear) | 4.10% | |
| 0.1 V step 1% settling | — | 0.795 µs | |
| 0.1 V step 0.1% settling | — | 1.205 µs | |

**What the table says.** The model matches its design targets: 120 dB DC gain, 1 MHz UGF, 2 MHz second pole, 1 V/µs slew, 1 mV offset, ±11.5 V rails, 75 Ω output. The derived closed-loop numbers (1.4 MHz unity-gain −3 dB, 103 kHz gain-10 −3 dB, 1.04% large-signal overshoot, 4.10% small-signal overshoot) are consequences, not independent targets. That is how a macromodel should work: a small number of fitted parameters, and a larger number of predictions you can check.

### 7. Numericals

**Problem 1.** Design a macromodel with $A_0=120\,\text{dB}$, UGF $=10\,\text{MHz}$, phase margin $=60°$, SR $=10\,\text{V}/\mu\text{s}$, rails $\pm15\,\text{V}$, $R_{out}=50\,\Omega$, $R_{in}=10\,\text{M}\Omega$, and $V_{OS}=0.5\,\text{mV}$. Choose $g_m$, $R_1$, $C_1$, $R_2$, $C_2$, and $I_{max}$. *Check:* choose $g_m=1\,\text{mA/V}$ and $C_1=g_m/(2\pi\text{UGF})=15.915\,\text{pF}$; $R_1=A_0/g_m=10^9\,\Omega$; $I_{max}=\text{SR}\cdot C_1=159.15\,\mu\text{A}$; for 60° PM, $f_{p2}=\text{UGF}/\tan(30°)=17.32\,\text{MHz}$; with $R_2=1\,\text{k}\Omega$, $C_2=1/(2\pi\cdot1\,\text{k}\cdot17.32\,\text{M})=9.19\,\text{pF}$. The rails and $R_{out}$ are direct.

**Problem 2.** The model's unity-gain −3 dB is 1.4 MHz but its UGF is 910 kHz. Explain why the closed-loop bandwidth is larger than the unity-gain frequency. *Hint:* the loop gain crosses 0 dB at 910 kHz, but the closed-loop response has a small peak because the phase margin is 65.5°; the −3 dB point is on the falling side of that peak. The two frequencies are not the same quantity.

**Problem 3.** Change $C_1$ from 159.155 pF to 15.9155 pF. Predict the new UGF, dominant pole, and slew rate. *Check:* UGF = 10 MHz, $f_{p1}=10\,\text{Hz}$, SR = 159 µA/15.9155 pF = 10 V/µs. The DC gain is unchanged because $R_1$ is unchanged.

**Problem 4.** Change the current limit from 159 µA to 500 µA. Predict the new slew rate and the 1 V step settling. *Check:* SR = 500 µA/159.155 pF = 3.14 V/µs; the 1 V step's slew time falls from about 1 µs to 0.32 µs. The small-signal AC response is unchanged.

**Problem 5.** The model's output is loaded with 100 Ω instead of 10 kΩ. Predict the rail and the gain error. *Check:* the divider is $100/(100+75)=0.571$, so the rail is 6.57 V and the gain is reduced by the same factor at low frequency. The model's 75 Ω output resistance is not negligible for a 100 Ω load. A real op-amp would also current-limit; this model does not.

**Problem 6.** Add a 1 kΩ resistor in series with the non-inverting input. What happens to the offset and the gain? *Hint:* the input resistance is 1 MΩ, so the 1 kΩ creates a negligible divider (0.1%); the offset is unchanged because the offset source is after the resistor. If you put the resistor before the offset source, it forms a divider with the input resistance. This is a good check on where the offset is injected.

> **Trap to avoid:** do not use the macromodel to measure CMRR, PSRR, or input bias current. It has infinite CMRR and PSRR and zero bias current by construction. A simulation that “measures” 200 dB CMRR is measuring the model's idealization, not the op-amp. Use the transistor-level bench for those parameters.

> **Trap to avoid:** do not equate the unity-gain −3 dB with the UGF. In this model they are 1.4 MHz and 910 kHz. The UGF is where the open-loop gain crosses 0 dB; the closed-loop −3 dB is where the closed-loop gain falls by 3 dB. They are related by the phase margin and the closed-loop peaking, not by an identity.

> **Trap to avoid:** a larger step can have *less* overshoot than a smaller step. The 1 V step overshoots 1.04%; the 0.1 V step overshoots 4.10%. The 1 V step is slew-limited, so the output never reaches the full error and the loop does not ring as much. If you tune the compensation on a large step, you may miss the small-signal peaking.

> **Trap to avoid:** the rail clamp is not an output-stage model. It clips at ±11.5 V with zero recovery time and no current limit. A real op-amp takes microseconds to recover from saturation and may draw excessive supply current. Do not use this model for overload-recovery or short-circuit tests.

### Errata for Lesson 30

- **The −63.8° phase at 1 MHz is the closed-loop phase, not the open-loop phase.** The earlier note labeled it open-loop. The open-loop gain at 1 MHz is 0.888 with a phase of −116.6°; the closed-loop unity-gain response at 1 MHz is 0.890 with a phase of −63.8°. The feedback adds the input to the output and shifts the phase. The UGF is 912 kHz with an open-loop phase of −114.5°, giving a 65.5° phase margin.
- **The unity-gain −3 dB is 1.4 MHz, not 1 MHz.** The single-pole estimate is 1 MHz, but the second pole and the closed-loop peaking move the −3 dB point to 1.403 MHz (interpolated) or 1.445 MHz (sweep bin). The UGF is 910 kHz. Do not use “−3 dB = UGF” for a unity-gain buffer with a 65° phase margin.
- **The gain-10 −3 dB is 103.3 kHz, not 104.7 kHz.** The 104.7 kHz figure is the first sweep bin below the −3 dB level; interpolation gives 103.3 kHz. The difference is small, but state which number you used.
- **The 1 V step overshoot is 1.04%, but the small-signal overshoot is 4.10%.** The 1 V step is slew-limited; the 0.1 V step is not. The earlier note quoted 1.1% for the 1 V step and did not mention the small-signal value. Both are correct for their amplitudes, and the difference is the lesson.
- **The model's input resistance is 1 MΩ, not infinite.** In the application lessons, this loads the feedback network and the source. For most benches the error is small, but it is not zero. If you need a high-impedance input, add a buffer or increase $R_{in}$ and note the change.
- **The model has no CMRR, PSRR, or bias current.** The application lessons use it for topology and transient behavior, not for op-amp characterization. The Lesson 31 difference-amplifier CMRR of 179.33 dB with matched resistors is a numerical artifact of the ideal op-amp (measured at 1 Hz; it collapses to 122.34 dB at 1 kHz as op-amp gain falls). A real op-amp is limited to about 96 dB by its own CMRR.
- **The output rail is a hard clamp.** The unloaded rail is ±11.5 V; with a 10 kΩ load it is ±11.414 V because of the 75 Ω output resistor. A real op-amp's rail depends on the output current, temperature, and saturation voltage. Do not quote ±11.5 V as a universal swing.

# Lesson 31 — Inverting, Non-Inverting, and Difference Amplifiers

**Razavi *Fundamentals* §8–9; S&S §4–5.** Lesson 30 turned the measured op-amp behavior into a reusable behavioral macromodel (`OPAMP`, ±12 V rails, 1 mV offset, 0.976 V/µs slew, 910 kHz UGF, ±11.414 V loaded rails). This lesson uses that macromodel as the building block and focuses on what the *feedback network* does: closed-loop gain, noise gain, input impedance, bandwidth, resistor tolerance, CMRR, and slew-limited sine behavior.

The `OPAMP` macromodel has infinite CMRR and PSRR and zero bias current by construction, so the CMRR numbers in this lesson come from the resistor network (and the finite op-amp gain at frequency), not from an op-amp CMRR parameter. A real op-amp adds its own CMRR limit (about 96 dB), so a real difference amplifier can never beat the op-amp's CMRR no matter how well you match the resistors.

---

### 1. Concept

All three circuits are the same op-amp with a different feedback topology. The key quantity is the **noise gain** (the gain from the input-referred offset to the output), which sets both the output DC offset and the closed-loop bandwidth:

$A_{n} = 1 + \frac{R_f}{R_g}$ (non-inverting), $A_{n} = 1 + \frac{R_F}{R_1}$ (inverting).

- **Inverting amplifier:** input at the inverting input through $R_g$, feedback $R_f$ from output to the inverting input, non-inverting input grounded. Gain $= -R_f/R_g$. Input impedance $\approx R_g$. The offset is amplified by the noise gain.
- **Non-inverting amplifier:** input at the non-inverting input, feedback divider $R_f/R_g$ to the inverting input. Gain $= 1+R_f/R_g$. Input impedance is bootstrapped to a very large value ($\approx A_{ol} R_{in} / A_n$). The offset is amplified by the noise gain.
- **Difference amplifier:** a balanced subtractor. With matched ratios $R_2/R_1 = R_4/R_3$ (here $R_1=R_2=10\,\text{k}$, $R_3=R_4=100\,\text{k}$ in the notation below), the differential gain is $R_4/R_3=10$ and the output responds to $(V_2 - V_1)\cdot 10$ while rejecting common-mode signals. Resistor mismatch is what limits CMRR.

**Slew-limited sine testing.** The macromodel slews at 0.976 V/µs. A sine of peak amplitude $V_p$ at frequency $f$ requires a maximum slope of $2\pi f V_p$. When the required slope exceeds 0.976 V/µs, the output can't keep up, the sine distorts, and THD rises. The full-power bandwidth for a 1 Vpk sine is $0.976/(2\pi) \approx 155\,\text{kHz}$.

---

### 2. Hand derivation

**Inverting amplifier.** Virtual ground at the inverting input, so input current $I_{in}=V_{in}/R_g$ flows through $R_f$:

$V_{out} = -I_{in}R_f = -V_{in}\frac{R_f}{R_g} \;\Rightarrow\; A_v = -\frac{R_f}{R_g}.$

With $R_g=10\,\text{k}$, $R_f=100\,\text{k}$: $A_v = -10$ (20 dB). Input impedance $Z_{in}\approx R_g=10\,\text{k}\Omega$. Noise gain $A_n=1+R_f/R_g=11$, so the 1 mV offset appears at the output as $\approx 11\,\text{mV}$. Closed-loop bandwidth $\approx \text{UGF}\cdot\beta = 910\,\text{kHz}/11 \approx 82.7\,\text{kHz}$ (single-pole estimate).

**Non-inverting amplifier.** Non-inverting input at $V_{in}$, feedback divider sets the inverting input to $V_{out} R_g/(R_f+R_g)$. With infinite op-amp gain the two inputs are equal:

$V_{in} = V_{out}\frac{R_g}{R_f+R_g} \;\Rightarrow\; A_v = 1+\frac{R_f}{R_g}.$

With $R_f=90\,\text{k}$, $R_g=10\,\text{k}$: $A_v = 10$. Noise gain $A_n=10$, output offset $\approx 10\,\text{mV}$, bandwidth $\approx 910\,\text{kHz}/10 = 91\,\text{kHz}$. Input impedance: the bootstrapped input sees $Z_{in}\approx A_{ol}R_{in}/A_n$. At low frequency $A_{ol}=10^6$, so $Z_{in}\approx 10^6\cdot10^6/10 = 10^{11}\,\Omega$ (100 GΩ), falling with frequency as $A_{ol}$ drops.

**Difference amplifier.** With $R_3=R_1$ and $R_4=R_2$ (balanced), superposition gives

$V_{out} = \frac{R_4}{R_3}(V_2 - V_1).$

With $R_1=R_2=10\,\text{k}$, $R_3=R_4=100\,\text{k}$: $V_{out}=10(V_2-V_1)$. A common-mode signal $V_1=V_2$ ideally gives $V_{out}=0$. Resistor mismatch $\delta$ in any one resistor gives a common-mode gain $A_{cm}\approx A_v\delta$, so

$\text{CMRR} \approx \frac{A_v}{A_{v}\delta} = \frac{1}{\delta}\cdot\frac{1+A_v}{1} \approx \frac{1+A_v}{\delta}$

for a single-resistor mismatch $\delta$; with $A_v=10$ and $\delta=1\%$: $\text{CMRR}\approx 11/0.01 = 1100$ (60.8 dB). A simultaneous worst-case mismatch of all four resistors gives roughly $(1+A_v)/(4\delta) = 11/0.04 = 275$ (48.8 dB).

---

### 3. Worked numerical example

Reference benches (run exactly as written):

**Inverting amplifier** (`l31_inv`): $R_g=10\,\text{k}$, $R_f=100\,\text{k}$, gain $-10$.
- DC gain magnitude: **9.999888** (phase $180^\circ$)
- Output offset with inputs grounded: **+11.0999 mV** (noise gain 11 $\times$ 1 mV)
- Input impedance: **10.0 kΩ** @ 1 kHz
- −3 dB bandwidth: **93.5 kHz** (interpolated)

**Non-inverting amplifier** (`l31_noninv`): $R_f=90\,\text{k}$, $R_g=10\,\text{k}$, gain $+10$.
- DC gain: **9.999898**
- Output offset: **+10.0899 mV** (noise gain 10 $\times$ 1 mV)
- Input impedance (bootstrapped): **70.1 GΩ @ 1 Hz**, **99.2 MΩ @ 1 kHz**, **1.38 MΩ @ 100 kHz**
- −3 dB bandwidth: **103.3 kHz** (interpolated)

**Difference amplifier** (`l31_diff`): $R_1=R_2=10\,\text{k}$, $R_3=R_4=100\,\text{k}$, gain $+10$.
- Differential gain: **9.999887** @ 1 Hz
- Output offset with inputs grounded: **+11.1999 mV**
- Matched CMRR: **179.33 dB** @ 1 Hz ($A_{cm}=1.08\times10^{-8}$); **122.34 dB** @ 1 kHz (falls with frequency as op-amp gain drops)
- 1% resistor mismatch (any one resistor): CMRR **≈ 60.8–60.9 dB**
- Worst-case 4-resistor mismatch ($R_1=9.9\,\text{k},R_2=10.1\,\text{k},R_3=101\,\text{k},R_4=99\,\text{k}$): CMRR **48.63 dB**

**Slew-limited sine tests** (non-inverting gain 10; THD from an FFT over the last 4 cycles, $N=8192$, no window):

| Input | $V_{out,pk}$ | Required SR | Measured max $|dv/dt|$ | THD |
|---|---|---|---|---|
| 1 kHz, 0.3 Vpk in (2.9998 Vpk out) | 2.9998 V | 0.019 V/µs | 0.019 V/µs | ≈ 0% |
| 50 kHz, 0.22 Vpk in (1.9809 Vpk out) | 1.9809 V | 0.622 V/µs | 0.622 V/µs | ≈ 0% |
| 100 kHz, 0.07 Vpk in (0.5031 Vpk out) | 0.5031 V | 0.316 V/µs | 0.316 V/µs | ≈ 0% |
| 150 kHz, 0.1765 Vpk in (1.0004 Vpk out) | 1.0004 V | 0.943 V/µs | 0.943 V/µs | ≈ 0% |
| 100 kHz, 0.3 Vpk in (1.9303 Vpk out) | 1.9303 V | 1.213 V/µs | 0.991 V/µs | **5.07%** (H3 5.05%) |
| 200 kHz, 0.229 Vpk in (0.9307 Vpk out) | 0.9307 V | 1.170 V/µs | 0.991 V/µs | **3.86%** |
| 200 kHz, 0.5 Vpk in (1.1033 Vpk out) | 1.1033 V | 1.386 V/µs | 0.991 V/µs | **9.61%** (H3 9.31%) |
| Inverting, 100 kHz, 0.3 Vpk in | 1.8789 V | 1.181 V/µs | 0.991 V/µs | **4.16%** |

The 150 kHz / 1 Vpk case is still clean (required SR 0.943 V/µs < 0.976 V/µs); at 100 kHz with a 3 Vpk input the required 1.213 V/µs exceeds the 0.976 V/µs limit and the output slews, producing 5.07% THD dominated by the 3rd harmonic.

---

### 4. Circuit

**The `OPAMP` macromodel** (embedded in the first netlist of the lesson; later netlists use the same subcircuit):

```ngspice
.subckt OPAMP inp inn out vcc vee
Rin inp inn 1Meg
Vos ip inp DC 1m
Bgm 0 n1 I = min(max(1m*V(ip,inn), -159u), 159u)
R1 n1 0 1G
C1 n1 0 159.155p
Bclamp n1 0 I = (V(n1)>11.5 ? (V(n1)-11.5)*1 : 0) + (V(n1)<-11.5 ? (V(n1)+11.5)*1 : 0)
E2 n2 0 n1 0 1
R2 n2 n3 1k
C2 n3 0 79.577p
Bout out_int 0 V = min(max(V(n3), -11.5), 11.5)
Rout out_int out 75
.ends
```

**Inverting amplifier, gain −10 (`l31_inv_ac.cir`):**

```ngspice
* Lesson 31 inverting amplifier, gain -10
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN src 0 DC 0 AC 1
RG src inn 10k
RF out inn 100k
X1 0 inn out vcc vee OPAMP
RL out 0 10k
.control
op
print v(out) v(inn)
ac dec 50 1 10Meg
setplot ac1
wrdata l31_inv_ac.txt v(out) i(VIN)
.endc
.end
```

![Schematic — Lesson 31: inverting amplifier, gain -10](../figures/lesson31-inverting-amplifier-gain-10.png)

![Plot — Inverting amplifier, gain −10](../graphs/l31_inv_ac.png)

**Non-inverting amplifier, gain +10 (`l31_noninv_ac.cir`):**

```ngspice
* Lesson 31 non-inverting amplifier, gain +10
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN src 0 DC 0 AC 1
RF out fb 90k
RG fb 0 10k
X1 src fb out vcc vee OPAMP
RL out 0 10k
.control
op
print v(out) v(fb)
ac dec 50 1 10Meg
setplot ac1
wrdata l31_noninv_ac.txt v(out) i(VIN)
.endc
.end
```

![Schematic — Lesson 31: non-inverting amplifier, gain +10](../figures/lesson31-non-inverting-amplifier-gain-10.png)

![Plot — Non-inverting amplifier, gain +10](../graphs/l31_noninv_ac.png)

**Difference amplifier, differential mode (`l31_diff_dm.cir`) and common-mode mode (`l31_diff_cm.cir`):**

```ngspice
* Lesson 31 difference amplifier, differential input V2 = 1, V1 = 0
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
V1 s1 0 DC 0 AC 0
V2 s2 0 DC 0 AC 1
R1 s1 inn 10k
R2 s2 inp 10k
RF out inn 100k
R4 inp 0 100k
X1 inp inn out vcc vee OPAMP
RL out 0 10k
.control
op
print v(out)
ac dec 50 1 10Meg
setplot ac1
wrdata l31_diff_dm.txt v(out)
.endc
.end
```

![Schematic — Lesson 31: difference amplifier, differential input V2 = 1, V1 = 0](../figures/lesson31-difference-amplifier-differential-input-v2-1-v1-0.png)

![Plot — Difference amplifier, differential input V2 = 1, V1 = 0](../graphs/l31_diff_dm.png)

For the common-mode run, set `V1 s1 0 DC 0 AC 1` and `V2 s2 0 DC 0 AC 1` (both inputs driven equally) and write `l31_diff_cm.txt`. Mismatch runs change one resistor by ±1% (e.g. `R4 inp 0 101k`) or all four for the worst case.

**Slew-limited sine test (`l31_sine_100k_3v.cir`, distorted example):**

```ngspice
* Lesson 31 slew-limited sine: non-inverting gain 10, 100 kHz, 3 Vpk input
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN src 0 SIN(0 0.3 100k)
RF out fb 90k
RG fb 0 10k
X1 src fb out vcc vee OPAMP
RL out 0 10k
.control
tran 5n 120u
setplot tran1
wrdata l31_sine_100k_3v.txt v(out) v(src)
.endc
.end
```

![Schematic — Lesson 31: slew-limited sine: non-inverting gain 10, 100 kHz, 3 Vpk input](../figures/lesson31-slew-limited-sine-non-inverting-gain-10-100-khz-3-vpk-input.png)

![Plot — Slew-limited sine: non-inverting gain 10, 100 kHz, 3 Vpk input](../graphs/l31_sine_100k_3v.png)

For the clean cases, change the amplitude/frequency as in the table (e.g. `SIN(0 0.1765 150k)` for the 150 kHz / 1 Vpk clean case, `tran 5n 80u`). Compute THD in Python from the last 4 integer cycles with no window (ngspice `four` is unavailable in this build).

---

### 5. Analysis commands

```bash
ngspice -b l31_inv_ac.cir > l31_inv_ac.log 2>&1
ngspice -b l31_noninv_ac.cir > l31_noninv_ac.log 2>&1
ngspice -b l31_diff_dm.cir > l31_diff_dm.log 2>&1
ngspice -b l31_diff_cm.cir > l31_diff_cm.log 2>&1
ngspice -b l31_sine_100k_3v.cir > l31_sine_100k_3v.log 2>&1
```

The `.op` printout shows the DC output offset (inverting +11.0999 mV, non-inverting +10.0899 mV, difference +11.1999 mV). The AC sweep gives gain, −3 dB bandwidth, and input impedance ($Z_{in}=1/i(V_{IN})$ for the inverting case). The transient gives the slew-limited waveform; export `v(out)` and `v(src)` and run a Python FFT over an integer number of cycles to get THD.

---

### 6. Comparison table

| Quantity | Hand | Reference sim | Your sim |
|---|---|---|---|
| Inverting DC gain magnitude | 10.000 | 9.999888 | |
| Inverting phase @ DC | 180° | 179.999° | |
| Inverting −3 dB bandwidth | ~82.7 kHz (est.) | 93.5 kHz (interp.) | |
| Inverting Zin @ 1 kHz | 10 kΩ | 10.0 kΩ | |
| Inverting output offset | 11 mV | +11.0999 mV | |
| Non-inverting DC gain | 10.000 | 9.999898 | |
| Non-inverting −3 dB bandwidth | ~91 kHz (est.) | 103.3 kHz (interp.) | |
| Non-inverting Zin @ 1 kHz | bootstrapped, very large | 99.2 MΩ | |
| Non-inverting output offset | 10 mV | +10.0899 mV | |
| Difference amp differential gain | 10.000 | 9.999887 | |
| Difference amp output offset | 11 mV | +11.1999 mV | |
| Difference amp matched CMRR @ 1 Hz | very large | 179.33 dB | |
| Difference amp matched CMRR @ 1 kHz | falls with f | 122.34 dB | |
| 1% mismatch (one resistor) CMRR | ~60.8 dB | 60.8–60.9 dB | |
| Worst-case 4-resistor mismatch CMRR | ~48.8 dB | 48.63 dB | |
| 150 kHz / 1 Vpk sine THD | < SR limit | ≈ 0% | |
| 100 kHz / 3 Vpk sine THD | SR exceeded | 5.07% (H3 5.05%) | |

**What the table says.** The resistor ratio sets the gain to within 0.002%; the 1 mV offset is multiplied by the noise gain; the −3 dB bandwidth follows $\text{UGF}/A_n$; and the difference amplifier's CMRR collapses from ~179 dB (matched) to ~49 dB (worst-case mismatch) — resistor matching, not the op-amp, is the CMRR bottleneck here.

---

### 7. Numericals

**Problem 1.** Design a non-inverting amplifier of gain 100 with $f_{-3\,\text{dB}} \ge 20\,\text{kHz}$ using the `OPAMP` macromodel. Choose $R_f$ and $R_g$, predict the bandwidth, and verify with ngspice. *Check:* noise gain 100 → bandwidth $\approx 910\,\text{kHz}/100 = 9.1\,\text{kHz}$, which is below 20 kHz; you cannot meet both gain 100 and 20 kHz bandwidth with this op-amp — reduce the gain or use a faster op-amp. This is the gain-bandwidth tradeoff.

**Problem 2.** A difference amplifier uses 1% tolerance resistors. Predict the worst-case CMRR at DC and verify by sweeping each resistor ±1% in ngspice. *Check:* single-resistor 1% → ~60.8 dB; all four worst-case → 48.63 dB. Which resistor dominates?

**Problem 3.** For the non-inverting gain-10 bench, find the largest input amplitude at 100 kHz that stays slew-clean (THD < 0.1%). *Check:* required SR $= 2\pi\cdot100\,\text{k}\cdot V_p \le 0.976\,\text{V}/\mu\text{s}$ → $V_p \le 1.55\,\text{V}$ out → input $\le 0.155\,\text{V}$ for gain 10. Verify by simulation.

**Problem 4.** Explain why the matched difference amplifier shows 179.33 dB CMRR even though the `OPAMP` macromodel has infinite CMRR. *Hint:* with perfectly matched resistors and ideal op-amp inputs, the common-mode gain is numerically zero; the measured 179.33 dB is the residual from finite op-amp gain and the solver, not a real op-amp CMRR. A real op-amp would cap this near its own CMRR (~96 dB).

> **Trap to avoid:** the 1 mV offset is multiplied by the **noise gain**, not the signal gain. In the inverting amplifier the signal gain is −10 but the noise gain is +11, so the output offset is +11 mV, not −10 mV. Always compute offset with the noise gain.

> **Trap to avoid:** difference-amplifier CMRR is set by resistor **ratio matching**, not absolute values. Scaling all resistors by 10 leaves CMRR unchanged; a 1% mismatch in one resistor destroys it. Match and tempco-track the resistors; 0.1% matching is needed for ~80 dB CMRR.

> **Trap to avoid:** do not use the `OPAMP` macromodel to measure the op-amp's own CMRR or PSRR. It has infinite CMRR/PSRR and zero bias current by construction. The 179.33 dB figure is a network artifact; a real op-amp limits a difference amplifier to roughly its own CMRR (about 96 dB).

> **Trap to avoid:** a slew-limited sine does not clip symmetrically — the output becomes a triangle-like wave whose peaks are rounded. THD rises sharply once $2\pi f V_p$ exceeds 0.976 V/µs, and the distortion is dominated by the 3rd harmonic.

### Errata for Lesson 31

- **The matched-resistor CMRR of 179.33 dB is a macromodel artifact, not a real op-amp CMRR.** The `OPAMP` model has infinite CMRR; with perfectly matched resistors the common-mode gain is driven to numerical zero, leaving only the finite open-loop gain residual. A real difference amplifier is limited by the op-amp's own CMRR (about 96 dB), so do not expect ~179 dB from hardware. The earlier draft value of 178.9 dB is superseded by the measured 179.33 dB at 1 Hz (and CMRR collapses to 122.34 dB at 1 kHz as op-amp gain falls).
- **The inverting amplifier's output offset is +11 mV (noise gain 11), not −10 mV.** Offset follows the noise gain $1+R_f/R_g$, not the signal gain $-R_f/R_g$.
- **State which bandwidth number you used.** Interpolation gives 93.5 kHz (inverting) and 103.3 kHz (non-inverting); the first sweep bin below −3 dB gives 95.5 kHz and 104.7 kHz. The difference is ~2–3%; be consistent.

# Lesson 32 — Integrators and Differentiators

**Razavi *Fundamentals* §9–10; S&S §4–6.** The `OPAMP` macromodel from Lesson 30 (1 mV offset, 0.976 V/µs slew, 910 kHz UGF, ±11.414 V loaded rails) is again the op-amp. This lesson is about what the *RC feedback network* does: integration, differentiation, and the limits imposed by DC offset, finite open-loop gain, bandwidth, and slew rate.

---

### 1. Concept

An **integrator** puts a capacitor in the feedback path and a resistor at the input: $V_{out} = -\frac{1}{RC}\int V_{in}\,dt$. A square wave in produces a triangle wave out; a constant input produces a ramp. The problem is DC: any input offset (here the 1 mV op-amp offset) is integrated forever, so the output drifts to a rail. A **lossy integrator** adds a resistor in parallel with the feedback capacitor to provide DC feedback and set a low-frequency pole. A **differentiator** swaps R and C: $V_{out} = -RC\frac{dV_{in}}{dt}$. A triangle in produces a square wave out. The problem is high frequency: gain keeps rising with $f$, so noise is amplified. A **practical differentiator** adds a series resistor at the input and a small capacitor in parallel with the feedback resistor to limit the high-frequency gain.

Three non-ideal effects bound everything:
1. **DC offset** (1 mV) → integrator output ramps to the rail unless there's DC feedback.
2. **Finite open-loop gain / bandwidth** (910 kHz UGF) → the integrator's gain stops rising at the unity-gain frequency; the differentiator's gain peaks then falls.
3. **Slew rate** (0.976 V/µs) → large, fast signals can't be followed; the output slope is clamped.

---

### 2. Hand derivation

**Ideal inverting integrator.** Feedback impedance $Z_f = 1/(sC)$, input $Z_{in}=R$:

$H(s) = \frac{V_{out}}{V_{in}} = -\frac{Z_f}{Z_{in}} = -\frac{1}{sRC}.$

For a step input $V_{in}=V$, the output is a ramp $V_{out}=-(V/RC)t$. With $R=10\,\text{k}$, $C=10\,\text{nF}$: $RC=100\,\mu\text{s}$, so a 1 V step ramps at $1/(100\,\mu\text{s}) = 10\,\text{V/s}$. The 1 mV offset ramps at $V_{os}/RC = 1\,\text{mV}/100\,\mu\text{s} = 10\,\text{V/s}$... it reaches the +11.414 V rail in $11.414/10 = 1.14\,\text{s}$. ✓ Matches measured 10.053 V/s and 1.138 s.

**Lossy integrator.** Feedback resistor $R_f$ in parallel with $C$:

$H(s) = -\frac{R_f/R_1}{1 + s R_f C}.$

DC gain $= -R_f/R_1$. Low-frequency pole $f_L = 1/(2\pi R_f C)$. Unity-gain frequency $f_u = 1/(2\pi R_1 C)$. With $R_1=10\,\text{k}$, $C=10\,\text{nF}$, $R_f=1\,\text{M}\Omega$: DC gain $= -100$ (40 dB), $f_L = 1/(2\pi\cdot10^6\cdot10^{-8}) = 15.9\,\text{Hz}$, $f_u = 1/(2\pi\cdot10^4\cdot10^{-8}) = 1.59\,\text{kHz}$.

**Practical differentiator.** Input resistor $R_1$, series input capacitor $C_1$, feedback $R_f$ with parallel $C_f$:

$H(s) = -\frac{R_f C_1 s}{(1 + s R_1 C_1)(1 + s R_f C_f)}.$

The input capacitor $C_1$ blocks DC (gain → 0 at DC) and the feedback capacitor $C_f$ caps the high-frequency gain. Poles: $f_{p1}=1/(2\pi R_1 C_1)$, $f_{p2}=1/(2\pi R_f C_f)$. With $R_1=1\,\text{k}$, $C_1=10\,\text{nF}$, $R_f=10\,\text{k}$, $C_f=100\,\text{pF}$: $f_{p1}=15.9\,\text{kHz}$, $f_{p2}=159\,\text{kHz}$, midband gain $= R_f/R_1 = 10$ (20 dB). The op-amp closed-loop bandwidth (~91 kHz at gain 10) also limits the response.

---

### 3. Worked numerical example

**Pure integrator, DC drift** (`l32_int_drift`): $R=10\,\text{k}$, $C=10\,\text{nF}$, 0 V input, `.ic v(out)=0`.
- Ramp slope: **10.053 V/s** (hand $V_{os}/RC = 1\,\text{mV}/100\,\mu\text{s} = 10\,\text{V/s}$)
- Reaches the +11.414 V rail at **1.138 s** (hand $11.414/10 = 1.14\,\text{s}$)
- Lesson: a pure integrator has no DC feedback and always rails; it needs a reset switch or a lossy feedback resistor.

**Pure integrator, square → triangle** (`l32_int_square`): $R=10\,\text{k}$, $C=10\,\text{nF}$, 1 kHz ±1 V square, `.ic v(out)=0`.
- Output slopes: **−9974 / +9994 V/s** (hand ∓10 000 V/s)
- Triangle peak-to-peak: **≈ 5.0 V** over each 0.5 ms half-cycle
- Centered at about −2.5 V because it starts at 0 and the first half-cycle ramps negative; a small offset drifts the baseline (~0.05 V over 5 ms).

**Lossy integrator AC** (`l32_lossy_ac`): $R_1=10\,\text{k}$, $C=10\,\text{nF}$, $R_f=1\,\text{M}\Omega$.
- DC gain magnitude: **99.79** (39.98 dB), phase 176.40° @ 1 Hz
- Low-frequency pole $f_L$: **15.95 Hz** (hand 15.915 Hz)
- Unity-gain frequency: **1589 Hz** (hand 1.59 kHz), phase ≈ 90.5° there
- Output DC offset (1 mV × noise gain 101): **+0.10199 V**
- With the lossy integrator the DC offset is bounded (≈ +0.1 V), so it does not rail.

**Lossy integrator, square wave (settled)** (`l32_lossy_square`, 1 kHz ±1 V, 100 ms): after the initial transient the output is a triangle centered at ≈ +0.10 V, peak-to-peak **≈ 5.0 V** (−2.39 V to +2.60 V), slopes ∓9981 V/s. The DC feedback holds the baseline near zero instead of drifting to a rail.

**Pure differentiator** (`l32_pure_diff_ac`, $C_1=10\,\text{nF}$, $R_f=10\,\text{k}$, no $R_1$/$C_f$): gain rises as $+20\,\text{dB/dec}$ without bound (peak 60.6 dB @ 40 kHz in the sim, limited only by the op-amp). It amplifies high-frequency noise and has ~0 DC gain but no HF limit — not practical.

**Practical differentiator AC** (`l32_diff_ac`): $R_1=1\,\text{k}$, $C_1=10\,\text{nF}$, $R_f=10\,\text{k}$, $C_f=100\,\text{pF}$.
- Peak gain: **9.05 (19.14 dB) @ 30.9 kHz** (hand midband $R_f/R_1=10$, limited by op-amp BW)
- Poles: $f_{p1}=15.9\,\text{kHz}$, $f_{p2}=159\,\text{kHz}$
- Gain rolls off above $f_{p2}$ (and is capped by the op-amp's ~91 kHz closed-loop bandwidth at gain 10)

**Practical differentiator, triangle → square** (`l32_tri_square`, Cf=100 pF): 1 kHz ±1 V triangle in (slew ±0.004 V/µs → output steps). Output square wave plateaus at **≈ ±0.4 V** with rounded transitions; the Cf=100 pF falling edge is **19.2 µs** (10–90%). The capacitor sets the edge speed: larger Cf → slower, cleaner edges; smaller Cf → faster edges but more noise.

**Slew-rate limit on an integrator** (`l32_slew_int_clean` / `_limit`, $R=10\,\text{k}$, $C=1\,\text{nF}$, 100 kHz square):
- ±3 V input: output slope **0.295 V/µs** (hand $3\,\text{V}/(10\,\text{k}\cdot1\,\text{nF}) = 0.3\,\text{V}/\mu\text{s}$) — clean, below the 0.976 V/µs limit.
- ±12 V input: ideal slope 1.2 V/µs but clamped to **0.993 V/µs** (the 0.976 V/µs slew limit) — output peak-to-peak collapses to ≈ 5.0 V instead of the ideal 12 V.

---

### 4. Circuit

**The `OPAMP` macromodel** (embedded in the first netlist; later netlists use the same subcircuit — see Lesson 31):

```ngspice
.subckt OPAMP inp inn out vcc vee
Rin inp inn 1Meg
Vos ip inp DC 1m
Bgm 0 n1 I = min(max(1m*V(ip,inn), -159u), 159u)
R1 n1 0 1G
C1 n1 0 159.155p
Bclamp n1 0 I = (V(n1)>11.5 ? (V(n1)-11.5)*1 : 0) + (V(n1)<-11.5 ? (V(n1)+11.5)*1 : 0)
E2 n2 0 n1 0 1
R2 n2 n3 1k
C2 n3 0 79.577p
Bout out_int 0 V = min(max(V(n3), -11.5), 11.5)
Rout out_int out 75
.ends
```

**Pure integrator: DC drift to the rail (`l32_int_drift.cir`):**

```ngspice
* Lesson 32 pure integrator: offset drifts output to the rail
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN src 0 DC 0
R1 src inn 10k
C1 inn out 10n
X1 0 inn out vcc vee OPAMP
RL out 0 10k
.ic v(out)=0 v(inn)=0
.control
tran 2m 1.5 0 2m uic
setplot tran1
wrdata l32_int_drift.txt v(out)
.endc
.end
```

![Schematic — Lesson 32: pure integrator: offset drifts output to the rail](../figures/lesson32-pure-integrator-offset-drifts-output-to-the-rail.png)

![Plot — Pure integrator: offset drifts output to the rail](../graphs/l32_int_drift.png)

**Pure integrator: square wave in, triangle out (`l32_int_square.cir`):**

```ngspice
* Lesson 32 integrator: square in, triangle out (R = 10k, C = 10n, RC = 100 us)
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN src 0 PULSE(-1 1 0 1u 1u 0.499m 1m)
R1 src inn 10k
C1 inn out 10n
X1 0 inn out vcc vee OPAMP
RL out 0 10k
.ic v(out)=0 v(inn)=0
.control
tran 1u 5m 0 1u uic
setplot tran1
wrdata l32_int_square.txt v(out) v(src)
.endc
.end
```

![Schematic — Lesson 32: integrator: square in, triangle out (R = 10k, C = 10n, RC = 100 us)](../figures/lesson32-integrator-square-in-triangle-out-r-10k-c-10n-rc-100-us.png)

![Plot — Integrator: square in, triangle out (R = 10 kΩ, C = 10 nF)](../graphs/l32_int_square.png)

**Lossy integrator AC (`l32_lossy_ac.cir`):**

```ngspice
* Lesson 32 lossy integrator AC: R1 = 10k, C = 10n, Rf = 1Meg
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN src 0 DC 0 AC 1
R1 src inn 10k
C1 inn out 10n
RF inn out 1Meg
X1 0 inn out vcc vee OPAMP
RL out 0 10k
.control
op
print v(out)
ac dec 50 1 10Meg
setplot ac1
wrdata l32_lossy_ac.txt v(out)
.endc
.end
```

![Schematic — Lesson 32: lossy integrator AC: R1 = 10k, C = 10n, Rf = 1Meg](../figures/lesson32-lossy-integrator-ac-r1-10k-c-10n-rf-1meg.png)

![Plot — Lossy integrator AC: R1 = 10 kΩ, C = 10 nF, Rf = 1 MΩ](../graphs/l32_lossy_ac.png)

**Lossy integrator square wave (settled) (`l32_lossy_square.cir`):** same as above but `VIN src 0 PULSE(-1 1 0 1u 1u 0.499m 1m)` and `tran 2u 100m 0 2u uic`, writing `v(out) v(src)`.

**Practical differentiator AC (`l32_diff_ac.cir`):**

```ngspice
* Lesson 32 practical differentiator: R1 = 1k, C1 = 10n, Rf = 10k, Cf = 100p
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN src 0 DC 0 AC 1
R1 src n1 1k
C1 n1 inn 10n
RF inn out 10k
CF inn out 100p
X1 0 inn out vcc vee OPAMP
RL out 0 10k
.control
op
print v(out)
ac dec 100 1 10Meg
setplot ac1
wrdata l32_diff_ac.txt v(out)
.endc
.end
```

![Schematic — Lesson 32: practical differentiator: R1 = 1k, C1 = 10n, Rf = 10k, Cf = 100p](../figures/lesson32-practical-differentiator-r1-1k-c1-10n-rf-10k-cf-100p.png)

![Plot — Practical differentiator: R1 = 1 kΩ, C1 = 10 nF, Rf = 10 kΩ, Cf = 100 pF](../graphs/l32_diff_ac.png)

**Differentiator: triangle in, square out (`l32_tri_square.cir`):**

```ngspice
* Lesson 32 differentiator: triangle in, square out (Cf = 100p)
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN src 0 PWL(0 0 0.25m 1 0.75m -1 1.25m 1 1.75m -1 2.25m 1 2.75m -1 3.25m 1 3.75m -1 4.25m 1)
R1 src n1 1k
C1 n1 inn 10n
RF inn out 10k
CF inn out 100p
X1 0 inn out vcc vee OPAMP
RL out 0 10k
.control
tran 0.2u 4m
setplot tran1
wrdata l32_tri_square.txt v(out) v(src)
.endc
.end
```

![Schematic — Lesson 32: differentiator: triangle in, square out (Cf = 100p)](../figures/lesson32-differentiator-triangle-in-square-out-cf-100p.png)

![Plot — Differentiator: triangle in, square out (Cf = 100 pF)](../graphs/l32_tri_square.png)

**Integrator slew test (`l32_slew_int_clean.cir`, ±3 V clean):** same as the drift netlist but `VIN src 0 PULSE(-3 3 0 10n 10n 5u 10u)`, `C1 inn out 1n`, `tran 5n 40u 0 5n uic`. For the slew-limited case change the pulse to ±12 V; the output slope clamps at 0.976 V/µs.

---

### 5. Analysis commands

```bash
ngspice -b l32_int_drift.cir > l32_int_drift.log 2>&1      # ramp slope, rail time
ngspice -b l32_int_square.cir > l32_int_square.log 2>&1    # triangle slopes, pp
ngspice -b l32_lossy_ac.cir > l32_lossy_ac.log 2>&1        # DC gain, fL, unity
ngspice -b l32_lossy_square.cir > l32_lossy_square.log 2>&1  # settled triangle
ngspice -b l32_diff_ac.cir > l32_diff_ac.log 2>&1          # differentiator poles/peak
ngspice -b l32_tri_square.cir > l32_tri_square.log 2>&1    # triangle→square edges
ngspice -b l32_slew_int_clean.cir > l32_slew_int_clean.log 2>&1  # slew limit
```

Measure slopes with a straight-line fit to a flat portion of the waveform, peak-to-peak from min/max over a settled cycle, and the −3 dB / unity points from the AC `.txt` file (interpolate between sweep points; ngspice `four` is unavailable, so THD — when needed — is an FFT over integer cycles).

---

### 6. Comparison table

| Quantity | Hand | Reference sim | Your sim |
|---|---|---|---|
| Pure integrator ramp slope (1 mV offset) | 10 V/s | 10.053 V/s | |
| Pure integrator rail time | 1.14 s | 1.138 s | |
| Pure integrator rail level | ±11.414 V | +11.4144 V | |
| Integrator triangle slope (10 k, 10 n, ±1 V) | ∓10 000 V/s | −9974 / +9994 V/s | |
| Integrator triangle p-p | 5.0 V | 5.01 V | |
| Lossy integrator DC gain | −100 (40 dB) | 99.79 (39.98 dB) | |
| Lossy integrator $f_L$ | 15.915 Hz | 15.95 Hz | |
| Lossy integrator unity gain | 1.59 kHz | 1.589 kHz | |
| Lossy integrator DC offset output | 1 mV × 101 | +0.10199 V | |
| Settled lossy triangle p-p | 5.0 V | 5.0 V (centered +0.1 V) | |
| Practical differentiator poles | 15.9 kHz / 159 kHz | peak 9.05 @ 30.9 kHz | |
| Practical differentiator midband gain | 10 (20 dB) | 9.05 (19.14 dB) | |
| Triangle→square edge (Cf=100 pF) | set by Cf | 19.2 µs (10–90%) | |
| Integrator clean slope (±3 V, 10 k, 1 n) | 0.3 V/µs | 0.295 V/µs | |
| Integrator slew-clamped (±12 V) | 1.2 V/µs ideal | 0.993 V/µs (0.976 limit) | |

**What the table says.** A pure integrator is useful only transiently — offset drifts it to a rail in about a second. Adding a feedback resistor makes a lossy integrator with a bounded DC output and a well-defined low-frequency pole. A differentiator needs both an input resistor (to set midband gain) and a feedback capacitor (to cap HF gain and set the edge speed); the op-amp's slew rate then clamps large fast signals.

---

### 7. Numericals

**Problem 1.** Design a lossy integrator with DC gain −10, $f_L = 10\,\text{Hz}$, and unity-gain frequency 1.59 kHz. Choose $R_1$, $C$, $R_f$ and verify the AC response and the settled square-wave output in ngspice. *Check:* $f_L=1/(2\pi R_f C)$, $f_u=1/(2\pi R_1 C)$, gain $=R_f/R_1=10$.

**Problem 2.** A pure integrator with $R=10\,\text{k}$, $C=10\,\text{nF}$ and the 1 mV offset drifts to a rail. How long does it take, and which rail? Verify, then add a feedback resistor to make it a lossy integrator that settles instead of railing. *Check:* drift $=10\,\text{V/s}$, rail in ≈1.14 s.

**Problem 3.** Design a practical differentiator with midband gain 10, poles at 15.9 kHz and 159 kHz. Verify the peak gain and frequency, then drive it with a 1 kHz triangle and measure the output square-wave amplitude and edge time. *Check:* $R_1=1\,\text{k}$, $C_1=10\,\text{nF}$, $R_f=10\,\text{k}$, $C_f=100\,\text{pF}$.

**Problem 4.** Find the largest input amplitude at 100 kHz that the integrator ($R=10\,\text{k}$, $C=1\,\text{nF}$) can reproduce slew-clean. *Check:* required slope $=V_p/(RC)=V_p/10\,\mu\text{s} \le 0.976\,\text{V}/\mu\text{s}$ → $V_p \le 9.76\,\text{V}$; beyond that the output slope clamps at 0.976 V/µs.

> **Trap to avoid:** a pure integrator has no DC feedback, so the 1 mV offset integrates forever and the output rails (≈1.14 s here). Always add a reset switch or a lossy feedback resistor for any real DC-coupled integrator.

> **Trap to avoid:** the lossy integrator's DC output is not zero — it's $V_{os}\times$noise gain ≈ +0.1 V here (noise gain 101). Measure the settled triangle about its true center, not about ground.

> **Trap to avoid:** a pure differentiator's gain rises with frequency without bound, so it amplifies noise and is limited only by the op-amp. You must add $R_1$ (midband gain) and $C_f$ (HF rolloff) to make it practical.

> **Trap to avoid:** slew rate clamps the *output* slope, not the input. A ±12 V input to the integrator asks for 1.2 V/µs but the output can only do 0.976 V/µs, so the triangle peak collapses. Don't confuse the input step with the achievable output step.

### Errata for Lesson 32

- **The pure-integrator AC sweep is not a valid closed-loop measurement.** With no DC feedback the op-amp sits at a rail (the drift test confirms it reaches +11.414 V in 1.14 s), so the small-signal AC gain is not the ideal $1/(2\pi fRC)$. Use the transient for the integrator and the lossy integrator's AC for a valid frequency response.
- **The drift slope is 10.053 V/s (≈10 V/s), set by $V_{os}/RC$.** An earlier draft attributed this to a different mechanism; it is simply the 1 mV offset integrated through the 100 µs time constant.
- **The differentiator's measured peak (9.05 @ 30.9 kHz) is below the ideal midband gain of 10** because the op-amp's closed-loop bandwidth (~91 kHz at gain 10) and the finite open-loop gain round off the peak. Use the simulated value, not the ideal $R_f/R_1=10$, above ~10 kHz.

# Lesson 33 — Active Filters: Sallen–Key and Multiple-Feedback

**Razavi *Fundamentals* §13; S&S §14.** This lesson builds second-order active filters around the `OPAMP` macromodel (±12 V rails, 1 mV offset, 0.976 V/µs slew, 910 kHz UGF). You will design a Sallen–Key low-pass and band-pass and a multiple-feedback band-pass, set $f_0$ and $Q$, check component sensitivity, and verify the finite gain-bandwidth requirement: the filter's center frequency must sit well below the op-amp's UGF or the realized $Q$ and peaking collapse.

---

### 1. Concept

A **Sallen–Key** filter uses the op-amp as a voltage-controlled voltage source (VCVS) gain block with an RC network. It's popular because it needs one op-amp, is not very sensitive to op-amp imperfections at low $f_0$, and the non-inverting input presents high impedance.

- **Sallen–Key low-pass (equal-component):** $R_1=R_2=R$, $C_1=C_2=C$. $f_0=1/(2\pi RC)$, $Q=1/(3-K)$ where $K=1+R_f/R_g$ is the op-amp gain. $K=1$ gives $Q=0.5$; $K=1.586$ gives the Butterworth $Q=0.707$; $K\to3$ sends $Q\to\infty$ (oscillation).
- **Sallen–Key band-pass (equal-component):** same resistors/capacitors, different arrangement. $f_0=\sqrt{2}/(2\pi RC)$, $Q=\sqrt{2}/(4-K)$, peak gain $=KQ/\sqrt{2}$. $K\to4$ sends $Q\to\infty$.
- **Multiple-feedback (MFB) band-pass:** the op-amp is used in the inverting configuration with two capacitors and three resistors. It inverts (phase = −180° at $f_0$), gives good $Q$ with moderate resistor spread, and is more sensitive to component tolerances than Sallen–Key.

The recurring design constraint is **finite gain-bandwidth**: at $f_0$ the loop gain is roughly $\text{UGF}/f_0$. If $f_0$ approaches UGF, the op-amp can no longer enforce the feedback, so the realized $Q$ drops, the peak shifts, and the filter can even become unstable. Rule of thumb: keep $f_0 \le \text{UGF}/10$ for the hand formulas to hold. With UGF = 910 kHz, that's $f_0 \lesssim 90\,\text{kHz}$.

---

### 2. Hand derivation

**Sallen–Key low-pass, equal component.** With the op-amp as a gain block $K$ ($V_{out}=K\,V_{nb}$) and negative feedback holding the two inputs equal:

$H(s) = \frac{K}{1 + s(3-K)RC + s^2 C^2 R^2}$

so

$f_0 = \frac{1}{2\pi RC}, \qquad Q = \frac{1}{3-K}, \qquad K = 3 - \frac{1}{Q}.$

DC gain $= K$. With $R=10\,\text{k}$, $C=10\,\text{nF}$: $f_0 = 1/(2\pi\cdot10^4\cdot10^{-8}) = 1591.5\,\text{Hz}$.

- $K=1$ ($R_f=0$): $Q=0.5$, DC gain 1
- $K=1.586$ ($R_f=5.86\,\text{k}$): $Q=0.707$ (Butterworth), DC gain 1.586 (4.01 dB)
- $K=2$ ($R_f=10\,\text{k}$): $Q=1$, DC gain 2
- $K=2.8$ ($R_f=18\,\text{k}$): $Q=5$, DC gain 2.8
- $K\to3$: $Q\to\infty$ (unstable/oscillates)

**Sallen–Key band-pass, equal component:**

$H(s) = \frac{K\,sCR}{1 + s(4-K)CR + s^2 C^2 R^2/2}$

so

$f_0 = \frac{\sqrt{2}}{2\pi RC}, \qquad Q = \frac{\sqrt{2}}{4-K}, \qquad K = 4 - \frac{\sqrt{2}}{Q}, \qquad \text{peak gain} = \frac{KQ}{\sqrt{2}}.$

With $R=10\,\text{k}$, $C=10\,\text{nF}$: $f_0 = \sqrt{2}/(2\pi\cdot10^{-4}) = 2250.8\,\text{Hz}$.

- $Q=2$: $K = 4 - 0.7071 = 3.2929$ ($R_f = 22.93\,\text{k}$), peak $= 3.2929\cdot2/\sqrt{2} = 4.656$ (13.36 dB)
- $Q=5$: $K = 4 - 0.2828 = 3.7172$ ($R_f = 27.17\,\text{k}$), peak $= 3.7172\cdot5/\sqrt{2} = 13.14$ (22.37 dB)
- $K\to4$: $Q\to\infty$ (unstable)

**MFB band-pass.** With equal capacitors $C_1=C_2=C$, passband gain $H_0$, center frequency $f_0$, and $Q$:

$H_0 = \frac{R_2}{2R_1},\qquad f_0 = \frac{1}{2\pi C\sqrt{R_1R_2R_B/(R_1+R_B)}}\approx\frac{1}{2\pi C\sqrt{R_B R_2}}\ (R_B\ll R_1)$

$Q \approx \frac{1}{2 C Q \omega_0 R_B}\Rightarrow R_B = \frac{1}{4\pi f_0 C Q},\qquad R_1 R_2 = \frac{1}{(2\pi f_0 C)^2},\qquad R_2 = 2 H_0 R_1$

where $R_B$ is the shunt resistor from the inverting-input node to ground. For $f_0=1\,\text{kHz}$, $Q=5$, $H_0=1$, $C=100\,\text{nF}$: $R_B = 1/(4\pi\cdot10^3\cdot10^{-7}\cdot5) = 159\,\Omega$, $R_2 = 2R_1$, and $R_1R_2 = 1/((2\pi\cdot10^3\cdot10^{-7})^2) \approx 2.53\times10^5$ → $R_1\approx 7.96\,\text{k}\Omega$, $R_2\approx 15.9\,\text{k}\Omega$.

---

### 3. Worked numerical example

**Sallen–Key low-pass** ($R=10\,\text{k}$, $C=10\,\text{nF}$, $f_0=1591.5\,\text{Hz}$):

| $K$ | $R_f$ ($R_g=10\,\text{k}$) | $Q=1/(3-K)$ | DC gain | Measured peak | Measured $f_{-3\,\text{dB}}$ vs DC |
|---|---|---|---|---|---|
| 1.000 | 0 | 0.5 | 1.000 | 1.000 | 1025 Hz |
| 1.586 | 5.86 kΩ | 0.707 | 1.586 (4.01 dB) | 1.586 (no peak) | 1592 Hz (= $f_0$) |
| 2.000 | 10 kΩ | 1.0 | 2.000 | 2.314 @ 1.12 kHz (7.29 dB) | 2021 Hz |
| 2.800 | 18 kΩ | 5.0 | 2.800 (8.94 dB) | 14.153 @ 1.57 kHz (23.02 dB) | 2440 Hz |

The $K=1.586$ (Butterworth) case is maximally flat with $f_{-3\,\text{dB}}=f_0=1592$ Hz. As $K$ rises the response peaks near $f_0$ and $Q$ grows; $K\to3$ would oscillate.

**Sallen–Key band-pass** ($R=10\,\text{k}$, $C=10\,\text{nF}$, $f_0=2250.8\,\text{Hz}$):

| $Q$ | $K$ | $R_f$ | Hand peak | Measured peak | Measured $Q$ |
|---|---|---|---|---|---|
| 2 | 3.2929 | 22.93 kΩ | 4.656 (13.36 dB) | 4.6556 @ 2239 Hz | 2.02 |
| 5 | 3.7172 | 27.17 kΩ | 13.14 (22.37 dB) | 13.097 @ 2213 Hz | 5.00 |

Phase at $f_0$ ≈ 0° (non-inverting band-pass). The realized $Q$ matches hand because $f_0 \ll \text{UGF}$.

**MFB band-pass** ($f_0=1\,\text{kHz}$, $Q=5$, $H_0=1$, $C=100\,\text{nF}$, $R_1=7.96\,\text{k}$, $R_B=162\,\Omega$, $R_2=15.9\,\text{k}$):
- Measured peak: **1.001 (0.008 dB) @ 996.7 Hz**, phase −180° at $f_0$ (inverting), $f_L=902.7\,\text{Hz}$, $f_H=1100.5\,\text{Hz}$, BW $=197.8\,\text{Hz}$, **$Q=5.04$**
- Hand: $f_0=1\,\text{kHz}$, $Q=5$, peak 1 (0 dB). ✓

**Finite gain-bandwidth degradation** (same MFB resistors, smaller capacitors to raise $f_0$ toward UGF):

| Target $f_0$ | C | Measured $f_{peak}$ | Measured $Q$ | Comment |
|---|---|---|---|---|
| 1 kHz | 100 nF | 996.7 Hz | 5.04 | clean ($f_0\ll$UGF) |
| 10 kHz | 10 nF | 9546 Hz | 5.35 | $f_0$ shifts down, $Q$ up |
| 100 kHz | 1 nF | 70.5 kHz | 6.98 | severe — $f_0$ too close to UGF |

At $f_0=100\,\text{kHz}$ (UGF/9.1), the op-amp loop gain at $f_0$ is only ≈9, so the filter can't hold its $Q$: the peak moves from 100 kHz to 70.5 kHz and $Q$ rises from 5 to 7. This is the finite gain-bandwidth requirement in action — keep $f_0$ at least a decade below UGF.

**Component sensitivity** (MFB $f_0=1\,\text{kHz}$, $Q=5$): changing $R_2$ by +5% ($15.9\,\text{k}\to16.695\,\text{k}$) moves the peak to **972.7 Hz** and $Q$ to **5.16**. MFB filters are sensitive to resistor tolerance; use 1% or better resistors and expect $f_0$ and $Q$ to shift.

---

### 4. Circuit

**The `OPAMP` macromodel** (embedded in the first netlist; later netlists use the same subcircuit — see Lesson 31):

```ngspice
.subckt OPAMP inp inn out vcc vee
Rin inp inn 1Meg
Vos ip inp DC 1m
Bgm 0 n1 I = min(max(1m*V(ip,inn), -159u), 159u)
R1 n1 0 1G
C1 n1 0 159.155p
Bclamp n1 0 I = (V(n1)>11.5 ? (V(n1)-11.5)*1 : 0) + (V(n1)<-11.5 ? (V(n1)+11.5)*1 : 0)
E2 n2 0 n1 0 1
R2 n2 n3 1k
C2 n3 0 79.577p
Bout out_int 0 V = min(max(V(n3), -11.5), 11.5)
Rout out_int out 75
.ends
```

**Sallen–Key low-pass (`l33_sklp_k1586.cir`, Butterworth $K=1.586$):**

```ngspice
* Lesson 33 Sallen-Key low-pass, R = 10k, C = 10n, f0 = 1591.5 Hz, K = 1.586
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN src 0 DC 0 AC 1
R1 src na 10k
R2 na nb 10k
C1 na out 10n
C2 nb 0 10n
RF out fb 5.86k
RG fb 0 10k
X1 nb fb out vcc vee OPAMP
RL out 0 10k
.control
op
print v(out)
ac dec 200 10 100k
setplot ac1
wrdata l33_sklp_k1586.txt v(out)
.endc
.end
```

![Schematic — Lesson 33: Sallen-Key low-pass, R = 10k, C = 10n, f0 = 1591.5 Hz, K = 1.586](../figures/lesson33-sallen-key-low-pass-r-10k-c-10n-f0-1591-5-hz-k-1-586.png)

![Plot — Sallen–Key low-pass, f0 = 1591.5 Hz, K = 1.586](../graphs/l33_sklp_k1586.png)

For the other $K$ values change `RF`: `0` ($K=1$, $Q=0.5$), `10k` ($K=2$, $Q=1$), `18k` ($K=2.8$, $Q=5$). For the sensitivity case use `18.18k` ($K$ +1%). For the high-bandwidth case use $R=1\,\text{k}$, $C=1\,\text{nF}$ ($f_0\approx159\,\text{kHz}$) to watch finite-GBW move the response.

**Sallen–Key band-pass (`l33_skbp_q5.cir`, $Q=5$):**

```ngspice
* Lesson 33 Sallen-Key band-pass, equal R = 10k C = 10n, f0 = 2250.8 Hz, Q = 5
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN src 0 DC 0 AC 1
R1 src na 10k
C2 na 0 10n
R3 na out 10k
C1 na nb 10n
R2 nb 0 10k
RF out fb 27.17k
RG fb 0 10k
X1 nb fb out vcc vee OPAMP
RL out 0 10k
.control
op
print v(out)
ac dec 400 100 100k
setplot ac1
wrdata l33_skbp_q5.txt v(out)
.endc
.end
```

![Schematic — Lesson 33: Sallen-Key band-pass, equal R = 10k C = 10n, f0 = 2250.8 Hz, Q = 5](../figures/lesson33-sallen-key-band-pass-equal-r-10k-c-10n-f0-2250-8-hz-q-5.png)

![Plot — Sallen–Key band-pass, f0 = 2250.8 Hz, Q = 5](../graphs/l33_skbp_q5.png)

For $Q=2$ change `RF` to `22.93k` ($K=3.2929$).

**Multiple-feedback band-pass (`l33_mfb_1k_q5.cir`, $f_0=1\,\text{kHz}$, $Q=5$):**

```ngspice
* Lesson 33 MFB band-pass, f0 = 1 kHz, Q = 5, H0 = 1
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN src 0 DC 0 AC 1
R1A src n2 7.96k
R1B n2 0 162
C1 n2 n3 100n
C2 n2 out 100n
R2 n3 out 15.9k
X1 0 n3 out vcc vee OPAMP
RL out 0 10k
.control
op
print v(out)
ac dec 400 100 100k
setplot ac1
wrdata l33_mfb_1k_q5.txt v(out)
.endc
.end
```

![Schematic — Lesson 33: MFB band-pass, f0 = 1 kHz, Q = 5, H0 = 1](../figures/lesson33-mfb-band-pass-f0-1-khz-q-5-h0-1.png)

![Plot — MFB band-pass, f0 = 1 kHz, Q = 5, H0 = 1](../graphs/l33_mfb_1k_q5.png)

For the finite-GBW cases keep the resistors and change `C1`/`C2` to `10n` ($f_0\to10\,\text{kHz}$) or `1n` ($f_0\to100\,\text{kHz}$). For the tolerance case change `R2` to `16.695k` (+5%).

---

### 5. Analysis commands

```bash
ngspice -b l33_sklp_k1586.cir > l33_sklp_k1586.log 2>&1
ngspice -b l33_skbp_q5.cir > l33_skbp_q5.log 2>&1
ngspice -b l33_mfb_1k_q5.cir > l33_mfb_1k_q5.log 2>&1
```

Read the DC offset from `.op`, then the AC `.txt`: find the peak (resonant frequency and gain), the −3 dB points on either side of the peak ($f_L$, $f_H$, BW $= f_H - f_L$, $Q = f_0/\text{BW}$), and the phase at $f_0$. Interpolate between sweep points; ngspice `four` is unavailable. For transient checks (step response, ringing) add a `.control tran ...` block.

---

### 6. Comparison table

| Quantity | Hand | Reference sim | Your sim |
|---|---|---|---|
| SK LP $f_0$ ($R=10\,\text{k},C=10\,\text{n}$) | 1591.5 Hz | 1591.7 Hz ($K=1.586$) | |
| SK LP $Q=1/(3-K)$ | 0.707 ($K=1.586$) | Butterworth, flat | |
| SK LP $K=2.8$, $Q=5$ peak | $2.8\times5/\sqrt{1-1/100}\approx14.07$ | 14.153 (23.02 dB) @ 1.57 kHz | |
| SK BP $f_0=\sqrt2/(2\pi RC)$ | 2250.8 Hz | 2213–2239 Hz | |
| SK BP $Q=2$ peak | 4.656 (13.36 dB) | 4.6556 @ 2239 Hz, $Q=2.02$ | |
| SK BP $Q=5$ peak | 13.14 (22.37 dB) | 13.097 @ 2213 Hz, $Q=5.00$ | |
| MFB $f_0=1\,\text{kHz}, Q=5$ peak | 1 (0 dB) | 1.001 @ 996.7 Hz, $Q=5.04$ | |
| MFB phase at $f_0$ | −180° (inverting) | −180° | |
| MFB $f_0=10\,\text{kHz}$ (finite GBW) | 10 kHz | 9546 Hz, $Q=5.35$ | |
| MFB $f_0=100\,\text{kHz}$ (finite GBW) | 100 kHz | 70.5 kHz, $Q=6.98$ | |
| MFB $R_2$ +5% tolerance | shifts $f_0,Q$ | 972.7 Hz, $Q=5.16$ | |

**What the table says.** Sallen–Key and MFB both deliver the hand-design $f_0$ and $Q$ when $f_0\ll\text{UGF}$. As $f_0$ approaches UGF (910 kHz), the realized $Q$ and peak depart from hand and the peak frequency shifts — keep $f_0\lesssim \text{UGF}/10$. MFB is more sensitive to resistor tolerance (±5% in $R_2$ moves $Q$ from 5 to 5.16 and $f_0$ by ~3%).

---

### 7. Numericals

**Problem 1.** Design a Sallen–Key low-pass with $f_0 = 1\,\text{kHz}$, $Q = 1$ (maximally flat is $Q=0.707$; here $Q=1$ gives mild peaking). Choose $R$, $C$, $K$, $R_f$, verify $f_0$, $Q$, and the peak in ngspice, and confirm the phase passes through −90° at $f_0$. *Check:* pick $C=10\,\text{nF}$, $R=1/(2\pi f_0 C)=15.9\,\text{k}$, $K=3-1/Q=2$, $R_f=(K-1)R_g$.

**Problem 2.** Design an MFB band-pass with $f_0 = 10\,\text{kHz}$, $Q = 5$, $H_0 = 1$ using $C=10\,\text{nF}$. Compute $R_1$, $R_B$, $R_2$, verify in ngspice, then repeat with $C=1\,\text{nF}$ (target $f_0=100\,\text{kHz}$) and observe how finite gain-bandwidth degrades $Q$ and shifts $f_0$. *Check:* with $C=10\,\text{nF}$ the result should be near $f_0=10\,\text{kHz}$, $Q\approx5$; with $C=1\,\text{nF}$ expect severe degradation (peak moves to ~70 kHz, $Q$ rises).

**Problem 3.** Show component sensitivity: take the $f_0=1\,\text{kHz}$, $Q=5$ MFB design and sweep $R_2$ from −5% to +5%. Plot/tabulate $f_0$ and $Q$ vs tolerance. *Check:* +5% in $R_2$ → $f_0\approx973\,\text{Hz}$, $Q\approx5.16$.

**Problem 4.** Explain why the Sallen–Key low-pass with $K=2.8$ ($Q=5$) peaks at 23 dB while $K=1.586$ ($Q=0.707$) has no peak, and why pushing $K$ toward 3 makes the circuit oscillate. *Check:* $Q=1/(3-K)$; as $K\to3$, $Q\to\infty$ and the poles move onto the imaginary axis.

> **Trap to avoid:** finite gain-bandwidth. The hand formulas assume infinite op-amp gain at $f_0$. With UGF = 910 kHz, keep $f_0\lesssim 90\,\text{kHz}$; at $f_0=100\,\text{kHz}$ the realized $Q$ and peak frequency depart strongly from hand.

> **Trap to avoid:** Sallen–Key low-pass $Q=1/(3-K)$ blows up as $K\to3$; $K=3$ is the oscillation boundary. Stay at least a few percent below ($K\le2.8$, $Q=5$, is a practical limit).

> **Trap to avoid:** MFB band-pass inverts, so phase at $f_0$ is −180°, not 0°. Don't mistake this for instability — it's the expected inverting response.

> **Trap to avoid:** MFB $f_0$ and $Q$ depend on products and ratios of resistors ($R_1R_2$, $R_B$), so a ±5% tolerance in one resistor shifts both $f_0$ and $Q$. Use matched, 1% (or better) resistors and verify by simulation.

### Errata for Lesson 33

- **Sallen–Key band-pass formulas:** for the equal-component topology used here, $f_0=\sqrt{2}/(2\pi RC)$ (not $1/(2\pi RC)$) and $Q=\sqrt{2}/(4-K)$ (so $K=4-\sqrt{2}/Q$, with $K\to4$ the oscillation boundary). The peak gain is $KQ/\sqrt{2}$. These are the values confirmed by symbolic analysis and ngspice.
- **MFB design equations** use equal capacitors $C_1=C_2=C$ and $R_B\ll R_1$; the exact $f_0$ includes the $(R_1+R_B)$ term. The tabulated values ($R_1=7.96\,\text{k}$, $R_B=162\,\Omega$, $R_2=15.9\,\text{k}$, $C=100\,\text{nF}$) give $f_0=996.7\,\text{Hz}$, $Q=5.04$ — verify rather than trusting rounded hand values.
- **Finite gain-bandwidth is real here:** the $f_0=100\,\text{kHz}$ MFB case peaks at 70.5 kHz with $Q=6.98$ instead of 100 kHz/$Q=5$, because the op-amp loop gain at $f_0$ is only ≈9. This is not a simulation error — it's the lesson.

# Lesson 34 — Comparators and Op-Amp Non-Idealities

**Razavi *Fundamentals* §8–9; S&S §4–5.** The `OPAMP` macromodel from Lesson 30 is an open-loop building block with very high gain (~10⁶ at DC). Used without feedback, it acts as a **comparator**: the output rails to whichever supply is closer, depending on which input is higher. This lesson covers comparators, Schmitt triggers (comparators with hysteresis), window comparators, relaxation oscillators, and the non-idealities that arise when real op-amps are used open-loop: input offset voltage, finite gain, limited bandwidth, and slew rate.

The `OPAMP` macromodel has a built-in 1 mV input offset, ±11.5 V rail clamps, 75 Ω output resistance, and 0.976 V/µs slew rate. These non-idealities directly affect comparator behavior: offset shifts the switching threshold, slew rate limits how fast the output can transition, and finite gain means the output never quite reaches the ideal rail.

---

### 1. Concept

A **comparator** is an op-amp used open-loop: no feedback network, inputs compared directly, output swings to the supply rails. If $V_+ > V_-$, output goes to the positive rail; if $V_+ < V_-$, output goes to the negative rail. Comparators are used for zero-crossing detection, level sensing, PWM generation, and analog-to-digital conversion.

A **Schmitt trigger** is a comparator with positive feedback (hysteresis). The switching threshold depends on the output state: a higher threshold when transitioning LOW→HIGH, a lower threshold when transitioning HIGH→LOW. This prevents chattering when the input is near the threshold and makes the circuit immune to noise on the input signal.

A **window comparator** uses two comparators with different reference voltages to detect whether an input voltage lies within a window. The output is active only when $V_{low} < V_{in} < V_{high}$.

A **relaxation oscillator** combines a Schmitt trigger with an RC integrator: the capacitor charges and discharges between the two hysteresis thresholds, producing a square wave at the output and a triangle wave across the capacitor.

**Op-amp non-idealities** matter when the op-amp is used open-loop:
- **Input offset voltage** shifts the comparator's switching threshold
- **Finite open-loop gain** means the output approaches but never exactly reaches the rail
- **Slew rate** limits how fast the output can transition between rails
- **Bandwidth** limits how fast the comparator can respond to input changes
- **Finite output resistance** attenuates positive feedback, reducing Schmitt trigger hysteresis

---

### 2. Hand derivation

**Basic comparator.** With no feedback, $V_{out} = A_{ol}(V_+ - V_-)$. With $A_{ol} = 10^6$, even a 1 µV difference drives the output to a rail. The switching threshold is $V_+ = V_-$. With input offset $V_{os}$, the effective threshold becomes $V_+ - V_- = V_{os}$.

**Schmitt trigger.** With positive feedback through a resistor divider from output to non-inverting input, the threshold depends on output state:

With $R_1$ from $V_{in}$ to $V_+$ and $R_f$ from $V_{out}$ to $V_+$, KCL at the non-inverting node gives

$V_+ = V_{in}\frac{R_f}{R_1+R_f} + V_{out}\frac{R_1}{R_1+R_f}$.

Switching occurs when $V_+=0$ (the inverting input is grounded), so

$V_{th} = -V_{out}\frac{R_1}{R_f} = \mp V_{sat}\frac{R_1}{R_f}$

for $V_{out}=\pm V_{sat}$. The upper and lower thresholds are separated by

$V_{hyst} = 2 V_{sat}\frac{R_1}{R_f}$.

With $V_{sat} = 11.4$ V, $R_1 = 10$ kΩ, $R_f = 100$ kΩ, the non-inverting node is $V_+ = V_{in}R_f/(R_1+R_f) + V_{out}R_1/(R_1+R_f)$ (the input and output resistors swap roles in the divider). Setting $V_+=0$ gives $V_{th}=\mp V_{sat}R_1/R_f=\mp 11.4\cdot10/100=\mp1.14$ V, so the hysteresis width is $2.28$ V. The measured values are +1.139 V and −1.141 V. The 75 Ω output resistance and 1 MΩ input resistance change this by well under 0.1%, not by a factor of ten.

**Propagation delay.** The comparator's propagation delay is set by slew rate and overdrive: for a small input step (small overdrive), the op-amp's internal nodes must slew before the output can switch. For a large overdrive, the delay approaches the slew-rate-limited transition time: $t_{pd} \approx \frac{2 V_{sat}}{SR} \approx \frac{22.8\text{ V}}{0.976\text{ V}/\mu\text{s}} \approx 23\,\mu\text{s}$ for a full rail-to-rail transition.

**Relaxation oscillator frequency.** The capacitor charges between the lower threshold $V_L$ and upper threshold $V_H$ through resistor $R$:

$f_{osc} = \frac{1}{2 R C \ln\left(\frac{V_{sat} - V_L}{V_{sat} - V_H}\right)}$

For a symmetric Schmitt trigger with $V_H = -V_L = V_{th}$:

$f_{osc} = \frac{1}{2 R C \ln\left(\frac{V_{sat} + V_{th}}{V_{sat} - V_{th}}\right)}$

---

### 3. Worked numerical example

**Basic comparator** (`l34_comp`): $V_{ref} = 0.5$ V, `OPAMP` open-loop.
- Switching threshold: **0.501 V** (close to 0.5 V reference, shifted by ~1 mV offset)
- Output high: **+11.414 V** (positive rail with 10 kΩ load)
- Output low: **−11.414 V** (negative rail with 10 kΩ load)

**Schmitt trigger** (`l34_schmitt`): $R_1 = 10$ kΩ, $R_f = 100$ kΩ, output swings ±11.4 V.
- Upper threshold (LOW→HIGH): **≈ +1.14 V**
- Lower threshold (HIGH→LOW): **≈ −1.14 V**
- Hysteresis width: **≈ 2.28 V** (measured upper +1.139 V, lower −1.141 V)
- Hand estimate: $V_{th}=\pm V_{sat}R_1/R_f=\pm11.4\cdot10/100=\pm1.14$ V (the earlier 20.7 V figure used the wrong resistor ratio; the 75 Ω/1 MΩ values are negligible here).

**Offset voltage effect.** The `OPAMP` macromodel has 1 mV built-in offset. With $V_{ref} = 0$ V, the comparator switches at **≈ +0.5 mV to +1 mV** input, not exactly at 0 V. This is the offset voltage in action.

**Window comparator** (`l34_window`): $V_{ref1} = +0.5$ V, $V_{ref2} = -0.5$ V.
- Comparator 1 switches at **≈+0.501 V** (input rising above upper threshold)
- Comparator 2 switches at **≈−0.501 V** (input falling below lower threshold)
- Window: output high when −0.501 V < $V_{in}$ < +0.501 V

**Relaxation oscillator** (`l34_relax`): Schmitt trigger ($R_1 = 10$ kΩ, $R_f = 100$ kΩ) + RC ($R_2 = 10$ kΩ, $C = 10$ nF), with the RC integrator driving the inverting input and positive feedback to the non-inverting input.
- The corrected circuit oscillates at **≈ 12.82 kHz** with output ±11.33 V, `inn` ±1.59 V, and `nplus` ±1.03 V.
- The hand estimate uses the actual hysteresis thresholds $V_{th}\approx\pm1.14$ V:
  $f_{osc} \approx \frac{1}{2 \cdot 10\text{k} \cdot 10\text{n} \cdot \ln\left(\frac{11.4 + 1.14}{11.4 - 1.14}\right)} \approx \frac{1}{200\text{n} \cdot 0.203} \approx 24.6$ kHz. The simulated 12.8 kHz is lower because the op-amp slew limit and finite gain slow the transitions; it is not a model latch.

---

### 4. Circuit

**The `OPAMP` macromodel** (same as Lessons 30–33):

```ngspice
.subckt OPAMP inp inn out vcc vee
Rin inp inn 1Meg
Vos ip inp DC 1m
Bgm 0 n1 I = min(max(1m*V(ip,inn), -159u), 159u)
R1 n1 0 1G
C1 n1 0 159.155p
Bclamp n1 0 I = (V(n1)>11.5 ? (V(n1)-11.5)*1 : 0) + (V(n1)<-11.5 ? (V(n1)+11.5)*1 : 0)
E2 n2 0 n1 0 1
R2 n2 n3 1k
C2 n3 0 79.577p
Bout out_int 0 V = min(max(V(n3), -11.5), 11.5)
Rout out_int out 75
.ends
```

**Basic comparator, reference = 0.5 V (`l34_comp_basic.cir`):**

```ngspice
* Lesson 34 basic comparator: open-loop op-amp comparing input to 0.5 V reference
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN in 0 SIN(0 1 1k)
VREF ref 0 DC 0.5
RREF ref 0 10k
X1 ref in out vcc vee OPAMP
RL out 0 10k
.control
op
print v(out)
tran 1u 5m
setplot tran1
wrdata l34_comp_tran.txt v(out) v(in)
.endc
.end
```

![Schematic — Lesson 34: basic comparator: open-loop op-amp comparing input to 0.5 V reference](../figures/lesson34-basic-comparator-open-loop-op-amp-comparing-input-to-0-5-v-reference.png)

![Plot — Basic comparator: input compared to 0.5 V reference](../graphs/l34_comp_tran.png)

**Comparator DC sweep: measure switching threshold (`l34_comp_dcsweep.cir`):**

```ngspice
* Lesson 34 comparator DC sweep: vin swept, ref = 0.5 V
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN in 0 DC 0
VREF ref 0 DC 0.5
X1 ref in out vcc vee OPAMP
RL out 0 10k
.control
dc VIN -2 2 0.001
setplot dc1
wrdata l34_comp_dcsweep.txt v(out) v(in)
.endc
.end
```

![Schematic — Lesson 34: comparator DC sweep: vin swept, ref = 0.5 V](../figures/lesson34-comparator-dc-sweep-vin-swept-ref-0-5-v.png)

![Plot — Comparator DC sweep: vin swept, ref = 0.5 V](../graphs/l34_comp_dcsweep.png)

**Schmitt trigger with hysteresis (`l34_schmitt.cir`):**

```ngspice
* Lesson 34 Schmitt trigger: non-inverting configuration with hysteresis
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN in 0 SIN(0 3 1k)
R1 in nplus 10k
RF out nplus 100k
X1 nplus 0 out vcc vee OPAMP
RL out 0 10k
.control
op
print v(out) v(nplus)
tran 10u 2m
setplot tran1
wrdata l34_schmitt_tran.txt v(out) v(in) v(nplus)
.endc
.end
```

![Schematic — Lesson 34: Schmitt trigger: non-inverting configuration with hysteresis](../figures/lesson34-schmitt-trigger-non-inverting-configuration-with-hysteresis.png)

![Plot — Schmitt trigger, non-inverting hysteresis](../graphs/l34_schmitt_tran.png)

**Window comparator (`l34_window_comp.cir`):**

```ngspice
* Lesson 34 window comparator: two thresholds, +0.5 V and -0.5 V
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN in 0 DC 0
VREF1 ref1 0 DC 0.5
VREF2 ref2 0 DC -0.5
X1 ref1 in out1 vcc vee OPAMP
X2 in ref2 out2 vcc vee OPAMP
RL1 out1 0 10k
RL2 out2 0 10k
.control
op
print v(out1) v(out2) v(in)
dc VIN -2 2 0.001
setplot dc1
wrdata l34_window_dc.txt v(out1) v(out2) v(in)
.endc
.end
```

![Schematic — Lesson 34: window comparator: two thresholds, +0.5 V and −0.5 V](../figures/lesson34-window-comparator-two-thresholds-0-5-v-and-0-5-v.png)

![Plot — Window comparator: thresholds ±0.5 V](../graphs/l34_window_dc.png)

**Offset voltage test (`l34_comp_offset.cir`): sweep input around 0 V with reference at 0 V to observe the ~1 mV offset shift.**

**Relaxation oscillator attempt (`l34_relax_osc.cir`):**

```ngspice
* Lesson 34 relaxation oscillator: Schmitt trigger + RC integrator
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
R1 nplus 0 10k
RF out nplus 100k
R2 out inn 10k
C1 inn 0 10n
X1 nplus inn out vcc vee OPAMP
RL out 0 10k
.ic v(inn)=0 v(out)=11
.control
tran 1u 5m
setplot tran1
wrdata l34_relax_tran.txt v(out) v(inn) v(nplus)
.endc
.end
```

![Schematic — Lesson 34: relaxation oscillator: Schmitt trigger + RC integrator](../figures/lesson34-relaxation-oscillator-schmitt-trigger-rc-integrator.png)

![Plot — Relaxation oscillator: Schmitt trigger + RC integrator](../graphs/l34_relax_tran.png)

Note: the op-amp macromodel now includes an internal-node clamp (`Bclamp`) so positive feedback cannot latch the internal high-impedance node. With the corrected RC-integrator topology the circuit oscillates at ≈12.82 kHz.

---

### 5. Analysis commands

```bash
ngspice -b l34_comp_basic.cir > l34_comp_basic.log 2>&1
ngspice -b l34_comp_dcsweep.cir > l34_comp_dcsweep.log 2>&1
ngspice -b l34_schmitt.cir > l34_schmitt.log 2>&1
ngspice -b l34_window_comp.cir > l34_window_comp.log 2>&1
ngspice -b l34_relax_osc.cir > l34_relax_osc.log 2>&1
```

The DC sweep shows the switching threshold where v(out) flips from +rail to −rail. The offset test (reference = 0 V) shows the threshold shift from the 1 mV built-in offset. The Schmitt trigger transient shows two distinct switching thresholds separated by the hysteresis width. The window comparator DC sweep shows two switching points (upper and lower thresholds). The relaxation oscillator produces a square wave at `out` and a triangular-ish capacitor waveform at `inn` at ≈12.82 kHz.

---

### 6. Comparison table

| Quantity | Hand | Reference sim | Your sim |
|---|---|---|---|
| Comparator switching threshold (ref = 0.5 V) | 0.5 V | 0.501 V | |
| Comparator output high (10 kΩ load) | +11.5 V | +11.414 V | |
| Comparator output low (10 kΩ load) | −11.5 V | −11.414 V | |
| Schmitt trigger upper threshold | $+V_{sat}\frac{R_1}{R_f}$ | +1.139 V | |
| Schmitt trigger lower threshold | $-V_{sat}\frac{R_1}{R_f}$ | −1.141 V | |
| Schmitt trigger hysteresis width | $2V_{sat}\frac{R_1}{R_f}$ | ~2.28 V | |
| Offset-induced threshold shift (ref = 0) | 0 V | ~+1 mV | |
| Window comparator upper threshold | +0.5 V | ≈+0.501 V | |
| Window comparator lower threshold | −0.5 V | ≈−0.501 V | |
| Relaxation oscillator frequency ($R=10\text{k},C=10\text{n}$) | ~24.6 kHz (ideal) | ~12.82 kHz | |

**What the table says.** The comparator switches close to the reference voltage (offset-shifted by ~1 mV). The Schmitt trigger's measured hysteresis (2.28 V) matches the divider calculation ±1.14 V; the earlier 20.7 V figure came from using the wrong resistor ratio. The relaxation oscillator works with the corrected topology and oscillates at ≈12.82 kHz.

---

### 7. Numericals

**Problem 1.** Design a Schmitt trigger with upper threshold +2 V and lower threshold −2 V using the `OPAMP` macromodel. Choose $R_1$ and $R_f$. Verify the thresholds in ngspice. *Check:* $V_{th}=\pm V_{sat}R_1/R_f$, so $R_f/R_1=11.4/2=5.7$. Pick $R_1=10$ kΩ and $R_f=57$ kΩ (or 56 kΩ; the 47 kΩ/10 kΩ pair from the old note gives ±53.6 V and cannot work from ±12 V rails).

**Problem 2.** A comparator has 1 mV input offset and a 10 mV input step. What is the propagation delay? *Check:* The output must slew from −rail to +rail (22.8 V) at 0.976 V/µs, but only after the internal nodes respond to the 10 mV overdrive. Estimate the delay as the sum of the internal response time and the slew time.

**Problem 3.** Derive the Schmitt trigger thresholds and explain why an earlier note's 20.7 V estimate was wrong. *Check:* The divider gives $V_+=V_{in}R_f/(R_1+R_f)+V_{out}R_1/(R_1+R_f)$; setting $V_+=0$ yields $V_{th}=\mp V_{sat}R_1/R_f=\mp1.14$ V, width 2.28 V. The 20.7 V result came from using the wrong resistor ratio, not from output-resistance loading (75 Ω and 1 MΩ are negligible).

**Problem 4.** Design a window comparator that detects when an input is between −1 V and +1 V. Choose the two reference voltages and resistor ratios. Verify both switching thresholds in ngspice.

**Problem 5.** Calculate the relaxation oscillator frequency for $R = 10$ kΩ, $C = 10$ nF, $V_{sat} = 11.4$ V, $V_{th} = 1.14$ V, then compare with the simulated ≈12.82 kHz. *Check:* The ideal formula gives ≈24.6 kHz; slew limiting and finite op-amp gain reduce the simulated frequency.

> **Trap to avoid:** a comparator is an op-amp used open-loop. Do not add a feedback resistor from output to inverting input and expect it to still compare — that's an amplifier, not a comparator.

> **Trap to avoid:** Schmitt trigger hysteresis depends on the output state. The threshold your input sees depends on whether the output is currently high or low. Always check both thresholds.

> **Trap to avoid:** input offset voltage shifts the comparator threshold. With 1 mV offset and a 0 V reference, the comparator switches at ≈1 mV, not 0 V. This matters for precision threshold detection.

> **Trap to avoid:** a relaxation oscillator needs the RC integrator on the inverting input and positive feedback on the non-inverting input. Putting both feedback paths on the same input creates a latch, not an oscillator.

### Errata for Lesson 34

- **Schmitt trigger hysteresis:** the correct divider formula is $V_{th}=\pm V_{sat}R_1/R_f$; with $R_1=10$ kΩ and $R_f=100$ kΩ the thresholds are ±1.14 V (width 2.28 V), not the earlier 20.7 V / 2.24 V explanation. The 75 Ω output resistance and 1 MΩ input resistance are negligible.
- **Relaxation oscillator:** the original netlist had a wiring error (both feedback paths on the same input). The corrected topology oscillates at ≈12.82 kHz. The `OPAMP` subcircuit also includes a clamp on its internal high-impedance node to prevent latch-up; the earlier “model limitation” claim was wrong.

---

# Lesson 35 — Phase-Locked Loop Basics: PD, Charge Pump, Loop Filter, VCO

**Razavi *Fundamentals* §14; S&S §17.4.** A **phase-locked loop (PLL)** is a negative-feedback system that locks the phase and frequency of a local oscillator to an input reference signal. The PLL consists of four blocks: a phase detector (PD), a loop filter, a voltage-controlled oscillator (VCO), and a feedback path. When locked, the VCO frequency equals the reference frequency and the phase difference is constant.

This lesson builds and verifies each PLL block individually using the `OPAMP` macromodel and discrete transistor models. Lesson 36 integrates them into a complete PLL with an LC Vco.

---

### 1. Concept

**Phase detector (PD).** Compares the phase of the reference signal and the VCO (feedback) signal. Outputs a voltage proportional to the phase error. Types: XOR gate (simple, but frequency-dependent), edge-triggered PFD (phase-frequency detector, captures frequency differences too).

**Charge pump.** Converts the PD's digital up/down signals into current pulses that charge or discharge the loop filter capacitor. Current $I_{cp}$ flows into the filter when UP is active, out when DN is active.

**Loop filter.** Integrates the charge pump current into a control voltage. A simple passive RC filter ($R$ in series, $C$ to ground) provides one pole at the origin (integration) and one finite pole (loop stability).

**VCO (voltage-controlled oscillator).** Produces an output frequency proportional to the control voltage: $f_{out} = f_0 + K_{vco} \cdot V_{ctrl}$. The Colpitts oscillator from Lesson 36 can be made voltage-controlled with a varactor diode.

**Lock.** When the PLL is locked, the VCO frequency equals the reference frequency, the phase error is constant, and the charge pump outputs zero average current (UP and DN pulses balance).

---

### 2. Hand derivation

**Charge pump → loop filter.** UP pulse of width $\tau$ injects charge $Q = I_{cp} \cdot \tau$ into the filter capacitor. Voltage step: $\Delta V = Q/C = I_{cp}\tau/C$. For a passive RC filter ($R$, $C$), the voltage decays with time constant $RC$ between pulses.

**VCO gain.** $K_{vco} = \frac{\Delta f}{\Delta V_{ctrl}}$ in Hz/V. From the Colpitts oscillator: changing $C$ from 5 nF to 25 nF changes frequency from ~352 kHz to ~147 kHz. A varactor diode would provide continuous $C(V)$ tuning, giving $K_{vco}$ in the range of 10⁴–10⁵ Hz/V.

**Loop natural frequency and damping.** For a second-order PLL (charge pump + RC filter + VCO):

$\omega_n = \sqrt{\frac{K_{pd} K_{vco}}{NC R C}}$ (for charge pump PLL with $K_{pd} = I_{cp}/2\pi$)

$\zeta = \frac{1}{2}\sqrt{\frac{R C K_{pd} K_{vco}}{N}}$

where $N$ is the feedback divider ratio (1 for no divider).

**Lock range.** The range of input frequencies over which the PLL can remain locked: $\Delta\omega_{lock} = \frac{K_{pd} K_{vco}}{N C}$ (approximately, for a charge pump PLL).

**Capture range.** The range of input frequencies over which the PLL can acquire lock from an unlocked state: approximately $\Delta\omega_{capture} \approx \sqrt{\frac{2 K_{pd} K_{vco}}{N R C}}$ for a second-order PLL. Capture range is always smaller than lock range.

**XOR phase detector.** For two square waves with phase difference $\phi_e$: average output $V_{pd} = V_{dd} \cdot \frac{\phi_e}{\pi}$ for $0 \le \phi_e \le \pi$. The PD gain is $K_{pd} = V_{dd}/\pi$ in V/rad.

---

### 3. Worked numerical example

**Charge pump and loop filter** (`l35_cp_lf`): $I_{cp} = 10\,\mu\text{A}$, $R = 10\,\text{k}\Omega$, $C = 100\,\text{nF}$.
- UP pulse (100 µs wide) injects $Q = 10\,\mu\text{A} \cdot 100\,\mu\text{s} = 1\,\text{nC}$
- Voltage step on capacitor: $\Delta V = Q/C = 1\,\text{nC}/100\,\text{nF} = 10\,\text{mV}$
- Filter time constant: $\tau = RC = 10\,\text{k}\cdot 100\,\text{n} = 1\,\text{ms}$
- Measured: cp node jumps to ±100 mV during UP/DN pulses, vctrl integrates toward steady state

**VCO gain** (Colpitts with simulated varactor):
- $C = 5$ nF → $f \approx 352$ kHz
- $C = 25$ nF → $f \approx 147$ kHz
- $\Delta f = 205$ kHz over $\Delta C = 20$ nF. A varactor with $C(V)$ range of 5–25 nF gives $K_{vco} \approx 10^4$ Hz/V.

**PLL loop parameters** ($I_{cp} = 10\,\mu\text{A}$, $R = 10\,\text{k}$, $C = 100\,\text{nF}$, $K_{vco} = 10^4$ Hz/V, $N = 1$):
- $K_{pd} = I_{cp}/2\pi = 1.59\,\mu\text{A/rad}$
- Using the formulas above with $RC=1$ ms: $\omega_n = \sqrt{K_{pd} K_{vco}/(RC)} = \sqrt{1.59\times10^{-6}\cdot10^4/10^{-3}} \approx 4.0$ rad/s → $f_n \approx 0.64$ Hz
- $\zeta = 0.5\sqrt{RC \cdot K_{pd} K_{vco}} \approx 0.5\sqrt{10^{-3}\cdot1.59\times10^{-6}\cdot10^4} \approx 0.002$ (very underdamped with these component values)
- Lock range: $\Delta f_{lock} = \frac{K_{pd} K_{vco}}{2\pi C} = \frac{1.59\mu \cdot 10^4}{2\pi \cdot 100\text{n}} \approx 25.3$ kHz
- With these values the linear second-order model predicts a very slow, underdamped loop; a practical charge-pump PLL usually chooses a smaller $C$ or larger $I_{cp}$ to place $\omega_n$ and $\zeta$ near the desired values.

**XOR phase detector:** $V_{dd} = 5$ V, phase error $\phi_e = \pi/2$ (90°):
- Average output: $V_{pd} = 5 \cdot \frac{\pi/2}{\pi} = 2.5$ V
- PD gain: $K_{pd} = 5/\pi \approx 1.59$ V/rad

---

### 4. Circuit

**The `OPAMP` macromodel** (embedded once, referenced throughout).

**Transistor model:**

```ngspice
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
```

**Charge pump and loop filter (`l35_cp_lf.cir`):**

```ngspice
* Lesson 35: Charge pump and loop filter
VCC vcc 0 DC 12
VUP up 0 PULSE(0 5 0 1u 1u 100u 200u)
VDN dn 0 PULSE(0 5 10u 1u 1u 100u 200u)
BCPUP cp 0 I = (v(up) > 2.5) ? 10u : 0
BCPDN 0 cp I = (v(dn) > 2.5) ? 10u : 0
R1 cp vctrl 10k
C1 vctrl 0 100n
RL vctrl 0 1Meg
.control
op
print v(cp) v(vctrl) v(up) v(dn)
tran 10u 1m
setplot tran1
wrdata l35_cp_lf_tran.txt v(cp) v(vctrl) v(up) v(dn)
.endc
.end
```

![Schematic — Lesson 35: Charge pump and loop filter](../figures/lesson35-charge-pump-and-loop-filter.png)

![Plot — Charge pump and loop filter](../graphs/l35_cp_lf_tran.png)

**Lag-lead loop filter (`l35_lag_lead.cir`): adds a series resistor $R_2$ with $C$ for better damping:**

```ngspice
* Lesson 35: Lag-lead loop filter
VCC vcc 0 DC 12
VUP up 0 PULSE(0 5 0 1u 1u 100u 200u)
VDN dn 0 PULSE(0 5 10u 1u 1u 100u 200u)
BCPUP cp 0 I = (v(up) > 2.5) ? 10u : 0
BCPDN 0 cp I = (v(dn) > 2.5) ? 10u : 0
R1 cp nfilt 10k
R2 nfilt vctrl 2k
C1 vctrl 0 100n
RL vctrl 0 1Meg
.control
tran 10u 1m
setplot tran1
wrdata l35_lag_lead_tran.txt v(cp) v(vctrl) v(nfilt) v(up) v(dn)
.endc
.end
```

![Schematic — Lesson 35: Lag-lead loop filter](../figures/lesson35-lag-lead-loop-filter.png)

![Plot — Lag-lead loop filter](../graphs/l35_lag_lead_tran.png)

**VCO: Colpitts oscillator with voltage-tunable capacitance (simulated by changing C)** — see Lesson 36 circuit (`l36_colpitts.cir`). The oscillation frequency varies from ~352 kHz (C = 5 nF) to ~147 kHz (C = 25 nF), demonstrating the VCO principle.

---

### 5. Analysis commands

```bash
ngspice -b l35_cp_lf.cir > l35_cp_lf.log 2>&1
ngspice -b l35_lag_lead.cir > l35_lag_lead.log 2>&1
ngspice -b l36_colpitts.cir > l36_colpitts.log 2>&1
```

The charge pump test shows cp node jumping during UP/DN pulses and vctrl ramping up/down. The lag-lead filter shows how $R_2$ damps the capacitor voltage, reducing overshoot. The Colpitts VCO shows oscillation at a frequency set by L and C.

---

### 6. Comparison table

| Quantity | Hand | Reference sim | Your sim |
|---|---|---|---|
| Charge pump current | 10 µA | 10 µA (behavioral) | |
| Voltage step per 100 µs UP pulse | $Q/C = 10$ mV | ~10 mV (cp node) | |
| Loop filter time constant | $RC = 1$ ms | 1 ms | |
| Lag-lead filter time constants | $\tau_1 = R_1 C = 1$ ms, $\tau_2 = R_2 C = 0.2$ ms | — | |
| VCO frequency, C = 5 nF | $1/(2\pi\sqrt{LC_{eq}})$ | ~352 kHz | |
| VCO frequency, C = 10 nF | $1/(2\pi\sqrt{LC_{eq}})$ | ~240 kHz | |
| VCO frequency, C = 25 nF | $1/(2\pi\sqrt{LC_{eq}})$ | ~147 kHz | |
| PLL natural frequency | ~0.64 Hz (given values) | — | |
| PLL damping factor | ~0.002 (given values) | — | |
| PLL lock range | ~25.3 kHz | — | |

**What the table says.** The charge pump injects predictable charge packets into the loop filter. The lag-lead filter provides better damping than a simple RC. The VCO frequency is set by the LC tank and can be tuned by changing capacitance (varactor principle). With the tabulated $I_{cp},R,C,K_{vco}$, the formulas give $f_n\approx0.64$ Hz and $\zeta\approx0.002$; the earlier 20 Hz/0.63 values were arithmetic errors.

---

### 7. Numericals

**Problem 1.** Design a charge pump PLL loop filter for $f_n = 100$ Hz, $\zeta = 0.707$, with $I_{cp} = 10\,\mu\text{A}$ and $K_{vco} = 50\,\text{kHz/V}$. Choose $R$ and $C$. *Check:* $K_{pd} = I_{cp}/2\pi = 1.59\,\mu\text{A/rad}$. $\omega_n = 2\pi\cdot 100 = 628$ rad/s. $RC = K_{pd} K_{vco}/\omega_n^2 = 1.59\mu\cdot 50\text{k}/628^2 \approx 201\,\mu\text{s}$. $\zeta = 0.5\sqrt{RC \cdot K_{pd} K_{vco}} = 0.707$ → solve for R and C.

**Problem 2.** A PLL has $K_{vco} = 10^4$ Hz/V and the VCO control voltage range is 0–5 V. What is the frequency tuning range? *Check:* $\Delta f = K_{vco} \cdot \Delta V = 10^4 \cdot 5 = 50$ kHz. If the center frequency is 100 kHz, the PLL can track inputs from 75 kHz to 125 kHz.

**Problem 3.** Explain why a charge pump PLL has zero steady-state phase error when locked. *Check:* When locked, the VCO frequency equals the reference. Any constant phase error would produce a constant PD output, which the charge pump would convert to a ramping control voltage, changing the VCO frequency until the phase error is zero. The integrator in the loop filter (capacitor) forces zero steady-state error.

**Problem 4.** Design a lag-lead loop filter for $f_n = 100$ Hz, $\zeta = 0.707$ with $R_1 = 10$ kΩ, $C = 100$ nF. Find $R_2$. *Check:* $\tau_1 = R_1 C = 1$ ms, $\tau_2 = R_2 C$. For a second-order PLL with lag-lead filter: $\zeta = \frac{1}{2}\sqrt{\tau_1 \cdot K_{pd} K_{vco}} \cdot \frac{\tau_2}{\tau_1}$. Solve for $R_2$.

**Problem 5.** An XOR phase detector with $V_{dd} = 5$ V measures a phase error of 45°. What is the average output voltage? *Check:* $V_{pd} = 5 \cdot \frac{\pi/4}{\pi} = 1.25$ V.

> **Trap to avoid:** the loop filter capacitor integrates charge pump current. If UP and DN pulses are perfectly balanced, the capacitor voltage doesn't change — that's the locked state. Any imbalance causes the control voltage to ramp, pulling the VCO frequency toward the reference.

> **Trap to avoid:** VCO gain $K_{vco}$ is not constant — it depends on the operating point (control voltage) and the varactor's C(V) curve. Measure it at the expected lock point.

> **Trap to avoid:** the PLL lock range and capture range are different. Lock range is the frequency range where the PLL stays locked once locked; capture range is where it can acquire lock from unlocked. Capture range is always smaller.

> **Trap to avoid:** an XOR phase detector has a frequency-dependent output — it responds to both phase difference and frequency difference. Use a PFD (phase-frequency detector) when you need capture from large frequency offsets.

### Errata for Lesson 35

- **The VCO is demonstrated using a Colpitts oscillator with capacitor-tuning (simulating varactor action), not a dedicated varactor diode.** The lesson model library does not include a varactor model; changing C from 5 nF to 25 nF demonstrates the same $f(C)$ relationship.
- **The charge pump uses behavioral current sources with ternary operators.** This is a behavioral model; a real charge pump uses switched current sources with finite output impedance and matching errors between UP and DN sources.
- **The lag-lead filter ($R_1$ series, $R_2$ + $C$ shunt) provides a zero at $1/(2\pi R_2 C)$ and a pole at $1/(2\pi(R_1+R_2)C)$.** This zero improves phase margin compared to a simple RC filter.

---

# Lesson 36 — PLL Design: LC VCO and Complete PLL

**Razavi *Fundamentals* §14; S&S §17.4.** This lesson integrates the PLL blocks from Lesson 35 into a complete phase-locked loop. The VCO is a Colpitts oscillator (verified at ~230 kHz) with varactor-like tuning (simulated by changing capacitance). The phase detector, charge pump, and loop filter are behavioral models. You will verify lock behavior, measure capture range, and observe the PLL pulling the VCO frequency to the reference.

---

### 1. Concept

A complete PLL connects the VCO output back to the phase detector through a feedback divider. The reference signal and the divided VCO signal are compared, and the error voltage adjusts the VCO frequency until the two signals are phase-aligned.

Key measurements:
- **Lock:** VCO output frequency equals reference frequency (within divider ratio)
- **Phase error:** constant offset between reference and feedback when locked
- **Capture range:** range of input frequencies over which the PLL can acquire lock from an unlocked state
- **Lock range:** range where the PLL remains locked once acquired

The Colpitts oscillator provides the VCO function. Its frequency is set by $L$ and $C$: $f_0 = 1/(2\pi\sqrt{LC_{eq}})$ where $C_{eq} = C_1 C_2/(C_1+C_2)$. Varactor tuning (changing $C$ with control voltage) makes it a VCO.

**PLL loop dynamics.** The closed-loop transfer function from reference phase $\phi_{ref}$ to output phase $\phi_{out}$ is:

$H(s) = \frac{\phi_{out}}{\phi_{ref}} = \frac{K_{pd} K_{vco} F(s)/N}{s + K_{pd} K_{vco} F(s)/N}$

where $F(s)$ is the loop filter transfer function and $N$ is the feedback divider ratio. For a simple RC filter ($F(s) = 1/(1+sRC)$), this is a second-order system with natural frequency $\omega_n$ and damping $\zeta$ as derived in Lesson 35.

**Pull-in process.** When the PLL is unlocked, the VCO runs at its free-running frequency $f_0$. The phase detector produces a beat note at $|f_{ref} - f_{vco}|$. The charge pump integrates this error, ramping the control voltage until the VCO frequency is pulled into lock range. The capture time depends on the initial frequency error and the loop filter time constant.

---

### 2. Hand derivation

**Colpitts oscillation condition.** For oscillation, the loop gain through the transistor and tank must be ≥ 1 with zero phase shift at resonance. The resonant frequency:

$f_0 = \frac{1}{2\pi\sqrt{L C_{eq}}}, \quad C_{eq} = \frac{C_1 C_2}{C_1 + C_2}$

With $L = 100\,\mu\text{H}$, $C_1 = C_2 = 10\,\text{nF}$: $C_{eq} = 5\,\text{nF}$, $f_0 = 1/(2\pi\sqrt{100\mu \cdot 5\text{n}}) \approx 225$ kHz.

Measured: ~240 kHz (about 6% higher than the ideal 225 kHz). The junction capacitances are only a few pF against a 5 nF equivalent tank capacitance, so they cannot explain a 6% shift; the upward shift comes from active-device loading and the transistor's feedback phase shifting the effective resonance. Removing the parasitic capacitors in a test still gives ≈244 kHz.

**VCO tuning sensitivity.** Changing $C$ from 5 nF to 25 nF changes frequency from ~352 kHz to ~147 kHz. The tuning sensitivity $K_{vco}$ near the center frequency (240 kHz) can be estimated from two points:

$K_{vco} \approx \frac{\Delta f}{\Delta V} \approx \frac{205\text{ kHz}}{5\text{ V}} \approx 41\,\text{kHz/V}$

assuming a varactor with $C(V)$ spanning 5–25 nF over 0–5 V control range. More realistically, a varactor might give 10:1 capacitance ratio over 0–5 V, giving $K_{vco} \approx 20–50$ kHz/V near center.

**PLL lock condition.** The PLL locks when the VCO frequency can be pulled to the reference frequency by the control voltage. The required control voltage:

$V_{ctrl} = \frac{f_{ref} - f_0}{K_{vco}}$

where $K_{vco}$ is the VCO gain in Hz/V. If $|V_{ctrl}|$ exceeds the available control voltage range, the PLL cannot lock.

**Capture time estimate.** For a second-order PLL with $\omega_n$ and $\zeta$, the capture time for an initial frequency error $\Delta\omega$ is approximately:

$t_{capture} \approx \frac{2\Delta\omega}{\omega_n^2 \zeta}$

Using the corrected Lesson 35 values ($\omega_n \approx 4$ rad/s, $\zeta \approx 0.002$) and $\Delta\omega = 2\pi \cdot 10$ kHz gives an enormous capture time; even with the earlier inconsistent 126 rad/s and 0.63 the formula gives ≈12.6 s, not 4 ms. The behavioral PLL demo below is a different loop with much faster dynamics and locks in ≈3–5 ms.

---

### 3. Worked numerical example

**Colpitts VCO** (`l36_colpitts`): $L = 100\,\mu\text{H}$, $C_1 = C_2 = 10\,\text{nF}$.
- Measured oscillation frequency: **~240 kHz** (theory: 225 kHz; no-parasitic test ~244 kHz)
- Output swing: tank node swings approximately ±8 V around the bias point
- Frequency tuning (simulated varactor): C = 5 nF → ~352 kHz; C = 10 nF → ~240 kHz; C = 25 nF → ~147 kHz
- Tuning ratio: 352/147 ≈ 2.4:1 frequency ratio for 5:1 capacitance ratio

**PLL lock range** ($K_{vco} \approx 8\,\text{kHz/V}$, control range 0–5 V):
- Frequency tuning range: $8\,\text{kHz/V} \cdot 5\text{ V} = 40$ kHz
- If $f_0 = 240$ kHz and the control range is 0–5 V, the tuning range is ±20 kHz, so the PLL can lock to references from ~220 kHz to ~260 kHz

**Capture time.** The time to acquire lock depends on the loop filter time constant and the initial frequency error. With the tabulated Lesson 35 component values ($f_n\approx0.64$ Hz, $\zeta\approx0.002$), the linear capture estimate is very long; the earlier 20 Hz/0.63 numbers were arithmetic errors. The separate behavioral lock-in demo below has a much faster loop and locks in ≈3–5 ms.

**Complete PLL design example:** Reference $f_{ref} = 250$ kHz, VCO $f_0 = 240$ kHz, $K_{vco} = 40$ kHz/V.
- Required control voltage: $V_{ctrl} = (250 - 240)\text{ kHz} / 40\text{ kHz/V} = 0.25$ V
- This is well within the 0–5 V control range, so the PLL can lock.
- Loop filter: $I_{cp} = 10\,\mu\text{A}$, $R = 10\,\text{k}$, $C = 100\,\text{nF}$ gives $f_n \approx 0.64$ Hz, $\zeta \approx 0.002$ with the Lesson 35 formulas; a faster behavioral loop is used for the lock-in demo.
- Capture time for 10 kHz initial error: not ~4 ms; the linear formula with the tabulated loop values is much longer (≈12.6 s even with the inconsistent 126 rad/s/0.63 pair). The behavioral demo below locks in ≈3–5 ms.

---

### 4. Circuit

**The `OPAMP` macromodel** (embedded once).

**Transistor model:**

```ngspice
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
```

**Colpitts oscillator / VCO (`l36_colpitts.cir`):**

```ngspice
* Lesson 36: Colpitts oscillator / VCO core
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
VCC vcc 0 DC 12
L1 vcc tank 100u
C1 tank emitter 10n
C2 emitter 0 10n
Q1 tank base emitter QN3904
RB1 vcc base 4.7k
RB2 base 0 4.7k
RE emitter 0 100
RL tank 0 10k
.control
tran 100n 50m
setplot tran1
wrdata l36_colpitts_tran.txt v(tank) v(emitter)
.endc
.end
```

![Schematic — Lesson 36: Colpitts oscillator / VCO core](../figures/lesson36-colpitts-oscillator-vco-core.png)

![Plot — Colpitts oscillator / VCO core](../graphs/l36_colpitts_tran.png)

**Colpitts with different capacitance for tuning curve (`l36_colpitts_5n.cir`, `l36_colpitts_25n.cir`):** same circuit but change C1 and C2 to 5 nF or 25 nF.

**Complete PLL (block-level, behavioral):** connect the VCO output to a frequency divider, compare with reference using an XOR-based phase detector, drive the charge pump and loop filter from Lesson 35, and feed the control voltage back to the VCO (via varactor tuning, simulated by parameter sweep).

For a full transient PLL simulation, you would need:
1. A working voltage-controlled Colpitts (varactor diode model not in lesson library — use parameter sweep instead)
2. A D-flip-flop PFD (can be built from cross-coupled NAND gates using transistors)
3. Charge pump and loop filter (from Lesson 35)

The parameter-sweep approach: run the Colpitts at different C values to build the $f_{vco}(C)$ curve, then compute the PLL response analytically.

---

### 5. Analysis commands

```bash
ngspice -b l36_colpitts.cir > l36_colpitts.log 2>&1
```

Measure the oscillation frequency from the tank node waveform. Then run at different C1/C2 values to build the tuning curve. For the complete PLL, simulate the charge pump + loop filter + VCO together with a reference input and verify lock.

### Additional Circuit: Complete Behavioral PLL Lock-in Demo

This complete PLL demonstrates lock-in behavior end-to-end: a 10 kHz reference is compared with the VCO output using an analog multiplier phase detector, the error is filtered by an RC loop filter, and the control voltage steers a behavioral VCO until the VCO frequency equals the reference. The VCO is mathematical/behavioral (not discrete transistors) — ngspice has no native VCO block, so the phase and frequency are computed directly in a behavioral source.

**Note:** This PLL uses different component values from the Lesson 35/36 charge-pump PLL analysis. The VCO center frequency is 9.5 kHz with Kvco = 5 kHz/V, locking to a 10 kHz reference in about 3–5 ms.

```ngspice
* PLL lock-in demonstration
* Behavioral phase-locked loop for ngspice / QUCS-S (ngspice backend)
*
* Reference: 10 kHz sine
* Phase detector: analog multiplier
* Loop filter: R1 = 10k, C1 = 47n  (fc ~ 339 Hz)
* VCO: f = 9500 + 5000*V(ctrl)  (center 9.5 kHz, Kvco = 5 kHz/V)
*
* At lock: V(ctrl) ~ 0.1 V, VCO = 10 kHz.
* Lock time is about 3-5 ms.
*
* Run:  ngspice pll.cir
* Data: pll_data.dat (time/value pairs for ctrl, freq, ref, vco)
*
* Plot in ngspice:
*   plot v(ctrl)
*   plot v(freq)
*   plot v(ref) v(vco)
*
* Note: V(freq) is the instantaneous VCO frequency normalized to 10 kHz,
* so 1.0 means the VCO is exactly on the reference frequency.

* Reference oscillator
V1 ref 0 SIN(0 1 10k)

* Phase detector: multiply reference and VCO
B1 pd 0 V = V(ref)*V(vco)

* Loop filter
R1 pd ctrl 10k
C1 ctrl 0 47n

* Integrate the control voltage: V(vint) = integral(V(ctrl)) dt
* B2 injects current into vint; C2 integrates it; R2 provides a DC path.
B2 0 vint I = V(ctrl)*1e-6
C2 vint 0 1u
R2 vint 0 100meg

* VCO: phase = 2*pi*9500*t + 2*pi*5000*integral(V(ctrl))
B3 vco 0 V = sin(2*pi*9500*time + 2*pi*5000*V(vint))

* Normalized VCO frequency (1.0 = 10 kHz)
B4 freq 0 V = (9500 + 5000*V(ctrl))/10000

.control
tran 1u 10m
wrdata pll_data.dat v(ctrl) v(freq) v(ref) v(vco)
.endc

.plot tran v(ctrl) v(freq) v(ref) v(vco)
.end
```

![Schematic — Lesson 36: Complete behavioral PLL lock-in demo](../figures/lesson36-complete-behavioral-pll-lock-in-demo.png)

![Plot — Complete behavioral PLL lock-in demo](../graphs/pll_data.png)

**VCO is mathematical/behavioral:** The VCO (B3) is a behavioral voltage source that computes the phase directly as `2·π·9500·time + 2·π·5000·∫V(ctrl)·dt`. It is not built from discrete transistors or an op-amp oscillator. ngspice has no native VCO block, so the phase and frequency are computed behaviorally. The loop still demonstrates real PLL behavior: phase detector → loop filter → VCO → feedback, with lock-in observable in the control voltage and normalized frequency traces.

**ngspice verification:** Running `ngspice -b pll.cir` with a 10 ms transient confirms lock-in behavior:
- VCO starts at 9.5 kHz (`v(freq) = 0.95`), free-running
- Control voltage ramps from 0 V to ~0.09 V as the loop integrates the phase error
- VCO frequency pulls from 9.5 kHz toward the 10 kHz reference (`v(freq)` rises toward 1.0)
- Lock is reached within ~3–5 ms, consistent with the design values above

---

### 6. Comparison table

| Quantity | Hand | Reference sim | Your sim |
|---|---|---|---|
| Colpitts $f_0$ ($L=100\,\mu\text{H}$, $C=10\,\text{n}$) | 225.1 kHz | ~240 kHz | |
| VCO frequency, C = 5 nF | ~318 kHz | ~352 kHz | |
| VCO frequency, C = 25 nF | ~142 kHz | ~147 kHz | |
| Frequency tuning ratio | 25/5 = 5:1 (C), √5:1 (f) | ~2.4:1 | |
| PLL lock range ($K_{vco} \approx 8$ kHz/V, 5 V range) | ±40 kHz | — | |
| Required $V_{ctrl}$ for $f_{ref}=250$ kHz, $f_0=240$ kHz, $K_{vco}=40$ kHz/V | 0.25 V | — | |
| Capture time for 10 kHz error ($f_n=20$ Hz, $\zeta=0.63$) | ~12.6 s (formula); demo ~3–5 ms | — | |

**What the table says.** The Colpitts oscillator provides a stable VCO frequency that can be tuned by changing capacitance. The measured frequency (~240 kHz) is close to theory (225 kHz); the small upward shift is due to active-device loading/feedback phase, not the pF-level junction capacitances. The PLL can lock to references within the VCO's tuning range (≈220–260 kHz for ±20 kHz tuning).

---

### 7. Numericals

**Problem 1.** Design a Colpitts VCO for $f_0 = 100$ kHz with tuning range ±20%. Choose $L$, $C_1$, $C_2$. *Check:* pick $L = 1\,\text{mH}$, $C_1 = C_2 = 2.5\,\text{nF}$ gives $C_{eq} = 1.25\,\text{nF}$, $f_0 = 1/(2\pi\sqrt{1\text{m}\cdot 1.25\text{n}}) \approx 142$ kHz. Adjust L or C for 100 kHz. For ±20% tuning, C must vary from ~1.6 nF to ~3.6 nF (varactor range).

**Problem 2.** A PLL has reference = 1 MHz, VCO free-running frequency = 950 kHz, $K_{vco} = 20\,\text{kHz/V}$, and control voltage range 0–3 V. Can the PLL lock? *Check:* required $V_{ctrl} = (1\text{M} - 950\text{k})/20\text{k} = 2.5$ V, which is within the 0–3 V range. Yes, it can lock.

**Problem 3.** Explain why the measured Colpitts frequency (~240 kHz) is higher than the theoretical value (225 kHz). *Check:* the junction capacitances are only pF against 5 nF and would lower, not raise, the frequency if simply added in parallel. The upward shift is caused by active-device loading and feedback phase shifting the effective resonance; a no-parasitic-cap test still gives ≈244 kHz.

**Problem 4.** Calculate the capture time for a PLL with $f_n = 20$ Hz, $\zeta = 0.63$, and an initial frequency error of 10 kHz. *Check:* $t_{capture} \approx \frac{2\Delta\omega}{\omega_n^2 \zeta} = \frac{2 \cdot 2\pi \cdot 10^4}{126^2 \cdot 0.63} \approx 12.6$ s (not 4 ms). Note that the tabulated Lesson 35 component values do not actually give $f_n=20$ Hz/$\zeta=0.63$; they give ≈0.64 Hz and ≈0.002.

**Problem 5.** A PLL has reference = 100 kHz, VCO $f_0 = 90$ kHz, $K_{vco} = 10$ kHz/V. What control voltage is needed to lock? What happens if the control voltage range is only 0–0.5 V? *Check:* $V_{ctrl} = (100 - 90)\text{ kHz} / 10\text{ kHz/V} = 1$ V. With only 0–0.5 V range, the PLL cannot lock — the VCO cannot be pulled high enough.

> **Trap to avoid:** a Colpitts oscillator needs the transistor biased in the active region. If $R_E$ is too large or the base bias is wrong, the transistor saturates or cuts off and oscillation stops.

> **Trap to avoid:** the VCO tuning range is limited by the varactor's C(V) range and the control voltage swing. Don't expect more tuning than the hardware can deliver.

> **Trap to avoid:** PLL lock requires the VCO frequency to be within the loop's ability to pull. If the initial frequency error is too large, the PLL will never capture (this is the capture range limitation).

> **Trap to avoid:** the lock range and capture range are different. You can be within lock range but still fail to capture if the initial error is too large for the loop filter to integrate quickly enough.

### Errata for Lesson 36

- **The Colpitts oscillator frequency measurement (~240 kHz) differs from theory (225 kHz) by ~6%.** This is due to active-device loading and feedback phase, not the pF-level junction capacitances (which would lower the frequency if simply added).
- **A complete discrete-transistor transient PLL simulation requires a varactor diode model** (not in the lesson library) and a working PFD. The lesson uses parameter sweep (changing C) for the Colpitts VCO and a separate behavioral PLL demo for lock-in.
- **The capture time estimate:** the formula gives ≈12.6 s for the quoted $f_n=20$ Hz/$\zeta=0.63$, not 4 ms; and the tabulated Lesson 35 values actually give ≈0.64 Hz/0.002. The behavioral lock-in demo is a separate fast loop and locks in ≈3–5 ms.

---

# Lesson 37 — Feedback Fundamentals: Loop Gain, Stability, and Bandwidth

**Razavi *Fundamentals* §8–9; S&S §8–10.** Feedback is the defining concept of op-amp circuits. Negative feedback trades gain for bandwidth, linearity, and input/output impedance modification. This lesson quantifies these tradeoffs using the `OPAMP` macromodel: measure closed-loop gain, loop gain, and bandwidth for different feedback factors.

---

### 1. Concept

**Negative feedback** samples the output, compares it to the input, and corrects the error. The feedback factor $\beta$ determines how much of the output is fed back to the inverting input. The closed-loop gain:

$A_{cl} = \frac{A_{ol}}{1 + A_{ol}\beta} \approx \frac{1}{\beta}$ (when $A_{ol}\beta \gg 1$)

**Loop gain** $L = A_{ol}\beta$ determines how much the feedback reduces gain error, distortion, and output impedance. It also determines bandwidth: $f_{-3dB,cl} \approx f_{-3dB,ol} \cdot (1 + A_{ol,0}\beta)$.

**Stability** depends on the loop gain's phase at the unity-gain crossover. If phase shift reaches −180° (or 180° absolute for inverting op-amps) while loop gain ≥ 1, the circuit oscillates.

**Sensitivity.** Feedback makes the closed-loop gain insensitive to open-loop gain variations:

$\frac{dA_{cl}}{A_{cl}} = \frac{1}{1 + A_{ol}\beta} \frac{dA_{ol}}{A_{ol}}$

With loop gain $10^5$, a 10% change in $A_{ol}$ causes only a 0.0001% change in $A_{cl}$.

**Input/output impedance.** Negative feedback increases input impedance and decreases output impedance for non-inverting amplifiers:

$R_{in,cl} = R_{in}(1 + A_{ol}\beta), \quad R_{out,cl} = R_{out}/(1 + A_{ol}\beta)$

For an inverting amplifier, input impedance is set by $R_{in}$ (approximately $R_g$) and output impedance is reduced by $1/(1+A_{ol}\beta)$.

---

### 2. Hand derivation

**Non-inverting amplifier.** Signal gain: $A_v = 1 + R_f/R_g = 1/\beta$ where $\beta = R_g/(R_f+R_g)$.

With $R_f = 90$ kΩ, $R_g = 10$ kΩ: $\beta = 10/100 = 0.1$, $A_v = 10$.

**Closed-loop bandwidth.** Open-loop UGF = 910 kHz. Closed-loop $-3$ dB:

$f_{cl} \approx \text{UGF} \cdot \beta = 910\text{ kHz} \cdot 0.1 = 91$ kHz

The measured value is 103.3 kHz; the simple estimate is close, with slight peaking from the second pole.

**Loop gain measurement.** Break the feedback loop and inject a test signal. Loop gain $L = V_{test}/V_{out}$ around the loop. At DC: $L = A_{ol}\beta = 10^6 \cdot 0.1 = 10^5$ (100 dB).

**Inverting amplifier.** Signal gain: $A_v = -R_f/R_g$. The noise gain (from offset to output) is $1 + R_f/R_g = 11$. The $-3$ dB bandwidth follows the noise gain:

$f_{-3dB} \approx \text{UGF}/A_n = 910\text{ kHz}/11 \approx 82.7$ kHz (measured 93.5 kHz; the second pole and closed-loop peaking extend it slightly)

---

### 3. Worked numerical example

**Non-inverting amplifier, gain 10** (`l37_fb`): $R_f = 90$ kΩ, $R_g = 10$ kΩ, `OPAMP` macromodel.
- Closed-loop DC gain: **9.9998** (≈10, error 0.002%)
- Closed-loop $-3$ dB bandwidth: **103.3 kHz** (interpolated)
- Noise gain: $1/\beta = 10$
- Expected bandwidth from UGF/noise gain: 910 kHz/10 = 91 kHz (simple estimate); measured 103.3 kHz, with slight peaking from the second pole

**Inverting amplifier, gain −10** (`l37_inv`): $R_g = 10$ kΩ, $R_f = 100$ kΩ, `OPAMP` macromodel.
- Closed-loop DC gain: **−9.9999** (magnitude 9.9999, phase 180°)
- Closed-loop $-3$ dB bandwidth: **93.5 kHz** (interpolated)
- Noise gain: 11
- Expected bandwidth: 910 kHz/11 ≈ 82.7 kHz; measured 93.5 kHz (second pole/closed-loop peaking extends it slightly)

**Loop gain measurement** (`l37_loopgain`): break the feedback loop at the fb node.
- Loop gain at DC: **~100 dB** ($10^5$)
- Loop gain at 1 kHz: **~39 dB** (~91)
- Loop gain unity frequency (gain-10 loop): **≈99 kHz**
- Phase margin at the gain-10 loop crossover: **≈87.7°** (the op-amp's open-loop UGF is 910 kHz with 65.5° PM)

**Gain sensitivity.** With loop gain $10^5$ at DC, a 10% change in $A_{ol}$ causes only a 0.0001% change in $A_{cl}$. At 1 kHz where loop gain is ~91 (39 dB), a 10% change in $A_{ol}$ causes about 0.1% change in $A_{cl}$.

---

### 4. Circuit

**The `OPAMP` macromodel** (embedded once).

**Non-inverting amplifier with feedback (`l37_fb.cir`):**

```ngspice
* Lesson 37: Non-inverting amplifier with feedback - loop gain measurement
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN in 0 DC 0 AC 1
RF out fb 90k
RG fb 0 10k
X1 in fb out vcc vee OPAMP
RL out 0 10k
.control
op
print v(out) v(fb) v(in)
ac dec 50 1 10Meg
setplot ac1
wrdata l37_fb_ac.txt v(out) v(in) v(fb)
.endc
.end
```

![Schematic — Lesson 37: Non-inverting amplifier with feedback - loop gain measurement](../figures/lesson37-non-inverting-amplifier-with-feedback-loop-gain-measurement.png)

![Plot — Non-inverting amplifier with feedback, loop gain](../graphs/l37_fb_ac.png)

**Inverting amplifier with feedback (`l37_inv.cir`):**

```ngspice
* Lesson 37: Inverting amplifier with feedback
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN in 0 DC 0 AC 1
RG in inn 10k
RF out inn 100k
X1 0 inn out vcc vee OPAMP
RL out 0 10k
.control
op
print v(out) v(inn) v(in)
ac dec 50 1 10Meg
setplot ac1
wrdata l37_inv_ac.txt v(out) v(in) v(inn)
.endc
.end
```

![Schematic — Lesson 37: Inverting amplifier with feedback](../figures/lesson37-inverting-amplifier-with-feedback.png)

![Plot — Inverting amplifier with feedback](../graphs/l37_inv_ac.png)

**Loop gain measurement (break feedback at fb) (`l37_loopgain.cir`):**

```ngspice
* Lesson 37: Loop gain measurement - break feedback at fb
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
VIN in 0 DC 0
RF out fb 90k
RG fb 0 10k
X1 in test out vcc vee OPAMP
VTEST fb test DC 0 AC 1
RL out 0 10k
.control
op
print v(out) v(fb) v(test) v(in)
ac dec 50 0.01 10Meg
setplot ac1
wrdata l37_loopgain.txt v(out) v(fb) v(test) v(in)
.endc
.end
```

![Schematic — Lesson 37: Loop gain measurement - break feedback at fb](../figures/lesson37-loop-gain-measurement-break-feedback-at-fb.png)

![Plot — Loop gain measurement, break feedback at fb](../graphs/l37_loopgain.png)

**Open-loop gain test:** connect `X1 in 0 out vcc vee OPAMP` (non-inverting input to signal, inverting input grounded) and measure AC gain. Compare to closed-loop.

---

### 5. Analysis commands

```bash
ngspice -b l37_fb.cir > l37_fb.log 2>&1
ngspice -b l37_inv.cir > l37_inv.log 2>&1
ngspice -b l37_loopgain.cir > l37_loopgain.log 2>&1
```

Measure closed-loop gain from the AC sweep (v(out)/v(in) at low frequency). Find the -3 dB bandwidth. Compare to the open-loop op-amp's gain and bandwidth. For loop gain, compute $V_{test}/V_{fb}$ from the broken-loop measurement.

---

### 6. Comparison table

| Quantity | Hand | Reference sim | Your sim |
|---|---|---|---|
| Non-inverting closed-loop DC gain (gain 10) | 10.0 | 9.9998 | |
| Inverting closed-loop DC gain (gain −10) | −10.0 | −9.9999 | |
| Feedback factor $\beta$ | 0.1 | 0.1 | |
| Noise gain $1/\beta$ | 10 | 10 | |
| Non-inverting −3 dB bandwidth | ~103 kHz | 103.3 kHz (interp.) | |
| Inverting −3 dB bandwidth | ~93.5 kHz | 93.5 kHz (interp.) | |
| Open-loop DC gain | 10⁶ (120 dB) | 10⁶ | |
| Open-loop UGF | 910 kHz | 910 kHz | |
| Loop gain at DC | 10⁵ (100 dB) | ~100 dB | |
| Loop gain unity frequency (gain-10 loop) | ~91 kHz | ~99 kHz | |
| Phase margin (gain-10 loop) | ~88° | 87.7° | |
| Open-loop UGF / PM (unity-gain test) | 910 kHz / 65.5° | 910 kHz / 65.5° | |
| Gain-bandwidth product (non-inverting, gain 10) | ~1.03 MHz | 1.033 MHz | |
| Gain-bandwidth product (inverting, gain −10) | ~0.94 MHz | 0.935 MHz | |

**What the table says.** Negative feedback gives precise gain (set by resistor ratio, not op-amp gain) at the cost of bandwidth. The measured −3 dB bandwidths are 103.3 kHz (non-inverting) and 93.5 kHz (inverting), giving gain-bandwidth products of about 1.03 MHz and 0.94 MHz. The open-loop UGF is 910 kHz with 65.5° phase margin; the gain-10 loop itself crosses unity near 99 kHz with ≈87.7° phase margin because the feedback factor is 0.1.

---

### 7. Numericals

**Problem 1.** Design a non-inverting amplifier with gain 100 using the `OPAMP` macromodel. What is the expected bandwidth? Verify in ngspice. *Check:* noise gain 100, bandwidth ≈ 910 kHz/100 = 9.1 kHz. The second pole will reduce this further.

**Problem 2.** Measure the loop gain of the gain-10 amplifier at 1 kHz. *Check:* loop gain = $A_{ol}\beta$. At 1 kHz, $A_{ol} \approx \text{UGF}/f = 910\text{ kHz}/1\text{ kHz} = 910$. Loop gain = $910 \cdot 0.1 = 91$ (39 dB). Closed-loop gain error ≈ $1/(1+91) \approx 1\%$ of the open-loop error — but since the open-loop gain is precise (set by macromodel), the closed-loop gain error is dominated by resistor tolerance.

**Problem 3.** Explain why increasing feedback factor $\beta$ (lower closed-loop gain) increases bandwidth but reduces the noise gain improvement. *Check:* higher $\beta$ means more feedback, which increases $1+\text{loop gain}$ and extends bandwidth, but the closed-loop gain $1/\beta$ decreases proportionally. The gain-bandwidth product is roughly constant.

**Problem 4.** Calculate the input and output impedance of a non-inverting amplifier with gain 10, $R_{in} = 1$ MΩ, $R_{out} = 75$ Ω, loop gain = 10⁵. *Check:* $R_{in,cl} = 1\text{M} \cdot (1+10^5) \approx 100\text{G}\Omega$, $R_{out,cl} = 75/(1+10^5) \approx 0.75\text{ m}\Omega$.

**Problem 5.** An inverting amplifier with gain −10 has loop gain 100 at DC. What is the closed-loop gain error due to open-loop gain uncertainty? *Check:* $\Delta A_{cl}/A_{cl} = \Delta A_{ol}/(A_{ol}(1+L)) = \Delta A_{ol}/(A_{ol} \cdot 101)$. With 10% $\Delta A_{ol}/A_{ol}$, error ≈ 0.1%.

> **Trap to avoid:** loop gain is not the same as closed-loop gain. Loop gain $L = A_{ol}\beta$ determines feedback benefits; closed-loop gain $A_{cl} = A_{ol}/(1+L)$ is what you measure at the output.

> **Trap to avoid:** bandwidth extension from feedback is not unlimited. The second pole limits how much loop gain you can use before the circuit becomes unstable.

> **Trap to avoid:** the closed-loop gain is set by $1/\beta$ only when loop gain $\gg 1$. At high frequency where loop gain drops, the closed-loop gain starts to deviate from $1/\beta$.

> **Trap to avoid:** the inverting amplifier's noise gain is $1 + R_f/R_g = 11$, not $|A_v| = 10$. Offset and noise are amplified by 11, not 10.

### Errata for Lesson 37

- **Closed-loop bandwidth:** the corrected measurements are 103.3 kHz (non-inverting gain 10) and 93.5 kHz (inverting gain −10), not 55 kHz/95.5 kHz. Their GBWs are 1.033 MHz and 0.935 MHz.
- **Loop gain:** the gain-10 loop crosses unity near 99 kHz with 87.7° phase margin; 910 kHz/65.5° is the op-amp's open-loop unity-gain UGF/PM, not the gain-10 loop crossover. The earlier netlist drove `VIN` and `VTEST` simultaneously; the corrected netlist grounds `VIN` and injects only `VTEST` at the broken feedback node.

---

# Lesson 38 — Oscillators: Barkhausen, Wien Bridge, Phase Shift, Relaxation

**Razavi *Fundamentals* §13; S&S §13–14.** An oscillator is a circuit that produces a periodic output without a periodic input. It is a positive-feedback system with loop gain = 1 and phase shift = 0° (or 360°) at the oscillation frequency. This is the **Barkhausen criterion**. This lesson covers Wien bridge, phase-shift, Colpitts, and relaxation oscillators, and verifies the oscillation condition in simulation.

---

### 1. Concept

**Barkhausen criterion.** For sustained oscillation: $|A\beta| = 1$ and $\angle A\beta = 0^\circ$ (mod 360°) at $f_0$. If $|A\beta| > 1$, the oscillation amplitude grows until it hits a nonlinear limit (supply rails, transistor saturation, or AGC). If $|A\beta| < 1$, the oscillation decays.

**Wien bridge oscillator.** Uses an RC frequency-selective network (series RC + parallel RC) in the positive feedback path of a non-inverting op-amp. At $f_0 = 1/(2\pi RC)$, the network has zero phase shift and attenuation of 1/3. The op-amp gain must be exactly 3 for stable oscillation. Gain > 3 causes amplitude growth (until clipping); gain < 3 causes decay.

**Phase-shift oscillator.** Uses three RC stages (each providing up to 60° phase shift) in the feedback path of an inverting op-amp. At $f_0 = 1/(2\pi\sqrt{3}RC)$, the total phase shift is 180°, and with the op-amp's inverting gain (another 180°), the total loop phase is 360° = 0°.

**Colpitts oscillator.** Uses an LC tank (two capacitors, one inductor) in the feedback path of a transistor amplifier. The tank provides zero phase shift at resonance. Covered in detail in Lesson 36.

**Relaxation oscillator.** Uses a Schmitt trigger with an RC integrator. The capacitor charges and discharges between the two hysteresis thresholds, producing a square wave at the output and a triangle wave across the capacitor. Covered partially in Lesson 34.

**Amplitude stabilization.** Real oscillators need amplitude control. Without AGC (automatic gain control), the amplitude either grows until clipping (distortion) or decays to zero. Common AGC methods: incandescent lamp (resistance increases with temperature), JFET (gain controlled by gate voltage), or diode limiter.

---

### 2. Hand derivation

**Wien bridge frequency.** The Wien network transfer function:

$H(s) = \frac{sRC}{s^2R^2C^2 + 3sRC + 1}$

At $s = j\omega$: phase is zero when $\omega = 1/RC$, magnitude is $1/3$.

$f_0 = \frac{1}{2\pi RC}$

**Oscillation condition.** Op-amp gain $A = 1 + R_f/R_g$ must equal 3: $R_f = 2R_g$. If $A > 3$, amplitude grows until clipping; if $A < 3$, oscillation dies out.

**Phase-shift frequency.** Each RC stage provides phase shift $\phi = -\tan^{-1}(\omega RC)$. Three stages: total phase = $-3\tan^{-1}(\omega RC)$. For oscillation: $-3\tan^{-1}(\omega RC) - 180^\circ = -180^\circ$ (inverting op-amp), so $\tan^{-1}(\omega RC) = 60^\circ$, $\omega RC = \sqrt{3}$.

$f_0 = \frac{\sqrt{3}}{2\pi RC}$

The attenuation of three RC stages at this frequency: each stage has magnitude $1/\sqrt{1+(\omega RC)^2} = 1/\sqrt{1+3} = 1/2$. Three stages: $(1/2)^3 = 1/8$. So the op-amp gain must be at least 8 to overcome the attenuation.

**Relaxation oscillator frequency.** The capacitor charges between the lower threshold $V_L$ and upper threshold $V_H$ through resistor $R$:

$f_{osc} = \frac{1}{2 R C \ln\left(\frac{V_{sat} - V_L}{V_{sat} - V_H}\right)}$

For a symmetric Schmitt trigger with $V_H = -V_L = V_{th}$:

$f_{osc} = \frac{1}{2 R C \ln\left(\frac{V_{sat} + V_{th}}{V_{sat} - V_{th}}\right)}$

---

### 3. Worked numerical example

**Wien bridge oscillator** (`l38_wien`): $R = 10$ kΩ, $C = 10$ nF, gain = 3.2 ($R_f = 22$ kΩ, $R_g = 10$ kΩ).
- Theoretical $f_0 = 1/(2\pi \cdot 10\text{k} \cdot 10\text{n}) = 1591.5$ Hz
- Measured oscillation frequency: **≈1551 Hz** (about 2.5% below theory; the finite GBW adds a small phase shift, and the 22 kΩ/10 kΩ gain is above 3 so the output clips at ±11.38 V)
- Gain = 2.5 ($R_f = 15$ kΩ): oscillation decays (verified in simulation)
- Gain exactly 3 ($R_f = 20$ kΩ) with the ideal lossless RC network sits at the oscillation boundary and settles near zero in simulation; practical Wien bridges use gain slightly above 3 plus AGC to stabilize amplitude

**Phase-shift oscillator** (three buffered RC stages, inverting op-amp):
- Theoretical $f_0 = \sqrt{3}/(2\pi RC)$ for three isolated RC sections
- Required op-amp gain: ≥ 8 (to overcome the 1/8 attenuation)
- With $R = 10$ kΩ, $C = 10$ nF: $f_0 \approx 2757$ Hz theory
- Measured: **≈2676 Hz** (about 3% below theory, consistent with finite op-amp GBW and the buffered stage loading)
- The unbuffered three-RC ladder has a different transfer function and oscillates lower (~1.16 kHz); the buffered topology is used here so the textbook $f_0$ and gain-8 derivation apply

**Relaxation oscillator** (Schmitt trigger + RC from Lesson 34):
- Frequency set by RC time constant and hysteresis thresholds
- Output: square wave at op-amp output, triangle wave across capacitor
- Corrected circuit oscillates at **≈12.82 kHz** (ideal formula ≈24.6 kHz; slew limiting reduces the actual frequency)
- With $R = 10$ kΩ, $C = 10$ nF, $V_{sat} = 11.4$ V, $V_{th} = 1.14$ V:
  $f_{osc} \approx \frac{1}{2 \cdot 10\text{k} \cdot 10\text{n} \cdot \ln((11.4+1.14)/(11.4-1.14))} \approx 24.6$ kHz

**Colpitts oscillator** (from Lesson 36):
- $L = 100\,\mu\text{H}$, $C_1 = C_2 = 10\,\text{nF}$: $f_0 \approx 240$ kHz measured (225 kHz theory)

---

### 4. Circuit

**The `OPAMP` macromodel** (embedded once).

**Wien bridge oscillator (`l38_wien.cir`):**

```ngspice
* Lesson 38: Wien bridge oscillator
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
R1 out n1 10k
C1 n1 inp 10n
R2 inp 0 10k
C2 inp 0 10n
RF out inn 22k
RG inn 0 10k
X1 inp inn out vcc vee OPAMP
RL out 0 10k
.ic v(out)=1 v(inp)=0.333 v(inn)=0.333
.control
tran 10u 20m
setplot tran1
wrdata l38_wien_tran.txt v(out) v(inp) v(inn)
.endc
.end
```

![Schematic — Lesson 38: Wien bridge oscillator](../figures/lesson38-wien-bridge-oscillator.png)

![Plot — Wien bridge oscillator](../graphs/l38_wien_tran.png)

**Gain-setting for Wien bridge.** The non-inverting gain is $1+R_f/R_g$; with $R_f=22$ kΩ and $R_g=10$ kΩ it is 3.2, slightly above the required 3. The RC network from `out` to `inp` is the Wien lead-lag network; the gain divider is in the inverting path. Change $R_f$ to 15 kΩ (gain 2.5, oscillation dies) or 25 kΩ (gain 3.5, grows until clipping) to demonstrate the Barkhausen criterion. The exact gain-3 case ($R_f=20$ kΩ) is marginal and settles to zero with an ideal lossless network; real oscillators add AGC.

**Phase-shift oscillator (`l38_phase_shift.cir`):**

```ngspice
* Lesson 38: Phase-shift oscillator - three buffered RC stages + inverting op-amp
.include opamp.sub
VCC vcc 0 DC 12
VEE vee 0 DC -12
* Three isolated RC phase-shift stages from output to inverting input
R1 out n1 10k
C1 n1 0 10n
E1 n1b 0 n1 0 1
R2 n1b n2 10k
C2 n2 0 10n
E2 n2b 0 n2 0 1
R3 n2b n3 10k
C3 n3 0 10n
E3 n3b 0 n3 0 1
* Inverting amplifier: gain = -RF/RIN = -10 (minimum needed is 8)
RIN n3b inn 10k
RF out inn 100k
X1 0 inn out vcc vee OPAMP
RL out 0 10k
.ic v(out)=1
.control
tran 10u 20m
setplot tran1
wrdata l38_phase_shift_tran.txt v(out) v(inn) v(n1) v(n2) v(n3)
.endc
.end
```

![Schematic — Lesson 38: Phase-shift oscillator - three RC stages + inverting op-amp](../figures/lesson38-phase-shift-oscillator-three-rc-stages-inverting-op-amp.png)

![Plot — Phase-shift oscillator, three buffered RC stages](../graphs/l38_phase_shift_tran.png)

**Relaxation oscillator (`l34_relax_osc.cir`)** — see Lesson 34 corrected circuit; it oscillates at ≈12.82 kHz.

---

### 5. Analysis commands

```bash
ngspice -b l38_wien.cir > l38_wien.log 2>&1
ngspice -b l38_phase_shift.cir > l38_phase_shift.log 2>&1
```

Measure the oscillation frequency from the output waveform. Compare to theory ($f_0 = 1591.5$ Hz for Wien bridge, $f_0 \approx 2757$ Hz for phase shift). The measured frequencies differ from theory because the op-amp's finite bandwidth adds phase lag, moving the zero-phase-shift point.

---

### 6. Comparison table

| Quantity | Hand | Reference sim | Your sim |
|---|---|---|---|
| Wien bridge $f_0$ ($R=10\,\text{k}$, $C=10\,\text{n}$) | 1591.5 Hz | ≈1551 Hz | |
| Wien bridge gain for oscillation | 3.0 | 3.2 ($R_f=22$ kΩ, $R_g=10$ kΩ) | |
| Wien bridge output swing | ±11.5 V (rails) | ±11.38 V (clipped) | |
| Phase-shift $f_0$ ($R=10\,\text{k}$, $C=10\,\text{n}$) | $\sqrt{3}/(2\pi RC) \approx 2757$ Hz | ≈2676 Hz | |
| Phase-shift required gain | ≥ 8 | — | |
| Colpitts $f_0$ ($L=100\,\mu\text{H}$, $C=10\,\text{n}$) | 225.1 kHz | ~240 kHz | |
| Relaxation oscillator ($R=10\,\text{k}$, $C=10\,\text{n}$, $V_{th}=1.14$ V) | ~24.6 kHz (ideal) | ≈12.82 kHz | |

**What the table says.** Oscillators operate at the boundary of stability (loop gain = 1, phase = 0). The Wien bridge oscillates at ≈1551 Hz vs theory 1591.5 Hz, and the buffered phase-shift oscillator at ≈2676 Hz vs 2757 Hz; both are within a few percent. The earlier 2632 Hz/1163 Hz values came from the miswired Wien bridge and the unbuffered ladder topology, not from a fundamental op-amp limitation.

---

### 7. Numericals

**Problem 1.** Design a Wien bridge oscillator for $f_0 = 1$ kHz. Choose $R$, $C$, $R_f$, $R_g$. Verify in ngspice. *Check:* pick $C = 100$ nF, $R = 1/(2\pi \cdot 1\text{k} \cdot 100\text{n}) \approx 1.59$ kΩ. Use standard value 1.6 kΩ. $R_f = 2R_g$, pick $R_g = 10$ kΩ, $R_f = 20$ kΩ.

**Problem 2.** A Wien bridge oscillator has $R = 10$ kΩ, $C = 10$ nF, and op-amp gain $A = 3.5$ (slightly above 3). What happens to the oscillation amplitude? *Check:* amplitude grows until the output hits the rails (±11.4 V), then clips. The distortion increases because the op-amp is overdriven.

**Problem 3.** A phase-shift oscillator uses three RC stages with $R = 10$ kΩ, $C = 10$ nF. What is the oscillation frequency? *Check:* $f_0 = \sqrt{3}/(2\pi \cdot 10\text{k} \cdot 10\text{n}) \approx 2757$ Hz. Required op-amp gain ≥ 8.

**Problem 4.** Calculate the relaxation oscillator frequency for $R = 10$ kΩ, $C = 10$ nF, $V_{sat} = 11.4$ V, $V_{th} = 1.14$ V. *Check:* $f_{osc} \approx \frac{1}{2 \cdot 10\text{k} \cdot 10\text{n} \cdot \ln((11.4+1.14)/(11.4-1.14))} \approx 24.6$ kHz. The corrected ngspice circuit gives ≈12.82 kHz because slew limiting slows the transitions.

**Problem 5.** A Wien bridge oscillator with $R = 10$ kΩ, $C = 10$ nF has $R_f = 15$ kΩ, $R_g = 10$ kΩ (gain = 2.5 < 3). What happens? *Check:* loop gain $|A\beta| = 2.5 \cdot (1/3) = 0.833 < 1$, so oscillation decays to zero.

> **Trap to avoid:** an oscillator needs $|A\beta| \ge 1$ to start, but exactly $= 1$ for stable amplitude. If $|A\beta| > 1$, the amplitude grows until nonlinearity (clipping) limits it — this introduces distortion.

> **Trap to avoid:** real oscillators rarely match ideal formulas. The op-amp's finite GBW, output resistance, and input capacitance all shift the oscillation frequency. Always measure.

> **Trap to avoid:** gain-setting resistors must be precise. A 1% error in the Wien bridge gain-setting divider changes the oscillation behavior noticeably (growth vs decay vs stable).

> **Trap to avoid:** without AGC (automatic gain control), the Wien bridge output either clips (gain > 3) or dies (gain < 3). A real Wien bridge needs a lamp, JFET, or diode limiter in the feedback path to stabilize amplitude at exactly gain = 3.

### Errata for Lesson 38

- **Wien bridge wiring and frequency:** the earlier netlist swapped the RC network and gain divider (RC on the inverting input). The corrected standard topology uses the RC network to the non-inverting input and the gain divider in the inverting path; with 22 kΩ/10 kΩ it oscillates at ≈1551 Hz (theory 1591.5 Hz), and with exact gain 3 (20 kΩ/10 kΩ) it settles near zero.
- **Phase-shift topology and frequency:** the buffered three-RC topology gives ≈2676 Hz vs theory 2757 Hz. The earlier ~1163 Hz figure came from an unbuffered loaded ladder whose transfer function does not match the three-isolated-section derivation.
- **Relaxation oscillator:** the corrected Lesson 34 topology oscillates at ≈12.82 kHz; the op-amp macromodel does not latch with the internal-node clamp.

---

## Reference values: what was simulated

All reference values in Part 1 come from ngspice 36 with the lesson model cards above, at 27 °C. The netlists are written to be run as-is. Small differences (a few percent) from your run are normal; a factor of two, a wrong bias region, or a sign flip is not.

The main checks:

| Lesson | Check | Reference |
|---|---|---|
| 26 | Folded-cascode loaded gain | 223.6k (107.0 dB) |
| 26 | Folded-cascode $R_{out}$ | 19.69 MΩ |
| 26 | Intrinsic gain | 664k (116.4 dB) |
| 26 | Input common-mode range | 3.5–8 V |
| 26 | Unity-gain output swing | 1.6–11.0 V |
| 27 | Class AB THD / efficiency | 0.55% / 22.9% |
| 27 | Class B THD / efficiency | 11.91% / 20.3% |
| 27 | Class A THD / efficiency | 0.86% / 3.9% |
| 28 | $A_0$ / UGF / phase margin | 827.6k / 5.49 MHz / 94.5° |
| 28 | Gain-10 −3 dB, 10 pF | 549.5 kHz (bin) |
| 28 | Gain-10 −3 dB, 10 nF | 724.4 kHz (bin) |
| 28 | Gain-10 −3 dB, 100 nF | 275.4 kHz (bin) |
| 28 | Unity-gain 100 nF peaking / PM | 18.37 dB / 6.9° |
| 29 | Input offset (matched) | 17.3 µV |
| 29 | CMRR, closed loop / open loop | 95.8 dB / 102.9 dB |
| 29 | PSRR at 1 kHz | −76.2 dB |
| 29 | Output swing | 1.6–11.0 V |
| 29 | Slew rate, 1 V / 2 V step | 3.73 / 4.63 V/µs |
| 30 | Macromodel UGF / PM | 910 kHz / 65.5° |
| 30 | Macromodel slew rate | 0.976 V/µs |
| 30 | Unity-gain −3 dB | 1.403 MHz (interp.) |
| 30 | Gain-10 −3 dB | 103.3 kHz (interp.) |
| 30 | Rails (10 kΩ load) | ±11.414 V |
| 31 | Inverting gain −10 DC | 9.999888 (phase 180°) |
| 31 | Inverting −3 dB bandwidth | 93.5 kHz (interp.) |
| 31 | Non-inverting gain +10 DC | 9.999898 |
| 31 | Non-inverting −3 dB bandwidth | 103.3 kHz (interp.) |
| 31 | Non-inverting Zin @ 1 kHz | 99.2 MΩ |
| 31 | Difference amp differential gain | 9.999887 |
| 31 | Difference amp matched CMRR @ 1 Hz | 179.33 dB |
| 31 | Difference amp matched CMRR @ 1 kHz | 122.34 dB |
| 31 | 1% mismatch CMRR (one resistor) | 60.8–60.9 dB |
| 31 | Worst-case 4-resistor mismatch CMRR | 48.63 dB |
| 31 | Slew-limited sine THD (clean) | ≈ 0% (to 150 kHz / 1 Vpk) |
| 31 | Slew-limited sine THD (distorted) | 5.07% @ 100 kHz / 3 Vpk in |
| 32 | Pure integrator ramp slope | 10.053 V/s (hand 10 V/s) |
| 32 | Pure integrator rail time | 1.138 s (hand 1.14 s) |
| 32 | Lossy integrator DC gain | 99.79 (39.98 dB) |
| 32 | Lossy integrator $f_L$ | 15.95 Hz (hand 15.915 Hz) |
| 32 | Lossy integrator unity gain | 1.589 kHz (hand 1.59 kHz) |
| 32 | Practical differentiator peak | 9.05 (19.14 dB) @ 30.9 kHz |
| 32 | Triangle→square edge (Cf=100 pF) | 19.2 µs (10–90%) |
| 32 | Integrator slew-clamped (±12 V) | 0.993 V/µs (0.976 limit) |
| 33 | SK LP $f_0$ ($R=10\,\text{k},C=10\,\text{n}$) | 1591.5 Hz |
| 33 | SK LP $K=2.8$, $Q=5$ peak | 14.153 (23.02 dB) @ 1.57 kHz |
| 33 | SK BP $f_0=\sqrt2/(2\pi RC)$ | 2250.8 Hz |
| 33 | SK BP $Q=5$ peak | 13.097 (22.34 dB) @ 2.21 kHz, $Q=5.00$ |
| 33 | MFB $f_0=1\,\text{kHz}, Q=5$ peak | 1.001 (0.008 dB) @ 996.7 Hz, $Q=5.04$ |
| 33 | MFB $f_0=100\,\text{kHz}$ (finite GBW) | 70.5 kHz, $Q=6.98$ |
| 34 | Comparator switching threshold (ref = 0.5 V) | 0.501 V |
| 34 | Comparator output high / low (10 kΩ load) | +11.414 V / −11.414 V |
| 34 | Schmitt trigger upper threshold | ~+1.14 V |
| 34 | Schmitt trigger lower threshold | ~−1.14 V |
| 34 | Schmitt trigger hysteresis width | ~2.28 V (+1.139 / −1.141 V) |
| 34 | Offset-induced threshold shift (ref = 0) | ~+1 mV |
| 34 | Window comparator upper threshold | ~+0.501 V |
| 34 | Window comparator lower threshold | ~−0.501 V |
| 34 | Relaxation oscillator frequency | ≈12.82 kHz |
| 35 | Charge pump current | 10 µA |
| 35 | Loop filter time constant ($R=10\,\text{k}$, $C=100\,\text{n}$) | 1 ms |
| 35 | VCO frequency, C = 5 nF | ~352 kHz |
| 35 | VCO frequency, C = 10 nF | ~240 kHz |
| 35 | VCO frequency, C = 25 nF | ~147 kHz |
| 36 | Colpitts $f_0$ ($L=100\,\mu\text{H}$, $C=10\,\text{n}$) | ~240 kHz (theory 225 kHz) |
| 37 | Non-inverting amp gain 10 DC | 9.9998 |
| 37 | Non-inverting amp −3 dB bandwidth | 103.3 kHz (interp.) |
| 37 | Inverting amp gain −10 DC | −9.9999 |
| 37 | Inverting amp −3 dB bandwidth | 93.5 kHz (interp.) |
| 37 | Loop gain at DC | ~10⁵ (100 dB) |
| 37 | Loop gain unity frequency (gain-10 loop) | ≈99 kHz |
| 37 | Phase margin (gain-10 loop) | ≈87.7° |
| 38 | Wien bridge $f_0$ ($R=10\,\text{k}$, $C=10\,\text{n}$) | ≈1551 Hz (theory 1591.5 Hz) |
| 38 | Phase-shift $f_0$ ($R=10\,\text{k}$, $C=10\,\text{n}$) | ≈2676 Hz (theory 2757 Hz) |

---

## Errata and open questions for Lessons 26–38

This is the complete 26–38 batch. The errata list is deliberately kept with the lessons rather than edited away. Add to it when you find a real fault; do not silently edit a netlist and leave the old expected value in place.

### Open

- **Lesson 26 — the folded-cascode output bias is a simulation helper.** The 10 MΩ resistor to 7 V sets the output common mode, but it also loads the 19.69 MΩ output and changes the gain and the dominant pole. A real folded cascode needs common-mode feedback (CMFB) or a bias servo. The lesson's gain of 107 dB is the *loaded* gain with that helper; the intrinsic gain is 116.4 dB. Do not quote the loaded gain as the op-amp's open-loop gain without the resistor.
- **Lesson 26 — the cascode bodies are tied to their sources.** This removes the cascode body effect and makes the hand $g_m r_o$ estimate match the simulation. A real IC ties the NMOS cascode bodies to the substrate and the PMOS cascode bodies to the n-well, which lowers the gain. If you build a transistor-level version on a real process, expect less than 116 dB.
- **Lesson 27 — the output-stage thermal model is absent.** The BJT model has a fixed $V_{BE}$ and no self-heating. A real class AB stage's quiescent current rises with temperature unless the bias network is compensated. The 0.22 Ω emitter resistors help, but they are not a complete thermal design. Do not run the class A stage at 3 W in a TO-92 package; it will overheat.
- **Lesson 29 — the CMRR test bench is not unique.** The closed-loop unity-gain sweep gives 95.8–96.6 dB; the open-loop AC test at 4 V gives 102.9 dB. Both are valid, but they answer different questions. If you need “the” CMRR for a datasheet, use the open-loop differential-gain/common-mode-gain method and state the input common mode, frequency, and supply.
- **Lesson 30 — the macromodel does not model distortion.** It has a hard slew limit and hard rails, but no smooth nonlinearity, no output-stage crossover distortion, and no input-pair nonlinearity. The sine tests in Lesson 31 will show slew-induced distortion, not device distortion. Do not use the macromodel to predict THD near the rails or at low frequencies.

### Fixed in this batch

- **Lesson 25 phase margin (cross-reference).** The open-loop phase at the 5.49 MHz UGF is 94.5° absolute. The phase margin is 94.5°, and 85.5° is the phase lag. The earlier Lesson 25 text and table said “~85° PM”; that was the lag, not the margin. Corrected in `LESSON18-25.md` and repeated in Lesson 28.
- **Lesson 26 — the 1.6 kHz pole was the external RC, not the loaded pole.** The output resistance $R_{out}=19.69\,\text{M}\Omega$ is in parallel with the 10 MΩ bias resistor, so the loaded pole is **2.51 kHz** (hand 2.40 kHz), not 1.59 kHz. The 1.6 kHz figure is the bias-resistor-alone pole; the intrinsic pole is about 808 Hz.
- **Lesson 26 — the intrinsic gain is 664k, not 632k.** The earlier estimate used a rounded $R_{out}$ and a slightly different bias. Use $R_{out}=19.69\,\text{M}\Omega$, $g_{m1}=33.83\,\text{mS}$, and $A_0=664\,\text{k}$ (116.4 dB).
- **Lesson 26 — the 1.53 V swing low end was a convergence artifact.** The clean sweep starts at 1.6 V and gives less than 0.15 mV of error to 11.0 V. Do not use the 1.53 V endpoint as a hard output-stage limit.
- **Lesson 27 — THD values were rounded.** The FFT over two cycles gives **0.55%** for class AB, **0.86%** for class A, and **11.91%** for class B. The earlier note's “about 0.6%” and “about 0.83%” are close but should use the same FFT method for all three.
- **Lesson 27 — the class AB quiescent current is a total, not per device.** The 20.3 mA is the total supply current; each output device carries about 10.1 mA. Read the datasheet's definition of “quiescent current per channel” carefully.
- **Lesson 27 — the 6 V peak clipping is a driver limitation.** The output devices and the ±12 V supplies could deliver more than 3.72 V peak, but the 1.1 kΩ bias network cannot supply the peak base current at 6 V. Fix the driver/bias network, not the output devices.
- **Lesson 27 — the class A output is measured at the load, not the emitter.** The emitter waveform is about 1.945 V peak; the AC-coupled load waveform is about 1.928 V peak. Use the load waveform for the load power and efficiency.
- **Lesson 28 — step-response overshoot and settling were wrong in the earlier note.** The earlier note quoted 0.29% for 10 nF and 2.86% for 100 nF, with settling of 3.5 µs and 9 µs. The actual waveforms give **1.47%** rise overshoot for 10 nF, **33.1%** fall undershoot for 10 nF, and **14.3%** rise overshoot for 100 nF. The 100 nF fall is still **0.878 V high at 30 µs**; it is not settled in 9 µs. The 10 pF case is clean (0% overshoot, about 2 µs settling).
- **Lesson 28 — the 100 nF “9 µs” figure came from a partial waveform.** The output at 9–12 µs is still decaying from its overshoot; using that average as the final value makes the overshoot look like 4.96% and the settling look short. The true final is 5.0 V (high) and 4.0 V (low), and the true overshoot is 14.3%. The sink-current estimate, $1\,\text{mA}/100\,\text{nF}=0.01\,\text{V}/\mu\text{s}$, explains why the fall takes about 100 µs.
- **Lesson 28 — the gain-10 −3 dB values are sweep-bin values.** The table quotes 549.5 kHz, 724.4 kHz, and 275.4 kHz, the first bins below −3 dB. Interpolation gives 542.4 kHz, 693.8 kHz, and 265.8 kHz. The difference is 1–4%; state which method you used.
- **Lesson 29 — the 2% width mismatch numbers were mislabeled.** A 2% input-pair width mismatch gives **0.58 mV** offset and **77.0 dB** closed-loop CMRR, not 59 mV and 38.4 dB. The 59–60 mV offset is reproduced by a **60 mV threshold mismatch**, and that case keeps a **95.9 dB** CMRR. The 38.4 dB figure is not reproducible from this bench; do not use it.
- **Lesson 29 — the input bias current is not 17.3 pA.** The MOSFET gate current in the lesson model is zero. The 17.3 pA is the current in the 1 MΩ feedback resistor due to the 17.3 µV offset. A real FET-input op-amp has pA-level gate leakage; a BJT op-amp has nA to µA base current.
- **Lesson 29 — the slew rate is step-dependent.** The hand formula $I_{tail}/C_C=2.03\,\text{V}/\mu\text{s}$ assumes a constant tail current. The measured values are 3.73 V/µs (1 V step) and 4.63 V/µs (2 V step) because the 1 kΩ tail resistor delivers more current during a large differential input.
- **Lesson 30 — the unity-gain −3 dB is 1.4 MHz, not 1 MHz.** The single-pole estimate is 1 MHz, but the second pole and the closed-loop peaking move the −3 dB point to 1.403 MHz (interpolated) or 1.445 MHz (sweep bin). The UGF is 910 kHz. Do not use “−3 dB = UGF” for a unity-gain buffer with a 65° phase margin.
- **Lesson 30 — the −63.8° phase at 1 MHz is the closed-loop phase, not the open-loop phase.** The earlier note labeled it open-loop. The open-loop gain at 1 MHz is 0.888 with a phase of −116.6°; the closed-loop unity-gain response at 1 MHz is 0.890 with a phase of −63.8°. The feedback adds the input to the output and shifts the phase. The UGF is 912 kHz with an open-loop phase of −114.5°, giving a 65.5° phase margin.
- **Lesson 30 — the 1 V step overshoot is 1.04%, but the small-signal overshoot is 4.10%.** The 1 V step is slew-limited; the 0.1 V step is not. Both are correct for their amplitudes, and the difference is the lesson. A larger step can have *less* overshoot than a smaller one.
- **Lesson 30 — the model has no CMRR, PSRR, or bias current.** The application lessons use it for topology and transient behavior, not for op-amp characterization. The Lesson 31 difference-amplifier CMRR of 179.33 dB with matched resistors is a numerical artifact of the ideal op-amp (measured at 1 Hz; collapses to 122.34 dB at 1 kHz); a real op-amp is limited to about 96 dB by its own CMRR.
- **Lesson 31 — difference-amplifier CMRR.** With perfectly matched resistors the measured 179.33 dB is a macromodel artifact (the model has infinite CMRR); a real difference amplifier is capped by the op-amp's own CMRR (~96 dB). Resistor mismatch is what sets real-world CMRR: 1% in one resistor → ~60.8 dB; worst-case four-resistor mismatch → 48.63 dB.
- **Lesson 32 — pure integrator AC is not a valid closed-loop measurement.** With no DC feedback the op-amp sits at a rail (it reaches +11.414 V in 1.14 s with the 1 mV offset), so use the transient for the integrator and the lossy integrator's AC for a valid frequency response.
- **Lesson 33 — finite gain-bandwidth.** The hand filter formulas assume infinite op-amp gain at $f_0$; with UGF = 910 kHz, keep $f_0 \lesssim 90\,\text{kHz}$. At $f_0=100\,\text{kHz}$ the MFB peak moves to 70.5 kHz and $Q$ rises to 6.98 — this is the finite gain-bandwidth requirement, not a simulation error.
- **Lesson 34 — Schmitt trigger hysteresis.** Correct thresholds are ±1.14 V (width 2.28 V) from $V_{th}=\pm V_{sat}R_1/R_f$; the earlier 20.7 V/2.24 V output-resistance explanation was wrong.
- **Lesson 34 — relaxation oscillator.** The original netlist was miswired; the corrected topology oscillates at ≈12.82 kHz, and the OPAMP model includes an internal-node clamp to prevent latch-up.
- **Lesson 35 — PLL loop parameters.** With the tabulated values, the printed formulas give $f_n\approx0.64$ Hz and $\zeta\approx0.002$, not 20 Hz/0.63; the capture-time expression gives ≈12.6 s even with the inconsistent 126 rad/s/0.63 pair, not 4 ms.
- **Lesson 35 — VCO tuning.** The Colpitts oscillator demonstrates VCO tuning by changing capacitance (5 nF → 352 kHz, 10 nF → 240 kHz, 25 nF → 147 kHz). A real VCO uses a varactor diode for continuous voltage control; the lesson model library does not include a varactor model.
- **Lesson 36 — Colpitts frequency discrepancy.** Measured (~240 kHz) is ~6% above theory (225 kHz) due to active-device loading and feedback phase, not pF-level junction capacitance (no-parasitic test ≈244 kHz).
- **Lesson 37 — bandwidth and loop gain.** Correct closed-loop −3 dB bandwidths are 103.3 kHz (non-inverting) and 93.5 kHz (inverting); the gain-10 loop crosses unity near 99 kHz with ≈87.7° PM. The earlier 55 kHz/95.5 kHz and 910 kHz/65.5° values confused the closed-loop response with the open-loop UGF.
- **Lesson 38 — Wien bridge.** The corrected standard topology with 22 kΩ/10 kΩ oscillates at ≈1551 Hz (theory 1591.5 Hz); exact gain 3 settles near zero.
- **Lesson 38 — phase-shift oscillator.** The buffered three-RC topology gives ≈2676 Hz (theory 2757 Hz); the earlier ~1163 Hz figure was the unbuffered ladder topology.
- **Lesson 39 — mixer arithmetic.** Diode current at 0.5 V is ≈2.5 µA (not 4.8 µA); RF current 10 mV/50 Ω = 200 µA (not 10 µA); Gilbert differential current is 96.5 µA at 1 mA tail (or 965 µA if 193 mS is used, not 0.965 µA). The diode-ring and Gilbert netlists were repaired with ideal baluns/balanced drive.
- **Lesson 40 — LNA numbers.** 100 MHz gain is 8.47 (18.56 dB); 7.67 is the 1 MHz gain. Bias current is ≈3.3 mA; CE bypasses RE at RF. Rc=1 kΩ gives 12.82 (22.2 dB) at 100 MHz and peak 18.05 (25.1 dB); bandwidth is 251 MHz relative to 1 MHz or 173.8 MHz relative to peak.
- **Lesson 41 — AM modulator/detector.** The transistor modulator base wiring was repaired; the envelope detector uses 10 nF/10 kΩ (RC=100 µs), giving 0–0.827 V output with 0.409 V at 1 kHz and 0.039 V ripple at 2 kHz. Raw control characters in the math text were also restored.
- **Lesson 42 — superhet chain.** The chain now includes the LC IF filter, two 20 dB IF stages, and an envelope detector; IF is ≈27.9 mV peak, IF2 ≈2.78 V, detector 0–2.09 V with 0.895 V at 1 kHz. The 51.7 dB/3.6 dB NF figures are hand estimates; Problem 2 Friis gives ≈3.40 dB, not 3.2 dB.

---

# Lesson 39 — Mixers: Frequency Conversion

**Razavi *RF Microelectronics* §2–§3.** A mixer is a nonlinear circuit that translates a signal from one frequency to another. It multiplies two input signals (RF and LO) to produce sum and difference frequencies. This is the fundamental operation behind superheterodyne receivers, transmitters, and frequency converters.

The ideal mixer output is:

$V_{out} = K \cdot V_{RF} \cdot V_{LO}$

With $V_{RF} = V_{RF,pk} \cos(\omega_{RF} t)$ and $V_{LO} = V_{LO,pk} \cos(\omega_{LO} t)$:

$V_{out} = \frac{K V_{RF,pk} V_{LO,pk}}{2} [\cos((\omega_{LO} - \omega_{RF}) t) + \cos((\omega_{LO} + \omega_{RF}) t)]$

The difference frequency $(\omega_{LO} - \omega_{RF})$ is the IF (intermediate frequency); the sum frequency is usually filtered out.

**Conversion gain** is the ratio of IF output power to RF input power:

$G_c = \frac{P_{IF}}{P_{RF}}$

In a well-designed mixer, the LO and RF are suppressed at the output (they don't appear as significant outputs), leaving only the sum and difference products.

---

### 1. Concept

**Diode ring mixer (double balanced):** Four diodes form a ring. RF and LO are applied to opposite diagonals through baluns (balanced transformers). IF is taken from the remaining diagonal. The diode ring naturally suppresses LO and RF at the IF port because of symmetry — when the LO switches the diode pairs, the RF signal is routed to either the IF+ or IF− output depending on the LO polarity, cancelling common-mode signals.

**Gilbert cell:** A bipolar transistor circuit with two cross-coupled differential pairs. The RF pair converts the RF input voltage to differential output currents; the LO pair switches these currents between the two output nodes. The LO pair acts as a high-speed switch that steers the transconductance current from one output to the other at the LO frequency. This is the standard IC mixer because it's compact, has good linearity, and good port isolation.

**Single-ended nonlinear mixer:** A single transistor biased nonlinearly. Both RF and LO are injected at the base (or one at base, one at emitter). The transistor's nonlinear $I_C(V_{BE})$ characteristic produces mixing products. Simple but has poor LO/RF isolation because the LO leaks through to both input and output ports.

**Switching vs. linear mixing:** In a switching mixer, the LO drives the switching devices between full cutoff and full saturation. The mixer acts like a sampled switch: when the LO is high, the RF signal passes to the output; when low, it's blocked. This produces a highly linear mixer because the switching action is independent of RF amplitude — as long as the LO fully switches the devices.

---

### 2. Hand derivation

**Ideal multiplier:**

$V_{out} = K \cdot v_{RF} \cdot v_{LO} = K \cdot V_{RF,pk} \cos(\omega_{RF} t) \cdot V_{LO,pk} \cos(\omega_{LO} t)$

Using $\cos A \cos B = \frac{1}{2}[\cos(A-B) + \cos(A+B)]$:

$V_{out} = \frac{K V_{RF,pk} V_{LO,pk}}{2} \cos(\omega_{IF} t) + \frac{K V_{RF,pk} V_{LO,pk}}{2} \cos(\omega_{sum} t)$

where $\omega_{IF} = \omega_{LO} - \omega_{RF}$ and $\omega_{sum} = \omega_{LO} + \omega_{RF}$.

**Conversion gain (voltage):**

$G_c = \frac{V_{IF,pk}}{V_{RF,pk}} = \frac{K V_{LO,pk}}{2}$

With $K = 10$ and $V_{LO,pk} = 0.5$ V: $G_c = \frac{10 \cdot 0.5}{2} = 2.5$ (7.96 dB).

**Conversion gain (power):** In a 50 Ω system, $G_c(\text{dB}) = 20\log_{10}(V_{IF,pk}/V_{RF,pk}) = 20\log_{10}(K V_{LO,pk}/2)$.

**Image frequency:** A superheterodyne receiver has an image at $f_{image} = f_{RF} + 2 f_{IF}$ (high-side LO) or $f_{image} = f_{RF} - 2 f_{IF}$ (low-side LO). The image must be rejected by a preselector filter before the mixer.

**Mixer linearity (IIP3):** The nonlinear $I_C(V_{BE})$ characteristic generates intermodulation products. For a two-tone input at $f_1$ and $f_2$, third-order intermodulation products appear at $2f_1 - f_2$ and $2f_2 - f_1$. The input third-order intercept point (IIP3) is the extrapolated input level where the third-order products equal the fundamental.

**LO drive requirements:** For a switching mixer, the LO drives the switching devices between full cutoff and full saturation. For a Gilbert cell, the LO swing must exceed $2V_{BE}$ across the switching pair to ensure complete switching. Typical LO drive is 0.2–0.5 V peak per side.

---

### 3. Worked numerical example

**Ideal behavioral mixer** (`l39_ideal_mixer`): RF at 10 MHz (10 mV), LO at 10.457 MHz (0.5 V), multiplier gain $K = 10$.
- IF frequency: $|10.457 - 10| = 457$ kHz
- IF amplitude: $\frac{K V_{RF,pk} V_{LO,pk}}{2} = \frac{10 \cdot 10\text{m} \cdot 0.5}{2} = 25$ mV peak
- Conversion gain: $25\text{m} / 10\text{m} = 2.5$ (7.96 dB)
- Sum frequency: 20.457 MHz

**Diode ring mixer** (`l39_diode_ring`): Four 1N4148 diodes in a ring, RF at 10 MHz, LO at 10.457 MHz with 0.7 V peak drive.
- With 0.5 V peak across a diode, $I_D \approx I_S e^{V_D/V_T} = 10^{-14} e^{0.5/0.02585} \approx 10^{-14}\cdot2.5\times10^8 \approx 2.5\,\mu$A (not 4.8 µA).
- RF current of 10 mV peak across 50 Ω is $10\text{mV}/50\Omega=200\,\mu$A peak (not 10 µA). With only ~2.5 µA of diode bias, the ring is not fully switched; the corrected netlist uses ideal baluns and a 0.7 V LO to demonstrate the switching action, giving an IF component of ≈4 mV from a 10 mV RF input.
- LO leakage at IF port due to imbalance; practical circuits use baluns for balance
- IF output present but LO/RF feedthrough significant without perfect balance

**Gilbert cell** (`l39_gilbert.cir`): R1 = R2 = 1 kΩ, RF = 5 mV peak at 10 MHz, LO = 0.25 V peak per side at 10.457 MHz, tail current 1 mA.
- Tail current of 1 mA splits between Q1/Q2 (0.5 mA each), so $g_m\approx I_C/V_T=0.5\text{m}/25.85\text{m}\approx19.3$ mS per device. With a 5 mV differential RF input, the differential current is approximately $g_m V_{RF}=19.3\text{m}\cdot5\text{m}=96.5\,\mu$A (if one mistakenly used 193 mS, $193\text{m}\cdot5\text{m}=965\,\mu$A, not 0.965 µA). This is much less than the 1 mA tail current — the RF pair is in its linear region, while the LO pair switches the tail current.
- For full current switching, increase RF amplitude or reduce tail current so that $g_m V_{RF}\approx I_{tail}/2$.

---

### 4. Circuit

**Diode models:**

```ngspice
.model DAB D(Is=1e-14 N=1)
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1 Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
```

**Ideal behavioral multiplier** (`l39_ideal_mixer.cir`):

```ngspice
* Lesson 39: Ideal behavioral mixer (multiplier)
VRF rf_in 0 SIN(0 10m 10meg)
VLO lo_in 0 SIN(0 0.5 10.457meg)
B1 out 0 V = 10 * v(rf_in) * v(lo_in)
RL out 0 10k
.control
tran 1n 200u
setplot tran1
wrdata l39_ideal_tran.txt v(out) v(rf_in) v(lo_in)
.endc
.end
```

![Schematic — Lesson 39: Ideal behavioral mixer (multiplier)](../figures/lesson39-ideal-behavioral-mixer-multiplier.png)

![Plot — Ideal behavioral mixer (multiplier)](../graphs/l39_ideal_tran.png)

**Diode ring mixer** (`l39_diode_ring.cir`):

```ngspice
* Lesson 39: Diode ring mixer with ideal baluns
.model DAB D(Is=1e-14 N=1)
VRF rf_in 0 SIN(0 10m 10meg)
VLO lo_in 0 SIN(0 0.7 10.457meg)
* LO balun: differential drive n2 - n4 = 2*lo_in, center tap ground
Elo1 n2 0 lo_in 0 1
Elo2 n4 0 lo_in 0 -1
* RF balun: differential drive n1 - n3 = 2*rf_in, center tap ct_rf = IF output
Erf1 n1 ct_rf rf_in 0 1
Erf2 n3 ct_rf rf_in 0 -1
D1 n1 n2 DAB
D2 n2 n3 DAB
D3 n3 n4 DAB
D4 n4 n1 DAB
RL ct_rf 0 1k
.control
tran 10n 1m
setplot tran1
wrdata l39_ring_tran.txt v(ct_rf) v(rf_in) v(lo_in)
.endc
.end
```

![Schematic — Lesson 39: Diode ring mixer](../figures/lesson39-diode-ring-mixer.png)

![Plot — Diode ring mixer with ideal baluns](../graphs/l39_ring_tran.png)

**Gilbert cell** (`l39_gilbert.cir`):

```ngspice
* Lesson 39: Gilbert cell mixer
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1 Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
VCC vcc 0 DC 5
VRF1 rf_p 0 SIN(1.5 2.5m 10meg)
VRF2 rf_n 0 SIN(1.5 2.5m 10meg 0 0 180)
VLO1 lo_p 0 SIN(3.0 0.25 10.457meg)
VLO2 lo_n 0 SIN(3.0 0.25 10.457meg 0 0 180)
ITAIL tail 0 DC 1m
Q1 c1 rf_p tail QN3904
Q2 c2 rf_n tail QN3904
Q3 out_p lo_p c1 QN3904
Q4 out_n lo_n c1 QN3904
Q5 out_n lo_p c2 QN3904
Q6 out_p lo_n c2 QN3904
RL1 vcc out_p 1k
RL2 vcc out_n 1k
BIF if_out 0 V = v(out_p)-v(out_n)
RIF if_out 0 1Meg
.control
op
print v(c1) v(c2) v(out_p) v(out_n) v(tail) v(rf_p) v(lo_p)
tran 10n 1m
setplot tran1
wrdata l39_gilbert_tran.txt v(if_out) v(rf_p) v(rf_n) v(lo_p)
.endc
.end
```

![Schematic — Lesson 39: Gilbert cell mixer](../figures/lesson39-gilbert-cell-mixer.png)

![Plot — Gilbert cell mixer](../graphs/l39_gilbert_tran.png)

---

### 5. Analysis commands

```bash
ngspice -b l39_ideal_mixer.cir > l39_ideal.log 2>&1
ngspice -b l39_diode_ring.cir > l39_ring.log 2>&1
ngspice -b l39_gilbert.cir > l39_gilbert.log 2>&1
```

Export `v(out)` or `v(if_out)` and compute the FFT. Identify peaks at $f_{RF}$, $f_{LO}$, $f_{LO}-f_{RF}$ (IF), and $f_{LO}+f_{RF}$. Conversion gain = $V_{IF,pk} / V_{RF,pk}$.

---

### 6. Comparison table

| Quantity | Hand | Reference sim | Your sim |
|---|---|---|---|
| Ideal mixer IF frequency | $10.457 - 10 = 457$ kHz | 457 kHz | |
| Ideal mixer IF amplitude | 25 mV peak | ~25 mV | |
| Ideal mixer conversion gain | 2.5 (7.96 dB) | 2.5 | |
| Diode ring IF output | LO/RF suppressed | ≈4 mV IF from 10 mV RF (ideal baluns) | |
| Gilbert cell conversion gain | ~2–4 (6–12 dB) | IF ≈59 mV peak at 457 kHz | |
| Diode ring LO leakage | Should be < IF amplitude | reduced by ideal balanced drive | |
| Gilbert cell LO/RF isolation | Better than diode ring | balanced output, LO/RF feedthrough reduced | |

**What the table says.** The ideal multiplier produces clean sum and difference frequencies with predictable conversion gain. Real mixers (diode ring, Gilbert cell) have LO/RF leakage and lower conversion gain due to non-idealities. Balance is critical for good LO/RF rejection.

---

### 7. Numericals

**Problem 1.** An ideal mixer has RF at 100 MHz and LO at 110.7 MHz. What are the IF and sum frequencies? What IF filter center frequency and bandwidth would you choose? *Check:* IF = 10.7 MHz, sum = 210.7 MHz. IF filter centered at 10.7 MHz with bandwidth appropriate for the signal (e.g., 200 kHz for FM).

**Problem 2.** A diode ring mixer has LO drive of 1 V peak and RF of 10 mV peak. If the conversion gain is 0.7 (−3 dB), what is the IF output amplitude? *Check:* $V_{IF} = 0.7 \cdot 10\text{m} = 7$ mV peak.

**Problem 3.** A superheterodyne receiver has RF at 100 MHz and IF at 10.7 MHz. What are the possible LO frequencies? What is the image frequency for each? *Check:* LO = 110.7 MHz or 89.3 MHz. Image = 121.4 MHz (high-side LO) or 78.6 MHz (low-side LO).

**Problem 4.** A Gilbert cell mixer has $K = 20$ (V/V²), LO drive of 0.4 V peak. What is the conversion gain? *Check:* $G_c = \frac{20 \cdot 0.4}{2} = 4$ (12 dB).

**Problem 5.** A diode ring mixer has LO drive of 1 V pk-pk and RF input of 10 mV pk. If each diode has $I_S = 10^{-14}$ A and $n = 1$, estimate the commutating current $I_{LO}$ through each diode during switching and whether the diodes are fully switched. *Check:* With $V_{LO} = 0.5$ V peak across a diode, $I_D \approx I_S e^{V_{LO}/V_T}=10^{-14}e^{0.5/0.02585}\approx2.5\,\mu$A. The RF current is $10\text{mV}/50\Omega=200\,\mu$A, so $I_{LO}\ll I_{RF}$ — this simplified calculation says the diodes are not fully switched at 0.5 V peak; increase LO drive or use a lower-drop/biased ring.

**Problem 6.** A Gilbert cell mixer has tail current $I_{tail} = 1$ mA and RF input of 5 mV peak. What is the peak differential output current? *Check:* $g_m = I_C/V_T = 0.5\text{m}/25.85\text{m} = 19.3$ mS per transistor. Differential output current = $g_m V_{RF} = 19.3\text{m} \cdot 5\text{m} = 96.5\,\mu$A peak. Since $I_{tail}/2 = 500\,\mu$A, the RF pair stays in its linear region while the LO pair switches.

> **Trap to avoid:** A single-ended mixer has poor LO-to-RF and LO-to-IF isolation. The LO can leak through to the RF port (antenna) or IF port, causing interference. Use double-balanced mixers (diode ring or Gilbert cell) for good port isolation.

> **Trap to avoid:** The image frequency can interfere with the desired signal. Always use a preselector (RF bandpass filter) before the mixer to reject the image.

> **Trap to avoid:** Mixer conversion gain depends on LO drive level. Too little LO drive → poor switching, low gain. Too much → distortion, compression. Use the LO level specified in the mixer datasheet.

> **Trap to avoid:** A Gilbert cell requires sufficient tail current. If $I_{tail} < I_{RF,peak}$, the transistors never fully turn off and conversion gain drops below ideal. Use $I_{tail} \ge 2 I_{RF,peak}$ for clean switching.

> **Trap to avoid:** In a diode ring mixer, the LO amplitude must be large compared to the RF amplitude for clean switching. If LO drive is too low, the diodes don't fully switch and conversion gain drops.

### Errata for Lesson 39

- **The single-transistor mixer has poor LO-to-IF isolation.** The LO fundamental appears at the output with much larger amplitude than the IF. Use a double-balanced mixer (diode ring or Gilbert cell) for applications requiring good LO suppression.

- **The diode ring mixer requires proper baluns for balance.** Without center-tapped transformers on both RF and LO ports, LO and RF leak to the IF port. The netlist shown is a simplified version; a real implementation needs balanced transformers.

- **The Gilbert cell requires sufficient tail current.** If $I_{tail} < I_{RF,peak}$, the transistors never fully turn off and conversion gain drops below ideal. Use $I_{tail} \ge 2 I_{RF,peak}$ for clean switching.

---
# Lesson 40 — LNA: Low Noise Amplifier

**Razavi *RF Microelectronics* §5–§6.** A Low Noise Amplifier (LNA) is the first active stage in a receiver. Its job is to amplify weak signals from the antenna while adding minimal noise. The LNA sets the receiver's noise figure and determines the weakest signal that can be detected. This lesson designs, simulates, and analyzes a common-emitter LNA with source degeneration for input matching.

Key specifications:
- **Gain:** Typically 10–30 dB, enough to overcome mixer and downstream noise
- **Noise figure (NF):** Typically 1–3 dB, determines receiver sensitivity
- **Input/output matching:** 50 Ω to match the antenna and downstream stages
- **Linearity (IIP3):** Must handle strong interferers without distortion
- **Stability:** Must not oscillate at any frequency

---

### 1. Concept

**Common-emitter LNA:** The transistor provides voltage gain. The input is matched to 50 Ω using input matching networks (or source degeneration for input matching and stability). The output is matched to the next stage (usually mixer, also 50 Ω).

**Source degeneration:** A resistor or inductor in the emitter provides:
- Input impedance matching to 50 Ω without lossy resistive matching
- Improved linearity (reduces nonlinearity at the emitter)
- Stability against oscillation (adds degeneration)
- Reduced gain (trade-off for stability and matching)

**Noise sources in an LNA:**
- Thermal noise from resistors: $4kTR$ (white noise)
- Shot noise from transistor: $2qI_C$ (shot noise from base and collector current)
- Flicker noise: significant at low frequencies, negligible at RF
- Base current shot noise: $2qI_B$
- Collector shot noise: $2qI_C$

**Noise figure:** For a common-emitter LNA with source degeneration resistor $R_E$:

$NF \approx 1 + 
rac{R_E + r_e}{R_S} + 
rac{\gamma}{g_m R_S}$

where $R_S = 50\,\Omega$ (source resistance), $r_e = V_T/I_C$ (emitter intrinsic resistance), $g_m = I_C/V_T$ (transconductance), and $\gamma \approx 1$–2 (excess noise factor).

The first term ($1$) is the ideal noiseless amplifier. The second term is the noise added by $R_E$ and $r_e$ referred to the source. The third term is the excess noise of the transistor itself.

**Trade-off:** Increasing $R_E$ improves input matching ($R_{in} \approx R_E + 1/g_m$) but increases noise figure. Increasing $I_C$ (increasing $g_m$) reduces $1/g_m$ and thus reduces the noise contribution from $r_e$, but increases power consumption.

---

### 2. Hand derivation

**Common-emitter gain without degeneration:**

$A_v = -g_m (R_C \parallel R_L)$

With $I_C = 5$ mA, $V_T = 25.85$ mV:

$g_m = I_C/V_T = 5\text{m}/25.85\text{m} = 193\,\text{mS}$

$R_C = 220\,\Omega$, $R_L = 10\,\text{k}\Omega$:

$A_v = -193\text{m} \cdot (220 \parallel 10\text{k}) = -193\text{m} \cdot 215.4 = -41.6$

$|A_v| = 41.6$ (32.4 dB)

This is too much gain for a single stage with a 220 Ω collector resistor. In practice, the gain is limited by $R_C$ and parasitic capacitances at high frequency.

**Common-emitter gain with source degeneration:**

$A_v = -
rac{R_C \parallel R_L}{R_E + 1/g_m}$

With $R_E = 200\,\Omega$ and $1/g_m = 5.18\,\Omega$:

$A_v = -
rac{215.4}{200 + 5.18} = -
rac{215.4}{205.18} = -1.05$

That's only 0.4 dB, which seems too low. The issue is that with $R_E = 200\,\Omega$ and $1/g_m = 5.18\,\Omega$, most of the gain is lost across $R_E$.

For an LNA, we typically use an **inductor** for source degeneration (provides AC degeneration but no DC drop), or we use a smaller $R_E$.

Let me recalculate with $R_E = 50\,\Omega$:

$A_v = -
rac{215.4}{50 + 5.18} = -
rac{215.4}{55.18} = -3.9$ (11.8 dB)

Or with inductive degeneration where $R_E \approx 0$ at RF:

$A_v = -g_m (R_C \parallel R_L) = -193\text{m} \cdot 215.4 = -41.6$ (32.4 dB)

But this doesn't provide input matching. For input matching with source degeneration:

$Z_{in} = R_E + 
rac{1}{g_m} + j\omega L_E$

For $Z_{in} = 50\,\Omega$:

$R_E + 
rac{1}{g_m} = 50\,\Omega$

With $1/g_m = 5.18\,\Omega$: $R_E = 44.8\,\Omega \approx 47\,\Omega$

Then:

$A_v = -
rac{R_C \parallel R_L}{R_E + 1/g_m} = -
rac{215.4}{47 + 5.18} = -
rac{215.4}{52.18} = -4.13$ (12.3 dB)

This is more realistic for an LNA with input matching.

**Noise figure:**

$NF \approx 1 + 
rac{R_E + r_e}{R_S} = 1 + 
rac{47 + 5.18}{50} = 1 + 1.04 = 2.04$ (3.1 dB)

This is reasonable for a discrete transistor LNA.

---

### 3. Worked numerical example

**Common-emitter LNA** (`l40_lna`): $R_C = 220\,\Omega$, $R_E = 200\,\Omega$ (bypassed by $C_E=100$ nF at RF), $I_C \approx 3.3$ mA from the supply-current printout.
- Measured gain at 1 MHz: **7.67 (17.7 dB)**; at 100 MHz: **8.47 (18.56 dB)**
- Measured gain at 200 MHz: **6.30 (16.0 dB)**
- Measured gain at 500 MHz: **3.01 (9.6 dB)**
- −3 dB bandwidth: **251 MHz** relative to the 1 MHz value, or **173.8 MHz** relative to the peak (≈9.8 at 11.5 MHz)
- DC bias: $V_{out} = 4.27$ V, $V_B = 1.26$ V, $V_E = 0.58$ V

**Designing for gain = 15 dB at 100 MHz:**

Target: $A_v = 10^{15/20} = 5.62$

$A_v = R_C / (R_E + 1/g_m)$

With $I_C = 5$ mA, $1/g_m = 5.18\,\Omega$, $R_E = 47\,\Omega$:

$R_C = 5.62 \cdot 52.18 = 293\,\Omega \approx 330\,\Omega$

Then $A_v = -330/52.18 = -6.33$ (16.0 dB)

Noise figure: the simple hand estimate $NF \approx 1 + (47 + 5.18)/50 = 2.04$ (3.1 dB) omits the collector shot-noise term $\gamma/(g_m R_S)$; including a typical $\gamma\approx1$ adds about 0.04 to F. The simulation uses noiseless device models, so treat ~3 dB as an estimate, not a simulated result.

---

### 4. Circuit

**Transistor model:**

```ngspice
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1 Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
```

**Common-emitter LNA** (`l40_lna.cir`):

```ngspice
* Lesson 40: LNA - common-emitter amplifier
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1 Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
VCC vcc 0 DC 5
VIN rf_in 0 AC 1m 0
RB1 vcc base 68k
RB2 base 0 47k
C1 rf_in base 100p
Q1 out base emitter QN3904
RC out vcc 220
RE emitter 0 200
CE emitter 0 100n
RL out 0 10k
.control
op
print v(out) v(base) v(emitter) v(vcc#branch)
ac dec 50 1meg 500meg
setplot ac1
wrdata l40_lna_ac.txt v(out) v(rf_in)
.endc
.end
```

![Schematic — Lesson 40: LNA - common-emitter amplifier](../figures/lesson40-lna-common-emitter-amplifier.png)

![Plot — LNA common-emitter amplifier](../graphs/l40_lna_ac.png)

**LNA with smaller feedback resistor** (`l40_lna_gain.cir`): Higher gain with $R_C = 1\,\text{k}\Omega$

```ngspice
* Lesson 40: LNA - higher gain
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1 Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
VCC vcc 0 DC 5
VIN rf_in 0 AC 1m 0
RB1 vcc base 68k
RB2 base 0 47k
C1 rf_in base 100p
Q1 out base emitter QN3904
RC out vcc 1k
RE emitter 0 200
CE emitter 0 100n
RL out 0 10k
.control
op
print v(out) v(base) v(emitter)
ac dec 50 1meg 500meg
setplot ac1
wrdata l40_lna_gain_ac.txt v(out) v(rf_in)
.endc
.end
```

![Schematic — Lesson 40: LNA - higher gain](../figures/lesson40-lna-higher-gain.png)

![Plot — LNA higher gain](../graphs/l40_lna_gain_ac.png)

---

### 5. Analysis commands

```bash
ngspice -b l40_lna.cir > l40_lna.log 2>&1
ngspice -b l40_lna_gain.cir > l40_lna_gain.log 2>&1
```

Measure gain from the AC sweep ($v(out)/v(rf\_in)$ at low frequency). Find the −3 dB bandwidth. Check DC operating point for proper bias ($V_{CE} > V_{CE(sat)}$).

---

### 6. Comparison table

| Quantity | Hand | Reference sim | Your sim |
|---|---|---|---|
| LNA gain at 100 MHz | ~4–8 (12–18 dB) | 8.47 (18.56 dB) | |
| LNA gain at 1 MHz | — | 7.67 (17.7 dB) | |
| LNA gain at 200 MHz | lower | 6.30 (16.0 dB) | |
| LNA gain at 500 MHz | lower | 3.01 (9.6 dB) | |
| −3 dB bandwidth | ~200–300 MHz | 251 MHz (rel. 1 MHz), 173.8 MHz (rel. peak) | |
| Noise figure | ~2–4 dB | ~3 dB (hand estimate; models noiseless) | |
| LNA gain with $R_C = 1\,\text{k}\Omega$ | higher | 12.82 (22.2 dB) at 100 MHz; peak 18.05 (25.1 dB) at 6 MHz | |

**What the table says.** The common-emitter LNA provides about 18.6 dB at 100 MHz; the 7.67 (17.7 dB) value is the 1 MHz gain. The emitter resistor is bypassed by $C_E=100$ nF, so it sets DC bias but does not degenerate the RF signal; at 100 MHz the transistor's internal $r_e$ and high-frequency parasitics set the gain. With $R_C=1$ kΩ the 100 MHz gain is 12.82 (22.2 dB) and the peak is 18.05 (25.1 dB) near 6 MHz. The noise figure is only a hand estimate because the ngspice BJT model is noiseless.

---

### 7. Numericals

**Problem 1.** Design an LNA for 100 MHz with gain ≥ 15 dB and input matched to 50 Ω. Choose $R_C$, $R_E$, bias current. *Check:* With $I_C = 5$ mA, $g_m = 193$ mS, $1/g_m = 5.18\,\Omega$. For $R_{in} = 50\,\Omega$: $R_E = 50 - 5.18 = 44.8\,\Omega \approx 47\,\Omega$. Gain: $A_v = -R_C/(R_E + 1/g_m) = -R_C/52.18$. For gain of 6 (15.6 dB): $R_C = 313\,\Omega$. Use 330 Ω.

**Problem 2.** Calculate the noise figure of an LNA with $R_E = 47\,\Omega$, $I_C = 5$ mA, $R_S = 50\,\Omega$. *Check:* $NF \approx 1 + (47 + 5.18)/50 = 2.04$ (3.1 dB). Adding source resistance noise: $NF_{total} \approx NF_{amp} + (R_S - 50)/50$ for mismatched source.

**Problem 3.** An LNA has gain 20 dB and NF 2 dB. It's followed by a mixer with gain −6 dB and NF 8 dB. What is the cascade noise figure? *Check:* Using Friis: $F_{total} = F_1 + (F_2 - 1)/G_1 = 10^{0.2} + (10^{0.8} - 1)/10^{2} = 1.58 + (6.31 - 1)/100 = 1.58 + 0.053 = 1.63$ (2.1 dB). The LNA's low NF dominates because its high gain suppresses the mixer's noise contribution.

**Problem 4.** An LNA has $I_C = 5$ mA, $R_E = 100\,\Omega$, $R_C = 1\,\text{k}\Omega$. What is the voltage gain at 100 MHz? What is the input impedance? *Check:* $g_m = 193$ mS, $1/g_m = 5.18\,\Omega$. $Z_{in} = R_E + 1/g_m = 100 + 5.18 = 105.18\,\Omega$. $A_v = -1\text{k}/105.18 = -9.51$ (19.6 dB). But $Z_{in} = 105\,\Omega$ is not 50 Ω — need better matching.

**Problem 5.** An LNA has $R_C = 220\,\Omega$, $R_E = 100\,\Omega$, $I_C = 5$ mA. What is the voltage gain? *Check:* $g_m = 193$ mS, $1/g_m = 5.18\,\Omega$. $Z_{in} = 100 + 5.18 = 105.18\,\Omega$. $A_v = -220/105.18 = -2.09$ (6.4 dB).

> **Trap to avoid:** An LNA needs input matching to 50 Ω, but resistive matching (series or shunt resistor) adds noise. Use reactive matching (source degeneration, LC networks) instead.

> **Trap to avoid:** High gain in an LNA can cause oscillation due to transistor feedback capacitance ($C_\mu$). Use neutralization or source degeneration to ensure stability.

> **Trap to avoid:** The LNA must handle strong signals without compression. Check IIP3 and ensure the 1 dB compression point is above the expected strong-signal level.

> **Trap to avoid:** Source degeneration improves input matching and linearity but reduces gain. There's always a trade-off between gain, noise figure, and input match.

### Errata for Lesson 40

- **The discrete-transistor LNA has limited gain (10–18 dB) compared to MMIC LNAs (20–30 dB).** This is due to lower $g_m$ and higher parasitic capacitances in discrete transistors.

- **Source degeneration resistors add noise.** For lowest NF, use inductive degeneration (inductor in emitter) which provides AC degeneration without DC voltage drop.

- **Input matching and gain are trade-offs.** Increasing $R_E$ improves input match but reduces gain. You cannot simultaneously maximize gain, minimize noise figure, and perfectly match 50 Ω input with a single transistor.

---

# Lesson 41 — AM: Amplitude Modulation

**Razavi *RF Microelectronics* §4–§5.** Amplitude Modulation (AM) varies the amplitude of a carrier in proportion to a modulating signal. It's the simplest analog modulation scheme and was used in the first radio broadcasts.

An AM signal is:

$s_{AM}(t) = A_c [1 + m \cos(\omega_m t)] \cos(\omega_c t)$

where $m$ is the modulation index ($0 \le m \le 1$ for no overmodulation).

Expanding:

$s_{AM}(t) = A_c \cos(\omega_c t) + 
rac{m A_c}{2} \cos((\omega_c + \omega_m) t) + 
rac{m A_c}{2} \cos((\omega_c - \omega_m) t)$

The AM signal has:
- **Carrier** at $\omega_c$ with amplitude $A_c$
- **Upper sideband (USB)** at $\omega_c + \omega_m$ with amplitude $mA_c/2$
- **Lower sideband (LSB)** at $\omega_c - \omega_m$ with amplitude $mA_c/2$

Total power: $P_{total} = P_c (1 + m^2/2)$. For $m = 1$ (100% modulation), sideband power is 50% of carrier power; for $m = 0.5$ (50% modulation), sideband power is 12.5% of carrier power. Most of the transmitted power is in the carrier, which carries no information — this is why AM is power-inefficient.

---

### 1. Concept

**AM modulator:** Multiplies the carrier by $(1 + m \cos(\omega_m t))$. Can be implemented with a multiplier IC, a diode ring, or a transistor biased nonlinearly. The key requirement is that the modulator must be linear — the output amplitude must be exactly proportional to the input message signal.

**AM demodulator (envelope detector):** A diode followed by an RC low-pass filter. The diode rectifies the AM signal, and the RC filter smooths out the carrier ripple, leaving the envelope (modulating signal). This is the simplest and cheapest demodulator, which is why AM radio was so successful historically.

**Envelope detector requirements:**
- RC time constant: $1/f_c \ll RC \ll 1/f_m$ (fast enough to follow modulation, slow enough to filter carrier ripple)
- Diode forward voltage drop creates distortion for small signals
- Overmodulation ($m > 1$) causes envelope distortion (phase reversal)
- Diode capacitance at high frequencies can affect the detected waveform

**Why AM?** Simple demodulation (simple diode + RC), simple transmitter (just vary transmitter amplitude with audio), works well over long distances. Disadvantages: power-inefficient (carrier carries no info), bandwidth-inefficient (2× message bandwidth), susceptible to noise and interference.

---

### 2. Hand derivation

**AM modulation index:**

$m = 
rac{A_m}{A_c}$ where $A_m$ is modulating amplitude and $A_c$ is carrier amplitude.

For no distortion: $m \le 1$. If $m > 1$, the envelope crosses zero and the detector output becomes distorted (phase reversal).

**Sideband power fraction:**

$
rac{P_{sidebands}}{P_{carrier}} = 
rac{m^2}{2}$

For $m = 0.5$: sideband power is 12.5% of carrier.
For $m = 1.0$: sideband power is 50% of carrier.
For $m = 0.1$: sideband power is 0.5% of carrier.

Most transmitted power is wasted in the carrier — this is why AM is being replaced by more efficient schemes (SSB, FM, digital).

**Envelope detector RC time constant:**

- Upper limit: $RC \ll 1/f_m$ (fast enough to follow modulation)
- Lower limit: $RC \gg 1/f_c$ (slow enough to filter carrier ripple)

For $f_c = 1$ MHz, $f_m = 1$ kHz:

$1\,\mu\text{s} \ll RC \ll 1\,\text{ms}$

Typical choice: $RC \approx 10\,\mu\text{s}$ to $100\,\mu\text{s}$.

If RC is too large: diagonal clipping (can't follow fast down-slopes).
If RC is too small: carrier ripple on output.

---

### 3. Worked numerical example

**AM modulator** (`l41_am_mod`): Carrier 1 MHz, 1 V peak; Modulating 1 kHz, 0.5 V peak.
- Modulation index: $m = 0.5/1 = 0.5$ (50% modulation)
- USB frequency: $1000 + 1 = 1001$ kHz
- LSB frequency: $1000 - 1 = 999$ kHz
- Sideband amplitude: $mA_c/2 = 0.5 \cdot 1/2 = 0.25$ V peak each
- Carrier amplitude: 1 V peak
- AM output swings: −1.48 V to +1.48 V (measured)

**Envelope detector:** Diode + RC ($R = 10\,\text{k}\Omega$, $C = 10\,\text{nF}$, $RC = 100\,\mu\text{s}$).
- $1/f_c = 1\,\mu\text{s} \ll 100\,\mu\text{s} \ll 1/f_m = 1\,\text{ms}$ — comfortably in the usual design window
- Detector output follows the envelope: 0 to 0.827 V, with a 1 kHz fundamental of 0.409 V and about 0.039 V of 2 kHz ripple
- Diode forward drop (~0.7 V) causes distortion for small signals

**AM modulator using transistor nonlinearity** (`l41_am_transistor`): Biases Q1 as a common-emitter stage with the carrier (5 mV, 1 MHz) and modulating signal (10 mV, 1 kHz) resistively summed (`RS1`, `RS2` = 1 kΩ) into the base so the two sources do not short each other out at RF. The exponential base-emitter characteristic generates sum and difference sidebands; the simulated output is 4.22–4.38 V with a 19.9 mV carrier component at 1 MHz and ≈2.29 mV sidebands at 999/1001 kHz (`m ≈ 22.9%`). Because there is no output bandpass/LC tank, the 1 kHz baseband (`58.0 mV`) also passes through to `out` — add a tuned LC load at 1 MHz to isolate the clean AM envelope.

---

### 4. Circuit

**Diode model:**

```ngspice
.model DAB D(Is=1e-14 N=1)
```

**AM modulator (behavioral)** (`l41_am_mod.cir`):

```ngspice
* Lesson 41: AM modulation and demodulation
VCAR carrier 0 SIN(0 1 1meg)
VMOD mod_in 0 SIN(0 0.5 1k)
B1 am_out 0 V = v(carrier) * (1 + v(mod_in))
RL am_out 0 10k
D1 am_out det_out DAB
C1 det_out 0 10n
RL2 det_out 0 10k
.model DAB D(Is=1e-14 N=1)
.control
tran 100n 20m
setplot tran1
wrdata l41_am_tran.txt v(am_out) v(mod_in) v(det_out) v(carrier)
.endc
.end
```

![Schematic — Lesson 41: AM modulation and demodulation](../figures/lesson41-am-modulation-and-demodulation.png)

![Plot — AM modulation and demodulation](../graphs/l41_am_tran.png)

**AM modulator using transistor nonlinearity** (`l41_am_transistor.cir`):

```ngspice
* Lesson 41: AM modulator using transistor nonlinearity
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1 Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
VCC vcc 0 DC 5
VCAR carrier 0 SIN(0 5m 1meg)
VMOD mod_in 0 SIN(0 10m 1k)
RB1 vcc base 100k
RB2 base 0 15k
C1 carrier c1_n 100n
RS1 c1_n base 1k
C2 mod_in c2_n 1u
RS2 c2_n base 1k
Q1 out base 0 QN3904
RC out vcc 1k
RL out 0 10k
.control
op
print v(base) v(out)
tran 100n 5m
setplot tran1
wrdata l41_am_tx_tran.txt v(out) v(mod_in) v(carrier)
.endc
.end
```

![Schematic — Lesson 41: AM modulator using transistor nonlinearity](../figures/lesson41-am-modulator-using-transistor-nonlinearity.png)

![Plot — AM modulator using transistor nonlinearity](../graphs/l41_am_tx_tran.png)

**AM demodulator (envelope detector)** — already included in l41_am_mod.cir:

```ngspice
D1 am_out det_out DAB
C1 det_out 0 10n
RL2 det_out 0 10k
```

---

### 5. Analysis commands

```bash
ngspice -b l41_am_mod.cir > l41_am.log 2>&1
ngspice -b l41_am_transistor.cir > l41_am_tx.log 2>&1
```

Export `v(am_out)` and `v(det_out)`. Compute FFT of `v(am_out)` to identify carrier and sidebands. Compare `v(det_out)` with `v(mod_in)` to verify envelope detection. Check for diode forward voltage drop distortion on small signals.

---

### 6. Comparison table

| Quantity | Hand | Reference sim | Your sim |
|---|---|---|---|
| AM modulation index | 0.5 (50%) | 0.5 | |
| Carrier amplitude | 1 V peak | ~1 V | |
| Sideband amplitude (each) | 0.25 V peak | ~0.25 V | |
| USB frequency | 1001 kHz | ~1001 kHz | |
| LSB frequency | 999 kHz | ~999 kHz | |
| Envelope detector output | follows mod_in | ~0.6–0.8 V DC + modulation | |
| Envelope detector ripple | small ripple at 1 MHz | visible ripple | |

**What the table says.** The behavioral AM modulator produces a 1 V carrier and 0.25 V sidebands at 999/1001 kHz. The diode envelope detector recovers the 1 kHz modulation (0.409 V fundamental, 0.039 V 2 kHz ripple) on a DC level set by the diode drop; the transistor modulator produces much smaller sidebands because it is operated in a weakly nonlinear regime.

---

### 7. Numericals

**Problem 1.** An AM transmitter has carrier 1 MHz, 10 V peak, and modulation index 0.7. What are the sideband frequencies and amplitudes? What is the total power relative to carrier power? *Check:* USB = 1.007 MHz, LSB = 0.993 MHz, sideband amplitude = $0.7 \cdot 10/2 = 3.5$ V each. Total power = $P_c(1 + 0.7^2/2) = P_c(1.245)$, sideband power is 24.5% of carrier.

**Problem 2.** An envelope detector has $RC = 100\,\mu\text{s}$, carrier = 1 MHz, modulation = 5 kHz. Is the time constant appropriate? *Check:* $1/f_c = 1\,\mu\text{s} \ll 100\,\mu\text{s} \ll 1/f_m = 200\,\mu\text{s}$. Yes, appropriate.

**Problem 3.** An AM signal has $m = 1.2$ (overmodulated). What happens to the envelope detector output? *Check:* The envelope crosses zero, causing phase reversal (distortion). The detector output follows $|1 + 1.2\cos(\omega_m t)|$, which has a different waveform than the original modulating signal.

**Problem 4.** Design an AM modulator for carrier 5 MHz, modulation 2 kHz, modulation index 0.8. Choose carrier and modulating amplitudes. *Check:* $A_c = 1$ V, $A_m = 0.8$ V. $m = 0.8/1 = 0.8$. USB = 5.002 MHz, LSB = 4.998 MHz.

**Problem 5.** An AM signal has carrier 1 MHz, 5 V peak, modulation index 0.3. What are the sideband frequencies and amplitudes? *Check:* USB = 1.001 MHz, LSB = 0.999 MHz, sideband amplitude = $0.3 \cdot 5/2 = 0.75$ V each. Sideband power ratio = $0.3^2/2 = 0.045$ (4.5% of carrier power).

> **Trap to avoid:** Overmodulation ($m > 1$) causes the envelope to cross zero, creating phase reversal and distortion in the detector output. Keep $m \le 1$.

> **Trap to avoid:** Envelope detector RC time constant too long causes diagonal clipping (can't follow fast envelope changes); too short causes carrier ripple in output.

> **Trap to avoid:** The diode forward voltage drop (~0.7 V) creates distortion for small input signals. Use larger carrier amplitude or a diode with lower forward drop (Schottky).

> **Trap to avoid:** AM is power-inefficient — most power is in the carrier which carries no information. For $m = 0.5$, only 11% of total power is in sidebands.

### Errata for Lesson 41

- **The behavioral multiplier modulator produces clean AM but requires a DC-coupled multiplier.** A real diode-ring or transistor modulator needs careful biasing.

- **The envelope detector output has DC offset equal to the diode drop plus carrier-dependent terms.** Use AC coupling or a DC blocking capacitor after the detector if needed.

---

# Lesson 42 — Superheterodyne Receiver

**Razavi *RF Microelectronics* §3–§4.** The superheterodyne ("superhet") receiver is the most common radio architecture. It converts the incoming RF signal to a fixed Intermediate Frequency (IF) for filtering and amplification, then demodulates.

Key advantage: All signal processing (except the first mixer) happens at a fixed IF, allowing optimized, stable filters and amplifiers regardless of the received frequency.

**Superhet block diagram:**

```
Antenna → BPF → LNA → Mixer → IF Filter → IF Amp → Detector → Audio
                              ↑
                           Local Oscillator
```

**Superhet equations:**

$f_{IF} = |f_{LO} - f_{RF}|$

$f_{image} = f_{RF} + 2f_{IF}$ (high-side LO) or $f_{RF} - 2f_{IF}$ (low-side LO)

---

### 1. Concept

**Why superhet?** Direct-conversion receivers (mix RF directly to baseband) suffer from DC offset, 1/f noise, and LO leakage to the antenna. The superhet moves the signal to a fixed IF where:
- Filters can be optimized for one frequency
- Gain can be distributed across multiple IF stages
- Image rejection can be designed into the preselector

**Image rejection:** The mixer responds to both $f_{RF} = f_{LO} - f_{IF}$ and $f_{RF} = f_{LO} + f_{IF}$. The latter is the image. A preselector (tuned RF filter) must reject the image before the mixer.

**AGC (Automatic Gain Control):** The receiver adjusts gain based on signal strength to handle signals from weak (−100 dBm) to strong (−20 dBm) without overload.

---

### 2. Hand derivation

**Image frequency calculation:**

For high-side LO injection: $f_{LO} = f_{RF} + f_{IF}$

The mixer also responds to $f_{image} = f_{LO} + f_{IF} = f_{RF} + 2f_{IF}$

For low-side LO injection: $f_{LO} = f_{RF} - f_{IF}$

Image: $f_{image} = f_{LO} - f_{IF} = f_{RF} - 2f_{IF}$

**Example:** $f_{RF} = 100$ MHz, $f_{IF} = 10.7$ MHz, high-side LO:
- $f_{LO} = 110.7$ MHz
- $f_{image} = 100 + 2 \cdot 10.7 = 121.4$ MHz

The preselector must reject 121.4 MHz while passing 100 MHz.

**IF amplifier gain:** Multiple IF stages provide most of the receiver gain. Each stage typically provides 20–40 dB.

**Overall receiver gain:**

$G_{total} = G_{LNA} + G_{mixer} + G_{IF1} + G_{IF2} + \dots$ (in dB)

**Overall noise figure:**

Using Friis' formula, the LNA's noise figure dominates because its gain suppresses later stages' noise:

$F_{total} = F_{LNA} + \frac{F_{mixer} - 1}{G_{LNA}} + \frac{F_{IF} - 1}{G_{LNA} G_{mixer}} + \dots$

---

### 3. Worked numerical example

**Superheterodyne receiver design:**
- RF input: 100 MHz
- IF: 10.7 MHz (standard IF)
- LO: 110.7 MHz (high-side injection)
- Image: 121.4 MHz

**Stage gains:**
- LNA: 17.7 dB (from Lesson 40)
- Mixer: −6 dB (conversion loss)
- IF amp 1: 20 dB
- IF amp 2: 20 dB
- Total gain: $17.7 - 6 + 20 + 20 = 51.7$ dB

**Noise figure (Friis):**
- LNA: NF = 3 dB, gain = 17.7 dB (linear: 58.9)
- Mixer: NF = 8 dB, gain = −6 dB (linear: 0.25)
- IF amp: NF = 6 dB, gain = 20 dB (linear: 100)

$F_{total} = 10^{0.3} + \frac{10^{0.8} - 1}{58.9} + \frac{10^{0.6} - 1}{58.9 \cdot 0.25}$
$F_{total} = 1.995 + \frac{6.31 - 1}{58.9} + \frac{3.98 - 1}{14.7}$
$F_{total} = 1.995 + 0.090 + 0.203 = 2.288$ (3.6 dB)

This is a hand block-level estimate assuming the stated stage gains/NFs; the ngspice netlist uses ideal noiseless behavioral blocks, so it verifies frequency conversion and detection, not noise figure. The mixer conversion loss makes the IF-stage contribution non-negligible (0.203), so the earlier statement that later stages contribute “little” should be qualified.

---

### 4. Circuit

**Superheterodyne receiver** (`l42_superhet.cir`):

```ngspice
* Lesson 42: Superheterodyne receiver - complete chain
.model DAB D(Is=1e-14 N=1)
VCC vcc 0 DC 5
* AM RF input: 100 MHz carrier, 1 kHz modulation, m=0.5, 5 mV peak
B_RF rf_in 0 V = 5m*(1+0.5*sin(2*pi*1k*time))*sin(2*pi*100meg*time)
* LO 110.7 MHz, 0.5 V peak
VLO lo_in 0 SIN(0 0.5 110.7meg)
* LNA gain 17.7 dB (7.7 V/V)
B_LNA lna_out 0 V = 7.7*v(rf_in)
* Behavioral mixer: conversion gain 0.5 (-6 dB) with 0.5 V LO
B_MIX if_mix 0 V = 1*v(lna_out)*v(lo_in)
* IF bandpass filter tuned to 10.7 MHz (series LC, 1 k load)
Lif if_mix if_l 10u
Cif if_l if_filt 22.13p
Rif if_filt 0 1k
* Two IF amplifier stages, 20 dB each
B_IF1 if1 0 V = 10*v(if_filt)
B_IF2 if2 0 V = 10*v(if1)
* Envelope detector
D1 if2 det_out DAB
Cdet det_out 0 10n
Rdet det_out 0 10k
.control
tran 10n 2m
setplot tran1
wrdata l42_superhet_tran.txt v(if_filt) v(if2) v(det_out) v(rf_in)
.endc
.end
```

![Schematic — Lesson 42: Superheterodyne receiver - complete chain](../figures/lesson42-superheterodyne-receiver-complete-chain.png)

![Plot — Superheterodyne receiver, complete chain](../graphs/l42_superhet_tran.png)

---

### 5. Analysis commands

```bash
ngspice -b l42_superhet.cir > l42_superhet.log 2>&1
```

Export `v(if_out)` and `v(det_out)`. Compute FFT of `v(if_out)` to verify IF at 10.7 MHz. Compare `v(det_out)` with the original modulating signal (if AM modulated RF was used).

---

### 6. Comparison table

| Quantity | Hand | Reference sim | Your sim |
|---|---|---|---|
| IF frequency | $110.7 - 100 = 10.7$ MHz | 10.7 MHz | |
| Image frequency | $100 + 2 \cdot 10.7 = 121.4$ MHz | — | |
| Total receiver gain | 51.7 dB block budget | ≈55 dB including resonant LC filter (RF 5 mV to IF2 2.78 V) | |
| Receiver noise figure | ~3.6 dB (hand Friis) | not modeled (ideal blocks) | |
| IF amp gain | 20 dB per stage | 20 dB per stage (10× each) | |
| IF filter output / detector | 10.7 MHz, envelope recovered | IF 27.9 mV peak, IF2 2.78 V, detector 0–2.09 V, 1 kHz component 0.895 V | |

**What the table says.** The superhet converts the 100 MHz RF to a fixed 10.7 MHz IF, filters it with the LC network, amplifies it by two 20 dB stages, and recovers the 1 kHz envelope. The ideal behavioral chain gives IF ≈27.9 mV peak and detector output 0–2.09 V with a 0.895 V 1 kHz component; the 51.7 dB block budget and 3.6 dB NF are hand estimates, not simulated noise results.

---

### 7. Numericals

**Problem 1.** A superhet receiver has RF at 98.1 MHz (FM broadcast) and IF at 10.7 MHz. What LO frequency is needed (high-side injection)? What is the image frequency? *Check:* LO = 108.8 MHz. Image = 119.5 MHz.

**Problem 2.** A receiver has LNA (gain 20 dB, NF 3 dB), mixer (gain −7 dB, NF 7 dB), and two IF amps (gain 20 dB each, NF 6 dB each). Calculate total noise figure. *Check:* $F_{LNA}=1.995$, $F_{mix}=5.012$, $G_{LNA}=100$, $G_{mix}=0.1995$, $F_{IF}=3.981$. $F_{total}=1.995+(5.012-1)/100+(3.981-1)/(100\cdot0.1995)+(3.981-1)/(100\cdot0.1995\cdot100)=1.995+0.040+0.149+0.0015=2.186$, so NF = 10 log10(2.186) ≈ **3.40 dB** (not 3.2 dB).

**Problem 3.** A superhet has RF at 500 kHz (AM broadcast) and IF at 455 kHz. What LO frequencies are possible? What are the image frequencies? *Check:* High-side LO: 955 kHz, image = 1.41 MHz. Low-side LO: 45 kHz, image = −410 kHz (not physical for this case, so low-side LO not practical here).

**Problem 4.** An AM broadcast receiver uses IF = 455 kHz. A station at 1000 kHz is received. What image frequency could interfere? *Check:* Image = $1000 + 2 \cdot 455 = 1910$ kHz (1.91 MHz). A station at 1910 kHz with high-side LO (1455 kHz) would also produce 455 kHz IF.

> **Trap to avoid:** The image frequency can be a strong interfering signal. Always use a preselector (tuned RF filter) before the mixer to reject it.

> **Trap to avoid:** LO leakage to the antenna can cause the receiver to transmit, interfering with nearby receivers. Use balanced mixers and good shielding.

> **Trap to avoid:** Multiple IF stages can oscillate due to feedback through power supply or ground. Use decoupling capacitors and proper grounding.

### Errata for Lesson 42

- **The behavioral mixer in the superhet netlist does not provide LO-to-IF isolation.** A real diode ring or Gilbert cell mixer would have better port isolation.
- **The IF filter in the netlist is a simple series-LC resonant network, not a real crystal/ceramic/SAW filter.** A real superhet uses a high-Q IF filter for sharp selectivity.

---

# Reference values: what was simulated

All reference values in this batch come from ngspice 36 with the lesson model cards above, at 27 °C. The netlists are written to be run as-is. Small differences (a few percent) from your run are normal; a factor of two, a wrong bias region, or a sign flip is not.

The main checks:

| Lesson | Check | Reference |
|---|---|---|
| 39 | Mixer IF frequency (RF=10 MHz, LO=10.457 MHz) | 457 kHz |
| 39 | Ideal mixer conversion gain | 2.5 (7.96 dB) |
| 39 | Diode ring mixer IF output | ≈4 mV peak at 457 kHz (ideal baluns) |
| 39 | Gilbert cell IF output | ≈59 mV peak at 457 kHz |
| 40 | LNA gain at 100 MHz | 8.47 (18.56 dB) |
| 40 | LNA gain at 1 MHz | 7.67 (17.7 dB) |
| 40 | LNA gain at 200 MHz | 6.30 (16.0 dB) |
| 40 | LNA gain at 500 MHz | 3.01 (9.6 dB) |
| 40 | LNA −3 dB bandwidth | 251 MHz (rel. 1 MHz); 173.8 MHz (rel. peak) |
| 40 | LNA gain, $R_C=1$ kΩ | 12.82 (22.2 dB) at 100 MHz; peak 18.05 (25.1 dB) |
| 41 | AM modulation index | 0.5 (50%) |
| 41 | AM sideband frequencies | 999 kHz, 1001 kHz |
| 41 | AM sideband amplitude | 0.25 V peak (for 1 V carrier, m=0.5) |
| 41 | Envelope detector output | 0–0.827 V; 1 kHz component 0.409 V, 2 kHz ripple 0.039 V |
| 42 | Superhet IF frequency | 10.7 MHz |
| 42 | Superhet image frequency | 121.4 MHz (for RF=100 MHz, IF=10.7 MHz) |
| 42 | Superhet total gain | 51.7 dB block budget; ≈55 dB simulated including LC filter |
| 42 | Superhet noise figure | ~3.6 dB (hand Friis; ideal blocks do not model noise) |

---

## Errata and open questions for Lessons 39–42

The Lessons 26–38 errata and reference table appear before Lesson 39. This section covers Lessons 39–42 only.

### Open

- **Lesson 39 —** the diode-ring mixer uses ideal baluns; a real implementation needs transformers or a balun with good balance.
- **Lesson 41 —** the envelope detector output has a diode-drop DC offset and some 2 kHz ripple; AC-couple if a zero-centered audio signal is needed.
- **Lesson 42 —** the behavioral chain uses noiseless blocks and a simple series-LC IF filter; it verifies conversion/detection, not noise figure or real IF selectivity.

### Fixed in this batch

- **Lesson 39 —** repaired diode-ring and Gilbert-cell wiring/baluns; corrected diode and Gilbert arithmetic (2.5 µA diode current, 200 µA RF current, 96.5 µA Gilbert diff current); verified ideal IF = 457 kHz and gain 2.5.
- **Lesson 40 —** corrected 100 MHz gain (8.47/18.56 dB), bias current (≈3.3 mA), CE bypass explanation, Rc=1 kΩ variant (12.82/22.2 dB at 100 MHz), bandwidth reference, and noise-figure caveat.
- **Lesson 41 —** repaired transistor modulator wiring, corrected detector RC to 10 nF/10 kΩ, restored escaped math, and updated measured sideband/detector values.
- **Lesson 42 —** repaired the complete superhet chain (LC IF filter, two 20 dB IF stages, envelope detector), corrected gain/NF hand-estimate caveats, and fixed the Friis Problem 2 result to ≈3.40 dB.

---

## What comes next

Lessons 26–42 are now complete in this file. The complete analog electronics curriculum (transistor circuits, op-amps, applications, filters, comparators, PLLs, oscillators, mixers, LNAs, AM, and superhet receivers) has been covered. The next track would be conducted RF measurements (dummy loads, attenuators, shielded bench tests) or digital communications (modulation schemes, software-defined radio). No antenna or radiated testing is planned; the licensing and safety issues are not worth it for a self-study bench.



