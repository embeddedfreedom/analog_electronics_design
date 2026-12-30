# Analog Electronics Slow Burn — Lessons 18–25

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

**Status:** complete draft of the next batch. These lessons continue `LESSON1-17.md`. The model cards and reference values below were checked with **ngspice 36**. If you find a mismatch, record it in the errata section at the end before changing a netlist.

**Scope:** BJT emitter follower, BJT cascode, BJT frequency response and Miller effect, MOSFET cascode, BJT differential pair, MOSFET differential pair and active load, offset/mismatch/CMRR, and the first two-stage op-amp.

**Where this fits:** Lessons 18–20 finish the BJT track. Lesson 21 finishes the MOSFET track. Lessons 22–24 are the differential-amplifier block. Lesson 25 starts the op-amp track.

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

## Model cards used in Lessons 18–25

The hand calculations and the netlists must use the same model. These are **lesson models**, simplified from the vendor cards so the arithmetic is checkable. They are not the exact 2N3904 or BSS138 cards.

```ngspice
* BJT lesson model: beta = 100, V_A = 100 V, constant junction capacitances
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)

* NMOS lesson model: BSS138-like
.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)

* PMOS lesson model: BSS84-like
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
```

**Why these models?** The vendor 2N3904 card has `Bf` around 400 and a voltage-dependent `Cjc`; the vendor MOSFET cards have a wide spread. Those are the right models for a real design, but they make a first hand calculation disagree with simulation for reasons that are not the lesson. Here the lesson model is the contract: `Bf=100`, `Vaf=100`, `Cjc=4p` constant, `Tf=300p`. When you move to a real design, swap in the vendor card and redo the bias — do not mix a hand calculation from one model with a simulation from another.

**Temperature:** 27 °C, so $V_T = 25.85\,\text{mV}$.

---

## Netlist conventions for this batch

- Analyses are written inside `.control` as `op`, `ac`, `dc`, or `tran`. This avoids the “which plot is active after `run`?” problem from the early lessons.
- Always `setplot ac1` (or `dc1`, `tran1`) before `wrdata`.
- When `wrdata` writes more than one vector, **each vector gets its own scale column**. A file written with `v(out) v(in)` has the columns `f, out_re, out_im, f, in_re, in_im`. Do not assume a single frequency column. This is a common source of “the plot is wrong” confusion.
- For a DC sweep written with two vectors, the columns are `sweep, v1, sweep, v2`, not `sweep, v1, v2`.
- Use `i(VTEST)` to measure output resistance by a DC sweep. The slope of the current versus the test voltage is $1/R_{out}$.

---

## Lesson map

| Lesson | Topic | Track |
|---|---|---|
| 18 | BJT emitter follower | BJT completion |
| 19 | BJT cascode | BJT completion |
| 20 | BJT frequency response and Miller effect | BJT completion |
| 21 | MOSFET cascode | MOSFET completion |
| 22 | BJT differential pair | Differential amplifiers |
| 23 | MOSFET differential pair and active load | Differential amplifiers |
| 24 | Offset, mismatch, and CMRR | Differential amplifiers |
| 25 | Two-stage op-amp | Op-amp track |

---

# Lesson 18 — BJT Emitter Follower: The Voltage Buffer

**Razavi *Fundamentals* §5.6.** S&S §7.5.

### 1. Concept

The emitter follower is the common-collector (CC) stage. The input is at the base, the output is at the emitter, and the collector is at AC ground. The voltage gain is slightly less than one; the current gain is roughly $\beta+1$. Its job is impedance transformation: it takes a high-impedance source and drives a low-impedance load without the gain loss a common-emitter stage would suffer.

The output sits about $V_{BE}$ below the base, so the DC emitter voltage is not zero. A coupling capacitor removes that offset when the load must sit at ground. The stage is still useful with a single supply; the output quiescent point is set by the bias divider and $R_E$.

### 2. Hand derivation

Let $R_L' = R_E \parallel R_L \parallel r_o$. The base-emitter resistance is $r_\pi$, and the emitter current is $(\beta+1)i_b$.

KVL around the base-emitter loop gives

$v_b = i_b r_\pi + i_e R_L' = i_b\left[r_\pi + (\beta+1)R_L'\right].$

Since $v_e = i_e R_L' = (\beta+1)i_b R_L'$,

$A_v = \frac{v_e}{v_b} = \frac{(\beta+1)R_L'}{r_\pi + (\beta+1)R_L'}.$

For large $\beta$, the gain approaches one. The input resistance is

$R_{in} = R_B \parallel \left[r_\pi + (\beta+1)R_L'\right], \qquad R_B = R_1 \parallel R_2,$

and the output resistance, looking into the emitter, is

$R_{out} = R_E \parallel \frac{r_\pi + R_B}{\beta+1} \parallel r_o.$

**Bias.** With a divider $R_1$ from $V_{CC}$ to the base and $R_2$ from base to ground:

$V_B = V_{CC}\frac{R_2}{R_1+R_2} - I_B(R_1\parallel R_2), \qquad V_E = V_B - V_{BE}, \qquad I_E = \frac{V_E}{R_E}.$

The base current loading matters here because the divider is often not stiff. Use the Thevenin form rather than the unloaded divider voltage.

**Assumptions:** active region, midband (coupling capacitors are shorts), $r_o$ included, $V_{BE}\approx0.65\,\text{V}$ for hand work. The model card's actual $V_{BE}$ at this bias is about $0.678\,\text{V}$; use the simulated value when comparing.

### 3. Worked numerical example

$V_{CC}=12\,\text{V}$, $R_1=22\,\text{k}\Omega$, $R_2=27\,\text{k}\Omega$, $R_E=2.2\,\text{k}\Omega$, $R_L=10\,\text{k}\Omega$, $\beta=100$, $V_A=100\,\text{V}$.

The operating point from the reference run is:

- $V_B = 6.321\,\text{V}$
- $V_E = 5.643\,\text{V}$
- $I_E = 5.643/2.2\,\text{k} = 2.566\,\text{mA}$
- $I_C \approx 2.540\,\text{mA}$
- $V_{CE} = 12 - 5.643 = 6.357\,\text{V}$

Small-signal parameters:

- $g_m = I_C/V_T = 2.540/25.85 = 98.2\,\text{mS}$
- $r_\pi = \beta/g_m = 100/0.0982 = 1.018\,\text{k}\Omega$ (the model reports $1.076\,\text{k}\Omega$; use the model value for comparison)
- $r_o = V_A/I_C = 100/2.540 = 39.4\,\text{k}\Omega$

Load and gain:

- $R_L' = 2.2\,\text{k} \parallel 10\,\text{k} \parallel 39.4\,\text{k} = 1.724\,\text{k}\Omega$
- $A_v = 101(1.724\,\text{k})/[1.076\,\text{k} + 101(1.724\,\text{k})] = 0.994$
- $R_{in} = 22\,\text{k} \parallel 27\,\text{k} \parallel [1.076\,\text{k} + 101(1.724\,\text{k})] = 11.35\,\text{k}\Omega$
- $R_{out} = 2.2\,\text{k} \parallel [(1.076\,\text{k} + 12.12\,\text{k})/101] \parallel 39.4\,\text{k} = 123\,\Omega$

**Predicted summary:**

| Quantity | Predicted | Reference sim | Difference |
|---|---|---|---|
| $V_B$ | 6.32 V | 6.321 V | — |
| $V_E$ | 5.64 V | 5.643 V | — |
| $I_E$ | 2.57 mA | 2.566 mA | — |
| $g_m$ | 98.2 mS | 98.21 mS | — |
| $r_\pi$ | 1.02 kΩ | 1.076 kΩ | model detail |
| $A_v$ | 0.994 | 0.9941 | <0.1% |
| $R_{in}$ | 11.35 kΩ | — | calculate |
| $R_{out}$ | 123 Ω | 116.9 Ω | −5% |

The output resistance is lower in simulation because the hybrid-π estimate neglects the transistor's parasitic resistances and the exact bias. A 5% difference is normal; a factor of two is not.

### 4. Circuit

**Emitter follower (`ef.cir`):**

```ngspice
* Lesson 18 emitter follower
VCC vcc 0 DC 12
VIN vin 0 DC 0 AC 1
C1  vin b 10u
R1  vcc b 22k
R2  b 0 27k
Q1  vcc b e QN3904
RE  e 0 2.2k
C2  e out 10u
RL  out 0 10k
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
.control
op
print all
ac dec 100 10 10Meg
setplot ac1
wrdata ef_ac.txt v(out) v(b) v(e)
.endc
.end
```

![Schematic — Lesson 18: emitter follower](../figures/lesson18-emitter-follower.png)

![Plot — BJT emitter follower, AC response](../graphs/ef_ac.png)

**Output resistance (`ef_rout.cir`):**

```ngspice
* Lesson 18 output resistance
VCC vcc 0 DC 12
VIN vin 0 DC 0 AC 0
R1  vcc b 22k
R2  b 0 27k
Q1  vcc b e QN3904
RE  e 0 2.2k
IAC 0 e DC 0 AC 1
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
.control
op
print all
ac dec 100 10 10Meg
setplot ac1
wrdata ef_rout_ac.txt v(e)
.endc
.end
```

![Schematic — Lesson 18: output resistance](../figures/lesson18-output-resistance.png)

![Plot — BJT emitter follower, output resistance](../graphs/ef_rout_ac.png)

The AC current source injects 1 A into the emitter node with the input AC source set to zero. The magnitude of $v(e)$ at midband is $R_{out}$ in ohms.

### 5. Analysis commands

Run `ngspice -b ef.cir`. The operating point should show $V_B\approx6.32\,\text{V}$ and $V_E\approx5.64\,\text{V}$. At 1 kHz, the gain should be about 0.994 and the phase about 0°. The gain is flat from a few hertz to tens of megahertz; the lower corner is set by $C_1$ and $C_2$:

$f_{L1}\approx\frac{1}{2\pi C_1(R_s+R_{in})}, \qquad f_{L2}\approx\frac{1}{2\pi C_2(R_L+R_{out})}.$

With $R_s=0$, $C_1=10\,\mu\text{F}$, $R_{in}=11.35\,\text{k}\Omega$, $f_{L1}\approx1.4\,\text{Hz}$. With $C_2=10\,\mu\text{F}$ and $R_L=10\,\text{k}\Omega$, $f_{L2}\approx1.6\,\text{Hz}$.

Run `ef_rout.cir` and measure $|v(e)|$ at 1 kHz. You should get about 117 Ω. Then change $R_E$ to $1\,\text{k}\Omega$ and $4.7\,\text{k}\Omega$; the gain stays near one, but $R_{out}$ and the bias current change. The follower's output resistance is set by the bias current and $r_\pi$, not by $R_E$ alone.

### 6. Comparison table

| Quantity | Predicted | Reference sim | Your sim |
|---|---|---|---|
| $V_B$ | 6.32 V | 6.321 V | |
| $V_E$ | 5.64 V | 5.643 V | |
| $I_E$ | 2.57 mA | 2.566 mA | |
| $A_v$ at 1 kHz | 0.994 | 0.9941 | |
| $R_{in}$ | 11.35 kΩ | — | |
| $R_{out}$ | 123 Ω | 116.9 Ω | |
| Lower corner | ~1.5 Hz | ~1.6 Hz | |

### 7. Numericals to solve

**Problem 1.** Design an emitter follower with $V_{CC}=12\,\text{V}$, $R_E=1\,\text{k}\Omega$, $R_L=1\,\text{k}\Omega$, and $I_E=5\,\text{mA}$. Choose $R_1$ and $R_2$ so the divider is stiff enough that $I_B$ loading is under 10%. Calculate $A_v$, $R_{in}$, $R_{out}$. Simulate.

**Problem 2.** The follower is driven by a source with $R_s=10\,\text{k}\Omega$. Calculate the overall gain $v_{out}/v_s$ with and without the follower (i.e., the source driving $R_L$ directly). Why is the follower useful even though its voltage gain is less than one?

**Problem 3.** Replace $Q_1$ with a Darlington pair of two identical transistors (effective $\beta\approx10^4$). Calculate $R_{in}$ and $R_{out}$; simulate with two transistors. What changes, and what is the cost?

**Problem 4.** Remove $C_2$ and connect the load directly to the emitter. Predict the DC voltage across $R_L$, the emitter current, and whether $Q_1$ stays in the active region. Simulate. This is a common wiring mistake.

**Problem 5.** Design a follower with $R_{out}<50\,\Omega$ driving $R_L=1\,\text{k}\Omega$. Choose $I_E$ and $R_E$; check the transistor power dissipation. Simulate and verify.

> **Trap to avoid:** the emitter follower has no voltage gain. If you measure $A_v>1$, you are at the wrong node, the transistor is not in the active region, or the input is driving the collector. The stage's value is current gain and impedance transformation, not voltage gain.

---

# Lesson 19 — BJT Cascode: Output Resistance and the Base-Current Limit

**Razavi *Fundamentals* §5.7.** S&S §7.6.

### 1. Concept

A cascode is a common-emitter stage followed by a common-base stage. $Q_1$ converts the input voltage to a current; $Q_2$ passes that current to the output while holding $Q_1$'s collector at a nearly fixed voltage. The result is a much higher output resistance, less Miller feedback from the collector to the base, and better input-output isolation. The cost is an extra transistor, a second bias voltage, and less headroom.

The important subtlety is the **BJT** cascode output resistance. The common shortcut $R_{out}\approx g_m r_o^2$ is the MOS cascode result (or the result for a bipolar cascode with an ideal base-current buffer). In the simple BJT cascode with the cascode base at AC ground, the base current flows through $r_{\pi 2}$ and loads the emitter node, limiting the boost to roughly $\beta r_o$. This lesson measures that limit instead of hiding it.

### 2. Hand derivation

**Bias.** $Q_1$ is a CE stage with its emitter grounded. $Q_2$ is a CB stage. The DC voltages are:

$V_{C1}=V_{B2}-V_{BE2}, \qquad V_{C2}=V_{CC}-I_C R_C.$

For $Q_1$ to stay active, $V_{C1}>V_{BE1}$. For $Q_2$ to stay active, $V_{C2}>V_{C1}-V_{BE2}$ (i.e. $V_{CE2}>0$). In a 12 V design, the cascode base is usually set a few volts above ground, not near $V_{CC}$.

**Small-signal gain.** With a resistor load,

$A_v \approx -g_{m1}\left(R_C \parallel R_{out,casc}\right).$

If $R_C\ll R_{out,casc}$, the gain is just $-g_{m1}R_C$; the cascode does not help. The cascode helps when the load is a current source or when $R_C$ is comparable to $R_{out,casc}$.

**Output resistance.** Using the hybrid-π model for $Q_2$ with its base at AC ground, the exact low-frequency result is

$R_{out,casc}=r_{o2}\left[1+g_{m2}\left(r_{o1}\parallel r_{\pi2}\right)\right]+\left(r_{o1}\parallel r_{\pi2}\right).$

Since $r_{o1}\gg r_{\pi2}$, this is approximately

$R_{out,casc}\approx r_{o2}\left(1+g_{m2}r_{\pi2}\right)=\beta r_{o2}.$

For $\beta=100$, the boost is about 100, not the $g_m r_o\approx3000$ that the MOS formula would suggest. The MOS cascode in Lesson 21 gets the full $(g_m+g_{mb})r_o$ boost because the gate draws no current.

**Miller effect.** $Q_1$'s collector is loaded by the emitter of $Q_2$, whose impedance is about $1/g_{m2}$. The voltage gain from $Q_1$'s base to its collector is therefore about $-g_{m1}/g_{m2}\approx-1$, not $-g_{m1}R_C$. The Miller multiplication of $C_{\mu1}$ is nearly eliminated. This is why a cascode is fast even when its resistor-loaded gain is not much higher than a CE stage.

**Assumptions:** both transistors active, midband, $Q_2$ base at AC ground, $r_o$ included, $\beta$ finite.

### 3. Worked numerical example

$V_{CC}=12\,\text{V}$, $R_1=100\,\text{k}\Omega$, $R_2=6.2\,\text{k}\Omega$ (Q1 base), $R_3=68\,\text{k}\Omega$, $R_4=47\,\text{k}\Omega$ (Q2 base), $R_C=6\,\text{k}\Omega$.

The reference operating point is:

- $I_{C1}=0.878\,\text{mA}$, $I_{C2}=0.869\,\text{mA}$ (about $0.87\,\text{mA}$)
- $V_{B1}=0.651\,\text{V}$
- $V_{C1}=4.017\,\text{V}$
- $V_{B2}=4.668\,\text{V}$
- $V_{C2}=6.784\,\text{V}$
- $V_{CE2}=V_{C2}-V_{C1}=2.767\,\text{V}$ (active)

The supply current is about $1.09\,\text{mA}$, but that is **not** the collector current: roughly $0.11\,\text{mA}$ goes down the $R_1$ divider, and another $0.11\,\text{mA}$ goes down the $R_3$ divider. Read $I_C$ from the collector node or from the transistor's operating point, not from the supply branch.

Small-signal parameters:

- $g_{m1}=33.93\,\text{mS}$, $r_{\pi1}=2.947\,\text{k}\Omega$, $r_{o1}=115\,\text{k}\Omega$
- $g_{m2}=33.61\,\text{mS}$, $r_{\pi2}=2.976\,\text{k}\Omega$, $r_{o2}=115\,\text{k}\Omega$

Output resistance:

$r_{o1}\parallel r_{\pi2}=115\,\text{k}\parallel2.976\,\text{k}=2.902\,\text{k}\Omega$

$R_{out,casc}=115\,\text{k}\left[1+33.61\,\text{m}(2.902\,\text{k})\right]+2.902\,\text{k}\approx11.3\,\text{M}\Omega.$

The DC sweep in the reference run gives about $9.6\,\text{M}\Omega$; the difference is the bias point and the exact $r_o$ at the test voltage. The order of magnitude is the lesson: about $100r_o$, not $3000r_o$.

Gain:

$A_v=-33.93\,\text{m}\left(6\,\text{k}\parallel11.3\,\text{M}\right)\approx-203.5.$

The reference simulation gives $-200.8$. A plain CE stage at the same bias would give

$A_{v,CE}=-33.93\,\text{m}\left(6\,\text{k}\parallel115\,\text{k}\right)\approx-193.5.$

The cascode gain is only about 5% higher because $R_C=6\,\text{k}\Omega$ is much smaller than $R_{out,casc}$. The intrinsic output resistance, however, is about $10\,\text{M}\Omega$ versus $115\,\text{k}\Omega$ for the CE stage — a factor of roughly 100. That difference matters when the load is a current source.

**Predicted summary:**

| Quantity | Predicted | Reference sim | Difference |
|---|---|---|---|
| $I_C$ | 0.87 mA | 0.87 mA | — |
| $V_{C1}$ | 4.02 V | 4.017 V | — |
| $V_{C2}$ | 6.78 V | 6.784 V | — |
| $g_{m1}$ | 33.9 mS | 33.93 mS | — |
| $r_{o1}$ | 115 kΩ | 117.7 kΩ | 2% |
| $R_{out,casc}$ | 11.3 MΩ | 9.6 MΩ | 15% |
| $A_v$ | −203.5 | −200.8 | 1.3% |
| $A_{v,CE}$ | −193.5 | — | comparison |

### 4. Circuit

**Cascode amplifier (`cascode.cir`):**

```ngspice
* Lesson 19 BJT cascode
VCC vcc 0 DC 12
VIN vin 0 DC 0 AC 1
C1  vin b1 10u
R1  vcc b1 100k
R2  b1 0 6.2k
Q1  c1 b1 0 QN3904
Q2  c2 b2 c1 QN3904
R3  vcc b2 68k
R4  b2 0 47k
C3  b2 0 10u
RC  vcc c2 6k
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
.control
op
print all
ac dec 100 10 10Meg
setplot ac1
wrdata cascode_ac.txt v(c2) v(c1) v(b1)
.endc
.end
```

![Schematic — Lesson 19: BJT cascode](../figures/lesson19-bjt-cascode.png)

![Plot — BJT cascode, AC gain](../graphs/cascode_ac.png)

**Output resistance by DC sweep (`cascode_rout.cir`):**

```ngspice
* Lesson 19 output resistance: fix the collector and sweep it
VCC vcc 0 DC 12
VIN vin 0 DC 0 AC 0
R1  vcc b1 100k
R2  b1 0 6.2k
Q1  c1 b1 0 QN3904
Q2  c2 b2 c1 QN3904
R3  vcc b2 68k
R4  b2 0 47k
C3  b2 0 10u
VTEST c2 0 DC 6.78
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
.control
op
print all
dc VTEST 6.6 7.0 0.002
setplot dc1
wrdata cascode_rout_dc.txt i(VTEST) v(c2)
.endc
.end
```

![Schematic — Lesson 19: output resistance: fix the collector and sweep it](../figures/lesson19-output-resistance-fix-the-collector-and-sweep-it.png)

![Plot — BJT cascode, output resistance sweep](../graphs/cascode_rout_dc.png)

The test voltage replaces $R_C$. It fixes the collector voltage, so the DC operating point is well defined. The current through `VTEST` is the collector current; its slope with respect to the test voltage is $1/R_{out}$. Compute

$R_{out}=\frac{\Delta V_{TEST}}{\Delta I_{TEST}}.$

Do not try to measure $R_{out}$ with the 6 kΩ resistor still in place: the resistor dominates, and you will measure 6 kΩ no matter how good the cascode is.

### 5. Analysis commands

Run `ngspice -b cascode.cir`. Check that $V_{C1}\approx4.0\,\text{V}$ and $V_{C2}\approx6.8\,\text{V}$. Both transistors should be active. At 1 kHz, the gain should be about $-203$ with a phase near $180^\circ$.

Run `ngspice -b cascode_rout.cir`. The `.op` should give $V_{C2}=6.78\,\text{V}$ and a collector current near $0.87\,\text{mA}$. The `.dc` sweep changes $V_{C2}$ by $\pm0.2\,\text{V}$; the current changes by only about $\pm20\,\text{nA}$ if $R_{out}\approx10\,\text{M}\Omega$. Use a linear fit over the middle of the sweep, not a single-point difference. A single-point difference is dominated by numerical noise.

Then change $R_3/R_4$ to lower $V_{B2}$ by 1 V. Predict what happens to $Q_1$'s collector voltage and the available output swing. Simulate. The cascode base bias is a headroom knob: too low and $Q_1$ saturates; too high and $Q_2$ saturates.

### 6. Comparison table

| Quantity | Predicted | Reference sim | Your sim |
|---|---|---|---|
| $I_C$ | 0.87 mA | 0.87 mA | |
| $V_{C1}$ | 4.02 V | 4.017 V | |
| $V_{C2}$ | 6.78 V | 6.784 V | |
| $A_v$ at 1 kHz | −203.5 | −200.8 | |
| $R_{out,casc}$ | 11.3 MΩ | 9.6 MΩ | |
| $R_{out,CE}$ | 115 kΩ | — | |
| $A_{v,CE}$ | −193.5 | — | |

### 7. Numericals to solve

**Problem 1.** Design a BJT cascode with $I_C=2\,\text{mA}$, $V_{CC}=15\,\text{V}$, $R_C=4.7\,\text{k}\Omega$. Choose $R_1,R_2,R_3,R_4$ so both transistors are active with at least 2 V of $V_{CE}$. Calculate $A_v$ and $R_{out,casc}$. Simulate.

**Problem 2.** Increase $\beta$ from 100 to 200 in the lesson model. Calculate the new $R_{out,casc}$. Simulate. Does the output resistance double, and why?

**Problem 3.** Replace $Q_2$ with the MOS cascode from Lesson 21 and compare $R_{out}$ at the same current. Explain the difference using the base-current versus gate-current argument.

**Problem 4.** Remove $C_3$ (the $Q_2$ base bypass capacitor). Predict the gain and the bias. Simulate. What happens to the cascode action, and why?

**Problem 5.** Sweep $V_{C2}$ from 2 V to 10 V and plot $I_C$. Identify the region where $Q_2$ leaves the active region. Compare with the hand estimate $V_{C2}>V_{C1}-V_{BE2}$.

> **Trap to avoid:** do not use $R_{out}\approx g_m r_o^2$ for this BJT cascode. The base current through $r_{\pi2}$ limits the boost to about $\beta r_o$. The $g_m r_o^2$ result is the MOS cascode (Lesson 21) or a bipolar cascode with an ideal base-current buffer.

---

# Lesson 20 — BJT Frequency Response and the Miller Effect

**Razavi *Fundamentals* §11.1–§11.3.** S&S §10.1–10.4.

### 1. Concept

A common-emitter stage has two capacitors inside the transistor: $C_\pi$ from base to emitter and $C_\mu$ from base to collector. At low frequency the coupling capacitors set the lower corner. At high frequency, $C_\pi$ and $C_\mu$ set the upper corner. The collector-base capacitor is the dangerous one: it connects the input to an inverted, amplified output, so the input sees it multiplied by $1+|A_v|$. This is the Miller effect, and it usually sets the bandwidth of a CE stage.

The lesson is not just “calculate $f_H$.” It is to see the trade-off: more gain means more Miller capacitance, which means less bandwidth. A cascode breaks that trade-off by holding the first transistor's collector nearly still.

### 2. Hand derivation

**Device capacitances.**

$C_\pi = C_{je} + g_m \tau_F, \qquad C_\mu = C_{jc}.$

The $g_m\tau_F$ term is the base-charging capacitance; it grows with bias current. In the lesson model, $C_{je}=8\,\text{pF}$, $C_{jc}=4\,\text{pF}$, $\tau_F=300\,\text{ps}$.

**Midband gain from the base.** With a collector resistor $R_C$, load $R_L$, and output resistance $r_o$:

$A_{vb}=\frac{v_c}{v_b}=-g_m\left(R_C\parallel R_L\parallel r_o\right).$

**Input pole.** The source sees $R_s$ in parallel with the bias network and $r_\pi$:

$R_s'=R_s\parallel R_1\parallel R_2\parallel r_\pi.$

The Miller capacitance at the input is

$C_{in}=C_\pi+C_\mu\left(1+|A_{vb}|\right),$

and the input pole is

$f_H\approx\frac{1}{2\pi R_s' C_{in}}.$

**Output pole.** The output node sees $R_C\parallel R_L\parallel r_o$ and $C_\mu$ (plus any load capacitance):

$f_{out}\approx\frac{1}{2\pi\left(R_C\parallel R_L\parallel r_o\right)C_\mu}.$

Usually $f_H\ll f_{out}$, so the input pole dominates.

**Overall gain with source resistance.**

$A_v=\frac{v_{out}}{v_{in}}=A_{vb}\frac{R_{in}}{R_s+R_{in}}, \qquad R_{in}=R_1\parallel R_2\parallel r_\pi.$

**Low corners.** The input coupling capacitor sees $R_s+R_{in}$; the output coupling capacitor sees $R_C+R_L$:

$f_{L1}=\frac{1}{2\pi C_1(R_s+R_{in})}, \qquad f_{L2}=\frac{1}{2\pi C_2(R_C+R_L)}.$

**Assumptions:** midband, constant capacitances, Miller approximation, $f_H\ll f_{out}$. The Miller approximation is good when the output pole is well above the input pole; it is approximate when the two are close.

### 3. Worked numerical example

$V_{CC}=12\,\text{V}$, $R_s=1\,\text{k}\Omega$, $R_1=100\,\text{k}\Omega$, $R_2=6.2\,\text{k}\Omega$, $R_C=4.7\,\text{k}\Omega$, $R_L=10\,\text{k}\Omega$, $C_1=C_2=10\,\mu\text{F}$.

Reference operating point:

- $I_C=0.909\,\text{mA}$ (the $1.023\,\text{mA}$ supply current includes the $R_1$ divider)
- $V_C=7.726\,\text{V}$
- $g_m=35.15\,\text{mS}$
- $r_\pi=2.845\,\text{k}\Omega$ (hand; the model's $1/g_\pi$ is $3.05\,\text{k}\Omega$)
- $r_o=110\,\text{k}\Omega$ (hand; the model's $1/g_o$ is $117.7\,\text{k}\Omega$)

Capacitances:

- $C_\pi = 8\,\text{p} + 35.15\,\text{m}(300\,\text{p}) = 8\,\text{p}+10.55\,\text{p}=18.55\,\text{pF}$
- $C_\mu=4\,\text{pF}$

Midband gain from the base:

$A_{vb}=-35.15\,\text{m}\left(4.7\,\text{k}\parallel10\,\text{k}\parallel110\,\text{k}\right)=-109.3.$

Input resistance and divider:

$R_{in}=100\,\text{k}\parallel6.2\,\text{k}\parallel2.845\,\text{k}=1.91\,\text{k}\Omega,$

$\frac{v_b}{v_{in}}=\frac{1.91\,\text{k}}{1\,\text{k}+1.91\,\text{k}}=0.656,$

$A_v=-109.3(0.656)=-71.7.$

The reference simulation gives $-72.77$; the difference is the exact bias and the Miller approximation.

Miller capacitance and input pole:

$C_{in}=18.55\,\text{p}+4\,\text{p}(1+109.3)=459.8\,\text{pF},$

$R_s'=1\,\text{k}\parallel100\,\text{k}\parallel6.2\,\text{k}\parallel2.845\,\text{k}=657\,\Omega,$

$f_H=\frac{1}{2\pi(657)(459.8\,\text{p})}=527\,\text{kHz}.$

The reference simulation gives about $495\,\text{kHz}$; the 6% difference is the output pole and the exact gain. The output pole alone is

$f_{out}=\frac{1}{2\pi(3.10\,\text{k})(4\,\text{p})}=12.8\,\text{MHz},$

so the input pole is indeed dominant.

**What if $C_\mu$ changes?**

| $C_\mu$ | $C_{in}$ | $f_H$ (hand) |
|---|---|---|
| 1 pF | 128.9 pF | 1.88 MHz |
| 4 pF | 459.8 pF | 527 kHz |
| 8 pF | 901.0 pF | 269 kHz |
| 10 pF | 1.102 nF | 220 kHz |

A small collector-base capacitance has a large effect because it is multiplied by the gain. This is why the cascode exists.

**Predicted summary:**

| Quantity | Predicted | Reference sim | Difference |
|---|---|---|---|
| $I_C$ | 0.909 mA | 0.909 mA | — |
| $g_m$ | 35.2 mS | 35.15 mS | — |
| $r_\pi$ | 2.845 kΩ | 3.05 kΩ | 7% |
| $r_o$ | 110 kΩ | 117.7 kΩ | 7% |
| $A_{vb}$ | −109.3 | — | — |
| $A_v$ | −71.7 | −72.77 | 1.5% |
| $C_\pi$ | 18.55 pF | — | — |
| $C_{in}$ | 459.8 pF | — | — |
| $f_H$ | 527 kHz | 495 kHz | 6% |
| $f_{out}$ | 12.8 MHz | — | — |

### 4. Circuit

**CE frequency response (`ce_freq.cir`):**

```ngspice
* Lesson 20 CE frequency response
VCC vcc 0 DC 12
VIN vin 0 DC 0 AC 1
RS  vin b1 1k
C1  b1 b 10u
R1  vcc b 100k
R2  b 0 6.2k
Q1  c b 0 QN3904
RC  vcc c 4.7k
C2  c out 10u
RL  out 0 10k
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
.control
op
print all
ac dec 200 10 100Meg
setplot ac1
wrdata ce_freq_ac.txt v(out) v(b)
.endc
.end
```

![Schematic — Lesson 20: CE frequency response](../figures/lesson20-ce-frequency-response.png)

![Plot — BJT CE frequency response (Miller effect)](../graphs/ce_freq_ac.png)

The model uses constant junction capacitances (`Mje=0`, `Mjc=0`) so the hand calculation and simulation use the same $C_\pi$ and $C_\mu$. A real 2N3904 card has voltage-dependent junctions; Lesson 20's last problem asks you to compare.

### 5. Analysis commands

Run `ngspice -b ce_freq.cir`. At 1 kHz the gain should be about $-72.8$. The gain stays flat to a few hundred kilohertz, then rolls off at 20 dB/decade. The phase should be near $180^\circ$ in the midband and drop toward $90^\circ$ above $f_H$.

To extract $f_H$, use a short Python script. Remember that `wrdata` with two vectors writes `f, out_re, out_im, f, b_re, b_im`:

```python
import numpy as np, math
d = np.loadtxt("ce_freq_ac.txt")
f = d[:, 0]
gain = np.hypot(d[:, 1], d[:, 2])
mid = gain[np.argmin(abs(f - 1e3))]
target = mid / math.sqrt(2)
for i in range(len(f) - 1):
    if gain[i] >= target > gain[i + 1]:
        f1, f2 = f[i], f[i + 1]
        g1, g2 = gain[i], gain[i + 1]
        fh = f1 * (f2 / f1) ** ((target - g1) / (g2 - g1))
        print("fH =", fh)
        break
```

Then change `Cjc` from `4p` to `1p` and `10p`, re-run, and plot $f_H$ versus $C_\mu$. The trend should follow the table above.

Finally, compare with the cascode from Lesson 19. In the cascode, $Q_1$'s collector moves by only about $v_b(g_{m1}/g_{m2})\approx v_b$, so $C_{\mu1}$ sees a gain near one instead of 109. The input capacitance is then about $C_\pi+2C_\mu\approx26.5\,\text{pF}$, and the input pole moves out by roughly a factor of 17. The cascode's bandwidth is limited by its output pole instead.

### 6. Comparison table

| Quantity | Predicted | Reference sim | Your sim |
|---|---|---|---|
| $I_C$ | 0.909 mA | 0.909 mA | |
| $g_m$ | 35.2 mS | 35.15 mS | |
| $A_v$ at 1 kHz | −71.7 | −72.77 | |
| $C_\pi$ | 18.55 pF | — | |
| $C_{in}$ | 459.8 pF | — | |
| $f_H$ | 527 kHz | 495 kHz | |
| $f_{out}$ | 12.8 MHz | — | |

### 7. Numericals to solve

**Problem 1.** Design a CE stage with $A_v=-50$, $f_H>1\,\text{MHz}$, $V_{CC}=12\,\text{V}$, $I_C=1\,\text{mA}$. Choose $R_C$, $R_s$, and the bias network. Calculate $C_{in}$ and $f_H$. Simulate. You will find that the gain and bandwidth pull in opposite directions.

**Problem 2.** For the lesson stage, calculate $f_H$ for $C_\mu=2\,\text{pF}$, $4\,\text{pF}$, and $8\,\text{pF}$. Plot $f_H$ versus $C_\mu$. Simulate each and compare.

**Problem 3.** Add an unbypassed emitter resistor $R_E=100\,\Omega$. Calculate the new $A_v$, $C_{in}$, and $f_H$. Simulate. Does degeneration improve the bandwidth enough to pay for the gain loss?

**Problem 4.** Build the cascode version of the same stage (Lesson 19) and compare $f_H$ with the CE stage at the same bias current. Simulate both. Explain the difference using the Miller capacitance.

**Problem 5.** Replace the lesson model with a vendor 2N3904 card (the one in `LESSON1-17.md`). Predict whether $f_H$ will be higher or lower than the constant-`Cjc` model, then simulate. The vendor card's `Cjc` is voltage-dependent; use the operating-point $V_{CB}$ to estimate the effective capacitance.

> **Trap to avoid:** use the gain from the base to the collector for the Miller multiplication, not the overall gain including $R_s$. If you plug in $-72.8$ instead of $-109$, you will underestimate $C_{in}$ and overestimate $f_H$. Also, a real `Cjc` is smaller at reverse bias than its zero-bias value; that is a model effect, not a mistake in the Miller idea.

---

# Lesson 21 — MOSFET Cascode: Output Resistance and Miller Suppression

**Razavi *Fundamentals* §7.7.** S&S §7.6.

### 1. Concept

The MOSFET cascode is a common-source stage followed by a common-gate stage. It is the MOS counterpart of Lesson 19, but the output-resistance story is different: the gate draws no current, so the full $(g_m+g_{mb})r_o$ boost is available. The cascode also shields the input transistor's drain from the output swing, which suppresses the Miller multiplication of $C_{gd}$.

The price is headroom. The cascode transistor needs its own gate bias, and the input transistor's drain sits at $V_{G2}-V_{GS2}$, which can be low. A cascode is easy to bias correctly and easy to bias incorrectly; this lesson does both.

### 2. Hand derivation

**Bias.** $M_1$ is the CS input device; $M_2$ is the cascode device. With a resistor load $R_D$:

$V_{D1}=V_{G2}-V_{GS2}, \qquad V_{D2}=V_{DD}-I_D R_D.$

Saturation requires

$V_{DS1}>V_{GS1}-V_{TH1}, \qquad V_{DS2}>V_{GS2}-V_{TH2}.$

Because $M_2$'s source is at $V_{D1}$, its body effect is set by $V_{SB2}=V_{D1}$ if the body is grounded. That increases $V_{TH2}$ and adds $g_{mb2}$.

**Output resistance.** With the body effect included,

$R_{out,casc}=r_{o2}\left[1+\left(g_{m2}+g_{mb2}\right)r_{o1}\right]+r_{o1}.$

If the body of $M_2$ is tied to its source, $g_{mb2}=0$ and

$R_{out,casc}=r_{o2}\left(1+g_{m2}r_{o1}\right)+r_{o1}.$

For $g_m r_o\gg1$, this is approximately $(g_m+g_{mb})r_o^2$. That is the full cascode boost. Unlike the BJT case, there is no base current to load the source node.

**Gain with a resistor load.**

$A_v=-g_{m1}\left(R_D\parallel R_{out,casc}\right).$

If $R_D\ll R_{out,casc}$, the gain is $-g_{m1}R_D$; the cascode's high output resistance is hidden by the resistor. The cascode pays off with a current-source load or a very large $R_D$.

**Miller suppression.** $M_1$'s drain is loaded by $M_2$'s source, whose impedance is about $1/(g_{m2}+g_{mb2})$. The voltage gain from $M_1$'s gate to its drain is about $-g_{m1}/(g_{m2}+g_{mb2})\approx-1$. The Miller multiplication of $C_{gd1}$ is therefore small. The input pole moves out; the output pole becomes the limiting one.

**Assumptions:** both devices in saturation, midband, $r_o$ from the model, body effect included, $R_D$ finite.

### 3. Worked numerical example

$V_{DD}=12\,\text{V}$, $R_1=1\,\text{M}\Omega$, $R_2=150\,\text{k}\Omega$ ($V_{G1}=1.565\,\text{V}$), $R_3=100\,\text{k}\Omega$, $R_4=27\,\text{k}\Omega$ ($V_{G2}=2.551\,\text{V}$), $R_D=10\,\text{k}\Omega$.

Reference operating point:

- $I_D=1.080\,\text{mA}$
- $V_{D1}=0.793\,\text{V}$
- $V_{D2}=1.198\,\text{V}$
- $V_{G1}=1.565\,\text{V}$
- $V_{G2}=2.551\,\text{V}$
- $V_{S}=0\,\text{V}$

Small-signal parameters from the model:

- $g_{m1}=33.13\,\text{mS}$, $r_{o1}=47.0\,\text{k}\Omega$
- $g_{m2}=33.00\,\text{mS}$, $g_{mb2}=6.75\,\text{mS}$, $r_{o2}=46.7\,\text{k}\Omega$

Output resistance with body effect:

$R_{out,casc}=46.7\,\text{k}\left[1+(33.0\,\text{m}+6.75\,\text{m})(47.0\,\text{k})\right]+47.0\,\text{k}\approx87.3\,\text{M}\Omega.$

The DC sweep reference gives about $100\,\text{M}\Omega$. The difference is the bias dependence of $r_o$ and the test point; the important number is “tens to hundreds of megohms,” not the third digit.

Gain:

$A_v=-33.13\,\text{m}\left(10\,\text{k}\parallel87.3\,\text{M}\right)\approx-331.$

The reference simulation gives $-331.0$. A plain CS stage at the same bias would give

$A_{v,CS}=-33.13\,\text{m}\left(10\,\text{k}\parallel47.0\,\text{k}\right)\approx-272.6.$

The cascode improves the gain by about 21% with this resistor load. With a current-source load, the improvement would be much larger because the load resistance would no longer mask $R_{out,casc}$.

Without body effect ($g_{mb2}=0$):

$R_{out,casc}=46.7\,\text{k}\left[1+33.0\,\text{m}(47.0\,\text{k})\right]+47.0\,\text{k}\approx72.5\,\text{M}\Omega.$

The body effect increases the cascode output resistance here. This is the opposite of the degenerated CS stage in Lesson 14, where $g_{mb}$ reduced the gain. Always ask where the body is connected and which node it loads.

**Predicted summary:**

| Quantity | Predicted | Reference sim | Difference |
|---|---|---|---|
| $I_D$ | 1.08 mA | 1.080 mA | — |
| $V_{D1}$ | 0.79 V | 0.793 V | — |
| $V_{D2}$ | 1.20 V | 1.198 V | — |
| $g_{m1}$ | 33.1 mS | 33.13 mS | — |
| $r_{o1}$ | 47.0 kΩ | 47.0 kΩ | — |
| $g_{mb2}$ | 6.75 mS | 6.75 mS | — |
| $R_{out,casc}$ | 87.3 MΩ | 100 MΩ | 13% |
| $A_v$ | −331.3 | −331.0 | <1% |
| $A_{v,CS}$ | −272.6 | — | comparison |

### 4. Circuit

**MOS cascode (`mos_cascode.cir`):**

```ngspice
* Lesson 21 MOS cascode
VDD vdd 0 DC 12
VIN vin 0 DC 0 AC 1
C1  vin g1 10u
R1  vdd g1 1meg
R2  g1 0 150k
M1  d1 g1 0 0 MNMOS
M2  d2 g2 d1 0 MNMOS
R3  vdd g2 100k
R4  g2 0 27k
C2  g2 0 10u
RD  vdd d2 10k
.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.control
op
print all
ac dec 100 10 10Meg
setplot ac1
wrdata mos_cascode_ac.txt v(d2) v(d1) v(g1)
.endc
.end
```

![Schematic — Lesson 21: MOS cascode](../figures/lesson21-mos-cascode.png)

![Plot — MOS cascode, AC gain](../graphs/mos_cascode_ac.png)

**Output resistance by DC sweep (`mos_cascode_rout.cir`):**

```ngspice
* Lesson 21 output resistance: fix the drain and sweep it
VDD vdd 0 DC 12
VIN vin 0 DC 0 AC 0
R1  vdd g1 1meg
R2  g1 0 150k
M1  d1 g1 0 0 MNMOS
M2  d2 g2 d1 0 MNMOS
R3  vdd g2 100k
R4  g2 0 27k
C2  g2 0 10u
VTEST d2 0 DC 1.198
.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.control
op
print all
dc VTEST 1.0 1.4 0.002
setplot dc1
wrdata mos_cascode_rout_dc.txt i(VTEST) v(d2)
.endc
.end
```

![Schematic — Lesson 21: output resistance: fix the drain and sweep it](../figures/lesson21-output-resistance-fix-the-drain-and-sweep-it.png)

![Plot — MOS cascode, output resistance sweep](../graphs/mos_cascode_rout_dc.png)

The slope of `i(VTEST)` versus `VTEST` gives $1/R_{out}$. With $R_D$ still in the circuit, the resistor dominates and you will measure $10\,\text{k}\Omega$; that is why the test voltage replaces $R_D$.

**Body-effect comparison.** Change the body connection of $M_2$ from ground to its source:

```ngspice
M2  d2 g2 d1 d1 MNMOS
```

Re-run the output-resistance sweep. The only difference is $g_{mb2}=0$; the measured $R_{out}$ should drop from about $100\,\text{M}\Omega$ to about $70\,\text{M}\Omega$.

### 5. Analysis commands

Run `ngspice -b mos_cascode.cir`. Check the bias: $V_{D1}\approx0.79\,\text{V}$, $V_{D2}\approx1.20\,\text{V}$, $I_D\approx1.08\,\text{mA}$. Verify saturation:

- $V_{DS1}=0.793\,\text{V}$; $V_{GS1}-V_{TH1}\approx0.065\,\text{V}$; $M_1$ is saturated.
- $V_{DS2}=0.405\,\text{V}$; $V_{GS2}-V_{TH2}\approx0.065\,\text{V}$ (with body effect); $M_2$ is saturated, but only just. This is a low-headroom design.

Run `mos_cascode_rout.cir` and compute the slope. The current should change by only a few nanoamps over a $\pm0.2\,\text{V}$ sweep. Then tie $M_2$'s body to its source and repeat; the slope should increase (lower $R_{out}$).

Finally, raise $R_D$ to $47\,\text{k}\Omega$ and lower the current by adjusting $V_{G1}$. The gain will rise until the output headroom or $r_o$ limits it. This is the design trade-off: gain versus swing.

### 6. Comparison table

| Quantity | Predicted | Reference sim | Your sim |
|---|---|---|---|
| $I_D$ | 1.08 mA | 1.080 mA | |
| $V_{D1}$ | 0.79 V | 0.793 V | |
| $V_{D2}$ | 1.20 V | 1.198 V | |
| $A_v$ at 1 kHz | −331.3 | −331.0 | |
| $R_{out,casc}$ (body) | 87.3 MΩ | 100 MΩ | |
| $R_{out,casc}$ (no body) | 72.5 MΩ | ~70 MΩ | |
| $A_{v,CS}$ | −272.6 | — | |

### 7. Numericals to solve

**Problem 1.** Design a MOS cascode with $I_D=2\,\text{mA}$, $V_{DD}=12\,\text{V}$, $R_D=2.2\,\text{k}\Omega$. Choose $V_{G1}$ and $V_{G2}$ so both devices are saturated with at least 0.3 V of $V_{DS}$ margin. Calculate $A_v$ and $R_{out,casc}$. Simulate.

**Problem 2.** Tie $M_2$'s body to its source instead of ground. Calculate the new $R_{out}$ and gain. Simulate. How much did the body effect contribute?

**Problem 3.** Replace $R_D$ with a 1 mA PMOS current source. Use $r_{o,p}=50\,\text{k}\Omega$ and calculate the gain. Simulate with a 1 GΩ bias helper at the output. Why is the gain much higher than the resistor-loaded case?

**Problem 4.** Set $V_{G2}$ too low (e.g. 2.0 V). Predict $V_{D1}$, the region of $M_2$, and the gain. Simulate. What is the symptom of a cascode biased out of saturation?

**Problem 5.** Compare the MOS cascode $R_{out}$ with the BJT cascode $R_{out}$ at the same 1 mA current. Explain the difference using the gate-current versus base-current argument.

> **Trap to avoid:** the body effect can help or hurt depending on the topology. In this cascode, $g_{mb2}$ adds to $g_{m2}$ and boosts $R_{out}$; in a degenerated CS stage, $g_{mb}$ adds to the degeneration and reduces gain. Always check where the body is connected.

---

# Lesson 22 — BJT Differential Pair: Difference Gain, Common-Mode Gain, CMRR

**Razavi *Fundamentals* §10.1–§10.3.** S&S §8.5.

### 1. Concept

The differential pair is the input stage of every op-amp. Two matched transistors share a tail current source. The input difference steers the tail current from one side to the other; the output difference is proportional to the input difference. A common-mode input moves both sides together and, ideally, produces no output. The quality of that rejection is the common-mode rejection ratio (CMRR).

The tail current source is the heart of the circuit. A resistor tail is simple and sets a bias current, but it is not a good current source: it has a finite output resistance, so common-mode input movement changes the tail current and produces a common-mode output. Lesson 24 replaces the resistor with a transistor current source and measures the improvement.

### 2. Hand derivation

**Bias.** With a tail resistor $R_{EE}$ from the emitters to a negative supply $V_{EE}$:

$I_{EE}\approx\frac{0-V_{BE}-V_{EE}}{R_{EE}}, \qquad I_{C1}=I_{C2}=\frac{I_{EE}}{2}.$

The collector voltages are $V_{C1}=V_{C2}=V_{CC}-I_C R_C$. For the transistors to stay active, $V_C>V_B-0.4\,\text{V}$ or so; in this design the collectors sit around 7 V, comfortably active.

**Small-signal parameters.** For each side, $g_m=I_C/V_T$, $r_\pi=\beta/g_m$, $r_o=V_A/I_C$.

**Differential half-circuit.** For a pure differential input, the emitter node is a virtual ground. Each side sees the full differential input across its base-emitter junction, but the current changes by only half the total. The differential output is

$A_{dm}=\frac{v_{c1}-v_{c2}}{v_{id}}=-g_m\left(R_C\parallel r_o\right).$

The single-ended output is half of that:

$A_{dm,se}=\frac{v_{c1}}{v_{id}}=-\frac{g_m}{2}\left(R_C\parallel r_o\right).$

**Common-mode gain.** For a common-mode input $v_{cm}$, both transistors move together. The tail resistor carries twice the emitter current change, so the emitter voltage follows the input with a divider. To first order,

$A_{cm,se}=\frac{v_{c1}}{v_{cm}}\approx-\frac{R_C}{2R_{EE}}.$

**CMRR.**

$\text{CMRR}_{dm}=\left|\frac{A_{dm}}{A_{cm,se}}\right|\approx2g_mR_{EE}, \qquad \text{CMRR}_{se}=\left|\frac{A_{dm,se}}{A_{cm,se}}\right|\approx g_mR_{EE}.$

The factor of two is a definition issue, not physics. State which gain you are using before comparing numbers.

**Input and output resistance.**

$R_{in,dm}=2r_\pi, \qquad R_{out}=R_C\parallel r_o \quad\text{(each collector)}.$

The common-mode input resistance is much larger, roughly $(\beta+1)(2R_{EE}+r_\pi)$.

**Assumptions:** matched transistors, active region, small signal, $R_{EE}\gg1/g_m$, $r_o$ included in the differential gain but neglected in the simple common-mode formula.

### 3. Worked numerical example

$V_{CC}=+12\,\text{V}$, $V_{EE}=-12\,\text{V}$, $R_C=4.7\,\text{k}\Omega$, $R_{EE}=5.6\,\text{k}\Omega$, $V_{B1}=V_{B2}=0\,\text{V}$.

Reference operating point:

- $I_{EE}=2.007\,\text{mA}$
- $I_C=1.004\,\text{mA}$ per side
- $V_{C1}=V_{C2}=7.282\,\text{V}$
- $V_E=-0.653\,\text{V}$
- $V_{CE}=7.936\,\text{V}$

Small-signal parameters:

- $g_m=38.80\,\text{mS}$
- $r_\pi=2.577\,\text{k}\Omega$
- $r_o=99.6\,\text{k}\Omega$

Gains:

$A_{dm}=-38.80\,\text{m}\left(4.7\,\text{k}\parallel99.6\,\text{k}\right)=-174.0.$

The reference simulation gives $-174.03$ for the differential output. The single-ended gain is $-87.0$; the reference gives $-87.22$.

$A_{cm,se}\approx-\frac{4.7\,\text{k}}{2(5.6\,\text{k})}=-0.420.$

The reference gives $-0.414$; the difference is the finite $r_o$ and the exact tail current.

CMRR:

$\text{CMRR}_{dm}=\frac{174.0}{0.414}=420\quad(52.5\,\text{dB}),$

$\text{CMRR}_{se}=\frac{87.2}{0.414}=210.6\quad(46.5\,\text{dB}).$

Input and output resistance:

$R_{in,dm}=2(2.577\,\text{k})=5.15\,\text{k}\Omega, \qquad R_{out}=4.7\,\text{k}\parallel99.6\,\text{k}=4.49\,\text{k}\Omega.$

**Predicted summary:**

| Quantity | Predicted | Reference sim | Difference |
|---|---|---|---|
| $I_{EE}$ | 2.01 mA | 2.007 mA | — |
| $I_C$ | 1.00 mA | 1.004 mA | — |
| $V_C$ | 7.28 V | 7.282 V | — |
| $V_E$ | −0.65 V | −0.653 V | — |
| $g_m$ | 38.8 mS | 38.80 mS | — |
| $A_{dm}$ | −174.0 | −174.03 | — |
| $A_{dm,se}$ | −87.0 | −87.22 | <1% |
| $A_{cm,se}$ | −0.420 | −0.414 | 1.5% |
| CMRR$_{dm}$ | 420 (52.5 dB) | 420 (52.5 dB) | — |
| CMRR$_{se}$ | 210 (46.5 dB) | 210.6 (46.5 dB) | — |
| $R_{in,dm}$ | 5.15 kΩ | — | — |
| $R_{out}$ | 4.49 kΩ | — | — |

### 4. Circuit

**Differential drive (`diffpair.cir`):**

```ngspice
* Lesson 22 BJT differential pair, differential drive
VCC vcc 0 DC 12
VEE vee 0 DC -12
V1  in1 0 DC 0 AC 1
V2  in2 0 DC 0 AC 0
RC1 vcc c1 4.7k
RC2 vcc c2 4.7k
Q1  c1 in1 e QN3904
Q2  c2 in2 e QN3904
REE e vee 5.6k
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
.control
op
print all
ac dec 100 10 10Meg
setplot ac1
wrdata diffpair_ac.txt v(c1) v(c2) v(e)
.endc
.end
```

![Schematic — Lesson 22: BJT differential pair, differential drive](../figures/lesson22-bjt-differential-pair-differential-drive.png)

![Plot — BJT differential pair, differential drive](../graphs/diffpair_ac.png)

**Common-mode drive (`diffpair_cm.cir`):** the same circuit with `V2` changed to `AC 1`:

```ngspice
V1  in1 0 DC 0 AC 1
V2  in2 0 DC 0 AC 1
```

The differential output is $v(c1)-v(c2)$; the common-mode output is either $v(c1)$ or $v(c2)$ (they should be equal by symmetry).

**DC transfer (`diffpair_dc.cir`):** remove the `AC` values, sweep one input, and plot the differential output:

```ngspice
V1  in1 0 DC 0
V2  in2 0 DC 0
...
.control
dc V1 -0.1 0.1 0.001
setplot dc1
wrdata diffpair_dc.txt v(c1) v(c2)
.endc
```

### 5. Analysis commands

Run `ngspice -b diffpair.cir`. Check that $V_C\approx7.28\,\text{V}$ and $V_E\approx-0.65\,\text{V}$. At 1 kHz, the differential output should be about $-174$ for a 1 V differential input. The single-ended output is about $-87$.

Run `diffpair_cm.cir`. The common-mode output should be about $-0.414$ for a 1 V common-mode input. Compute CMRR using the same definition for both runs:

$\text{CMRR}=\left|\frac{v_{c1}-v_{c2}}{v_{c1}}\right|_{\text{differential}} \div \left|\frac{v_{c1}}{v_{cm}}\right|.$

Then run `diffpair_dc.cir` and plot $v(c1)-v(c2)$ versus $V_1$. The curve is a hyperbolic tangent. The linear range is only a few tens of millivolts; beyond that, one transistor takes most of the tail current and the output limits. This is why differential pairs are often preceded by an attenuator or used with feedback.

Finally, increase $R_{EE}$ to $56\,\text{k}\Omega$. The tail current drops by roughly 10x, so the gain and bias change. To keep the same current, increase the negative supply or reduce $R_{EE}$; a resistor tail cannot independently set current and output resistance. That is the motivation for a current-source tail.

### 6. Comparison table

| Quantity | Predicted | Reference sim | Your sim |
|---|---|---|---|
| $I_{EE}$ | 2.01 mA | 2.007 mA | |
| $I_C$ | 1.00 mA | 1.004 mA | |
| $A_{dm}$ | −174.0 | −174.03 | |
| $A_{dm,se}$ | −87.0 | −87.22 | |
| $A_{cm,se}$ | −0.420 | −0.414 | |
| CMRR$_{dm}$ | 420 (52.5 dB) | 420 (52.5 dB) | |
| CMRR$_{se}$ | 210 (46.5 dB) | 210.6 (46.5 dB) | |
| $R_{in,dm}$ | 5.15 kΩ | — | |
| $R_{out}$ | 4.49 kΩ | — | |

### 7. Numericals to solve

**Problem 1.** Design a BJT differential pair with $I_{EE}=4\,\text{mA}$, $V_{CC}=+12\,\text{V}$, $V_{EE}=-12\,\text{V}$, $R_C=2.2\,\text{k}\Omega$. Choose $R_{EE}$. Calculate $A_{dm}$, $A_{cm}$, and CMRR. Simulate.

**Problem 2.** Increase $R_{EE}$ from $5.6\,\text{k}\Omega$ to $56\,\text{k}\Omega$. Calculate the new bias current, gain, and CMRR. Simulate. What is the trade-off? (Hint: the tail current and the tail resistance are coupled.)

**Problem 3.** Replace $R_{EE}$ with an ideal $2\,\text{mA}$ current source. Simulate the differential and common-mode gains. Compare the CMRR with the resistor-tail result. Why is the current source better?

**Problem 4.** Apply a $100\,\text{mV}$ differential step to the pair. Simulate the transient and find the output settling and the point where the pair leaves its linear range. Compare with the DC transfer curve.

**Problem 5.** Make $R_{C2}$ 5% larger than $R_{C1}$. Predict the input offset voltage and the CMRR. Simulate. This is the subject of Lesson 24.

> **Trap to avoid:** differential gain and single-ended gain differ by a factor of two. CMRR depends on which one you use. Write down the definition before comparing numbers; a “6 dB discrepancy” is often just a single-ended versus differential definition.

---

# Lesson 23 — MOSFET Differential Pair and Active Load

**Razavi *Fundamentals* §10.3–§10.4.** S&S §8.6.

### 1. Concept

The MOSFET differential pair is the input stage of a CMOS op-amp. With a resistor load it behaves like the BJT pair: the difference input steers the tail current, and the output difference is proportional to the input difference. With an active load (a PMOS current mirror), the mirror converts the differential current to a single-ended output and presents a high output resistance. The gain jumps by roughly the ratio of the active-load resistance to the resistor load.

The active-load pair is also the first high-impedance node in an op-amp. That is good for gain and bad for DC bias: without common-mode feedback, the output operating point is undefined. In simulation, a large bias resistor is enough to define it; in a real circuit, a bias servo or common-mode feedback is required.

### 2. Hand derivation

**Bias with a tail resistor.** For a single-supply NMOS pair with the sources at $V_S$ and a tail resistor $R_{TAIL}$ to ground:

$I_{EE}=\frac{V_S}{R_{TAIL}}, \qquad I_{D1}=I_{D2}=\frac{I_{EE}}{2}.$

The gate bias is $V_G=V_S+V_{GS}$. For a given $I_D$, the square-law model gives

$V_{GS}=V_{TH}+\sqrt{\frac{2I_D}{K}}, \qquad g_m=\sqrt{2KI_D}, \qquad r_o=\frac{1}{\lambda I_D}.$

The body effect raises $V_{TH}$ when the source is above the body; use the model's $g_{mb}$ for the small-signal calculation.

**Resistor load.**

$A_{dm}=-g_m\left(R_D\parallel r_o\right), \qquad A_{dm,se}=-\frac{g_m}{2}\left(R_D\parallel r_o\right),$

$A_{cm,se}\approx-\frac{R_D}{2R_{TAIL}}, \qquad \text{CMRR}_{dm}\approx2g_mR_{TAIL}.$

**Active load.** The PMOS mirror copies the current from $M_1$'s branch to $M_2$'s branch. For a differential input, the mirror adds the two current changes at the output, so the output current is $g_m v_{id}$ rather than $g_m v_{id}/2$. The output resistance is $r_{o,n}\parallel r_{o,p}$, and

$A_{dm}=g_m\left(r_{o,n}\parallel r_{o,p}\right).$

This is the same form as a CS stage with a current-source load, but the transconductance is the full $g_m$ because the mirror converts the differential current to single-ended.

**Input and output resistance.** The gate input resistance is essentially infinite at low frequency. The resistor-load output resistance is $R_D\parallel r_o$; the active-load output resistance is $r_{o,n}\parallel r_{o,p}$.

**Assumptions:** matched devices, saturation, body effect included, mirror ideal, $R_{TAIL}$ large enough that the tail is a reasonable current source.

### 3. Worked numerical example

**Part A — resistor load.** $V_{DD}=12\,\text{V}$, $V_1=V_2=4\,\text{V}$ DC, $R_D=4.7\,\text{k}\Omega$, $R_{TAIL}=1\,\text{k}\Omega$.

Reference operating point:

- $V_S=2.031\,\text{V}$
- $I_D=1.016\,\text{mA}$ per side
- $V_D=7.226\,\text{V}$
- $V_{GS}=1.967\,\text{V}$ (including body effect)
- $g_m=34.46\,\text{mS}$
- $r_o=57.5\,\text{k}\Omega$

Gains:

$A_{dm}=-34.46\,\text{m}\left(4.7\,\text{k}\parallel57.5\,\text{k}\right)=-149.7.$

The reference gives $-144.85$ for the differential output. The single-ended gain is $-72.4$, and the reference gives $-72.4$.

$A_{cm,se}\approx-\frac{4.7\,\text{k}}{2(1\,\text{k})}=-2.35.$

The reference gives $-2.012$; the difference is the finite $r_o$ and the body effect.

$\text{CMRR}_{dm}\approx\frac{149.7}{2.012}=74.4\quad(37.4\,\text{dB}).$

The reference gives $144.85/2.012=72.0$ (37.1 dB). The CMRR is much lower than the BJT pair because the tail resistor is only $1\,\text{k}\Omega$; a better tail current source is needed.

**Part B — active load.** The same diff pair with a PMOS mirror. Reference operating point:

- $V_{D1}=V_{D2}=10.437\,\text{V}$
- $I_D=1.016\,\text{mA}$ per side
- $g_{m,n}=34.46\,\text{mS}$, $r_{o,n}=57.5\,\text{k}\Omega$
- $g_{m,p}=32.38\,\text{mS}$, $r_{o,p}=50.7\,\text{k}\Omega$

Gain:

$A_{dm}=34.46\,\text{m}\left(57.5\,\text{k}\parallel50.7\,\text{k}\right)=927.$

The reference gives $928$. The output resistance is $57.5\,\text{k}\parallel50.7\,\text{k}=26.9\,\text{k}\Omega$. The active-load gain is about 6.4x the resistor-load differential gain because the load resistance is 6.2x higher and the mirror doubles the effective transconductance.

**Predicted summary:**

| Quantity | Predicted | Reference sim | Difference |
|---|---|---|---|
| $I_D$ (each) | 1.02 mA | 1.016 mA | — |
| $V_S$ | 2.03 V | 2.031 V | — |
| $V_D$ (resistor load) | 7.23 V | 7.226 V | — |
| $g_m$ | 34.5 mS | 34.46 mS | — |
| $r_o$ | 57.5 kΩ | 57.5 kΩ | — |
| $A_{dm}$ (resistor) | −149.7 | −144.85 | 3% |
| $A_{cm,se}$ (resistor) | −2.35 | −2.012 | 15% |
| CMRR$_{dm}$ (resistor) | 74.4 (37.4 dB) | 72.0 (37.1 dB) | 3% |
| $A_{dm}$ (active) | 927 | 928 | <1% |
| $R_{out}$ (active) | 26.9 kΩ | — | — |

### 4. Circuit

**Resistor-loaded pair (`mos_diffpair.cir`):**

```ngspice
* Lesson 23 MOS differential pair, resistor load
VDD vdd 0 DC 12
V1  in1 0 DC 4 AC 0.5
V2  in2 0 DC 4 AC -0.5
RD1 vdd d1 4.7k
RD2 vdd d2 4.7k
M1  d1 in1 s 0 MNMOS
M2  d2 in2 s 0 MNMOS
RTAIL s 0 1k
.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.control
op
print all
ac dec 100 10 10Meg
setplot ac1
wrdata mos_diffpair_ac.txt v(d1) v(d2) v(s)
.endc
.end
```

![Schematic — Lesson 23: MOS differential pair, resistor load](../figures/lesson23-mos-differential-pair-resistor-load.png)

![Plot — MOS differential pair, resistor load](../graphs/mos_diffpair_ac.png)

**Common-mode drive:** change both AC sources to `AC 1` and measure $v(d1)$.

**Active-load pair (`mos_diffpair_al.cir`):**

```ngspice
* Lesson 23 MOS differential pair, PMOS active load
VDD vdd 0 DC 12
V1  in1 0 DC 4 AC 0.5
V2  in2 0 DC 4 AC -0.5
M1  d1 in1 s 0 MNMOS
M2  d2 in2 s 0 MNMOS
M3  d1 d1 vdd vdd MPPMOS
M4  d2 d1 vdd vdd MPPMOS
RTAIL s 0 1k
RBIAS d2 0 1G
.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.control
op
print all
ac dec 100 10 10Meg
setplot ac1
wrdata mos_diffpair_al_ac.txt v(d2) v(d1) v(s)
.endc
.end
```

![Schematic — Lesson 23: MOS differential pair, PMOS active load](../figures/lesson23-mos-differential-pair-pmos-active-load.png)

![Plot — MOS differential pair, PMOS active load](../graphs/mos_diffpair_al_ac.png)

`RBIAS` is a 1 GΩ simulation helper. It draws almost no current at DC and is an open at signal frequencies, but it defines the output node's DC solution. Without it, the active-load output is a high-impedance node with no DC feedback and ngspice may find a rail. In a real IC, common-mode feedback or a bias servo does this job. Do not pretend the 1 GΩ resistor is a real component.

### 5. Analysis commands

Run `mos_diffpair.cir`. Check $V_S\approx2.03\,\text{V}$ and $V_D\approx7.23\,\text{V}$. At 1 kHz, the differential output should be about $-145$; the single-ended output is about $-72.4$.

Run the common-mode version. The common-mode output should be about $-2.0$. Compute CMRR with the same definition as Lesson 22. It should be only about 37 dB — much worse than the BJT pair's 52 dB, because the tail resistor is only $1\,\text{k}\Omega$.

Run `mos_diffpair_al.cir`. The output should sit near $10.44\,\text{V}$ and the gain should be about 928. The first-stage output is now a high-impedance node; this is the node that will become the input of the second stage in Lesson 25.

Then increase $R_{TAIL}$ to $10\,\text{k}\Omega$ and readjust $V_{CM}$ to keep $I_D$ near $1\,\text{mA}$. The CMRR should improve, but the required $V_S$ and $V_{CM}$ change. This is the coupling between bias and CMRR that a current-source tail solves.

### 6. Comparison table

| Quantity | Predicted | Reference sim | Your sim |
|---|---|---|---|
| $I_D$ (each) | 1.02 mA | 1.016 mA | |
| $V_S$ | 2.03 V | 2.031 V | |
| $V_D$ (resistor) | 7.23 V | 7.226 V | |
| $A_{dm}$ (resistor) | −149.7 | −144.85 | |
| $A_{cm,se}$ (resistor) | −2.35 | −2.012 | |
| CMRR$_{dm}$ (resistor) | 74.4 (37.4 dB) | 72.0 (37.1 dB) | |
| $A_{dm}$ (active) | 927 | 928 | |
| $R_{out}$ (active) | 26.9 kΩ | — | |

### 7. Numericals to solve

**Problem 1.** Design a resistor-loaded MOS differential pair with $I_D=2\,\text{mA}$ per side, $V_{DD}=12\,\text{V}$, $R_D=2.2\,\text{k}\Omega$, $V_{CM}=4\,\text{V}$. Choose $R_{TAIL}$ and verify saturation. Calculate $A_{dm}$, $A_{cm}$, and CMRR. Simulate.

**Problem 2.** Design an active-load version at the same current. Calculate $A_{dm}$ and $R_{out}$ using $r_{o,n}=r_{o,p}=25\,\text{k}\Omega$. Simulate with a bias helper. Compare with the resistor-loaded gain.

**Problem 3.** Increase $R_{TAIL}$ from $1\,\text{k}\Omega$ to $10\,\text{k}\Omega$. What happens to $V_S$, $I_D$, and CMRR? Simulate. Why can't you simply increase $R_{TAIL}$ without changing the gate bias?

**Problem 4.** Tie the bodies of $M_1$ and $M_2$ to their sources instead of ground. How does $V_{TH}$ change? How does the gain change? Simulate.

**Problem 5.** Make the PMOS mirror 10% mismatched (`Kp=0.45` for $M_4$). Predict the output DC offset and the gain. Simulate. What does this tell you about the need for matching in an active-load pair?

> **Trap to avoid:** the active-load output is a high-impedance node. If you simulate it without a DC bias helper, the operating point can rail. That is not a bug in the amplifier; it is an undefined DC operating point without common-mode feedback. Add the helper, then measure the AC gain.

---

# Lesson 24 — Offset, Mismatch, and CMRR

**Razavi *Fundamentals* §10.4–§10.5.** S&S §8.7.

### 1. Concept

A real differential pair is not perfectly matched. Collector resistors differ, $V_{BE}$ differs, $\beta$ differs, and device dimensions differ. These mismatches produce an input-referred offset: the differential input you must apply to make the output zero. They also degrade CMRR, because the same mismatch that breaks the differential balance also breaks the common-mode rejection.

The other limit on CMRR is the tail current source. A resistor tail is a poor current source; a transistor current source with emitter degeneration is a much better one. This lesson measures both effects and shows how to design for them.

### 2. Hand derivation

**Offset from collector-resistor mismatch.** At balance, $I_{C1}R_{C1}=I_{C2}R_{C2}$. For a small relative mismatch $\Delta R_C/R_C$,

$\frac{\Delta I_C}{I_C}\approx\frac{\Delta R_C}{R_C}.$

Referred to the input, $\Delta I_C=g_m V_{OS}$, so

$V_{OS}\approx\frac{I_C}{g_m}\frac{\Delta R_C}{R_C}=V_T\frac{\Delta R_C}{R_C}.$

For a 1% mismatch and $V_T=25.85\,\text{mV}$, $V_{OS}\approx0.2585\,\text{mV}$. This is a systematic offset; the sign depends on which resistor is larger.

**Offset from $V_{BE}$ mismatch.** If the two base-emitter voltages differ by $\Delta V_{BE}$, the input offset is simply

$V_{OS}=\Delta V_{BE}.$

A 1 mV $V_{BE}$ mismatch gives a 1 mV offset — about four times larger than a 1% resistor mismatch.

**Offset from $\beta$ mismatch.** With equal collector resistors, a relative $\beta$ mismatch $\Delta\beta/\beta$ produces a base-current mismatch. To first order,

$V_{OS}\approx V_T\frac{\Delta\beta}{\beta}.$

This is usually smaller than a $V_{BE}$ mismatch, but it matters at low bias currents.

**CMRR with a resistor tail.** For a single-ended output,

$A_{cm,se}\approx-\frac{R_C}{2R_{EE}}, \qquad \text{CMRR}_{dm}\approx2g_mR_{EE}.$

For $R_{EE}=5.6\,\text{k}\Omega$ and $g_m=38.8\,\text{mS}$, the differential CMRR is about $2(38.8\,\text{m})(5.6\,\text{k})=434$ (52.7 dB). The reference simulation gives 420 (52.5 dB). Good.

**CMRR with a current-source tail.** Replace $R_{EE}$ with a transistor current source. Its output resistance is not simply $r_o(1+g_mR_E)$: the base divider resistance $R_B$ is comparable to $r_\pi$, so the emitter degeneration is partly lost. With the base at AC ground through $R_B$,

$R_{out,tail}\approx r_o\frac{1+\beta R_E/(r_\pi+R_B)}{1+R_E/(r_\pi+R_B)}.$

Then

$\text{CMRR}_{dm}\approx2g_mR_{out,tail},$

where $g_m$ is the input-pair transconductance, not the tail transistor's.

With $I_{TAIL}=1.96\,\text{mA}$, the input pair has $g_m=37.6\,\text{mS}$. The tail device has $r_o=56.0\,\text{k}\Omega$, $r_\pi=1.45\,\text{k}\Omega$, $g_m=75.8\,\text{mS}$, and $R_B=68\,\text{k}\parallel10\,\text{k}=8.68\,\text{k}\Omega$. For $R_E=360\,\Omega$:

$R_{out,tail}\approx56\,\text{k}\frac{1+100(360)/(10.13\,\text{k})}{1+360/(10.13\,\text{k})}\approx246\,\text{k}\Omega.$

A DC sweep of the tail alone gives $267\,\text{k}\Omega$; the simple formula is within 8%. Using $267\,\text{k}\Omega$,

$\text{CMRR}_{dm}\approx2(37.6\,\text{m})(267\,\text{k})\approx20{,}100\quad(86.0\,\text{dB}).$

The reference simulation gives 20,268 (86.1 dB). The improvement over the resistor tail is about 48x (33 dB).

**Assumptions:** small mismatch, active region, matched devices otherwise, tail current source output resistance much larger than $1/g_m$.

### 3. Worked numerical example

**Part A — 1% collector-resistor mismatch.** Use the Lesson 22 pair with $R_{C1}=4.7\,\text{k}\Omega$ and $R_{C2}=4.747\,\text{k}\Omega$. The reference operating point is $V_{C1}=7.2815\,\text{V}$, $V_{C2}=7.2363\,\text{V}$, with the same tail current. Sweeping $V_1$ from $-5\,\text{mV}$ to $+5\,\text{mV}$ and finding the zero crossing of $v(c1)-v(c2)$ gives

$V_{OS}=+0.2584\,\text{mV}.$

The hand formula gives $25.85\,\text{mV}\times0.01=0.2585\,\text{mV}$. The agreement is excellent because the mismatch is small and the pair is otherwise matched.

**Part B — CMRR with a resistor tail.** Reference values:

- $A_{dm}=-174.03$ (differential output)
- $A_{dm,se}=-87.22$
- $A_{cm,se}=-0.4141$

$\text{CMRR}_{dm}=\frac{174.03}{0.4141}=420\quad(52.5\,\text{dB}),$

$\text{CMRR}_{se}=\frac{87.22}{0.4141}=210.6\quad(46.5\,\text{dB}).$

**Part C — CMRR with a current-source tail.** Replace $R_{EE}$ with $Q_3$, $R_5=68\,\text{k}\Omega$, $R_6=10\,\text{k}\Omega$, and $R_{E3}=360\,\Omega$. Reference values:

- $I_{TAIL}\approx1.96\,\text{mA}$
- $A_{dm,se}=-84.39$
- $A_{cm,se}=-0.008325$

$\text{CMRR}_{se}=\frac{84.39}{0.008325}=10{,}134\quad(80.1\,\text{dB}),$

$\text{CMRR}_{dm}=\frac{168.76}{0.008325}=20{,}268\quad(86.1\,\text{dB}).$

The differential gain is slightly lower than the resistor-tail case because the tail current and bias point shifted; the CMRR is dramatically higher.

**Predicted summary:**

| Quantity | Predicted | Reference sim | Difference |
|---|---|---|---|
| $V_{OS}$ (1% $R_C$) | 0.2585 mV | 0.2584 mV | <1% |
| $A_{dm}$ (resistor tail) | −174.0 | −174.03 | — |
| $A_{cm,se}$ (resistor tail) | −0.420 | −0.4141 | 1.5% |
| CMRR$_{dm}$ (resistor tail) | 434 (52.7 dB) | 420 (52.5 dB) | 3% |
| CMRR$_{se}$ (resistor tail) | 217 (46.7 dB) | 210.6 (46.5 dB) | 3% |
| CMRR$_{dm}$ (current source) | 20,100 (86.0 dB) | 20,268 (86.1 dB) | <1% |
| CMRR$_{se}$ (current source) | 10,050 (80.0 dB) | 10,134 (80.1 dB) | <1% |

### 4. Circuit

**Offset measurement (`diff_offset.cir`):** the Lesson 22 pair with a 1% collector-resistor mismatch.

```ngspice
* Lesson 24 offset from 1% RC mismatch
VCC vcc 0 DC 12
VEE vee 0 DC -12
V1  in1 0 DC 0
V2  in2 0 DC 0
RC1 vcc c1 4.7k
RC2 vcc c2 4.747k
Q1  c1 in1 e QN3904
Q2  c2 in2 e QN3904
REE e vee 5.6k
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
.control
op
print all
dc V1 -5m 5m 0.01m
setplot dc1
wrdata diff_offset_dc.txt v(c1) v(c2)
.endc
.end
```

![Schematic — Lesson 24: offset from 1% RC mismatch](../figures/lesson24-offset-from-1-rc-mismatch.png)

![Plot — Offset from 1% RC mismatch](../graphs/diff_offset_dc.png)

The `wrdata` columns are `V1, v(c1), V1, v(c2)`. Compute the difference and interpolate the zero crossing.

**CMRR with a resistor tail (`diff_cmrr_res.cir`):** the Lesson 22 pair. Run it twice: once with `V1 AC 1, V2 AC 0` for the differential gain, and once with `V1 AC 1, V2 AC 1` for the common-mode gain. Use the same output definition in both runs.

**CMRR with a current-source tail (`diff_cmrr_cs.cir`):**

```ngspice
* Lesson 24 CMRR with a current-source tail
VCC vcc 0 DC 12
VEE vee 0 DC -12
V1  in1 0 DC 0 AC 1
V2  in2 0 DC 0 AC 0
RC1 vcc c1 4.7k
RC2 vcc c2 4.7k
Q1  c1 in1 e QN3904
Q2  c2 in2 e QN3904
Q3  e b3 e3 QN3904
R5  0 b3 68k
R6  b3 vee 10k
RE3 e3 vee 360
.model QN3904 NPN(Is=1e-14 Bf=100 Vaf=100 Rb=10 Rc=1
+ Cje=8p Mje=0 Cjc=4p Mjc=0 Tf=300p)
.control
op
print all
ac dec 100 10 10Meg
setplot ac1
wrdata diff_cmrr_cs_ac.txt v(c1) v(c2) v(e)
.endc
.end
```

![Schematic — Lesson 24: CMRR with a current-source tail](../figures/lesson24-cmrr-with-a-current-source-tail.png)

![Plot — CMRR with a current-source tail](../graphs/diff_cmrr_cs_ac.png)

For the common-mode run, set both AC sources to 1. The current-source base divider sets $V_{B3}\approx-10.6\,\text{V}$; the emitter resistor sets the tail current. The $Q_3$ output resistance is boosted by $R_{E3}$, which is why the CMRR improves so much.

### 5. Analysis commands

**Offset.** Run the DC sweep and export the data. In Python:

```python
import numpy as np
d = np.loadtxt("diff_offset_dc.txt")
v = d[:, 0]
diff = d[:, 1] - d[:, 3]   # v(c1) - v(c2)
for i in range(len(v) - 1):
    if diff[i] * diff[i+1] <= 0:
        vos = v[i] - diff[i] * (v[i+1] - v[i]) / (diff[i+1] - diff[i])
        print("Vos =", vos)
        break
```

You should get about $+0.258\,\text{mV}$. Then change $R_{C2}$ to $4.747\,\text{k}\Omega$ (0.1%) and $5.0\,\text{k}\Omega$ (about 6%); the offset should scale linearly with the mismatch until the pair leaves its linear range.

**CMRR.** Run the differential and common-mode cases. Compute

$\text{CMRR}_{se}=\left|\frac{v(c1)_{\text{diff}}}{v(c1)_{\text{cm}}}\right|.$

For the differential case, the input is 1 V differential; for the common-mode case, the input is 1 V common mode. Do not mix single-ended and differential gains.

**Current-source tail.** Sweep $R_{E3}$ from 0 to $1\,\text{k}\Omega$. As $R_{E3}$ increases, the tail current drops and the current-source output resistance rises. There is a trade-off: higher $R_{E3}$ improves CMRR but consumes headroom and reduces the available tail current. Plot CMRR versus $R_{E3}$ and find a reasonable operating point.

**Mismatch.** Add a 1 mV series voltage source in one base to model a $V_{BE}$ mismatch. Measure the offset. Compare with the resistor mismatch case; the $V_{BE}$ mismatch is much more important.

### 6. Comparison table

| Quantity | Predicted | Reference sim | Your sim |
|---|---|---|---|
| $V_{OS}$ (1% $R_C$) | 0.2585 mV | 0.2584 mV | |
| CMRR$_{dm}$ (resistor tail) | 434 (52.7 dB) | 420 (52.5 dB) | |
| CMRR$_{se}$ (resistor tail) | 217 (46.7 dB) | 210.6 (46.5 dB) | |
| CMRR$_{dm}$ (current source) | 20,100 (86.0 dB) | 20,268 (86.1 dB) | |
| CMRR$_{se}$ (current source) | 10,050 (80.0 dB) | 10,134 (80.1 dB) | |
| Tail current (current source) | 1.96 mA | 1.96 mA | |

### 7. Numericals to solve

**Problem 1.** Design a BJT differential pair with CMRR $>80\,\text{dB}$ using a current-source tail. Choose $R_{E3}$ and the base divider. Calculate the tail current, $R_{out,tail}$, and CMRR. Simulate.

**Problem 2.** For a 1% collector-resistor mismatch, calculate $V_{OS}$. Repeat for 0.1% and 5%. Plot $V_{OS}$ versus mismatch. Simulate each and compare.

**Problem 3.** Add a 2 mV $V_{BE}$ mismatch. Calculate and simulate the input offset. Which mismatch dominates: 1% resistors or 2 mV $V_{BE}$?

**Problem 4.** Compare the CMRR of three tails: a $5.6\,\text{k}\Omega$ resistor, a simple current source ($R_{E3}=0$), and a degenerated current source ($R_{E3}=360\,\Omega$). Tabulate the results. What is the cost of each?

**Problem 5.** Remove the current-source base bypass capacitor (if your version has one) or add a 1 kΩ resistor in series with the base bias. Predict the CMRR and bias. Simulate. What is the symptom of a poorly bypassed current-source base?

> **Trap to avoid:** a resistor tail is not a current source. Its CMRR is set by $R_{EE}$, and $5.6\,\text{k}\Omega$ gives only about 52 dB. A current source with emitter degeneration can give 80–90 dB, but it costs headroom and design effort. Also, a 1 mV $V_{BE}$ mismatch is a 1 mV input offset — much larger than a 1% resistor mismatch.

---

# Lesson 25 — Two-Stage Op-Amp: Architecture, Gain, and Miller Compensation

**Razavi *Fundamentals* §9.5, §12.1–§12.3.** S&S §9.1–9.3.

### 1. Concept

A two-stage op-amp is the smallest complete op-amp architecture: a differential input stage for high input impedance and common-mode rejection, followed by a common-source stage for additional gain and output swing. The first stage is the active-load differential pair from Lesson 23. The second stage is a common-source amplifier with a current-source load. A Miller capacitor from the first-stage output to the op-amp output sets the dominant pole and makes the closed-loop response stable.

The design is a study in trade-offs: gain versus bandwidth, bandwidth versus phase margin, slew rate versus compensation capacitor, and output swing versus bias current. This lesson builds one working op-amp, measures its open-loop gain and unity-gain bandwidth, compensates it, and checks the unity-gain step response.

### 2. Hand derivation

**First stage.** The active-load differential pair has

$A_1=g_{m1}\left(r_{o,n}\parallel r_{o,p}\right), \qquad R_1=r_{o,n}\parallel r_{o,p}.$

**Second stage.** The common-source stage has

$A_2=g_{m2}\left(r_{o,n}\parallel r_{o,p}\right), \qquad R_2=r_{o,n}\parallel r_{o,p}.$

**Total open-loop gain.**

$A_0=A_1A_2.$

**Miller compensation.** Connect $C_C$ from the first-stage output (the high-impedance node) to the op-amp output. The Miller multiplication makes the first-stage pole

$f_{p1}\approx\frac{1}{2\pi R_1C_C A_2}.$

The unity-gain frequency is approximately

$\text{UGF}\approx\frac{g_{m1}}{2\pi C_C}.$

The second pole is set by the load capacitance and the second-stage transconductance:

$f_{p2}\approx\frac{g_{m2}}{2\pi C_L}.$

For a 45° phase margin, $f_{p2}$ should be at least the UGF; for 60°, put it a few times higher. A nulling resistor $R_Z\approx1/g_{m2}$ in series with $C_C$ moves the right-half-plane zero to infinity and improves the phase margin.

**Slew rate.** The tail current charges the compensation capacitor:

$\text{SR}=\frac{I_{tail}}{C_C}.$

This is the large-signal limit; the small-signal bandwidth can be much higher.

**Output swing.** The output stage can swing between the saturation voltage of the NMOS current sink and $V_{DD}$ minus the saturation voltage of the PMOS current source. The input common-mode range is set by the input pair and the tail current source.

**Assumptions:** all devices in saturation, balanced bias, $C_C$ dominates the first pole, $R_Z$ cancels the RHP zero, $C_L$ sets the second pole.

### 3. Worked numerical example

$V_{DD}=12\,\text{V}$, $I_{tail}=2\,\text{mA}$, $I_{D1}=I_{D2}=1\,\text{mA}$, $I_{D5}=I_{D6}=1\,\text{mA}$, $C_C=1\,\text{nF}$, $R_Z=31\,\Omega$, $C_L=10\,\text{pF}$.

Reference operating point:

- $V_{D1}=V_{D2}=10.437\,\text{V}$
- $V_{out}=5.989\,\text{V}$
- $V_S=2.033\,\text{V}$
- $V_{BIAS}=1.563\,\text{V}$

First stage:

- $g_{m1}=34.46\,\text{mS}$
- $r_{o,n}=57.5\,\text{k}\Omega$
- $r_{o,p}=50.7\,\text{k}\Omega$
- $R_1=26.9\,\text{k}\Omega$
- $A_1=34.46\,\text{m}(26.9\,\text{k})=927$

Second stage:

- $g_{m2}=32.38\,\text{mS}$
- $R_2=26.9\,\text{k}\Omega$
- $A_2=32.38\,\text{m}(26.9\,\text{k})=872$

Total:

$A_0=(927)(872)=808{,}000\quad(118.1\,\text{dB}).$

The reference simulation gives $827{,}700$ (118.4 dB) at 0.1 Hz. The difference is the exact bias and the finite output resistance of the current sources.

Compensation:

$f_{p1}=\frac{1}{2\pi(26.9\,\text{k})(1\,\text{n})(872)}=6.8\,\text{Hz},$

$\text{UGF}=\frac{34.46\,\text{m}}{2\pi(1\,\text{n})}=5.48\,\text{MHz}.$

The reference simulation gives a UGF of $5.49\,\text{MHz}$ with $R_Z=31\,\Omega$. The second pole is

$f_{p2}=\frac{32.38\,\text{m}}{2\pi(10\,\text{p})}=515\,\text{MHz},$

so the phase margin is comfortable. The reference phase margin is about 94.5°; the 85.5° figure is the phase lag relative to the inverting baseline, not the margin.

Slew rate:

$\text{SR}=\frac{2.03\,\text{mA}}{1\,\text{nF}}=2.03\,\text{V}/\mu\text{s}.$

The unity-gain step response in the reference run gives about $2.9\,\text{V}/\mu\text{s}$ for a 1 V step, because the tail current increases during the step. The output settles to 5.000 V by about $1.5\,\mu\text{s}$ with no overshoot.

**Predicted summary:**

| Quantity | Predicted | Reference sim | Difference |
|---|---|---|---|
| $A_1$ | 927 | — | — |
| $A_2$ | 872 | — | — |
| $A_0$ | 808k (118.1 dB) | 827.7k (118.4 dB) | 2% |
| $R_1$ | 26.9 kΩ | — | — |
| $f_{p1}$ | 6.8 Hz | — | — |
| UGF | 5.48 MHz | 5.49 MHz | <1% |
| $f_{p2}$ | 515 MHz | — | — |
| Phase margin | 94.5° | 94.5° (85.5° lag) | — |
| Slew rate | 2.03 V/µs | 2.89 V/µs | 30% |
| Settling (1 V step) | — | ~1.5 µs | — |

### 4. Circuit

**Open-loop op-amp (`opamp.cir`):**

```ngspice
* Lesson 25 two-stage CMOS op-amp, open loop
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
print all
ac dec 40 0.1 100Meg
setplot ac1
wrdata opamp_ac.txt v(out) v(d2)
.endc
.end
```

![Schematic — Lesson 25: two-stage CMOS op-amp, open loop](../figures/lesson25-two-stage-cmos-op-amp-open-loop.png)

![Plot — Two-stage CMOS op-amp, open loop](../graphs/opamp_ac.png)

`RBIAS` is a 1 GΩ simulation helper. It defines the output DC point without loading the signal. `RZ` is the nulling resistor; `CC` is the Miller compensation capacitor. The first-stage output is `d2`; the op-amp output is `out`.

**Unity-gain buffer (`opamp_buffer.cir`):**

```ngspice
* Lesson 25 two-stage CMOS op-amp, unity-gain step
VDD vdd 0 DC 12
VIN in2 0 PULSE(4 5 1u 10n 10n 10u 20u)
VREF ref 0 DC 4
M1  d1 out s 0 MNMOS
M2  d2 in2 s 0 MNMOS
M3  d1 d1 vdd vdd MPPMOS
M4  d2 d1 vdd vdd MPPMOS
M5  out d2 vdd vdd MPPMOS
M6  out nb 0 0 MNMOS
VBIAS nb 0 DC 1.5628
RTAIL s 0 1k
RSTART out ref 1meg
RZ  d2 nz 31
CC  nz out 1n
CL  out 0 10p
.model MNMOS NMOS(Vto=1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.model MPPMOS PMOS(Vto=-1.5 Kp=0.5 Lambda=0.02 Gamma=0.5 Phi=0.7)
.control
op
print all
tran 1n 5u
setplot tran1
wrdata opamp_buffer_tran.txt v(out) v(in2) v(d2)
.endc
.end
```

![Schematic — Lesson 25: two-stage CMOS op-amp, unity-gain step](../figures/lesson25-two-stage-cmos-op-amp-unity-gain-step.png)

![Plot — Two-stage CMOS op-amp, unity-gain step](../graphs/opamp_buffer_tran.png)

Two details matter here:

1. **Feedback polarity.** `in1` is the inverting input; connect the output to `in1`, and drive `in2`. If you connect feedback to `in2`, you get positive feedback and the output will rail.
2. **Startup.** The 1 MΩ resistor from `out` to the 4 V reference avoids the degenerate DC solution where `out` sits at 0 V and the second stage is off. In a real op-amp, the bias circuit guarantees startup. The resistor is a simulation helper, not a required external component.

### 5. Analysis commands

Run `ngspice -b opamp.cir`. Check the bias: `d1=d2≈10.44 V`, `out≈5.99 V`, `s≈2.03 V`, `nb≈1.56 V`. The open-loop gain at 0.1 Hz should be about 828k (118.4 dB). The gain rolls off at 20 dB/decade and crosses 0 dB at about 5.49 MHz. The absolute phase at the UGF should be about 94.5°. Because the DC phase is 180° (inverting), the loop phase is −85.5° and the phase margin is 94.5°; the 85.5° is the phase lag, not the margin. If the phase is near 0° at the UGF, the op-amp is unstable; check the compensation.

Run `ngspice -b opamp_buffer.cir`. The output should follow the 4 V to 5 V step and settle by about $1.5\,\mu\text{s}$. Measure the slew rate from the steepest part of the output. Compare with $I_{tail}/C_C$.

Then change `CC` to `100p` and `10n` and re-run the open-loop AC. At `100p`, the UGF moves to about 55 MHz; the phase margin is still acceptable with `RZ=31`, but the second pole starts to matter. At `10n`, the UGF drops to about 0.55 MHz and the slew rate drops to about 0.2 V/µs. Plot UGF and phase margin versus $C_C$.

Finally, change `CL` to `100p` and `1n` and re-run. The second pole moves down and the phase margin degrades. Find the largest $C_L$ that still gives a 60° phase margin. This is the capacitive-load limit of the op-amp.

### 6. Comparison table

| Quantity | Predicted | Reference sim | Your sim |
|---|---|---|---|
| $A_0$ | 808k (118.1 dB) | 827.7k (118.4 dB) | |
| UGF | 5.48 MHz | 5.49 MHz | |
| Phase margin | 94.5° | 94.5° (85.5° lag) | |
| Slew rate | 2.03 V/µs | 2.89 V/µs | |
| Settling (1 V step) | — | ~1.5 µs | |
| $V_{out}$ (open loop) | 5.99 V | 5.989 V | |
| $V_{D2}$ | 10.44 V | 10.437 V | |

### 7. Numericals to solve

**Problem 1.** Design a two-stage op-amp with $A_0>80\,\text{dB}$, UGF $=1\,\text{MHz}$, phase margin $>60^\circ$, and $C_L=10\,\text{pF}$. Choose $C_C$ and $R_Z$. Simulate and verify.

**Problem 2.** For the lesson op-amp, vary $C_C$ from $100\,\text{pF}$ to $10\,\text{nF}$. Plot UGF and phase margin versus $C_C$. Find the value that gives the best compromise between bandwidth and stability.

**Problem 3.** Vary $C_L$ from $10\,\text{pF}$ to $1\,\text{nF}$. Find the phase margin and the maximum $C_L$ for a 60° margin. Simulate. Why does a heavy capacitive load destabilize the op-amp?

**Problem 4.** Measure the slew rate for $I_{tail}=1\,\text{mA}$, $2\,\text{mA}$, and $5\,\text{mA}$. Plot the slew rate versus $I_{tail}$ and compare with $I_{tail}/C_C$.

**Problem 5.** Fault: connect the Miller capacitor from `in1` to `out` instead of from `d2` to `out`. Predict the AC response and the transient. Simulate. What happens, and why?

> **Trap to avoid:** the op-amp's first-stage output is a high-impedance node. The Miller capacitor must connect from that node (`d2`) to the output, not from the input to the output. Also, check the input polarity: the inverting input is the one that gives a 180° phase shift; connect feedback there, or the op-amp will latch to a rail.

---

## Reference values: what was simulated

All reference values in this file come from ngspice 36 with the lesson model cards above, at 27 °C. The netlists are written to be run as-is. Small differences (a few percent) from your run are normal; a factor of two, a wrong bias region, or a sign flip is not.

The main checks:

| Lesson | Check | Reference |
|---|---|---|
| 18 | Follower gain / $R_{out}$ | 0.9941 / 116.9 Ω |
| 19 | Cascode gain / $R_{out}$ | −200.8 / 9.6 MΩ |
| 20 | CE gain / $f_H$ | −72.77 / 495 kHz |
| 21 | MOS cascode gain / $R_{out}$ | −331.0 / 100 MΩ |
| 22 | Diff gain / CMRR | −174.03 / 420 (52.5 dB) |
| 23 | Resistor load / active load | −144.85 / 928 |
| 24 | Offset / CMRR (current source) | 0.2584 mV / 20,268 (86.1 dB) |
| 25 | $A_0$ / UGF / PM | 827.7k / 5.49 MHz / 94.5° (85.5° lag) |

---

## Errata and open questions for Lessons 18–25

This batch is new, so the errata list is short. Add to it when you find a real fault; do not silently edit a netlist and leave the old expected value in place.

### Open

- **Lesson 19 — the BJT cascode $R_{out}$ shortcut.** The exact hybrid-π result is $\beta r_o$ for this circuit, not $g_m r_o^2$. If a textbook or earlier note quotes $g_m r_o^2$ for a BJT cascode, check whether it assumes an ideal base-current buffer. The netlist here does not.
- **Lesson 23 — active-load DC bias.** The 1 GΩ resistor is a simulation helper. A real active-load pair needs common-mode feedback or a bias servo. If you build this on a breadboard without one, the output will sit at a rail.
- **Lesson 25 — startup and bias.** The 1 MΩ startup resistor and the 1 GΩ output bias resistor are simulation helpers. The real op-amp needs a bias circuit and a defined common-mode operating point.
- **Lesson 20 — constant junction capacitances.** The lesson model uses `Mje=0` and `Mjc=0` so the hand calculation is checkable. Vendor cards have voltage-dependent junctions; the effective `Cjc` at reverse bias is smaller than the zero-bias value, so the vendor-card bandwidth is usually higher. This is a model difference, not a Miller-effect failure.

### Fixed in this batch

- **Plot context.** All netlists use `op`/`ac`/`dc`/`tran` inside `.control` and `setplot` before `wrdata`. The early-lesson “wrote AC data into the transient file” fault cannot occur here.
- **Model-card mismatch.** Every hand calculation uses the same `Bf`, `Vaf`, `Cje`, `Cjc`, and `Tf` as the netlist. The vendor-card numbers from Lessons 8–17 are not mixed in.
- **Impossible bias points.** Every MOSFET bias is checked against $V_{DS}>V_{GS}-V_{TH}$ and the supply headroom. The 10 kΩ / 10 mA mistake from Lessons 13–15 is not repeated.
- **Unit slips.** The cascode and diff-pair gains use kΩ and mS consistently; the 1000x slip from Lessons 14–15 is not present.
- **Lesson 25 — phase margin, not phase lag.** The open-loop phase at the 5.49 MHz UGF is 94.5° absolute. For the inverting op-amp the loop phase is −85.5°, so the phase margin is 94.5°; the 85.5° is the lag. The old text and table said ~85° PM. Corrected here: the text now quotes 94.5° PM (85.5° lag), and the reference table uses the same convention.

---

## What comes next

Lessons 26–42 are now complete in `LESSON26-42.md`: folded-cascode OTA, output stages, frequency response and stability, op-amp characterization, the behavioral macromodel (26–30), inverting/non-inverting/difference amplifiers, integrators/differentiators, and Sallen–Key/MFB active filters (31–33), comparators, PLL basics and design, feedback fundamentals, oscillators (34–38), and mixers, LNA, AM, and superheterodyne receiver (39–42). All reference values were checked with ngspice 36 at 27 °C.

The canonical lesson map in `LESSON1-17.md` reflects the delivered order through Lesson 42.


