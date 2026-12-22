# Schematics

Editable LTspice-style `.asc` sources for the schematic figures in [`../figures/`](../figures/), generated from the complete lesson netlists with [aiSPICE](https://github.com/danieltyukov/aispice) v0.3.0.

- Each `.asc` keeps its SPICE directives (`.control`, `.model`, `.subckt`, `.include`, etc.) as `TEXT` lines for editing and re-netlisting. The embedded PNGs omit those directive lines, and long `PWL(...)` / `PULSE(...)` / `SIN(...)` source labels are abbreviated to keep wide circuits legible; the exact source values are in the netlist immediately above each figure.
- `OPAMP5.asy` is the five-pin op-amp symbol used by the lesson `OPAMP` subcircuits. Their port order is `inp inn out vcc vee`, while LTspice's stock `opamp2` symbol uses `inp inn vcc vee out`; `OPAMP5.asy` keeps the lesson port order while preserving the standard op-amp drawing. Keep it beside the `.asc` files (aiSPICE searches the schematic folder for symbols; for LTspice, copy it into your symbol library). Adapted from aiSPICE's MIT-licensed `OpAmps/opamp2.asy`.
- For Lesson 27's class-B stage, the shared `QN3904` / `QP3906` model cards from the preceding netlist are included in the `.asc` `TEXT` directives so the NPN/PNP symbols redraw correctly.
- Lesson 42's independent source islands were packed below the signal chain in the `.asc` files and PNG to keep the figure readable.
