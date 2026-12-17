# Developing the software

For contributors who want to change the PC application or the firmware. Read {doc}`firmware/architecture` first.

## Get the code

```bash
git clone --recurse-submodules https://github.com/Open-BeatBox/Open-BeatBox_Software.git
cd Open-BeatBox_Software
```

Branches: `main` is the integration branch; `mock_gui` holds an early, hardware-free `tkinter` mock-up of the interface, **deprecated**, kept for reference.

Development happens on the ICM GitLab and reaches GitHub by releases. The table below is the published release (`biorxiv-v1`); the differences in the developers' version V0.0.rc follow it.

## Repository map

| Path | What it is |
| --- | --- |
| `pc_app/beatbox/gui/` | Qt interface: main window (`arduino_control_app.py`), one widget per box (`bb_device_widget.py`), hardware panel, stage panels, broadcast controller, summary cards |
| `pc_app/beatbox/experiment_managers/` | One state machine per stage (`s1.py` … `s4.py`), the base class, the CSV loggers, the phase and type definitions, the stage registry |
| `pc_app/beatbox/comm/` | Serial communication with the main module (`serial_com.py`), the pin table loader |
| `pc_app/beatbox/config/` | `experiment.cfg`, `pins_config.cfg`, validation specs |
| `pc_app/tests/` | Tests with a fake box (no hardware) |
| `micropython/modules/` | One program per module role |
| `micropython/libs/` | Shared libraries and the main module's protocol layers |
| `micropython/tools/bb_cli.py` | The validation command-line client |
| `micropython/tests/` | Host-side tests of the protocol layers |
| `micropython/deploy_module.py` | Deployment script |

**From V0.0.rc:**

| Path | What it is |
| --- | --- |
| `pc_app/beatbox/gui/app.py` | The main window and entry point (replaces `arduino_control_app.py`) |
| `pc_app/beatbox/comm/` | Adds `hw_box.py` and `hw_module.py` (output words and input bits), `edges.py`, `backend.py` and `ftdi_latency.py` |
| `pc_app/beatbox/version.py` | The application's revision and protocol version, and the compatibility check with the main module |
| `pc_app/doc/README.md` | Developer summary of the application: sessions, files, link loss |
| `pc_app/udev/` | Optional Linux rule for the FTDI latency timer |
| `micropython/main.py` | The start-up file copied to every board; it reads `board_id.json` and starts the program of that role |
| `micropython/tools/deploy_module.py` | Deployment script, by role (moved from `micropython/`) |
| `micropython/tools/bench_pc.py`, `bench.json`, `bench_rig.json` | Timing bench, PC side |
| `micropython/libs/` | Adds `board_id.py`, `bb_version.py`, `can_rx_ring.py`, `bb_profile.py`, `bb_bench.py` |
| `micropython/doc/` | `boards.md` (installing and updating the boards, for non-programmers), `host_link.md` (the serial session), `bench.md`, `bench_design.md`, `harp_migration.md` (a design study) |
| `ROADMAP.md`, `CONTRIBUTING.md` | Known issues and planned work; rules for contributors |
| `07_tests_and_measurements/` | The developers' bench sessions and the rig validation of V0.0.rc |

`pc_app/beatbox/todo.md` no longer exists in V0.0.rc.

## How a stage works (PC application)

Each stage is a **state machine**. A table maps every *phase* to what happens on entering it, the next phase, an optional timeout, which sensor edges matter and a function that decides the route. Adding a stage means subclassing the previous one, overriding the table entries that change, adding a configuration section and specification, and registering it in `registry.py` (stage classes and the stage order) and in the panel factory (`stage_panels.py`).

The GUI is a thin skin: it displays what the experiment manager emits through signals. Several design notes are in `pc_app/beatbox/todo.md` (moving more decoding from the GUI to the managers, removing duplicated pin-config objects, re-enabling the sequence-number check).

## Running the tests

PC application (needs the dev extras; no hardware):

```bash
cd pc_app
pip install -e ".[dev]"
pytest
```

Firmware protocol layers (run on an ordinary Python):

```bash
cd micropython
python -m pytest tests/ -q
```

Tests that exercise real boards (`timing_benchmarking/`, parts of `tests/`) are not stable yet.

From V0.0.rc both conda environments already contain `pytest` (and `pytest-qt` for the application), and the commands are `python -m pytest tests -q` in `micropython/` and in `pc_app/`. On a machine without a display, set `QT_QPA_PLATFORM=offscreen` before the application tests. The firmware suite gains tests for the deploy tool, the board identity, the screen patterns, the V2 codec and the bench tools. Part of the application suite still uses a pseudo-terminal, which exists on Linux and macOS only. The manual's maintainers have not run the V0.0.rc suites.

## Conventions that matter

- Keep everything under `main_module.py` free of `machine` and `canio` imports so it can be tested on a PC.
- Shared firmware code must run on **both** MicroPython and CPython: no 3.10+ typing syntax, no `typing` import.
- Compare ticks with `bb_ticks.ticks_diff`.
- Interrupt handlers set a flag only.
- One CAN encoding: add commands in `can_protocol.py`, intents in `bb_intents.py`, events in `bb_events.py`, and mapping tables in the V2/CLI frontends. Update the specification ({doc}`firmware/can-intermodule-protocol`) in the same change.
- The pin table in the PC application and the firmware's V2 emulation must agree (a known duplication).
- From V0.0.rc the developers' `CONTRIBUTING.md` adds: the code is the reference when it disagrees with a document; collect data only with committed code (a `-dirty` revision in a result cannot be reproduced); deploy every board from the same commit, with `--clean`, before a measurement.

## Roadmap (from the repository)

The list in the published release, roughly in order of priority:

1. Fix the application handshake that sometimes fails inadvertently.
2. Investigate dropped CAN messages in the main module when many arrive (for example the replies to `SCAN`).
3. Evaluate and improve MicroPython performance under load (Viper and native code for hot paths; interrupt-driven CAN; debounce).
4. Graph plotting in the PC application.
5. Log storage in the main module and more consistent logging.
6. Clean up the repository structure.
7. Retire previous-generation names ("V2", "bbv2") where appropriate.

**From V0.0.rc** the roadmap is a file of its own, `ROADMAP.md`, with the evidence for each item. Item 1 above is done (the handshake is confirmed in both directions). The developers' stated order of work is:

1. **One animal per box**: today the same animal is recorded for every box of a window.
2. **Stage chains**: any sequence of stages, defined in the experiment's settings, with sections that list only what differs.
3. **Timing and data integrity**: CAN frames are still lost on the main module (one overflow in 54 frames in their V0.0.rc bench); events are stamped by the PC, with a resolution of about 100 ms; basic operations on the main module are several times slower than expected, for a reason not yet found; the FTDI latency timer is not handled on Windows and macOS.
4. **Naming**: retire "V2", "V3", `bbv2` and "Arduino" in code and documents.
5. **Installation**: `git` in the environments, a launcher per operating system, later a pip package.
6. **Stage customisation**, still being designed.

Further items: refuse incompatible protocol versions (today the application only warns), report the peripheral modules' versions, one MicroPython file for every board, logging on the main module's memory card, supervision of the peripheral modules (the `RESET` command is parsed but only prints), plots in the application.

See {doc}`../project/status` for the full list of open points.

## Contributing

Open an issue first for larger changes. See {doc}`../contributing` for the repositories, licensing and the review process.
