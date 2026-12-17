# Troubleshooting

Start with the symptom you see. The most common causes are listed first. If nothing here helps, open an issue (see the end of this page) and include the information listed there.

```{admonition} Safety first
:class: warning
Disconnect power before touching wiring or changing a board. Do not power-cycle the system with exposed wiring while an animal is inside.
```

## Building and flashing

### A new board does not show up as a USB drive named RPI-RP2

- A **module board** (feeder, lighting, nosepoke, screen, tunnel) gets its power through its DB9 cable, not through USB: connect it to the box (12 V off while you connect, then on) before plugging in the USB cable. See {doc}`hardware/flashing-cards`.
- Use a **data** USB cable, not a charge-only cable.
- Put the board in bootloader mode: hold the **BOOT** button while pressing **RESET** (or powering it), then release. Some boards need *RESET* pressed twice quickly.
- From a board that is already running MicroPython, `machine.bootloader()` in the REPL, or `mpremote bootloader` from your PC, restarts it in bootloader mode.

### The deployment script fails part-way

`deploy_module.py` can occasionally leave a board unable to enter its "raw REPL" (the mode used to copy files). Press the reset button or power-cycle the board, then run the script again. See {doc}`software/firmware/deploy`.

### "Some dependency files are missing" when deploying

The deployment script copies a few third-party libraries by path (CAN driver, LED driver, screen driver, protocol package) from `micropython/libs/` in the Software repository. The CAN and LED drivers are included as plain folders; the protocol package and the screen driver are Git submodules. If their folders are empty, the repository was cloned without submodules: run `git submodule update --init` in it. From V0.0.rc all four are submodules, and the same command fetches them.

### The board is flashed but the module does nothing

- Published release: the module runs the program saved as `main.py`. Deploy with `--as-main` (see {doc}`software/firmware/deploy`).
- From V0.0.rc: the board starts the program of the role stored in its `board_id.json`. A line `[boot] ERROR: …` at start-up means the role is missing or unusable: deploy again with `--role` ({ref}`flashing-v00rc`).
- Open the REPL (`mpremote`) and look for an error message printed at start-up.

## Connecting

### `SCAN` finds nothing, or only some modules

- Check that **every module board was flashed** ({doc}`hardware/flashing-cards`). A board without firmware does nothing on the bus, even if its screen or LEDs light up: power alone can light a screen's backlight.
- Check each module's **power** (5 V and 12 V are distributed from the main module) and the **cables between modules**: a loose connector is the most common cause. Switch the 12 V off before you plug or unplug any DB9 cable.
- Each module has a CAN LED; the `LED` command toggles it so you can tell a module is alive.
- Known issue: the main module can drop CAN messages when too many arrive at once (for instance the replies to a broadcast `SCAN`). Run `SCAN` again, or query modules one by one with `STATUS <module>`.

### The PC application cannot connect, or the handshake fails

- Confirm the main module is deployed in **V2 emulation** mode (`CLI_MODE = False`), not CLI mode. In CLI mode it speaks text and the application cannot connect.
- Make sure no other program (a serial terminal, the CLI tool) holds the serial port.
- The application and the main module both use **921600 baud**. If you changed one of them, change the other to match.
- Check the wiring of the serial link between the PC and the main module (see {doc}`software/firmware/index`). On the `BB_RPI_shield_V1` board, use the USB-C connector of the serial link, not the one used for flashing ({ref}`module-main`).
- Published release: a failed handshake "inadvertently" is a known item on the roadmap. Restarting the application and power-cycling the main module usually helps.
- From V0.0.rc: the application waits up to 10 seconds for the main module, then reports an error. If it warns about a **`beatbox_protocol` version mismatch**, the application and the main module come from different versions: update the boards, or the application, so that both match ({doc}`software/pc-app`).

### A "Serial connection lost" window appears (from V0.0.rc)

The application lost the main module: the USB cable was unplugged, the main module lost power or restarted, or it stopped answering for 30 seconds. The experiment is stopped and the event is written in the event log. Plug the cable back in, click *Refresh*, then *Connect*, and start again.

### The application does not list my port

The application looks for known USB-serial identifiers (Arduino, FTDI, CH340, CP210x). Unplug and re-plug the adapter, and check that your operating system recognises it (device manager on Windows, `ls /dev/ttyUSB*` on Linux).

## During an experiment

### No pellet is delivered

- An empty feeder or a jammed disc is the usual cause. Refill or clear it.
- In an experiment the application tries again every second and shows a **pellet delivery alert** in the hardware panel while it does. If the alert keeps counting, stop and inspect the feeder.
- With the test command `FEED`, the feeder tries up to 20 times (1/25 of a turn each time, about 10 seconds in all), then reports an error. A new request is accepted even after an error, so you can refill and retry.
- If a single reward often needs more than one attempt, the feeder is running low or the disc is starting to jam.

### The pellet is delivered but the application does not notice

The pellet sensor (a small infrared photo-interrupter in the feeder) may be misaligned. The assembly tutorial mentions removing a small black locating pin if it stops the sensor lying flat. Check the sensor board seating and the connector.

### A screen stays black, or shows the wrong pattern

- Check the screen's ribbon / cable seating and the backlight.
- Use the CLI `PATTERN <screen> <id>` command to test the screen without the application ({doc}`software/firmware/cli`).
- The pattern numbers for that command are listed in {doc}`software/firmware/cli`; the letters used in the settings file are in {doc}`software/configuration`.
- **A wrong pattern with the published release is a known fault**, not a wiring problem: in release `biorxiv-v1` the screens number the patterns differently from the application, so some requested patterns are drawn as others. V0.0.rc corrects it ({doc}`project/status`, F4).

### Responses are not detected

- Check the infrared light curtain boards of that screen and the cable.
- Remember that the infrared barrier is sensitive to alignment and to cracked or dirty acrylic. Do not clean laser-cut plexiglass with alcohol ({doc}`build/safety`).

### The application is slow when many events arrive

Known limitation of the current MicroPython firmware under heavy event load. It is on the roadmap ({doc}`project/status`). The developers measured it on V0.0.rc: the main module's loop takes about 25 ms per round, and an event typically reaches the PC about 50 ms late.

### My stage never finishes

The stage is complete only when the success rate over the last *n* trials reaches the learning threshold (in S3 and S3.1, *on each side*). Look at the left and right performance values in the application and at your `n_trials` and `learning_threshold` values ({doc}`software/configuration`).

- **S4 never finishes by itself**: it has no completion rule in the current code. Stop it yourself ({doc}`software/stages`).
- If you raised `n_trials` in the window during S3 or a later stage, the stage can no longer complete: restart it with the value set in the settings file.

## Data

### I cannot find my result files

Files are written in the **experiment folder** you chose with **Select Folder** before pressing *Start Experiment* (the start button stays disabled until you have chosen one). File names contain the animal name, the stage and a timestamp ({doc}`software/data-output`). From V0.0.rc they are one level down, in a session folder named `<date>_<time>_<animal>_<box>` inside the experiment folder.

### Timestamps look wrong

Event timestamps in the logs are relative to the start of the session. The absolute date and time are in the `date` column and come from the PC's clock — check that it is synchronised.

All times are taken by the PC when it reads the message, not when the sensor changed. The developers give a resolution of the order of 100 ms for V0.0.rc, with occasional delays of several hundred milliseconds ({doc}`software/data-output`). A response time that looks 0.1 s too long or too short is within that uncertainty.

### Two boxes wrote the same animal name

With `--n-devices 2` or more, the animal's details entered at start-up are written for every box. Start one application per box ({doc}`software/pc-app`).

## Reporting a problem

Open an issue in the repository that matches the problem and include:

- the **hardware revision** (for example V3) and module(s) involved, and for a board the commit of the files it was made from;
- the **software commit** or release, and the MicroPython version (from V0.0.rc: the `[boot]` lines of the board and the `Versions:` row of the event log);
- what you did, what you expected, what happened;
- for a build problem: the item ID and module ID from the BOM, and a photograph.

| Problem with… | Issue tracker |
| --- | --- |
| Assembly tutorials or BOM | [Open-BeatBox_Documentation](https://github.com/Open-BeatBox/Open-BeatBox_Documentation/issues) |
| CAD, PCB or mechanical files | [Open-BeatBox_Hardware](https://github.com/Open-BeatBox/Open-BeatBox_Hardware/issues) |
| PC application or module firmware | [Open-BeatBox_Software](https://github.com/Open-BeatBox/Open-BeatBox_Software/issues) |
| This manual or the website | [Open-BeatBox.github.io](https://github.com/Open-BeatBox/Open-BeatBox.github.io/issues) |
