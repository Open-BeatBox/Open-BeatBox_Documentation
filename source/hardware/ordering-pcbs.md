# Ordering the V3 circuit boards

Use this guide to prepare a JLCPCB quote for Open-BEATBox V3. Choose assembled boards if you want the supplier to fit components, or bare boards if your lab will handle assembly. The designers recommend assembled boards for this project. Each builder uploads the files and places the order from their own account: JLCPCB does not let one account share an order with another. The guide does not place an order.

```{admonition} Before using the files
:class: important
The [public manufacturing files](https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/47f3a5f356e2c14b554b5526ec95740badb274b7/electronics) below are the snapshot documented on 17 December 2026, not an approved cart or a hardware test. Check that the release you intend to build matches the files provided to you. Do not mix a Gerber archive, BOM or placement file from different revisions. Confirm the settings marked for review before submitting an order.
```

## 1. Prepare one file set per board design

| File in `production/` | What it does | Which route uses it? |
| --- | --- | --- |
| `<board>.zip` | Gerber and drill files for the empty board | Both |
| `bom.csv` | What to fit: designators, footprint, quantity, value and supplier reference | Assembled |
| `positions.csv` | Where to fit it: coordinates, rotation and side (CPL) | Assembled |
| `designators.csv` | Extra reference for cross-checking the board; not a replacement for the CPL | Reference only |

Upload the Gerber ZIP intact. If it is a tiny text file rather than an archive, get the actual Git LFS file from the repository or run `git lfs pull` in the matching checkout. Compare its preview with the board outline, holes and connectors for that design.

## 2. Choose a route

<details open>
<summary><strong>Assembled boards · fabrication and component fitting</strong></summary>

1. Upload the Gerber ZIP and check the outline, holes and layer preview.
2. Check the fabrication settings for this revision. The design README recommends **lead-free HASL**; that is guidance, not a confirmed setting for every board. Ask the designers before accepting an unverified thickness, stackup, finish or panel setup.
3. Enable PCB assembly. Select the side or sides only after checking what the supplier should fit. A part on the bottom in the placement file may instead be a connector, placeholder or manual-fit part.
4. Upload the matching `bom.csv` and `positions.csv` as BOM and CPL. Check that their designators match and review missing, unmatched or unexpected rows. See [JLCPCB’s BOM and CPL guidance](https://jlcpcb.com/help/article/advice-for-bom-and-cpl-files-preparation).
5. In the placement preview, check footprint, physical orientation and polarity. Pay particular attention to connectors, LEDs and diodes. If a part is unavailable, have any substitute checked for electrical and mechanical compatibility before accepting it.
6. Review the board and assembly quantities, supplier minimums, everything excluded from assembly, total price and lead time. Save the quote details and revision before ordering.

</details>

<details>
<summary><strong>Bare boards · fabrication only</strong></summary>

1. Upload the same revision-pinned Gerber ZIP and inspect the preview.
2. Confirm fabrication settings, quantity and price; leave PCB assembly off. No BOM or CPL upload is needed for fabrication only.
3. Plan the full component purchase and assembly separately. Check that your workshop has the tools and skills for fine-pitch parts, as well as a way to inspect the assembled boards.

</details>

<details>
<summary><strong>What to check when a part is missing or flagged</strong></summary>

Look up the exact board designator in the matching schematic and PCB. Distinguish **supplier-fitted**, **manually fitted/off-board**, **intentionally unpopulated**, and **still unknown**. A blank supplier number, an unmatched placement, or stock status is not permission to drop a part or accept a default substitute. Check the BOM/CPL preview again after adjustments.

</details>

## 3. Check quantities and separate purchases

A standard V3 configuration in this manual uses **14 physical boards across eight designs**. Two standard boxes need **28 physical boards**: two MAIN, two feeder MAIN, two feeder IR barriers, two lighting, two nosepoke, two tunnels, four screen MAIN and twelve IR curtains. The count includes one nosepoke board per box, which the standard V3 assembly tutorials do not build. This is the build count, not the supplier minimum or a recommendation about spares. For other quantities and configurations, use {doc}`../build/quantities` and {doc}`pcbs`.

<details>
<summary><strong>Off-board checklist · cables, displays and mechanics</strong></summary>

The [hardware README lists examples](https://github.com/Open-BeatBox/Open-BeatBox_Hardware/blob/47f3a5f356e2c14b554b5526ec95740badb274b7/electronics/README.md#additional-components-to-order): 12 V supply, screen and tunnel PicoBlade cables, DB9 cables, USB-C cable, two displays per standard box, a feeder motor and a camera example. Cross-check options and quantities against the {doc}`../build/bom` and the module tutorials. For the standard feeder, the specified motor is the [Gotronic 14HM11-0404S](https://www.gotronic.fr/art-moteur-14hm11-0404s-23048.htm) (NEMA 14, code 31115). The current Master BOM link goes to a different motor, 17HS15-0404S. Use the specified reference, not the older link. A PCB assembly quote does not include these off-board parts or the enclosure.

</details>

## 4. Stop for review before ordering

- [ ] One recorded revision and one consistent production set for each board.
- [ ] Fabrication settings and assembly sides confirmed for the chosen revision.
- [ ] Every missing, manual-fit or intentionally unpopulated part accounted for.
- [ ] Preview checked for connector orientation, polarity and rotations.
- [ ] Supplier minimum, ordered quantities, assembly exclusions, total cost and delivery checked.

## Reference: what the 17 December public files contain

These facts were read from the `production/` files at commit `3732b3d`. They are observations, not order instructions. If the designers have given you files from a later revision, read these facts again from those files: counts, sides and part numbers may differ.

- **Layers.** Every Gerber archive contains four copper layers (`F_Cu`, `In1_Cu`, `In2_Cu`, `B_Cu`): the eight designs are four-layer boards.
- **Placement entries by side**, from the `Layer` column of `positions.csv`. A placement entry is a position in the export. It does not show that the supplier will fit the part, or that the part is fitted at all: it may be a connector fitted by hand, a placeholder or an unpopulated position.

  | Board | Placement entries on top | Placement entries on bottom |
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

  On four boards (`BB_feeder_main_V1`, `BB_feeder_IRBarrier_V1`, `BB_screen_main_V1`, `BB_nosepoke_V1`) the column holds manufacturer references (for example `RP2040`) where it is filled, and no LCSC number at all. Rows with an empty column are mostly resistors and capacitors given by value only; they also include a few named parts, for example the USB-serial chip `FT234XD` on the main-module board. Check each match before assigning a supplier reference; do not copy it from another board without confirming value, footprint and manufacturer part ({doc}`../build/quantities`).

## After the boards arrive

- [ ] Count the boards against {doc}`pcbs`.
- [ ] Note the commit of the files you ordered from, and for the main-module board which revision it is ({ref}`pcbs-status`).
- [ ] Inspect visually: connectors seated, no solder bridges, correct orientation.
- [ ] **Before flashing:** confirm that the firmware pin map matches the actual PCB revision, especially the MAIN shield. If the combination has not been confirmed, stop and ask the maintainers. Once confirmed, follow {doc}`flashing-cards` before closing each board into its housing.
