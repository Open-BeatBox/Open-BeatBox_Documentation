# How to order PCBs for your first BEATBox V3

Never ordered a circuit board before? Start by preparing **one quote for the main board**. Once you know the steps, repeat them for the other board designs. You don't need to install KiCad or open the design files to prepare the quote. You place the order from your own JLCPCB account: JLCPCB does not let one account share an order with another.

**The designers recommend assembled boards.** The supplier makes the board and fits the parts you approve. A **bare board** is just the board, with no electronic parts fitted. Choose bare boards only if someone in your lab can source and solder the parts.

```{admonition} Production revision and settings confirmed (21 December 2026)
:class: important
The links below point to the [confirmed production file set](https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/87a6b8092e1dd36b6d9167515270c8ff339512f7/electronics) (ICM GitLab commit `ded4b8e`, 18 December 2026, confirmed by the ICM fab lab on 21 December 2026 for all eight V3 boards), and Step 3 below gives the confirmed JLCPCB fabrication and assembly settings.

Boards from this revision have **not been manufactured or tested yet** ({ref}`pcbs-status`). Treat an order placed now as a first production run, and check component polarity and connector orientation in JLCPCB's preview before paying.
```

## 1. Count the boards you need

Pick the number of **standard V3 boxes** you're building. Each design is ordered separately. For example, two boxes need **2 main boards, 4 screen controllers and 12 infrared curtains**.

```{raw} html
<div class="bb-planner" id="bb-order-planner">
  <p><label for="bb-boxes"><strong>How many boxes?</strong></label>
  <input type="number" id="bb-boxes" min="1" max="999" step="1" value="1" inputmode="numeric" style="width: 5rem"></p>
  <p role="status" id="bb-order-total">1 standard V3 = 14 boards in total.</p>
  <div class="bb-scroll" style="overflow-x: auto"><table class="docutils align-default">
  <thead><tr><th scope="col">Board and files</th><th scope="col">Per box</th><th scope="col">For your build</th></tr></thead>
  <tbody>
<tr data-per-box="1"><th scope="row" style="text-align: left"><a href="https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/87a6b8092e1dd36b6d9167515270c8ff339512f7/electronics/BB_RPI_shield_V1/production">Main board</a><small> BB_RPI_shield_V1</small></th><td>1</td><td class="bb-count">1</td></tr>
<tr data-per-box="2"><th scope="row" style="text-align: left"><a href="https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/87a6b8092e1dd36b6d9167515270c8ff339512f7/electronics/BB_screen_main_V1/production">Screen controller</a><small> BB_screen_main_V1</small></th><td>2</td><td class="bb-count">2</td></tr>
<tr data-per-box="6"><th scope="row" style="text-align: left"><a href="https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/87a6b8092e1dd36b6d9167515270c8ff339512f7/electronics/BB_IR_light_curtain_V2_38k/production">Infrared curtain</a><small> BB_IR_light_curtain_V2_38k</small></th><td>6</td><td class="bb-count">6</td></tr>
<tr data-per-box="1"><th scope="row" style="text-align: left"><a href="https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/87a6b8092e1dd36b6d9167515270c8ff339512f7/electronics/BB_feeder_main_V1/production">Pellet feeder controller</a><small> BB_feeder_main_V1</small></th><td>1</td><td class="bb-count">1</td></tr>
<tr data-per-box="1"><th scope="row" style="text-align: left"><a href="https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/87a6b8092e1dd36b6d9167515270c8ff339512f7/electronics/BB_feeder_IRBarrier_V1/production">Feeder pellet sensor</a><small> BB_feeder_IRBarrier_V1</small></th><td>1</td><td class="bb-count">1</td></tr>
<tr data-per-box="1"><th scope="row" style="text-align: left"><a href="https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/87a6b8092e1dd36b6d9167515270c8ff339512f7/electronics/BB_lighting_V1/production">Lighting ring</a><small> BB_lighting_V1</small></th><td>1</td><td class="bb-count">1</td></tr>
<tr data-per-box="1"><th scope="row" style="text-align: left"><a href="https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/87a6b8092e1dd36b6d9167515270c8ff339512f7/electronics/BB_tunnel_V1/production">Tunnel controller</a><small> BB_tunnel_V1</small></th><td>1</td><td class="bb-count">1</td></tr>
<tr data-per-box="1"><th scope="row" style="text-align: left"><a href="https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/87a6b8092e1dd36b6d9167515270c8ff339512f7/electronics/BB_nosepoke_V1/production">Nosepoke board <em>(optional)</em></a><small> BB_nosepoke_V1</small></th><td>1</td><td class="bb-count">1</td></tr>
  </tbody></table></div>
  <noscript><p>The total column is shown for one box. Multiply each quantity by the number of boxes you are building.</p></noscript>
</div>
<script>
(() => {
  const panel = document.getElementById("bb-order-planner");
  const boxes = panel.querySelector("#bb-boxes");
  const rows = Array.from(panel.querySelectorAll("tr[data-per-box]"));
  function update() {
    const n = Number(boxes.value);
    if (!Number.isInteger(n) || n < 1 || n > 999) {
      rows.forEach(row => row.querySelector(".bb-count").textContent = "—");
      panel.querySelector("#bb-order-total").textContent = "Enter a whole number from 1 to 999.";
      return;
    }
    let total = 0;
    rows.forEach(row => {
      const count = n * Number(row.dataset.perBox);
      row.querySelector(".bb-count").textContent = count;
      total += count;
    });
    panel.querySelector("#bb-order-total").textContent =
      n + (n === 1 ? " standard V3 = " : " standard V3s = ") + total + " boards in total.";
  }
  boxes.addEventListener("input", update);
  update();
})();
</script>
```

These are the boards you need to build, **not necessarily the quantities the supplier will sell**. JLCPCB usually enforces a minimum PCB quantity (for example, 5 bare boards per design) while allowing a smaller assembled quantity (for example, 2 assembled boards out of 5). Record both numbers so you know how many spares you are paying for. The total above (14 boards/box) includes one **optional** nosepoke board (`BB_nosepoke_V1`), which is **not required by default** for a standard V3 box (**13 boards/box**, or **26 boards for two standard boxes** without nosepoke). For a build without another module, check {doc}`pcbs` and {doc}`../build/quantities` rather than guessing which boards to remove.

## 2. Download the files for your first board

Start with the **Main board** folder above. Keep the files together in a folder named for that board and its revision (`ded4b8e`). On GitHub, open each file and use its download control; don't copy the text from the web preview. **Always use the ZIP, `bom.csv` and `positions.csv` from the same revision** — do not mix files from older revisions (for example, feeder connector `J501` changed footprint and position in `ded4b8e`).

| File you see | What it tells the factory | When to upload it |
| --- | --- | --- |
| The board's `.zip` file (Gerbers and drill files) | What shape to make the board and where to drill | Always. Keep it zipped. |
| `bom.csv` (bill of materials) | Which electronic parts to fit | Only for assembly |
| `positions.csv` (component placement list, or CPL) | Where each part goes, which way it faces and which side it goes on | Only for assembly |
| `designators.csv` | A reference list of the part labels printed on the board | Keep for reference. It is not the CPL. |

**ZIP won't open or upload?** If the download is a tiny text file, you probably got a Git LFS pointer. Download the actual ZIP from the file's GitHub page, or clone the Hardware repository with `git lfs install`. Don't upload the pointer or a ZIP of the entire repository.

## 3. Prepare the quote at JLCPCB

### Confirmed fabrication and assembly settings

The ICM fab lab confirmed the following JLCPCB settings on 21 December 2026 for all eight designs at revision `ded4b8e`:

| Setting | Value to select | Notes |
| --- | --- | --- |
| **PCB Thickness** | **1.6 mm** | Applies to **all eight boards**, including the main board (`BB_RPI_shield_V1`) |
| **Surface Finish** | **LeadFree HASL** | **Change this from the default** (see red underline in the reference screenshot below) |
| **All other PCB options** | **Keep defaults** | 4 layers (auto-detected from Gerber ZIP), FR-4 TG135, 1 oz outer / 0.5 oz inner copper, green solder mask, white silkscreen, single PCB |
| **Assembly side — single-sided boards** | **Top Side** | `BB_RPI_shield_V1`, `BB_feeder_main_V1`, `BB_IR_light_curtain_V2_38k`, `BB_tunnel_V1` |
| **Assembly side — double-sided boards** | **Both Sides** *(or Top Side + hand-solder bottom connectors)* | **`BB_lighting_V1`** and **`BB_screen_main_V1`** require parts on both sides. JLCPCB can assemble both sides directly, or you can choose **Top Side** only and solder the bottom connectors yourself (see below) |
| **Photo-interrupter boards** | **Check bottom part in preview** | `BB_feeder_IRBarrier_V1` (`U101`) and `BB_nosepoke_V1` (`U501`) place the through-hole `GP1A57HRJ00F` sensor on the bottom side in `positions.csv`; confirm in JLCPCB's preview whether JLCPCB fits it or whether you solder it by hand |
| **Passives without an LCSC code** | **Free choice (0603)** | Standard resistors and capacitors with no LCSC code can use any matching **0603** part proposed by JLCPCB. Match package and voltage rating on the three larger capacitors (`C405`/`C406` 1210 on main; `C504` 1206 on feeder). Leave bare PCB test points (`TP*`) unpopulated |

```{figure} ../_static/img/jlcpcb-order-settings.png
:alt: JLCPCB order form for BB_RPI_shield_V1 showing default 4-layer 1.6 mm settings, LeadFree HASL underlined in red, and Top Side PCB Assembly enabled
:figclass: jlcpcb-screenshot
:width: 680px

**Reference JLCPCB order settings** (provided by the ICM fab lab for `BB_RPI_shield_V1`). Leave every PCB parameter at its default except **Surface Finish**, which is set to **LeadFree HASL** (underlined in red). Confirm **1.6 mm** thickness, enable **PCB Assembly**, and select the assembly side(s) for each board. Click the image to view full size.
```

### Step-by-step on JLCPCB

1. **Upload the board ZIP first.** In the preview, check that the board looks like the one you selected (outline, mounting holes, connector holes) and that **4 layers** are detected. Enter the PCB quantity for **this design**, not the total number of boards in the box.
2. **Set the PCB parameters.** Confirm **PCB Thickness = 1.6 mm**, change **Surface Finish** to **LeadFree HASL**, and leave all other PCB fabrication parameters at their defaults (as in the screenshot above).
3. **Enable PCB Assembly (recommended).** Toggle **PCB Assembly** on, set your assembled board quantity (**PCBA Qty**), and choose the assembly side(s):
   - **`BB_lighting_V1`** and **`BB_screen_main_V1`**: select **Both Sides** so JLCPCB fits the bottom connectors too — or select **Top Side** only if you prefer to buy and hand-solder those connectors yourself (see the DIY option below).
   - **All other single-sided boards**: select **Top Side**.
   - Upload `bom.csv` as the **BOM** and `positions.csv` as the **CPL**. If you are ordering **bare boards**, leave PCB Assembly off and skip straight to Step 4.
4. **Match components and inspect the placement preview.**
   - **0603 passives without an LCSC number:** accept JLCPCB's suggested matching **0603** resistors/capacitors (check the value and tolerance).
   - **Larger capacitors without an LCSC number:** on `BB_RPI_shield_V1` select matching `1210` parts for `C405` (`22 µF`) and `C406` (`10 µF, 25 V`); on `BB_feeder_main_V1` select a matching `1206` part for `C504` (`4.7 µF, 16 V`).
   - **Test points (`TP*`):** `TP1/TP2/TP5` on `BB_IR_light_curtain_V2_38k` and `TP301–TP303` on `BB_tunnel_V1` / `BB_nosepoke_V1` are bare copper pads — mark them as do-not-populate.
   - **Feeder IR barrier (`BB_feeder_IRBarrier_V1`):** its `bom.csv` still lists manufacturer codes instead of LCSC codes for `J101` (`53048-0310`) and `U101` (`GP1A57HRJ00F`). Verify and select the matching parts in JLCPCB's library (the other V3 boards use `C505275` for `53048-0310` and `C919627` for `GP1A57HRJ00F`).
   - **Visual check:** inspect the 2D/3D placement preview closely, paying special attention to **connectors, LEDs, diodes and IC pin-1 orientation**. See [JLCPCB's BOM and placement guide](https://jlcpcb.com/help/article/advice-for-bom-and-cpl-files-preparation).

<details>
<summary><strong>Optional: hand-soldering the bottom connectors instead of Both-Sides assembly</strong></summary>

If you prefer to order **Top Side** assembly only on `BB_lighting_V1` and `BB_screen_main_V1` (for example to reduce assembly cost and solder the through-hole/bottom connectors yourself), purchase these connectors separately (or pin-compatible equivalents):

| Board | Designators | Part number | Quantity per box |
| --- | --- | --- | ---: |
| `BB_lighting_V1` | `J401` | `D09P24A4PA00LF` (DB9 male, right-angle) | 1 |
| `BB_lighting_V1` | `J402` | `D09S24A4PA00LF` (DB9 female, right-angle) | 1 |
| `BB_screen_main_V1` (×2/box) | `BOM401`, `BOM402` | `M20-7822046` (2×20 pin header) | 4 |

</details>

<details>
<summary><strong>What if JLCPCB flags a named IC or connector as out of stock?</strong></summary>

Write down the designator (such as `U301` or `J401`), the LCSC code and the warning. Do **not** accept an automatic substitute for an IC, sensor, LED or connector without checking the footprint and pinout first — ask the BEATBox team in [Discussions](https://github.com/Open-BeatBox/Open-BeatBox.github.io/discussions) whether to wait for restock, use a verified equivalent, or fit the part by hand.

</details>

## 4. Before you pay

If this is your first BEATBox order, save screenshots of your main-board quote and placement preview and double-check every item below before paying. Once your first board is confirmed, repeat Steps 2–3 for each remaining design and review total cost, shipping and lead time across all eight designs.

**Don't forget the parts that do not come in the PCB order.** In addition to the assembled PCBs, order separately:

- **Light pipe `515-1049`** (Dialight `515-1049F`, **1 per box** for `BB_RPI_shield_V1`, designator `LG401`) — removed from the PCB assembly BOM; order and fit by hand.
- **Optional bottom connectors** (`D09P24A4PA00LF`, `D09S24A4PA00LF`, `M20-7822046`, or equivalents) **only if** you chose Top-Side-only assembly for `BB_lighting_V1` / `BB_screen_main_V1`.
- **Displays, power supply, cables, feeder motor and enclosure:** check the {doc}`../build/bom` and the [electronics parts list](https://github.com/Open-BeatBox/Open-BeatBox_Hardware/blob/87a6b8092e1dd36b6d9167515270c8ff339512f7/electronics/README.md#additional-components-to-order). Order **one DB9 cable per module, MAIN included** (6 cables for a standard box without nosepoke; 7 with nosepoke). The specified standard feeder motor is the [Gotronic 14HM11-0404S](https://www.gotronic.fr/art-moteur-14hm11-0404s-23048.htm) (code 31115).

<details>
<summary><strong>Quick check before placing the order</strong></summary>

- All files come from the confirmed `ded4b8e` revision (`Open-BeatBox_Hardware` snapshot `87a6b80`) — no mixing of old and new ZIP/BOM/CPL files.
- **PCB Thickness = 1.6 mm** and **Surface Finish = LeadFree HASL** are set on every board; all other fabrication options are left at default.
- **`BB_lighting_V1`** and **`BB_screen_main_V1`** are set to **Both Sides** assembly (or you have added `D09P24A4PA00LF`, `D09S24A4PA00LF` and `M20-7822046` to your separate parts order).
- Component orientation (connectors, LEDs, diodes, ICs) is verified in JLCPCB's placement preview.
- The quote has the right PCB/PCBA quantity for each design, and any supplier minimum spares are accounted for.
- Separate orders cover the **`515-1049`** light pipe, TFT screens, 12 V power supply, PicoBlade/DB9/USB-C cables, `14HM11-0404S` feeder motor and enclosure parts.

</details>

## When the boards arrive

Count the boards and check for visible damage, unexpected missing parts or connectors facing the wrong way. Keep a note of the revision you ordered (`ded4b8e`), and for the main board confirm its revision ({ref}`pcbs-status`). **Before flashing**, confirm that the firmware pin map matches the physical board revision, especially the main board ({doc}`../project/status`, H8). If the pin-map disposition is still open, ask the maintainers before following {doc}`flashing-cards`.

<details>
<summary><strong>For the lab reviewer: file-level reference at revision ded4b8e</strong></summary>

The confirmed production snapshot (`ded4b8e`, published at `Open-BeatBox_Hardware` commit `87a6b80`) has four copper layers and 1.6 mm board thickness across all eight designs. Its placement lists still include mechanical holes (`H*`), test points (`TP*`), jumpers (`JP*`) and some unpopulated header positions that have no BOM line. See the [versioned hardware README](https://github.com/Open-BeatBox/Open-BeatBox_Hardware/blob/87a6b8092e1dd36b6d9167515270c8ff339512f7/electronics/README.md) and {doc}`pcbs` for the board-level reference.

**Placement entries by side**, read from the `Layer` column of `positions.csv` at `ded4b8e`:

| Board | Placement entries on top | Placement entries on bottom |
| --- | ---: | --- |
| `BB_RPI_shield_V1` | 135 | none *(light pipe `LG401` removed; ordered and fitted by user)* |
| `BB_feeder_main_V1` | 107 | none *(terminal block `J501` updated with `C2757925`)* |
| `BB_feeder_IRBarrier_V1` | 4 | 1 (`U101`, through-hole photo-interrupter `GP1A57HRJ00F`) |
| `BB_lighting_V1` | 103 | 2 (`J401` `C75752`, `J402` `C183530` — DB9 connectors) |
| `BB_screen_main_V1` | 85 | 2 (`BOM401`, `BOM402` — `M20-7822046`, `C7499336`) |
| `BB_IR_light_curtain_V2_38k` | 29 | none |
| `BB_tunnel_V1` | 85 | none |
| `BB_nosepoke_V1` | 82 | 1 (`U501`, through-hole photo-interrupter `GP1A57HRJ00F`, `C919627`) |

**Positions without a BOM line.** On seven boards `positions.csv` lists designators that `bom.csv` does not: mounting holes (`H*`), test points (`TP*`), jumpers (`JP*`, on the screen board only) and, on six of the boards, one unpopulated connector (`J204`, `J303` or `J304`). All 547 BOM designators across the eight boards have a matching entry in `positions.csv`.

**LCSC part numbers.** Across the eight `bom.csv` files at `ded4b8e`, seven of eight boards now have valid LCSC `C…` numbers for every named component (77 existing designators updated across six boards compared with `3732b3d`):

```{include} ../build/quantities/generated/board_bom_summary.inc
```

Only `BB_feeder_IRBarrier_V1` (unchanged in `ded4b8e`) still carries manufacturer strings in the LCSC column (`J101`: `53048-0310`; `U101`: `GP1A57HRJ00F`). Empty cells across all eight boards are 340 standard `0603` passives (free choice in JLCPCB's library), three larger SMD capacitors (`C405`/`C406` `1210` on `BB_RPI_shield_V1`; `C504` `1206` on `BB_feeder_main_V1`), and nine bare PCB test points (`TP*`, do not populate). See {doc}`../build/quantities` for the consolidated part counts across multiple boxes.

</details>
