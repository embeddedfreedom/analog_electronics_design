# Graphs — Dark Oscilloscope Plots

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

Rendered dark-oscilloscope plots for **94 generated outputs** in this folder. They are produced by the **89 `../netlist/*.cir` decks that emit `wrdata`** out of 93 standalone netlists: five decks write both a transient and an AC output (`lesson01_rc-low-pass-step-response-and-frequency-response.cir`, `lesson02_rc-high-pass-r-1k-c-1u-v-1v-step.cir`, both Lesson 2 RL variants — `lesson02_rl-low-pass-r-1k-l-10mh-output-across-r.cir` and `lesson02_rl-low-pass-r-1k-l-10mh-v-1v-step.cir` — and `lesson03_rlc-series-r-10-l-1mh-c-1u-v-1v-step.cir`), 84 decks write one output, and four decks have no `wrdata` line (`lesson09_bjt-voltage-divider-bias.cir`, `lesson12_2n7000-voltage-divider-bias.cir`, `lesson26_lesson-26-device-currents-and-small-signal-parameters.cir`, and `lesson29_lesson-29-input-offset-test-1-mv-injected.cir`).

- **Generator script:** `generate_scope_graphs.py` (tracked right here in `graphs/`)
- **Output:** 94 PNGs (`1024×640`, dark oscilloscope theme) in this folder — 93 waveform plots plus 1 operating-point bar chart (`mirror_dc.png`)
- **Breakdown by analysis:** 41 AC, 36 transient, 16 DC sweep, 1 operating point
- **Stack:** Python 3, `numpy`, `matplotlib`, and `ngspice` (no temporary folder needs to be committed to Git)

---

## Prerequisites

- Python 3
- `numpy` and `matplotlib`
- `ngspice` (validated with ngspice 36)
- Optional: `gnuplot` only if you use the manual fallback below
- Reference: [Ngspice tutorials](https://ngspice.sourceforge.io/tutorials.html) and [documentation](https://ngspice.sourceforge.io/docs.html) for control blocks and batch-mode behavior

On Debian/Ubuntu:

```bash
sudo apt install ngspice python3-numpy python3-matplotlib
```

---

## Quick Start

### Regenerate all 94 graphs

From the repository root, run:

```bash
python3 graphs/generate_scope_graphs.py
```

By default, the script runs `ngspice -b` for each deck inside a **disposable OS temp directory** (automatically deleted when finished), leaving no `.txt`, `.dat`, or `.log` clutter in the repository. Each netlist gets its own work directory, and `netlist/opamp.sub` is copied into it automatically so decks using the shared `OPAMP` subcircuit resolve correctly. At the end it prints:

```text
=== Generated: 94 / 94  |  Failed: 0 ===
```

PNGs are always written to `graphs/<base>.png`, where `<base>` is the `wrdata` output filename without its extension. For example, `wrdata mirror_dc.txt i(VOUT) v(out)` produces `graphs/mirror_dc.png`, and `wrdata l33_sklp_k1586.txt v(out)` produces `graphs/l33_sklp_k1586.png`. Failures are listed after the summary and make the script exit with status 1.

The Lesson 2 RL pair both originally wrote `rl_lp_tran.txt` / `rl_lp_ac.txt`. The corrected output-across-R deck keeps those canonical names (`rl_lp_tran.png`, `rl_lp_ac.png`); the main-text output-across-L deck is renamed by `GRAPH_RENAME` to `rl_lp_step_tran.png` / `rl_lp_step_ac.png` while still reading its original `rl_lp_*` data files.

### Generate one graph

1. Edit the netlist in `netlist/`.
2. Run the script with `--only` and a substring of the **graph base name**:

```bash
python3 graphs/generate_scope_graphs.py --only rc_tran
```

This prints `=== Generated: 1 / 1  |  Failed: 0 ===` and overwrites `graphs/rc_tran.png`.

`--only` is a plain substring match on the graph base name, not the `.cir` path. For example, `--only rc_` regenerates `rc_tran.png` and `rc_ac.png` (plus any other `rc_` matches), while `--only rc_ac` regenerates only the AC graph. If you add a new `.cir` file to `netlist/` with a valid `wrdata` line, no registry needs updating; just run the full script (or `--only <new-base>`).

### Optional flags

```bash
# Regenerate only graphs matching a substring (e.g. all Lesson 31 graphs)
python3 graphs/generate_scope_graphs.py --only l31_

# Reuse existing pre-generated wrdata files instead of re-running ngspice
python3 graphs/generate_scope_graphs.py --data-dir /path/to/data_outputs
```

With `--data-dir`, the script looks for the `wrdata` output filename (for example `rc_tran.txt` or `pll_data.dat`) inside that directory. If a particular file is absent there, it falls back to running `ngspice -b` in a temp directory for that netlist.

---

## End-to-End Walkthrough: `.cir` → PNG

The generator follows this path:

```text
.cir netlist
  → scan leading comments + top-level cards + .control commands
  → parse title, active analysis, output filename, token list
  → run ngspice in a per-deck temp folder (or use --data-dir)
  → read the wrdata .txt / .dat file
  → inspect column count: 2×N real pairs, 3×N complex triples, or single-row op
  → sanity-check the analysis against the data shape
  → decide trace kinds, axes, scales, labels, legend, and limits
  → save graphs/<base>.png
```

### Step 1 — Discover and parse `.cir` metadata

The script scans every `.cir` in `netlist/`. `netlist/opamp.sub` is not a `.cir` deck; it is copied into each temp work directory before ngspice runs.

For each netlist it reads:

1. **Title — leading comments only.**
   It collects the leading `*` comment lines at the top of the file and skips the copyright/GPL boilerplate. The first leading comment matching `Lesson N...` becomes the title (for example, `Lesson 35: Charge pump and loop filter`). If no `Lesson N` line exists, the first comment that is not GPL/copyright boilerplate is used. If only license comments are present, the first such comment is used; if there are no leading comments (or the extracted title is empty), the output base name is the fallback title.

2. **Active analysis — top-level cards, `.control` commands, and `setplot`.**
   The parser keeps track of three things:
   - **Top-level analysis cards** (`.tran`, `.ac`, `.dc`, `.op`) and their arguments, stored in file order.
   - **`.control ... .endc` commands** in order.
   - The **current analysis** while walking the control block.

   Every control command is checked for:

   ```regex
   ^\.?\s*(tran|ac|dc|op)\b(.*)$
   ```

   The leading dot is optional because decks may use either style. A `run` command executes all top-level analyses and leaves the first declared analysis as the current plot; `setplot ac1` (or `tran1`, `dc1`, `op1`) switches the current analysis to the named plot type and fills in its arguments from the matching top-level card. This is what lets `lesson01_rc-low-pass-step-response-and-frequency-response.cir` emit a transient graph from `wrdata rc_tran.txt ...` followed by an AC graph after `setplot ac1`. Each `wrdata` line captures the current analysis and arguments. The type starts as `unknown` if no analysis can be determined.

3. **`wrdata` output and expression tokens.**
   A line beginning with `wrdata` is split into at most three parts:

   ```text
   wrdata <out_file> <expr1> <expr2> ...
   ```

   - The output base is `basename(<out_file>)` without its extension. This becomes the PNG filename. Both `.txt` and `.dat` outputs are supported (Lesson 36's PLL demo writes `pll_data.dat` → `pll_data.png`).
   - The expression list is tokenized by whitespace at parenthesis depth 0, so `v(out)`, `i(Vsense)`, `v(in)-v(n1)`, and expressions containing parenthesized arguments stay intact as single tokens.
   - A `wrdata` line without any expressions is ignored.

### Step 2 — Run ngspice and locate the output data

For each graph base, the loop does this:

1. If `--data-dir` was supplied and `<data-dir>/<wrdata output filename>` exists, use that text file.
2. Otherwise run `ngspice -b <path-to-cir>` with a temp directory as the working directory. Each netlist gets its own work subdirectory (`<tmp>/<cir-stem>/`) so two decks that use the same `wrdata` filename (the two Lesson 2 RL decks) cannot overwrite each other's outputs. Each `.cir` is run at most once per script invocation even if it emits multiple `wrdata` files.
3. Look for the output file in that work directory. If it was not produced, record a failure (`data file not produced by ngspice`) and continue.
4. Load the data with `numpy.loadtxt`. A single-row file is reshaped to one row; invalid/empty data or an unexpected column count is reported as a failure for that graph while the rest continue.

### Step 3 — Decode `wrdata` columns and build traces

Raw `wrdata` files are **not** `(x, y1, y2, y3)`. The script counts the actual columns (`ncols`) against the number of expression tokens (`N`):

| Shape | Meaning | How each trace is extracted |
|---|---|---|
| `ncols == 2 × N` | Real data: `tran`, `dc`, `op`, or AC `vdb()`/`vp()` outputs | For token `k` (0-based): `x = arr[:, 2k]`, `y = arr[:, 2k+1]` |
| `ncols == 3 × N` | Complex AC vectors written without `mag()`/`vdb()`/`vp()` | For token `k`: `x = arr[:, 3k]`, `re = arr[:, 3k+1]`, `im = arr[:, 3k+2]`, then `y = hypot(re, im)` |
| Single row of `(x, y)` pairs (`op`) | Operating-point solution; the repeated `x` is a scale placeholder, not a sweep | Each token's value is read as `y[-1]` (normally the only row) and drawn as a bar |

The complex-magnitude decision is based purely on **column count** (`ncols == 3 × N`), not on whether the analysis keyword says `ac`. When true:

- `v(...)` and `i(...)` labels become wrapped as `|v(...)|` and `|i(...)|`.
- Voltage/current Y-axis labels become `Magnitude (V)` / `Magnitude (A)`.
- The subtitle gets ` | complex magnitude`.
- The Y-axis is allowed to switch to logarithmic (see below).

`vdb(...)` and `vp(...)` remain their original labels because ngspice already writes them as real scalar columns.

### Step 4 — Decide axes, labels, scales, and trace styles

#### X-axis (line plots)

The analysis type and arguments determine the horizontal axis:

| Analysis | X-axis label | Tick formatter | Scale |
|---|---|---|---|
| `tran ...` | `Time (s)` | `EngFormatter("s")` (`ns`, `µs`, `ms`) | Linear |
| `ac ...` | `Frequency` | `EngFormatter("Hz")` (`Hz`, `kHz`, `MHz`) | Log if every finite `x > 0`; otherwise linear with the same Hz formatter |
| `dc V...` / other first arg | `Sweep voltage <var> (V)` | `EngFormatter("V")` | Linear |
| `dc I...` | `Sweep current <var> (A)` | `EngFormatter("A")` | Linear |
| `op` | `Operating-point variable` | Variable names (`v(out)`, `i(VOUT)`) | Categorical bars |
| `unknown` | `Sweep` | Default Matplotlib formatter | Linear |

Important details:

- For `dc`, `<var>` is the **first whitespace-delimited token after `dc` in the argument string** (for example `dc VOUT 0 10 0.1` gives `<var> = VOUT`). If that name starts with `i` (case-insensitive), it is treated as a current sweep (`Sweep current Iload (A)`); everything else is treated as a voltage sweep. This is a name-prefix heuristic, not a check of the circuit element, so keep current-source names beginning with `I` and voltage-source names beginning with `V`.
- For `ac`, the label is always `Frequency` without `(Hz)` appended because the tick formatter already carries the Hz unit. If any trace contains a non-positive `x`, the axis stays linear but still uses the Hz formatter.
- For `unknown`, no axis unit is added; the subtitle will say `UNKNOWN`. Ensure the netlist has a `tran`, `ac`, `dc`, or `op` line before the `wrdata` line.

#### Data-shape sanity checks

Before choosing the renderer, the script cross-checks the parsed analysis against the data shape:

- `ncols == 3 × N` (complex triples) is always treated as AC, overriding a stale analysis tag.
- A multi-row file parsed as `op` is treated as a DC sweep instead.
- A single-row 2×N file with an unknown analysis is treated as an operating point.

This guards against `.op` + `.dc` decks where ngspice's active plot after `run` does not match the last declared card.

#### Y-axis classification and labels

Each `wrdata` token is classified case-insensitively by these prefix/pattern rules (checked in this order):

| Token pattern | Kind | Unit | Legend label | Y-axis label |
|---|---|---|---|---|
| `vdb(...)` | `dB` | `dB` | unchanged | `Magnitude (dB)` |
| `vp(...)` | `phase` | `rad` | unchanged | `Phase (rad)` |
| `vm(...)` or `v(...)` | `V` | `V` | unchanged, or `\|token\|` if complex AC | `Magnitude (V)` if complex AC, else `Voltage (V)` |
| `i(...)`, `@m...[id]`, or any token containing `[i` | `A` | `A` | unchanged, or `\|token\|` if complex AC | `Magnitude (A)` if complex AC, else `Current (A)` |
| Anything else | `val` | none | unchanged, or `\|token\|` if complex AC | `Value` |

For **single-axis line plots**, the Y tick formatter uses the unit of the first trace: `EngFormatter(..., places=1, sep=" ")` for `V`, `A`, `s`, `Hz`, or `Ω`; `ScalarFormatter` for `dB`, `rad`, and unknown units.

#### Dual-axis decision

Kinds are collected in order of first appearance in the token list:

1. If there is only one kind, all traces share the **left** Y-axis.
2. If at least two kinds are present:
   - If both `V` and `A` are present → **left = V, right = A**.
   - Else if both `dB` and `phase` are present → **left = dB, right = phase**.
   - Else → left = first kind seen, right = second kind seen.
3. Traces whose kind equals the chosen `right_kind` are plotted on the right axis as **dashed** lines (`--`); all others remain on the left axis as **solid** lines (`-`). Any additional third kind is left-side by this rule.
4. In dual-axis mode, every legend label gets a `[L]` or `[R]` suffix. In single-axis mode, no side suffix or dashed line is used.

`maybe_logy` applies independently to each Y-axis: it switches that axis to logarithmic only when the plot is complex AC (`3 × N`), the axis kind is `V` or `A`, there are positive finite values, and `max_positive / min_positive > 50`. Real `tran`/`dc` plots are never auto-log-scaled.

#### Trace colors, legend, and limits (line plots)

- Channel colors cycle through `CH1` yellow `#ffd23f`, `CH2` cyan `#38d9f5`, `CH3` magenta `#ff5ea8`, `CH4` green `#57e389`, `CH5` amber `#ff9f43`, `CH6` violet `#b388ff`, then repeat.
- Legend labels are `CH<index> · <label>` (plus `  [L]` or `  [R]` in dual-axis mode). The legend sits above the axes; when there are more than four traces the top margin is increased.
- Line width is 1.65 px; traces with more than two channels use alpha 0.86 otherwise 0.96, and earlier channels are drawn on top (`zorder = 10 - index`).
- The X limits are set to the finite `min`/`max` of the X data when there is more than one distinct X value; otherwise Matplotlib auto-scales. The Y limits are auto-scaled by Matplotlib for line plots.

#### Operating-point bar charts (`op`)

`op` bypasses the line-plot X-axis logic and calls `render_op_plot`:

- Each token becomes one bar (`v(out)`, `i(VOUT)`, etc.); bar labels are the token labels and the X-axis label is `Operating-point variable`.
- Bar colors use the same channel palette cycling per variable.
- The Y-axis uses the common kind/unit when all bars match (`Voltage (V)`, `Current (A)`, etc.); if kinds/units are mixed it uses `Value`. For a common `V` or `A` unit the Y-ticks use `EngFormatter(places=2)`.
- Each bar is annotated with its value formatted with `EngFormatter(unit, places=3)` when the token has a unit, otherwise `{value:.4g}`.
- Bars start from zero; the Y range gets bottom padding only for negative values and 17% headroom above the maximum for value labels. Long/many bar labels rotate 20° when there are more than 8 bars or a label exceeds 10 characters.
- There is no legend; the bar labels themselves identify the traces.

### Step 5 — Titles, layout, theme, and output

- **Title:** the parsed netlist title (for example, `Lesson 42: Superheterodyne receiver - complete chain`). Titles longer than 78 characters are truncated to the first 75 characters plus `...`.
- **Subtitle:** `<cir basename>  |  <ANALYSIS>` followed by the analysis arguments verbatim when present. Examples: `lesson08_bjt-switch-2n3904.cir  |  TRAN 1u 2m`, `lesson16_simple-bjt-current-mirror.cir  |  OP`. Complex AC plots add `  |  complex magnitude`.
- **Watermark:** the graph base name appears in the bottom-right corner.
- **Figure:** `10.24 × 6.4` inches at 100 dpi = **1024 × 640** pixels. Background `#0c1115`; axes background `#070b0e`; major grid `#23323c`; minor dotted grid `#152028`; spines `#3c505e`; text `#e5edf2` / `#8fa3b0`.
- **Fonts/math:** title, subtitle, legend, ticks, and watermark use monospace text with `parse_math=False` so underscores and Unicode symbols render literally.
- **Margins:** line plots use `left=0.095`, `right=0.955` (or `0.905` with dual axes), `top=0.825` (`0.795` with more than four legend entries), `bottom=0.115`. OP bar charts use `left=0.12`, `right=0.955`, `top=0.825`, `bottom=0.16`.
- **Output:** `graphs/<base>.png` is overwritten on each run.

### Worked Example 1 — `lesson08_bjt-switch-2n3904.cir`

Netlist excerpts:

```ngspice
* BJT switch, 2N3904
.tran 1u 2m
.control
run
wrdata bjt_switch.txt v(vin) v(c) i(V2)
.endc
```

The generator decides:

1. **Title** = `BJT switch, 2N3904` (GPL header lines skipped).
2. **Analysis** = `tran`, args = `1u 2m` (from the top-level `.tran` card, since `.control` uses `run`).
3. **Graph base** = `bjt_switch`, **tokens** = `["v(vin)", "v(c)", "i(V2)"]`.
4. `ngspice -b` runs in a temp folder and writes `bjt_switch.txt`.
5. The file has `ncols = 6 = 2 × 3`: real pairs. Trace extraction:
   - `v(vin)` → `x = time` (col 1), `y = v(vin)` (col 2), kind `V`
   - `v(c)` → `x = time` (col 3), `y = v(c)` (col 4), kind `V`
   - `i(V2)` → `x = time` (col 5), `y = i(V2)` (col 6), kind `A`
6. Kinds present = `[V, A]`, so **left Y = Voltage (V)** solid, **right Y = Current (A)** dashed. Trace order gives `CH1 · v(vin) [L]` yellow, `CH2 · v(c) [L]` cyan, `CH3 · i(V2) [R]` magenta dashed.
7. **X-axis** = `Time (s)` linear with `ns`/`µs`/`ms` ticks; **Y-axis** = `Voltage (V)` left and `Current (A)` right, both `EngFormatter` places=1. No auto-log Y because this is not complex AC.
8. **Subtitle** = `bjt_switch.cir  |  TRAN 1u 2m`; output = `graphs/bjt_switch.png`.

### Worked Example 2 — `lesson01_rc-low-pass-step-response-and-frequency-response.cir` (one netlist → two graphs)

```ngspice
* RC low-pass: step response and frequency response
.tran 1u 5m
.ac dec 100 1 1Meg
.control
run
wrdata rc_tran.txt v(out) v(in)
setplot ac1
wrdata rc_ac.txt v(out)
.endc
```

Parsing produces two graph bases: `rc_tran` (analysis `tran`) and `rc_ac` (analysis `ac`). The `.cir` runs once in the temp folder and writes both `.txt` files.

- `rc_tran` has 2 tokens (`v(out)`, `v(in)`), `ncols = 4 = 2 × 2` → real pairs; X = `Time (s)`, Y = `Voltage (V)`, left axis only.
- `rc_ac` has 1 token (`v(out)`), `ncols = 3 = 3 × 1` → complex AC magnitude; X = `Frequency` log scale (Hz formatter), Y = `Magnitude (V)`, label `|v(out)|`, subtitle includes ` | complex magnitude`. If its positive dynamic range exceeds 50×, its Y-axis becomes logarithmic.

### Worked Example 3 — `lesson16_simple-bjt-current-mirror.cir` (`op` bar chart)

```ngspice
* Simple BJT current mirror
.op
.dc VOUT 0 10 0.1
.control
run
print all
wrdata mirror_dc.txt i(VOUT) v(out)
.endc
```

The netlist also has a `.dc` card, but after `run` the active plot is the operating point; the wrdata file has one row of two `(x, y)` pairs. Analysis = `op`; tokens = `["i(VOUT)", "v(out)"]`. The data is one row of four columns (`2 × N`), so the script takes the two `y` values (`-1.0428 mA` and `5.0 V`) and renders two bars labeled `i(VOUT)` and `v(out)` with value annotations in their own units. X-axis = `Operating-point variable`; because voltage and current are mixed, Y-axis = `Value`; subtitle = `lesson16_simple-bjt-current-mirror.cir  |  OP`.

---

## Adding or Fixing a Graph — Checklist

1. **Put the deck in `netlist/`.** Add a leading `* Lesson N: ...` comment if you want a readable title.
2. **Put an analysis before `wrdata`:** declare a top-level `tran`/`ac`/`dc`/`op` card (run with `run`, and use `setplot ac1` etc. before each `wrdata`), or put the analysis command directly inside `.control ... .endc` before the `wrdata` line.
3. **Give `wrdata` a unique output filename and space-separated expressions:**
   ```ngspice
   wrdata my_new_graph.txt v(out) i(L1)
   ```
   The PNG will be `graphs/my_new_graph.png`; token order sets channel order (`CH1`, `CH2`, ...) and axes side/color.
4. **Run the matching generator command:**
   ```bash
   python3 graphs/generate_scope_graphs.py --only my_new_graph
   ```
5. **Check the output** in `graphs/my_new_graph.png` and the summary line. For a new deck with no existing `graphs/` entry, `--only` creates that graph; before committing, run the full generator once to confirm the complete set still reports `Generated: 94 / 94  |  Failed: 0` (or the new total).

### Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `FAIL <base>: data file not produced by ngspice` | Run `cd netlist && ngspice -b <file>.cir` to see the simulation error; verify the `wrdata` filename matches what the netlist writes, and check that `opamp.sub` is beside the deck. |
| `unexpected cols=... for ... vars` | The `wrdata` file has a column count other than `2×N` or `3×N`. Check for missing/extra tokens or malformed expressions; expressions with spaces must stay inside parentheses so they remain one token. |
| Subtitle says `UNKNOWN`, X-axis says `Sweep` | No recognized `tran`/`ac`/`dc`/`op` command or `setplot` appeared before `wrdata`; add one inside `.control` or a top-level card. |
| Y-axis says `Value` or legend shows raw/odd expression text | Token does not match `v(...)`, `vm(...)`, `vdb(...)`, `vp(...)`, or `i(...)`. Use those forms or extend `classify_token()` in `generate_scope_graphs.py`. |
| `dc` sweep label says voltage when it is a current sweep | The `dc` heuristic checks the first letter of the sweep variable name: rename the current source with an `I...` name (or update the script). |
| Graph is missing after adding a `.cir` | Ensure it has a `wrdata` line; decks without `wrdata` (for example `lesson09_bjt-voltage-divider-bias.cir`) intentionally produce no graph. |
| Wrong title in a graph | Title comes from the leading comment. Add or correct `* Lesson N: ...` near the top (GPL license lines are skipped automatically). |

---

## Manual Fallback (Optional, Not Used by the Generator)

The generator above is the source of truth for all 94 graphs. The steps below are only for inspecting one output manually or prototyping a plot without the Python script; they do not reproduce all of the generator's automatic decisions and styling. They produce `*_manual.png` so they never overwrite tracked PNGs.

For example, using `lesson08_bjt-switch-2n3904.cir`:

### Step 1 — Run the netlist in `ngspice`

```bash
cd netlist
ngspice -b lesson08_bjt-switch-2n3904.cir
```

This writes `bjt_switch.txt` (because the netlist contains `wrdata bjt_switch.txt v(vin) v(c) i(V2)`).

### Step 2 — Check the column layout

Because `wrdata` repeats the X-axis before **every** variable:

- **Real DC / transient (`2 × N` columns):** `i(V2)` is `col 5:6`, `v(c)` is `col 3:4`, `v(vin)` is `col 1:2`.
- **Complex AC (`3 × N` columns):** `col 1` = frequency, `col 2` = `Re`, `col 3` = `Im` (compute magnitude as `sqrt(Re² + Im²)`).
- **Operating point (`op`):** a single row of pairs; use the second column of each pair as the value (or use the script's bar-chart renderer).

Confirm quickly with:

```bash
head -n 2 bjt_switch.txt
```

### Step 3A — Plot one diagram with `gnuplot` (dual V/I axes)

```bash
gnuplot -e "
  set terminal pngcairo noenhanced size 1024,640 background rgb '#0c1115';
  set output '../graphs/bjt_switch_manual.png';
  set border lc rgb '#3c505e';
  set tics tc rgb '#8fa3b0';
  set grid lc rgb '#23323c';
  set title 'BJT switch, 2N3904' tc rgb '#e5edf2';
  set xlabel 'Time (s)' tc rgb '#e5edf2';
  set ylabel 'Voltage (V)' tc rgb '#e5edf2';
  set y2label 'Current (A)' tc rgb '#e5edf2';
  set y2tics tc rgb '#8fa3b0';
  set key top left tc rgb '#e5edf2';
  plot 'bjt_switch.txt' using 1:2 with lines lc rgb '#ffd23f' title 'v(vin) [L]', \
       '' using 3:4 with lines lc rgb '#ff5ea8' title 'v(c) [L]', \
       '' using 5:6 axes x1y2 with lines dt 2 lc rgb '#38d9f5' title 'i(V2) [R]'
"
```

*(Notice `noenhanced` so underscores never turn into subscripts, and `using 1:2`, `3:4`, `5:6` instead of `1:2`, `1:3`, `1:4`.)*

For a **complex AC** file (e.g., `rc_ac.txt` written by the RC deck's AC `wrdata` with `freq, Re, Im`):

```bash
gnuplot -e "
  set terminal pngcairo noenhanced size 1024,640 background rgb '#0c1115';
  set output '../graphs/rc_ac_manual.png';
  set logscale xy;
  set border lc rgb '#3c505e'; set tics tc rgb '#8fa3b0'; set grid lc rgb '#23323c';
  set xlabel 'Frequency (Hz)' tc rgb '#e5edf2';
  set ylabel '|v(out)| (V)' tc rgb '#e5edf2';
  plot 'rc_ac.txt' using 1:(sqrt(\$2*\$2 + \$3*\$3)) with lines lc rgb '#ffd23f' title '|v(out)|'
"
```

### Step 3B — Or inspect/plot with a quick Python snippet

```bash
python3 -c "
import numpy as np, matplotlib.pyplot as plt
a = np.loadtxt('bjt_switch.txt')
fig, ax = plt.subplots()
ax2 = ax.twinx()
ax.plot(a[:,0], a[:,1], label='v(vin)')
ax.plot(a[:,2], a[:,3], label='v(c)')
ax2.plot(a[:,4], a[:,5], '--', color='tab:cyan', label='i(V2)')
ax.set_xlabel('Time (s)'); ax.set_ylabel('Voltage (V)'); ax2.set_ylabel('Current (A)')
plt.savefig('../graphs/bjt_switch_manual.png', dpi=120, bbox_inches='tight')
"
```

When done, delete the generated `.txt`/`.dat` files and any `.log` file you created by redirecting stdout/stderr (`.txt` and `.log` are git-ignored by `.gitignore`; remove `.dat` as well).

---

## Pitfalls Caught From Earlier Scripts

Earlier ad-hoc gnuplot scripts had six bugs that produced confusing labels and wrong curves:

1. **Repeated X-axis plotted as data:** Using `1:2`, `1:3`, `1:4` instead of `(2k-1):(2k)` caused every even variable to plot the sweep axis itself (for example, `i(V2)` in `bjt_switch` or `v(c)` drawn against time).
2. **Complex AC real part plotted instead of magnitude:** `3N` AC files were plotted using column 2 (`Re(v)`) on a linear frequency axis instead of `sqrt(Re² + Im²)` on a log-frequency axis.
3. **Chopped first character in legend labels:** `awk '{$1=$2=""; print substr($0,4)}'` trimmed one extra character, turning `v(a)` → `(a)`, `v(out)` → `(out)`, and `v(sw)` → `(sw)`.
4. **Underscores turned into subscripts:** Gnuplot's `pngcairo` enhanced mode rendered `bjt_switch` as `bjtₛwitch` and `rc_ac` as `rcₐc`.
5. **X-axis stuck on `"index"`:** Grepping `^\s*\.\s*tran` missed `.control`-block commands and `.setplot` switches, and checking variable names for `"time"` never matched because `wrdata` puts the axis in column 1 implicitly.
6. **Generic `"value"` Y-axis:** Volts, Amps, dB, and radians shared one unlabeled scale.

---

## License

GPLv3 — see `../LICENSE` for details.
