# Ordering the circuit boards

The eight board designs ({doc}`pcbs`) are made by a PCB service from the manufacturing files in each board's `production/` folder. The project's files were prepared for **JLCPCB**; other services accept the same Gerber files, but the BOM and pick-and-place files use **LCSC** part numbers, which map directly to JLCPCB's assembly service.

```{admonition} Recommendation
:class: tip
Order **assembled** boards (fabrication + component assembly). Hand-soldering the fine-pitch components of these boards is not recommended.
```

```{admonition} What is known on 17 December 2026
:class: important
- **Each builder places their own order.** JLCPCB does not let one account share an order with another, so the designers cannot pass theirs on. You upload the files yourself.
- **A step-by-step ordering tutorial is expected from the designers** (the ICM fab lab). It has not been received yet. When it arrives it will replace the generic steps of *Option A* below, which come from the designers' short README and do not give the order settings.
- **The final boards have not been manufactured yet** ({ref}`pcbs-status`). Nobody has confirmed an order made from the final files.
- This page therefore gives **no order settings** (board thickness, copper weight, surface finish beyond the README's recommendation, assembly side, panelisation, minimum quantities): they are not confirmed. Do not take a value from elsewhere in this manual as one.
```

## What you need from each board folder

| File | Used for |
| --- | --- |
| `production/<board>.zip` | **Gerber files**: the board itself. Upload as it is, do not unzip. *(stored with Git LFS)* |
| `production/bom.csv` | Which components go on the board (designator, footprint, quantity, value, LCSC part number) |
| `production/positions.csv` | Pick-and-place: the position and rotation of every component |
| `production/designators.csv` | Reference designators |

If the `.zip` arrives as a tiny text file, you cloned the repository without Git LFS. Download the file from the GitHub web page, or run `git lfs install` and `git lfs pull`.

## How many to order

One box uses 14 boards of eight designs. {doc}`../build/quantities` gives the boards and the consolidated component list for 1, 4, 8 and 12 boxes, as exact multiples without spares.

## What the production files themselves say

These facts were read from the `production/` files at commit `3732b3d` (the files declared final). They are observations, not order instructions.

- **Layers.** Every Gerber archive contains four copper layers (`F_Cu`, `In1_Cu`, `In2_Cu`, `B_Cu`): the eight designs are four-layer boards.
- **Component sides**, from the `Layer` column of `positions.csv`:

  | Board | Placements on top | Placements on bottom |
  | --- | ---: | --- |
  | `BB_RPI_shield_V1` | 136 | none |
  | `BB_feeder_main_V1` | 107 | none |
  | `BB_feeder_IRBarrier_V1` | 4 | 1 (`U101`, the photo-interrupter) |
  | `BB_lighting_V1` | 103 | none |
  | `BB_screen_main_V1` | 85 | 2 (`BOM401`, `BOM402`: value `M20-7822046`, footprint named `Placeholder`) |
  | `BB_IR_light_curtain_V2_38k` | 29 | none |
  | `BB_tunnel_V1` | 85 | none |
  | `BB_nosepoke_V1` | 82 | 1 (`U501`, the photo-interrupter) |

- **Positions without a BOM line.** On seven boards `positions.csv` lists designators that `bom.csv` does not: those beginning with `H`, `TP` and `JP` (in KiCad's usual naming, mounting holes, test points and jumpers; `JP` on the screen board only) and, on six of the boards, one connector (`J204`, `J303` or `J304`). No component is specified for these positions; whether they are meant to stay empty is a question put to the designers.
- **LCSC part numbers.** The last column of `bom.csv` is headed *LCSC Part #*, but it does not always hold an LCSC number (the letter C followed by digits):

  ```{include} ../build/quantities/generated/board_bom_summary.inc
  ```

  On four boards (`BB_feeder_main_V1`, `BB_feeder_IRBarrier_V1`, `BB_screen_main_V1`, `BB_nosepoke_V1`) the column holds manufacturer references (for example `RP2040`) where it is filled, and no LCSC number at all. Rows with an empty column are mostly resistors and capacitors given by value only; they also include a few named parts, for example the USB-serial chip `FT234XD` on the main-module board. For all of these you choose the part in the assembly service's selection table; the same components carry LCSC numbers on the boards that have them ({doc}`../build/quantities`).

## Option A — assembled boards (recommended)

These are the designers' generic steps. They will be replaced by the step-by-step tutorial when it is received.

1. **Upload** the Gerber `.zip` and check the board preview.
2. **Configure the PCB:** most defaults are fine. You may choose a thickness and colour. A **lead-free HASL** finish is recommended.
3. **Enable PCB assembly** and choose the assembly side(s).
4. **Upload `bom.csv` and `positions.csv`.** Check that every component in the selection table is available.
5. **Verify**: availability, the mapping to LCSC parts, rotations, polarity and connectors. Compare against the board's PDF schematic if in doubt.
6. **Final check:** no missing components, price and lead time. Confirm the quantity (see {doc}`pcbs` for how many of each board, {doc}`../build/quantities` for several boxes). The service may impose a minimum quantity per design; this manual does not know it yet.

## Option B — bare boards

Fabrication only, no assembly. Follow steps 1, 2 and the final check above. You then buy the components and solder everything yourself. This is cheaper but needs good soldering skills and equipment.

## Components that need separate handling

- Some connectors may not be offered by the assembly service. Order them separately and solder by hand.
- Parts that are out of stock can sometimes be substituted. **Always double-check polarity and orientation** before confirming the assembly.
- If a non-generic component is unavailable, consult an electronics engineer to choose an equivalent or adapt the design.

## After the boards arrive

- [ ] Count the boards against {doc}`pcbs`.
- [ ] Note the commit of the files you ordered from, and for the main-module board which revision it is ({ref}`pcbs-status`).
- [ ] Inspect visually: connectors seated, no solder bridges, correct orientation.
- [ ] **Flash** each board ({doc}`flashing-cards`) before closing it into its housing.
