# How many boards and parts for 4, 8 or 12 boxes

This page multiplies what one box needs: the circuit boards, the electronic components on them, and the rows of the Master BOM. Use it to prepare an order for several boxes.

```{admonition} Read this before you order
:class: warning
- **The numbers are exact multiples.** They contain **no spares**. Decide your own margin for parts that break, get lost or fail.
- **Minimum order quantities are not included.** A PCB service may impose a minimum number of boards per design, and its own rules for spare components. These are not confirmed yet for this project, so they are not in the tables ({doc}`../hardware/ordering-pcbs`).
- **The final boards have not been manufactured yet**, and the mechanical parts are not final ({ref}`pcbs-status`). An order made today is a first production run.
- **The Master BOM is still under review.** Some of its rows cannot be multiplied, and it has no row for the main-module board or the nosepoke board ({doc}`bom`). Those rows are listed below, not guessed.
- The nosepoke board is counted (one per box) because it is one of the eight designs, but the standard V3 tutorials do not build a nosepoke module. Leave it out if you do not use one.
```

## What the tables are made from

| Table | Made from | Version of the source |
| --- | --- | --- |
| Boards | `boards_per_box.csv`, written from the table in {doc}`../hardware/pcbs` | The designers' README of the electronics |
| Electronic components | Each board's `production/bom.csv` | The production revision confirmed by the designers, commit `ded4b8e` (18 December 2026, confirmed 21 December 2026). Unmodified copies are kept with the manual; their Git blob identifiers are recorded and checked |
| Master BOM rows | {download}`BOM.csv <assembly-tutorials/BOM.csv>` | The file in this manual ({doc}`bom`) |

The tables are produced by a small script, `tools/quantity_planner.py`, in the Documentation repository. Nothing is typed by hand, and a quantity that is not a whole number is listed rather than interpreted. In short:

```{include} quantities/generated/facts.inc
```

## Calculator

Type a number of boxes. The page computes the totals in your browser; nothing is sent anywhere.

```{raw} html
:file: quantities/generated/calculator.html
```

## Boards to order

One box uses 14 boards of eight designs.

```{include} quantities/generated/boards_to_order.inc
```

Download: {download}`boards_to_order.csv <quantities/generated/boards_to_order.csv>` · {download}`boards_per_box.csv (the input) <quantities/boards_per_box.csv>`

If you order **assembled** boards, the components of the next section come with them and you do not buy them separately. The section then tells you how many of each part the assembly consumes, which is what you need to check stock and price.

## Electronic components on the boards

This is the consolidated list of every component in the eight `bom.csv` files, multiplied by the number of boards per box and by the number of boxes.

**How rows are grouped.** A component that has an LCSC part number (the letter C followed by digits) is grouped by that number across boards. A component without one is grouped by its value and footprint. The two kinds are never merged, even when they are visibly the same part: in commit `ded4b8e`, seven of the eight boards list LCSC numbers for every named component, while `BB_feeder_IRBarrier_V1` still lists manufacturer references (`53048-0310` and `GP1A57HRJ00F`) instead of LCSC numbers, so those two parts appear on separate rows from the other boards. The *Remark* column says so each time. Add such rows together yourself once you have checked that they are the same part. For standard 0603 passives without an LCSC code, the designers confirmed free choice of matching 0603 parts in JLCPCB's library ({doc}`../hardware/ordering-pcbs`).

Values are kept exactly as written in the files: `1µF` and `1uF`, or `10k` and `10kR`, stay on separate rows.

::::{dropdown} Show the component table
:animate: fade-in

```{include} quantities/generated/electronic_components.inc
```

::::

Download: {download}`electronic_components.csv <quantities/generated/electronic_components.csv>` (the same rows, with the grouping rule in the first column)

How complete the LCSC numbers are, board by board:

```{include} quantities/generated/board_bom_summary.inc
```

Download: {download}`board_bom_summary.csv <quantities/generated/board_bom_summary.csv>`

## Master BOM rows

The Master BOM lists the mechanical parts, fasteners, cables, purchased components and tools. Each row with a whole-number quantity is multiplied as it is written.

```{admonition} Three things to know about these numbers
:class: warning
1. **The screen rows count one screen, and a box has two.** For `PRT-SCR-001`, `PRT-SCR-002`, `PCB-SCR-001`, `PCB-SCR-002`, `CMP-SCR-TFT-2.8` and `CBL-PICO-3P-50MM`, the Master BOM gives half the quantity of the screen tutorial, which builds both screens. The column *Tutorials, per box* shows the tutorial's figure. Until the Master BOM is corrected, **use the tutorial's figure for these six rows** and multiply it yourself.
2. **Three identifiers appear on two rows each** (`FST-M3X8`, `FST-M3X10`, `PCB-PBG-002`). Each row is multiplied separately; whether the two rows of a pair add up or repeat each other is not stated in the file.
3. The column *Tutorials, per box* is the sum of the quantities given for that identifier in the parts tables of the six tutorials. It is shown for comparison. Where it differs from the Master BOM the *Remark* says so; for fasteners and inserts the Master BOM figure is larger than the tutorials' sum, and the file does not say why.
```

```{include} quantities/generated/master_bom_quantities.inc
```

Download: {download}`master_bom_quantities.csv <quantities/generated/master_bom_quantities.csv>`

### Rows that are not multiplied

```{include} quantities/generated/master_bom_not_multiplied.inc
```

Download: {download}`master_bom_not_multiplied.csv <quantities/generated/master_bom_not_multiplied.csv>`

The Master BOM also ends with 29 empty rows, which are ignored.

### What the Master BOM does not contain

- **The main-module board** (`BB_RPI_shield_V1`) and **the nosepoke board** (`BB_nosepoke_V1`): no row. They are in the boards table above.
- **The items of {doc}`../hardware/pcbs` under "Additional components to order"** that have no Master BOM row: the 12 V power adapter, the DB9 cables between modules, the camera and the USB-C cable. No document states how many DB9 cables a box needs: count them from your own layout.
- Four identifiers used by the tutorials have no row of that name in the Master BOM: `FST-M3X6-SHCS` and `FST-M3X8-SHCS` (feeder tutorial), `TBC-CBL-PBG-001` (photobeam-gate tutorial; the Master BOM lists this cable under `PCB-PBG-002`) and `TOL-FORC` (written `TOL-FORC-` in the Master BOM).

## Keeping the tables up to date

The generated files are in `source/build/quantities/generated/`. After changing the Master BOM, a tutorial's parts table, `boards_per_box.csv` or a board BOM copy, run from the root of the Documentation repository:

```bash
python tools/quantity_planner.py           # write the tables again
python tools/quantity_planner.py --check   # verify: exits with an error if a file is out of date
```

The script needs Python 3.10 or newer and nothing else. `--check` also verifies that the copies of the board BOMs in `source/build/quantities/board-boms/` match the files of the recorded commit (`SOURCE.json` in that folder). To move to newer board files, replace the copies, update `SOURCE.json`, and run the script.
