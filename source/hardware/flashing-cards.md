# Flashing the module boards

Every Open-BEATBox module has a small computer (an RP2040 microcontroller) that runs the **firmware**. A new board has no firmware, so it does nothing. This page shows how to put the firmware on each board.

**Do this before the boards are installed in their housings**: the USB connector and the buttons are easy to reach on a bare board and hard to reach later, and you can check each board on its own.

```{admonition} You do not need to be a programmer
:class: tip
Flashing is two short operations per board: (1) drag one file onto a USB drive, then (2) run one command. The commands are copied from this page. If a step fails, see {doc}`../troubleshooting`.
```

```{admonition} Libraries: clone with submodules
:class: note
The deployment script copies several libraries from `micropython/libs/`. The CAN driver (`microPython_MCP2515`) and the LED driver (`CircuitPython_PCA9955B`) are included as plain folders in the Software repository. The host-protocol package (`beatbox-protocol`) and the screen driver are Git submodules: clone with `git clone --recurse-submodules`, or run `git submodule update --init` in an existing clone. From V0.0.rc all four libraries are submodules, fetched by the same commands. See {doc}`../software/firmware/deploy`.
```

```{admonition} Which version of the software do you have?
:class: important
The commands in Steps 2 and 3 are those of the published release of the Software repository (`biorxiv-v1`), where the deployment script is `micropython/deploy_module.py`.

The developers' version **V0.0.rc** (9 December 2026) deploys by *role*, with `micropython/tools/deploy_module.py`. It is on the `main` branch of the GitHub repository since 17 December 2026 and is not part of a tagged release yet; a fresh clone of `main` therefore gives V0.0.rc, while release `biorxiv-v1` is the earlier version. **If your copy contains `micropython/tools/deploy_module.py`, use {ref}`flashing-v00rc` instead of Steps 2 and 3.** Step 1 is the same in both.
```

```{admonition} A module board is powered through its DB9 cable, not through USB
:class: important
On the module boards (feeder, lighting, nosepoke, screens, tunnel), the USB-C connector carries **data only**: the link that would let USB power the board (R316 on the lighting, nosepoke, screen and tunnel boards) is not fitted. A module board that is not connected to a powered box is invisible to your computer, even with a good USB cable.

To flash a bare module board, connect it with a DB9 cable to the main module (or to a module that is already connected), with the box's 12 V **switched off**. Then switch the 12 V on and plug in the USB cable.
```

## What you need

- A computer (Windows, macOS or Linux) with **Python 3.11 or newer** — installing it with [conda](https://docs.conda.io/) is the simplest way.
- A **USB data cable** (not a charge-only cable) that fits your board. Many USB-C and micro-USB cables only charge; if nothing at all appears on your computer, try a cable that has already worked with another board.
- **Power for each module board**: the main module with its 12 V adapter and one DB9 cable (see the box above).
- The **Software repository** on your computer: [Open-BeatBox_Software](https://github.com/Open-BeatBox/Open-BeatBox_Software) (`git clone --recurse-submodules …`). A *Download ZIP* or a release archive does not contain the two libraries kept as submodules (`beatbox-protocol` and the screen driver); the Software README lists how to fetch them.
- The **MicroPython** file for the RP2040 boards, a `.uf2` file from [micropython.org/download](https://micropython.org/download/). The firmware was developed on the *Adafruit Feather RP2040* build (`ADAFRUIT_FEATHER_RP2040-20260406-v1.28.0.uf2` was the one in use), which is compatible with the custom boards.

## One-time setup on your computer

Open a terminal in the `micropython/` folder of the Software repository and run:

```bash
conda env create -f environment.yml
conda activate bb_mpy
pip install mpremote
```

`mpremote` is the free tool that copies files to a MicroPython board. In the published release it is not included in `environment.yml`, hence the third line. From V0.0.rc the environment installs it, and the third line then changes nothing.

## Step 1 — Install MicroPython on the board

1. With the 12 V **off**, connect the board to the box with a DB9 cable. Switch the 12 V on, then plug the USB cable into the board.
2. A drive named **RPI-RP2** appears on your computer. A new board with no firmware shows it by itself. A board that already has firmware needs bootloader mode: hold **BOOT**, press and release **RESET**, then release BOOT.
3. **Drag the `.uf2` file onto that drive.** The board reboots by itself and the drive disappears; the board is now a USB serial device (a new COM port on Windows, `/dev/ttyACM…` on Linux, `/dev/cu.usbmodem…` on macOS).

```{admonition} Never plug or unplug a DB9 cable with the 12 V on
:class: warning
The DB9 cables carry 12 V and 5 V as well as the CAN bus. Plugging one in with the power on can connect a supply pin before the ground pin, and with a USB cable also attached the current can briefly return through your computer. Switch the 12 V off, change the cables, then switch it on again. The USB cables can stay connected.
```

If the drive does not appear, see *Troubleshooting*.

## Step 2 — Load the Open-BEATBox program

Each module type has its own program. Choose the row for the board in your hand:

| Board | Program to deploy | Notes |
| --- | --- | --- |
| Main module (`BB_RPI_shield_V1`) | `main_module` | Mode: see below |
| Feeder (`BB_feeder_main_V1`) | `feeder` | |
| Nosepoke (`BB_nosepoke_V1`) | `nosepoke` | |
| Screen (`BB_screen_main_V1`) | `screenmodule` | **Left or right: see below** |
| Lighting (`BB_lighting_V1`) | `lighting` | |
| Tunnel (`BB_tunnel_V1`) | `ir_barrier` | |

The two sensor-only boards (the infrared light curtains and the feeder IR barrier) do not appear in the deployment list: the firmware reads them through the module board they are cabled to.

**Check the main board revision.** The firmware's main module runs on `BB_RPI_shield_V1`, which carries its own RP2040 chip, two USB-C connectors and a microSD slot. An earlier shield (`BB_RPi_shield_V1.1`) has a socket for a separate plug-in board instead of an on-board RP2040 and cannot run this firmware. If you received one, ask your board supplier for a V1.

**Use the right USB-C connector on the main board.** One of its two connectors belongs to the RP2040 and is the one for flashing; the other is the serial link to the PC application and shows neither the RPI-RP2 drive nor the MicroPython console. If the drive does not appear, move the cable to the other connector.

First check what the command would do (nothing is copied):

```bash
python deploy_module.py feeder --dry-run
```

Then deploy (replace `feeder` with the program for your board):

```bash
python deploy_module.py feeder --as-main --port auto
```

`--as-main` installs the program so that it **starts by itself every time the board is powered**. `--port auto` finds the board.

If more than one board is connected to your computer, `--port auto` may pick the wrong one. Give the port yourself instead, for example `--port COM9` on Windows or `--port /dev/ttyACM0` on Linux. On Windows, the Device Manager lists the ports under *Ports (COM & LPT)*; the board you just flashed is the one that appeared last.

```{admonition} Updating a board that is already running its program
:class: tip
On a board that is already running an Open-BEATBox program, the copy tool can stop answering part-way. Press the board's **RESET** button just before running the deploy command. If the board stops answering anyway, press RESET and run the same command again.
```

````{admonition} Two modules need one extra decision
:class: important
**Screens — left or right.** The same program serves both screens, and each must announce a different address on the bus. The program ships set to the **right** screen. Before deploying to the **left** screen, open `micropython/modules/screenmodule.py`, and in the last lines change `ScreenModule(module_name="SCREEN_RIGHT")` to `ScreenModule(module_name="SCREEN_LEFT")`; change it back for the right one. Label the boards "L" and "R" right away. Two boards with the same address will confuse the system.

**Main module — which mode?** Open `micropython/modules/main_module/main_module.py`. The line `CLI_MODE = False` (default) makes the board speak to the PC application. Set `CLI_MODE = True` while you **test** the box with the command-line tool ({doc}`../software/firmware/cli`), then set it back to `False` and deploy again before running experiments. See {doc}`../software/firmware/deploy`.
````

If the script stops half-way, press the board's reset button (or unplug and replug it) and run the same command again.

## Step 3 — Check the board

Open the board's text console (called the REPL):

```bash
mpremote
```

On start-up the board prints a line like `Module initialized: NAME=FEEDER, ID=2`. If you see this, the program is running and the board has the right identity. Press `Ctrl+X` to leave. (The line appears only at start-up, so you miss it if the board started before you opened the console; the `SCAN` check below then confirms the board instead.)

Then **label the board** (module name) before it goes into its housing.

To tell two boards of the same kind apart later (for example the two screen boards), note each board's unique number next to its label. In the console, press `Ctrl+C` to stop the program, then type:

```python
import machine, binascii; print(binascii.hexlify(machine.unique_id()))
```

Press the board's **RESET** button afterwards to start the program again. Use this number, not the name the computer shows for the board in bootloader mode: two different boards can show the same name there.

Once all boards are flashed and the box is connected, the final check is the `SCAN` command from the main module: every module you flashed should answer ({doc}`../build/first-power-up`).

(flashing-v00rc)=
## From V0.0.rc: deployment by role

```{admonition} Where this section comes from
:class: note
It is written from the V0.0.rc sources (`micropython/README.md`, `micropython/doc/boards.md` and `micropython/tools/deploy_module.py` at tag `V0.0.rc`), not from a test on a box by the manual's maintainers. The developers validated V0.0.rc on their own rig on Linux ({doc}`../project/status`).
```

From V0.0.rc every board carries the same start-up file and remembers its **role** in a small file on the board, `board_id.json`. You no longer edit a source file to choose the left or the right screen, and `--as-main` no longer exists.

| Board | Role |
| --- | --- |
| Main module (`BB_RPI_shield_V1`) | `MAIN` |
| Feeder (`BB_feeder_main_V1`) | `FEEDER` |
| Nosepoke (`BB_nosepoke_V1`) | `NOSEPOKE` |
| Left screen (`BB_screen_main_V1`) | `SCREEN_LEFT` |
| Right screen (`BB_screen_main_V1`) | `SCREEN_RIGHT` |
| Tunnel (`BB_tunnel_V1`) | `IR_BARRIER` |
| Lighting (`BB_lighting_V1`) | `LIGHTING` |

**One board.** In the firmware folder (`micropython/`), with the `bb_mpy` environment active and one board plugged in:

```bash
python tools/deploy_module.py --list-roles                      # the roles the tool knows
python tools/deploy_module.py --role FEEDER --dry-run           # show what would be copied
python tools/deploy_module.py --role FEEDER --port auto --clean # deploy
```

Role names can be typed in lower case. `--clean` erases the board's old files first (it keeps `boot.py`); the developers recommend keeping it, because leftover files can cause strange behaviour.

**All boards, one after the other.**

```bash
python tools/deploy_module.py --role ALL --clean
```

The tool goes through the roles in this order: `MAIN`, `FEEDER`, `NOSEPOKE`, `SCREEN_LEFT`, `SCREEN_RIGHT`, `IR_BARRIER`, `LIGHTING`. Before each one it asks you to connect that board; press Enter to deploy, `s` to skip a board your box does not have (the nosepoke, usually), `q` to stop. Plug in **one board at a time**, and close the PC application first: only one program can talk to a board.

**A board keeps its role.**

- A brand-new board has no role and takes the one you deploy, so label each board as you go.
- If you deploy a different role to a board that already has one, the tool refuses before changing anything. This protects you from swapping two boards by mistake.
- To change a board's role on purpose, add `--force-id`: `python tools/deploy_module.py --role SCREEN_LEFT --port auto --force-id`.
- To read a board's role without changing it: `python tools/deploy_module.py --show-id --port auto`.

**The main module's mode** is still chosen by editing `CLI_MODE` in `micropython/modules/main_module/main_module.py` before deploying the `MAIN` role (see Step 2 above and {doc}`../software/firmware/deploy`).

**Check what a board runs.** With one board plugged in, type `mpremote`, then press `Ctrl+C`, then `Ctrl+D`. The board restarts and prints lines like:

```text
[boot] role=FEEDER entry=feeder instance=0 schema=1
[boot] build=1a2b3c4d git=v0.0.rc deployed=2026-12-01T15:40:00Z mpy=1.28.0
```

- `role` must match the board in your hand.
- `git` is the version of the code. All boards of a box should show the same one. An ending in `-dirty` means the code was copied from a modified folder: acceptable for a test, not for an experiment.
- `build` is a fingerprint of the files on the board: two boards with the same role and the same `git` show the same `build`.
- `mpy` is the MicroPython version.

Leave with `Ctrl+]` or `Ctrl+X`. Write these lines in your lab notebook: they are the record of what the box ran.

```{admonition} MicroPython file: ask before flashing
:class: warning
The V0.0.rc documents say that the boards of the developers' own rig do not all run the same MicroPython file: at least one runs a custom build that is not in the repository, and one board ran out of memory at start-up with the file that is in the repository until the screen program was changed to use less. They ask builders to check with them which file to use. Until one file is chosen and published, compare the `mpy=` value of your boards and report a `MemoryError` at start-up.
```

## Recommended order for a complete box

1. Flash all boards (this page), labelling the left and right screen boards.
2. Assemble each module ({doc}`../build/assembly`).
3. Install the modules and connect them.
4. Power up and test with `SCAN` ({doc}`../build/first-power-up`).

## Updating firmware later

To update a module, repeat Step 2 only (no need to reinstall MicroPython). Note the software version you deployed in your lab notebook so that your data can be traced to the exact firmware. Installing a new MicroPython `.uf2` may erase the files on the board, so deploy the program again afterwards.

## Troubleshooting

| Problem | What to try |
| --- | --- |
| Nothing at all appears on the computer (no drive, no new port) | The module board has no power: connect it to the box with a DB9 cable and switch the 12 V on (see the box at the top). Then try a USB cable that has already worked with another board, and another USB port. |
| No **RPI-RP2** drive, but the board appears as a serial port | The board already has firmware: hold BOOT, press and release RESET, release BOOT. |
| The board disappears from the computer while you work | It lost power through its DB9 cable. Switch the 12 V off, push both ends of the cable fully in (tighten the screws), switch on again. Try another cable if it keeps happening. |
| `mpremote` not found | `pip install mpremote` inside the activated `bb_mpy` environment. |
| Script says dependency files are missing | The submodules were not fetched: run `git submodule update --init` in the Software repository (see the note at the top). |
| Script fails half-way | Reset the board and run the command again. |
| A board that was running stops answering after a deploy or `mpremote` command | Press its RESET button, then run the command again. |
| `--port auto` picks the wrong board | Give the port yourself, for example `--port COM9`. |
| Board does nothing after deployment | Published release: deploy with `--as-main`. Then open `mpremote` and read the error message. |
| `deploy_module.py: Unknown module` | Published release: check the name in the table above (for example `screenmodule`, with no space or dash). |
| The script does not know `--as-main`, or asks for `--role` | Your copy is V0.0.rc or later: see {ref}`flashing-v00rc`. |
| V0.0.rc: the tool refuses the role | The board already holds another role. Plug in the right board, or see {ref}`flashing-v00rc` to change a board's role. |
| V0.0.rc: `[boot] ERROR: …` on the console | The board has no valid `board_id.json`. Deploy again with `--role`. |
