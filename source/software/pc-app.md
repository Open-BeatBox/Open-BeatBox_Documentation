# Using the PC application

This page walks through a session with the control application, from launch to the result files. It assumes the application is installed ({doc}`install`) and the box is powered and connected, with the main module in **experiment (V2 emulation) mode** ({doc}`firmware/deploy`).

```{admonition} About the screenshots
:class: note
The screenshots on this page were taken with a **simulated box** (no hardware connected), so the sensor indicators are all off and the numbers in the stage panel were filled in for illustration. They show the real layout of the current interface.
```

## Your session in six steps

1. **Launch** the application (`beatbox`).
2. **Choose the stage and enter the animal's details** in the first dialog.
3. **Connect** to the box: choose the serial port, click *Connect*.
4. **Choose the experiment folder** where results will be saved.
5. **Start** the experiment.
6. **Monitor**; **stop** when done (or let the stage finish).

## 1–2. The start dialog

On launch, a small dialog **Select Experiment Stage** appears.

![The start dialog, filled in for animal M012 at stage S3](../_static/img/gui-start-dialog.png)

| Field | What to enter |
| --- | --- |
| **Experiment stage** | `S1`, `S2`, `S3`, `S3.1`, `S4`, or **All** |
| **Animal name** | The animal's identifier. It is written in the file names and in the logs. |
| **Weight (g)** | The animal's weight |
| **Box** | The box identifier |
| **Sex** | X (unset), Male or Female |
| **Light cycle** | X (unset), Red or White |

- Choose a single stage to run just that stage.
- Choose **All** to start at **S1**; when a stage is complete, the application **moves automatically to the next one** (S1 → S2 → S3 → S3.1 → S4). S4 is the last stage and has no completion rule in the current code: it runs until you stop it. See {doc}`stages` for what each stage is.

Use identifiers that are unique and consistent across animals and boxes: they end up in your data.

## 3. Connect to the box

The main window has one **panel per box** (one by default; several if you started with `--n-devices`). Before you connect, it looks like this (stage S1):

![The main window just after launch, not yet connected](../_static/img/gui-main-window.png)

In a panel:

- **Serial Connection**: pick the **Port** (click *Refresh* if the list is empty) and click **Connect**. A progress window appears while the application performs a **handshake** with the main module. When it succeeds, the card's status turns to connected.
- If the handshake fails, check that the main module is in experiment mode and that no other program is using the port ({doc}`../troubleshooting`).

**From V0.0.rc**, the application waits up to 10 seconds for the main module to answer, so *Connect* also works while the main module is still starting. On success the log shows a line beginning with `Versions:` (the application's revision and protocol version, and the main module's build, protocol version and MicroPython version). If the two protocol versions differ, the application **warns but still connects**: update the boards ({doc}`../hardware/flashing-cards`) or the application so that both come from the same version. On Linux the log also shows `FTDI latency timer of /dev/ttyUSB0: 1 ms`.

## 4. Choose the experiment folder

Click **Select Folder** (in *Experiment Setup*) and pick or create a folder for this session. **The *Start Experiment* button stays disabled until you are connected *and* have chosen a folder.** This is where the CSV files are written ({doc}`data-output`).

**From V0.0.rc** the folder you select is an **experiment folder**, kept for the whole experiment rather than one session:

- the first time, the application creates `experiment.cfg` in it, as a copy of the packaged default; afterwards it reads the settings from that file, and saves there the values you change in the window ({doc}`configuration`);
- each time you press *Start Experiment*, a new **session folder** is created inside it, named `<date>_<time>_<animal>_<box>`, holding a read-only copy of the settings and the CSV files of that session. With **All**, the following stages write in the same session folder.

## 5. Start the experiment

Click **Start Experiment**. The button turns into **Stop Experiment**. The experiment runs as a sequence of **phases** shown under *Current Phase*, for example *ITI*, *WAIT_TUNNEL*, *SHOW_STIM*, *WAIT_TOUCH*, *DELIVER_PELLET*, *WAIT_PELLET_RETRIEVAL*.

In the *Experiment Setup* area you can see (and change before the start) the number of trials and the inter-trial interval. Stages from S2 have a **stage setup** area with the **blink duration** (how long the screens flash after an error) and the **learning threshold**.

## 6. Monitor

This is a stage S3 panel during a session (simulated values): connected card at the top, left and right performance, trial counters, sensors, actuators, animal information, phase and the log.

![A stage S3 panel during a session, with simulated values](../_static/img/gui-stage-s3.png)

Each box panel shows:

| Area | What it tells you |
| --- | --- |
| **Summary card** (top row) | Box name, connection status, current stage and phase, at a glance. Handy with several boxes. |
| **Stage setup / Experiment Data** | Trial counters and success rates for the stage: current trial (S1); total trials, correct responses, left and right touches and overall performance (S2); left and right performance, correct count and number of corrective loops (S3, S4). |
| **Sensors** | One indicator per sensor: nose-poke / pellet sensor, left and right response, left and right tunnel crossing, feeder alert. They light when the sensor is active. |
| **Actuators** | Reward, lights, and the **left and right display** controls. You can switch them by hand to test (for example *Send Set Command*). Avoid doing this during a real session. |
| **Pellet alert** (red text) | Appears if the application has had to retry pellet delivery several times: *check the feeder*. |
| **Animal Information** | The details you entered. |
| **Stage / Phase info** | Where the experiment is in the stage. |
| **Log** (bottom) | A running log, coloured by level (yellow information, orange warning, red error). |

### Several boxes at once

With `--n-devices 2` (or more), one panel per box is shown, named *Box 1*, *Box 2*, …. The **Broadcast Controls** let you tick several boxes (**Select All** / **Select None**) and then **Start Selected**, **Stop Selected** or **Set Folder for Selected** in one click.

```{admonition} The same animal is recorded for every box
:class: warning
The animal's details are entered once, in the start dialog, and written for **every** box of the window: with two boxes, both sets of files carry the same animal name and box number. The developers list this as the first item to correct and ask users to **start one application per box** until then ({ref}`software-v00rc`).
```

![Two boxes with the Broadcast Controls bar](../_static/img/gui-two-boxes.png)

## Stopping

Click **Stop Experiment**. The application stops the trial sequence, resets the outputs to a known state, logs *Experiment ended*, and closes the event log. Closing the window closes the serial connection.

## If the connection is lost (from V0.0.rc)

From V0.0.rc the application notices a broken link and tells you, instead of carrying on silently:

| What happened | What you see |
| --- | --- |
| The USB cable was unplugged, or the main module lost power | A *Serial connection lost* window; the experiment is stopped and an `ERROR` row followed by *Experiment ended* is written in the event log |
| The main module restarted while connected | The same, with the reason *MAIN restarted* |
| The main module stopped answering | The same after 30 seconds without a reply, with the reason *no reply from MAIN* |

Plug the cable back in, click *Refresh*, then *Connect*.

## What a stage looks like to you

- The application waits for the animal, runs the trials, and updates the counters.
- When the success rate reaches the **learning threshold** (see {doc}`stages`), the stage ends and — if you chose **All** — the next one starts. S4 does not end by itself.
- Every sensor change and every trial is recorded in the CSV files as it happens, and flushed to disk immediately, so a crash does not lose what was recorded before it.

## Good practice

- Do a short dry run **without an animal** after any change to the box or the software.
- Keep a copy of the configuration file used for each cohort ({doc}`configuration`).
- Record the software version and firmware version with your data. From V0.0.rc the event log does this for you (the `Versions:` row, {doc}`data-output`).
- Do not use the response times for analyses that need better than about 100 ms: the times are taken by the PC ({doc}`data-output`).
- Copy the CSV files to a safe location after each session and never edit the originals.
