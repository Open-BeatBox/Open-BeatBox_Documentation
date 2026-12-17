# Software

The Open-BEATBox software has **two halves**, both in the [Open-BeatBox_Software](https://github.com/Open-BeatBox/Open-BeatBox_Software) repository (licence: AGPL-3.0):

| Half | Where it runs | What it does | Folder |
| --- | --- | --- | --- |
| **PC application** | Your computer | Runs the experiment: training stage, trial logic, graphical interface, result files | `pc_app/` |
| **Module firmware** | Inside each module (MicroPython on RP2040) | Reads sensors, drives motors, screens and LEDs, talks on the CAN bus | `micropython/` |

A third, smaller piece, the **validation command-line tool**, lets you test the box from a terminal without the application (`micropython/tools/bb_cli.py`).

```{admonition} Development version
:class: warning
The software is an **ongoing development version**. Interfaces, CAN payloads and the host protocol are still moving, and the developers' roadmap lists known issues (CAN messages lost on the main module, event times stamped by the PC with a resolution of about 100 ms, performance). Always note the software version you used with your data. See {doc}`../project/status`.
```

```{admonition} Two versions are described in this manual
:class: important
- The **published release** on GitHub, `biorxiv-v1`. The commands in this manual work on it.
- The developers' version **V0.0.rc** (tag `V0.0.rc` on the ICM GitLab, 9 December 2026, described by them as "ready for extensive testing"). It is on the `main` branch of the GitHub repository since 17 December 2026 and is not part of a tagged release yet; a fresh clone of `main` therefore gives V0.0.rc, while release `biorxiv-v1` is the earlier version. Where it differs, the page says so in a note marked **From V0.0.rc**; the list is in {ref}`software-v00rc`.

The V0.0.rc notes are written from the tagged source files. They were not obtained by the manual's maintainers running V0.0.rc on a box.
```

## Which page do I need?

::::{grid} 1 1 2 2
:gutter: 3

:::{grid-item-card} Install the PC application
Python, conda, and the first launch.

{doc}`install`
:::

:::{grid-item-card} Use the application
Connect to the box, choose a stage, enter animal details, start, monitor, stop.

{doc}`pc-app`
:::

:::{grid-item-card} Training stages S1–S4
What the animal does at each stage, what is rewarded, and when a stage is complete.

{doc}`stages`
:::

:::{grid-item-card} Configure experiments
Every parameter of the configuration file, with examples.

{doc}`configuration`
:::

:::{grid-item-card} Your data
Which files are written, what every column means, how to open them.

{doc}`data-output`
:::

:::{grid-item-card} Firmware and protocol
How modules are programmed and how they talk to each other.

{doc}`firmware/index`
:::

:::{grid-item-card} Contribute code
Repository layout, running the tests, coding constraints.

{doc}`development`
:::

::::

```{toctree}
:maxdepth: 2
:hidden:

install
pc-app
stages
configuration
data-output
firmware/index
development
```

(software-v00rc)=
## What V0.0.rc changes

Each line was checked in the files of tag `V0.0.rc`; the file is named so that you can check it too.

| Area | Published release (`biorxiv-v1`) | From V0.0.rc | Where to read |
| --- | --- | --- | --- |
| Deploying a board | `python deploy_module.py <module> --as-main` | `python tools/deploy_module.py --role <ROLE>`; the board stores its role in `board_id.json`; `--role ALL` walks through every board | {ref}`flashing-v00rc`, {ref}`deploy-v00rc` |
| Left and right screens | One line edited in `screenmodule.py` | Roles `SCREEN_LEFT` and `SCREEN_RIGHT`, no file to edit | {ref}`flashing-v00rc` |
| `mpremote` | Installed by hand with pip | Installed with the `bb_mpy` environment (`micropython/environment.yml`) | {doc}`../hardware/flashing-cards` |
| Libraries | Two Git submodules, two plain folders | Four Git submodules; the CAN and LED drivers are the project's forks on GitHub | {doc}`firmware/deploy` |
| What a board runs | Not recorded | Each deploy writes a build identifier, the Git revision and the date on the board (`deploy.json`); the board prints them when it starts | {ref}`flashing-v00rc` |
| Handshake | A handshake that sometimes failed was a known problem on the roadmap | Confirmed in both directions; the application waits up to 10 s, so *Connect* works while the main module is starting; the main module reports its protocol version, build and MicroPython version | {doc}`pc-app`, {doc}`firmware/architecture` |
| Lost connection | No dedicated handling | A *Serial connection lost* window; the experiment is stopped and the event is written in the CSV file | {doc}`pc-app` |
| Experiment settings | One `experiment.cfg` inside the application folder | Each experiment folder has its own `experiment.cfg`; the packaged file is only the starting point and is never modified | {doc}`configuration` |
| Result files | Written in the folder you chose | Each start creates a **session folder** inside the experiment folder, with a read-only copy of the settings and the CSV files | {doc}`data-output` |
| A wrong setting | The stage refuses to start | The message also names the file and the parameter | {doc}`configuration` |
| Screen patterns | The screens number the patterns differently from the application, so some patterns are drawn as others | The screens use the application's codes; the developers checked each pattern on both screens | {doc}`firmware/cli`, {doc}`../project/status` (F4) |
| Tunnel beams | A beam cut for less than 10 ms can stay reported as broken | Corrected; the specification of the beam messages matches the code | {doc}`firmware/can-intermodule-protocol` |
| Start-up options | `--n-trials`, `--inter-trial-interval`, `--from-config-file`, `--pins-config-file` exist | Removed; `--protocol` added (leave it at its default) | {doc}`install` |
| Start with Python | `python -m beatbox.gui.arduino_control_app` | `python -m beatbox.gui.app` (the `beatbox` command is unchanged) | {doc}`install` |
| Serial delay on Linux | Not handled | The application sets the FTDI latency timer to 1 ms at connection and writes the value in the CSV file. Not handled on Windows and macOS | {doc}`pc-app` |
| Timing measurements | — | Bench tools (`tools/bench_pc.py`, `doc/bench.md`) and the developers' measurements and rig validation (`07_tests_and_measurements/`) | {doc}`development` |

```{admonition} One animal per window
:class: warning
The start dialog asks for the animal's details once, and the application gives the **same** details to every box of the window. With `--n-devices 2` or more, every box writes the same animal and box number in its files. This is true of V0.0.rc (the developers list it as their first item to fix) and of the published release. **Until it is fixed, start one application per box.**
```

## Overview of the flow

```text
 Your PC                                   Inside the box
┌─────────────────────────┐   serial     ┌──────────────┐   CAN bus    ┌───────────────────────┐
│ PC application          │◄────────────►│ MAIN module  │◄────────────►│ feeder · screens      │
│  • stage logic          │  921600 baud │ (firmware)   │              │ tunnel · lighting …   │
│  • GUI                  │              └──────────────┘              │ (firmware in each)    │
│  • CSV logs             │                                            └───────────────────────┘
└─────────────────────────┘
```

For the full story of a trial see {doc}`../how-it-works`.
