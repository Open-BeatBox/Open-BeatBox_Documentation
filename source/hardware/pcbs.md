# Circuit boards (PCBs)

Open-BEATBox uses **eight circuit-board designs**, all drawn in [KiCad](https://www.kicad.org/) and stored in the `electronics/` folder of the [Hardware repository](https://github.com/Open-BeatBox/Open-BeatBox_Hardware/tree/main/electronics). Each design has its own folder with the same structure.

All boards are built around the **RP2040** microcontroller and talk over the **CAN bus** using the **MCP25625** controller, and share the same core circuit. Only the parts needed for a board's function are added.

(pcbs-status)=
## Status of the board files (22 December 2026)

```{admonition} Production revision confirmed, boards not yet made
:class: important
- The designers (the ICM fab lab) confirmed on 21 December 2026 that **commit `ded4b8e` of their GitLab repository** (18 December 2026) is the revision to manufacture for all eight boards, together with the JLCPCB fabrication and assembly settings recorded in {doc}`ordering-pcbs`.
- Compared with release `biorxiv-v1`, this incorporates two updates: the **4 December 2026 (`3732b3d`)** main-board pin reassignment (`BB_RPI_shield_V1` only, see below) and the **17–18 December 2026 (`ded4b8e`)** JLCPCB manufacturing corrections across six boards (LCSC part numbers populated, feeder `J501` updated, lighting bottom DB9 connectors `J401`/`J402` added to BOM/placements, main-board light pipe `LG401` removed to be fitted by the user, and Gerber/IPC production files regenerated).
- **No board has been manufactured from the final files yet.** Treat an order placed now as a first production run.
- The `main` branch of the Hardware repository on GitHub holds the confirmed `ded4b8e` files since 22 December 2026; release `biorxiv-v1` holds the earlier revision. Check which one you have before ordering (next section) and never mix Gerber, BOM and placement files from different revisions.
```

### The main-module board revision (4 December 2026, preserved in `ded4b8e`)

The revision keeps the folder name `BB_RPI_shield_V1`. On 4 December 2026 (`3732b3d`) it moved two RP2040 signals; the 18 December 2026 (`ded4b8e`) manufacturing update kept the exact same U203 pin assignment and updated BOM/placement entries (`U405` FT234XD `C132158`, `D303`/`D401` `C233383`, and removal of light pipe `LG401`). Comparing `production/netlist.ipc` against release `biorxiv-v1` gives exactly two moved signals:

| Signal | RP2040 pin before | RP2040 pin at `3732b3d` / `ded4b8e` |
| --- | --- | --- |
| Real-time clock, I²C clock (`I2C_SCL`, to the DS3231) | GPIO9 | **GPIO11** |
| User button (SW202, through R203) | GPIO11 | **GPIO9** |

The I²C data line of the clock stays on GPIO10. Nothing else differs between the two netlists.

To tell which revision a copy of the files is: open `production/netlist.ipc` in a text editor and look for the line that contains `/MCU/I2C_SCL` and `U203`. The pin number that follows `U203` is `-14` in the final revision (pin 14 of the chip is GPIO11) and `-12` in the previous one (pin 12 is GPIO9).

```{admonition} The firmware's pin table does not match the final board
:class: warning
The firmware's table of main-module pins (`micropython/libs/bb_pin_map.py`) differs from the final netlist for the clock, the user button, one LED and the memory-card detect line, in V0.0.rc as in the published release. None of these pins is used by the experiment path (serial link and CAN bus match). The comparison is in {doc}`../project/status` (H8); a bring-up and pin-map fix patch (tagged **`V0.0.rc-1`**) is planned once the `ded4b8e` boards are produced and received.
```

## The eight boards

| Board (folder) | Quantity per box | Module | What it does |
| --- | ---: | --- | --- |
| `BB_RPI_shield_V1` | 1 | Main | Connection to the computer; distributes 5 V and 12 V; microSD slot; real-time clock; CAN communication with every module |
| `BB_feeder_main_V1` | 1 | Feeder | Controls pellet distribution with an **A4988** driver and a **14HM11-0404S** stepper motor |
| `BB_feeder_IRBarrier_V1` | 1 | Feeder | Infrared photo-interrupter **GP1A57HRJ00F** that detects pellets in the feeder |
| `BB_lighting_V1` | 1 | Lighting | Drives 5000 K white, 615 nm red and 940 nm infrared LEDs through a **PCA9955B** driver |
| `BB_screen_main_V1` | 2 | Screens | Drives a 2.8″ TFT screen with touch (ILI9341, Adafruit) over an 8-bit parallel bus; backlight control |
| `BB_IR_light_curtain_V2_38k` | 6 | Screens and tunnel | Pairs of boards that emit and detect **38 kHz** pulsed infrared beams (insensitive to room light); individual beam states (tunnel) and a combined output (screens) |
| `BB_tunnel_V1` | 1 | Tunnel | Reads a pair of light-curtain boards to find the direction and speed of movement; Qwiic connector; free pins for expansion |
| `BB_nosepoke_V1` | 1 *(optional)* | Nosepoke | Infrared photo-interrupter **GP1A57HRJ00F** for nose-poke detection (**optional — not required by default** for a standard box) |

The quantity of `BB_IR_light_curtain_V2_38k` is 6 because each of the two screens uses two (four in total) and the tunnel uses two. That makes **13 boards per standard box** (without the optional nosepoke board), or **14 boards per box** if you include `BB_nosepoke_V1`. For several boxes, {doc}`../build/quantities` multiplies the boards and their components for 4, 8 and 12 boxes.

On `BB_RPI_shield_V1`, the on-board USB-serial bridge (`U405`) is an **`FT234XD`** (LCSC `C132158`), which enumerates as **`FT230X`** on Ubuntu/Linux hosts.

## How the boards map to the assembly tutorials

The tutorials and the {doc}`Master BOM <../build/bom>` use their own item identifiers. This table connects them to the board folders in the Hardware repository.

| BOM item | Tutorial | Board folder |
| --- | --- | --- |
| `PCB-FDR-001` | Feeder (`MOD-FDR`) | `BB_feeder_main_V1` |
| `PCB-FDR-002` | Feeder (`MOD-FDR`) | `BB_feeder_IRBarrier_V1` |
| `PCB-LGT-001` | Light ring (`MOD-LGT`) | `BB_lighting_V1` |
| `PCB-PBG-001` | Photobeam gate (`MOD-PBG`) | `BB_tunnel_V1` |
| `PCB-PBG-002` (×2) | Photobeam gate (`MOD-PBG`) | `BB_IR_light_curtain_V2_38k` |
| `PCB-SCR-001` (×2) | Screen (`MOD-SCR`) | `BB_screen_main_V1` |
| `PCB-SCR-002` (×4) | Screen (`MOD-SCR`) | `BB_IR_light_curtain_V2_38k` |
| *(no BOM row yet)* | — | `BB_RPI_shield_V1` (main module) |
| *(no BOM row yet)* | — | `BB_nosepoke_V1` |

```{admonition} Known gap
:class: warning
The Master BOM does not yet contain rows for the main module board or the nosepoke board, and no tutorial builds the main module. Until it does, use the board folders above and the information on this page. The Master BOM also counts the screen-module items for one screen, whereas a box has two; the table above and {doc}`../build/quantities` give the per-box numbers. See {doc}`../project/status`.
```

## What is inside each board folder

```text
BB_feeder_main_V1/
├── BB_feeder_main_V1.kicad_pro     KiCad project (open this one)
├── BB_feeder_main_V1.kicad_sch     circuit schematic (what is connected to what)
├── BB_feeder_main_V1.kicad_pcb     board layout (where parts and tracks are)
├── BB_feeder_main_V1.pdf           schematic as a PDF — readable without KiCad
├── *.kicad_sch                     sub-sheets: CAN_bus, Driver, MCU, Power, Sensor …
└── production/
    ├── BB_feeder_main_V1.zip       Gerber files — what the PCB factory needs  (Git LFS)
    ├── bom.csv                     list of components and their LCSC part numbers
    ├── positions.csv               pick-and-place: where each part goes
    ├── designators.csv             reference designators
    └── netlist.ipc                 electrical test netlist
```

Other helpful folders:

- `electronics/STEPs/` — 3D models of the boards (useful to check they fit in a housing);
- `electronics/pictures/` — renders of each board.

You **do not need KiCad** just to order boards: the `production/` folder is enough. You need it only to inspect or modify a design.

## Additional components to order

The assembled boards are only part of the electronics. You will also need (see the BOM and {doc}`ordering-pcbs` for exact references and current links):

| Item | Reference used in the design |
| --- | --- |
| Light pipe (main board `LG401`, 1 per box) | Dialight **515-1049** (`515-1049F`) — ordered and fitted by the user |
| 12 V power adapter | MEAN WELL **GST60A12-P1J** |
| Connector for the screen | Molex PicoBlade **15134-0300** |
| Connector for the tunnel | Molex PicoBlade **15134-0606** |
| DB9 cables (between modules) | RS PRO **EX-011-0.5MTR-BLK** — **1 cable per module, MAIN included** (6 per standard box; 7 with optional nosepoke) |
| 2 × TFT screen | Adafruit **1770** (2.8″ with touch) |
| Stepper motor | **14HM11-0404S** |
| Mini camera | colour mini-HD 700TVL 1/3″ CMOS, 3.6 mm lens (CCTV/FPV type) |
| USB-C cable | to connect the computer |

If you choose **Top-Side-only** PCB assembly instead of **Both-Sides** assembly for `BB_lighting_V1` and `BB_screen_main_V1`, also order and hand-solder the bottom connectors `D09P24A4PA00LF` (×1/box), `D09S24A4PA00LF` (×1/box) and `M20-7822046` (×4/box), or equivalents ({doc}`ordering-pcbs`).

## Notes on names and revisions

Folder names carry the board revision (`V1`; `V2_38k` for the light curtain, a 38 kHz design). Older documents use slightly different names for some boards — for example `BB_Feeder_main_V1.1`, `BB_RPi_shield_V1.1`, `BP_Lighting_V1.1`. Treat the folders in the Hardware repository as the reference and check the revision before ordering.

A folder name does not change with every revision: the main-module board was revised on 4 December 2026 and is still `BB_RPI_shield_V1` ({ref}`pcbs-status`). Record the **commit** of the files you order from, not only the folder name. The Gerber archive of the light curtain is named `BB_IR_light_curtain_V2_38.zip` (without the final `k` of its folder).

## Next

- {doc}`../build/quantities` — how many boards and components for 4, 8 or 12 boxes.
- {doc}`ordering-pcbs` — upload the files and order.
- {doc}`flashing-cards` — put the firmware on the boards.
