# How to order PCBs for your first BEATBox V3

Never ordered a circuit board before? Start by preparing **one quote for the main board**. Once you know the steps, repeat them for the other board designs. You don't need to install KiCad or open the design files to prepare the quote. You place the order from your own JLCPCB account: JLCPCB does not let one account share an order with another.

**The designers recommend assembled boards.** The supplier makes the board and fits the parts you approve. A **bare board** is just the board, with no electronic parts fitted. Choose bare boards only if someone in your lab can source and solder the parts.

```{admonition} Prepare the quote now. Wait before paying.
:class: important
The links below point to a [versioned public file set](https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/47f3a5f356e2c14b554b5526ec95740badb274b7/electronics) so you can find the right files and learn the process. Before you order, ask the BEATBox team to confirm **which file revision to use**, the fabrication settings, and which parts the supplier should fit. The public file set isn't a confirmed production cart.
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
<tr data-per-box="1"><th scope="row" style="text-align: left"><a href="https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/47f3a5f356e2c14b554b5526ec95740badb274b7/electronics/BB_RPI_shield_V1/production">Main board</a><small> BB_RPI_shield_V1</small></th><td>1</td><td class="bb-count">1</td></tr>
<tr data-per-box="2"><th scope="row" style="text-align: left"><a href="https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/47f3a5f356e2c14b554b5526ec95740badb274b7/electronics/BB_screen_main_V1/production">Screen controller</a><small> BB_screen_main_V1</small></th><td>2</td><td class="bb-count">2</td></tr>
<tr data-per-box="6"><th scope="row" style="text-align: left"><a href="https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/47f3a5f356e2c14b554b5526ec95740badb274b7/electronics/BB_IR_light_curtain_V2_38k/production">Infrared curtain</a><small> BB_IR_light_curtain_V2_38k</small></th><td>6</td><td class="bb-count">6</td></tr>
<tr data-per-box="1"><th scope="row" style="text-align: left"><a href="https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/47f3a5f356e2c14b554b5526ec95740badb274b7/electronics/BB_feeder_main_V1/production">Pellet feeder controller</a><small> BB_feeder_main_V1</small></th><td>1</td><td class="bb-count">1</td></tr>
<tr data-per-box="1"><th scope="row" style="text-align: left"><a href="https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/47f3a5f356e2c14b554b5526ec95740badb274b7/electronics/BB_feeder_IRBarrier_V1/production">Feeder pellet sensor</a><small> BB_feeder_IRBarrier_V1</small></th><td>1</td><td class="bb-count">1</td></tr>
<tr data-per-box="1"><th scope="row" style="text-align: left"><a href="https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/47f3a5f356e2c14b554b5526ec95740badb274b7/electronics/BB_lighting_V1/production">Lighting ring</a><small> BB_lighting_V1</small></th><td>1</td><td class="bb-count">1</td></tr>
<tr data-per-box="1"><th scope="row" style="text-align: left"><a href="https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/47f3a5f356e2c14b554b5526ec95740badb274b7/electronics/BB_tunnel_V1/production">Tunnel controller</a><small> BB_tunnel_V1</small></th><td>1</td><td class="bb-count">1</td></tr>
<tr data-per-box="1"><th scope="row" style="text-align: left"><a href="https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/47f3a5f356e2c14b554b5526ec95740badb274b7/electronics/BB_nosepoke_V1/production">Nosepoke board</a><small> BB_nosepoke_V1</small></th><td>1</td><td class="bb-count">1</td></tr>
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

These are the boards you need to build, **not necessarily the quantities the supplier will sell**. If the supplier requires a minimum, record both numbers so you can see how many spares you're paying for. The count includes one nosepoke board per box, which the standard V3 assembly tutorials do not build. For a build without a standard module, check {doc}`pcbs` and {doc}`../build/quantities` rather than guessing which boards to remove.

## 2. Download the files for your first board

Start with the **Main board** folder above. Keep the files together in a folder named for that board and its revision. On GitHub, open each file and use its download control; don't copy the text from the web preview. Use all the files from the **same revision**.

| File you see | What it tells the factory | When to upload it |
| --- | --- | --- |
| The board's `.zip` file (Gerbers and drill files) | What shape to make the board and where to drill | Always. Keep it zipped. |
| `bom.csv` (bill of materials) | Which electronic parts to fit | Only for assembly |
| `positions.csv` (component placement list, or CPL) | Where each part goes, which way it faces and which side it goes on | Only for assembly |
| `designators.csv` | A reference list of the part labels printed on the board | Keep for reference. It is not the CPL. |

**ZIP won't open or upload?** If the download is a tiny text file, you probably got a Git LFS pointer. Download the actual ZIP from the file's GitHub page, or ask the team for the production archive. Don't upload the pointer or a ZIP of the entire repository.

## 3. Prepare the quote at JLCPCB

1. **Upload the board ZIP first.** In the preview, check that the board looks like the one you selected. Look at its outline and connector holes. Enter the number for **this design**, not the total number of boards in the box.
2. **Check the board settings.** If the site asks for thickness, layer stack, finish or panel settings, use the values confirmed for that exact board revision. The design README recommends lead-free HASL as a finish; that isn't a complete set of approved options. Save the quote as a draft if you're missing a value.
3. **Choose assembly if you want parts fitted.** Turn on PCB assembly and use the confirmed side or sides. Upload `bom.csv` as the BOM and `positions.csv` as the CPL. If you're ordering **bare boards**, leave assembly off and skip straight to the final review.
4. **Review the parts list and picture of the assembled board.** Check that the selected parts match the list. In the preview, pay particular attention to connectors, LEDs and diodes. If you're new to this, save a screenshot and ask the BEATBox team to check the part orientation before you pay. See [JLCPCB’s BOM and placement guide](https://jlcpcb.com/help/article/advice-for-bom-and-cpl-files-preparation).

<details>
<summary><strong>What if JLCPCB flags or can't find a part?</strong></summary>

Write down the designator (the part’s label on the board, such as J401), the warning and any suggested replacement. Ask whether it should be fitted by JLCPCB, fitted by hand, or left empty. Don't accept an automatic substitute or drop a line to clear a warning. A location on the underside in the preview does not by itself mean you should buy assembly for both sides.

</details>

## 4. Before you pay

Send the BEATBox team your first-board quote and placement preview for review. Include **the file revision, chosen settings, board count, flagged parts and anything the supplier won't fit**. Once that's resolved, repeat the process for each remaining board design. Review the total price, shipping and lead time across all designs.

**Don't forget the parts that don't come in the PCB order.** The displays, power supply, cables, feeder motor and enclosure are separate. Check the {doc}`../build/bom` and the [electronics parts list](https://github.com/Open-BeatBox/Open-BeatBox_Hardware/blob/47f3a5f356e2c14b554b5526ec95740badb274b7/electronics/README.md#additional-components-to-order). The specified standard feeder motor is the [Gotronic 14HM11-0404S](https://www.gotronic.fr/art-moteur-14hm11-0404s-23048.htm) (code 31115).

<details>
<summary><strong>Quick check before placing the order</strong></summary>

- The team confirmed which revision to order, the settings and what the supplier should fit.
- Each design uses its own matching ZIP, BOM and CPL (or just ZIP for bare boards).
- The quote has the right quantity for each design and lists any supplier-forced extras.
- Each missing or flagged part is accounted for, including parts you will fit yourself.
- You know what’s in the PCB quote, what to buy separately, and when each will arrive.

</details>

## When the boards arrive

Count the boards and check for visible damage, unexpected missing parts or connectors facing the wrong way. Keep a note of the revision you ordered, and for the main board which revision it is ({ref}`pcbs-status`). **Before flashing**, confirm that the firmware pin map matches the physical board revision, especially the main board. If you haven't confirmed the match, ask the maintainers before following {doc}`flashing-cards`.

<details>
<summary><strong>For the lab reviewer: what the public files do and do not establish</strong></summary>

The public snapshot shows four copper layers for the eight designs. Its placement lists include mechanical holes, test points, jumpers and some entries with no BOM line. The screen controller's two bottom entries are placeholders in that snapshot. See the [versioned hardware README](https://github.com/Open-BeatBox/Open-BeatBox_Hardware/blob/47f3a5f356e2c14b554b5526ec95740badb274b7/electronics/README.md) and {doc}`pcbs` for the file-level reference. These are observations about the exports, not approved fabrication or assembly settings. They were read from the `production/` files at commit `3732b3d`; if the designers give you files from a later revision, read them again from those files.

**Placement entries by side**, from the `Layer` column of `positions.csv`. A placement entry is a position in the export. It does not show that the supplier will fit the part, or that the part is fitted at all: it may be a connector fitted by hand, a placeholder or an unpopulated position.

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

**Positions without a BOM line.** On seven boards `positions.csv` lists designators that `bom.csv` does not: those beginning with `H`, `TP` and `JP` (in KiCad's usual naming, mounting holes, test points and jumpers; `JP` on the screen board only) and, on six of the boards, one connector (`J204`, `J303` or `J304`). No component is specified for these positions; whether they are meant to stay empty is a question for the designers.

**LCSC part numbers.** The last column of `bom.csv` is headed *LCSC Part #*, but it does not always hold an LCSC number (the letter C followed by digits):

```{include} ../build/quantities/generated/board_bom_summary.inc
```

On four boards (`BB_feeder_main_V1`, `BB_feeder_IRBarrier_V1`, `BB_screen_main_V1`, `BB_nosepoke_V1`) the column holds manufacturer references (for example `RP2040`) where it is filled, and no LCSC number at all. Rows with an empty column are mostly resistors and capacitors given by value only; they also include a few named parts, for example the USB-serial chip `FT234XD` on the main board. Check each match before assigning a supplier reference; do not copy it from another board without confirming value, footprint and manufacturer part ({doc}`../build/quantities`).

</details>
