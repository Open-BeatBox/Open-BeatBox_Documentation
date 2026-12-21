# Status and open points

Open-BEATBox is a working platform, but not every part is finished. This page is the honest list: what is solid, and what is still open. It is meant for builders (so you know what to expect) and for contributors (so you know where help is needed).

```{admonition} Last reviewed on 17 December 2026
:class: note
This page was reviewed against two new references given by the designers and developers (the ICM fab lab):

- **Electronics:** commit `3732b3d` of their GitLab repository (4 December 2026), which they declare final. It changes the main-module board only.
- **Software and firmware:** tag `V0.0.rc`, commit `d739cb2` (9 December 2026), which they describe as "ready for extensive testing, before improving roadmap items".

Each item below keeps its original wording and gains a **state**. *Resolved in V0.0.rc* means: resolved in the developers' version, which is on the `main` branch of the GitHub Software repository since 17 December 2026 but not in a tagged release yet; the published release `biorxiv-v1` still has the problem. Statements about V0.0.rc come from its source files and from the developers' own test records. **The manual's maintainers have not validated V0.0.rc or the final boards on hardware.**
```

## What is working

| Area | State |
| --- | --- |
| **Hardware V3** | Complete set of CAD files and eight KiCad board designs with manufacturing files; real boxes have been built. The electronics files are declared final (4 December 2026) but boards from the final files have not been made yet (H7); the mechanical files are not final (H9) |
| **Assembly tutorials** | Six module tutorials with videos, plus a Master BOM — marked `0.1-draft` |
| **Module firmware** | MicroPython programs for the main, feeder, nosepoke, screen, lighting and tunnel roles; CAN protocol; validation CLI |
| **PC application** | Qt interface with the five training stages S1–S4, CSV result files, multi-box control (one application per box for now, S9) |
| **Manual** | This manual, built and published with the website |

## What the developers validated for V0.0.rc

The developers keep their own record of checks on hardware (`07_tests_and_measurements/rig_validation_v0.0.rc.md` in their repository). It is their validation, on their rig; it is summarised here so that you know what stands behind V0.0.rc.

- **Conditions:** one complete rig (main, feeder, tunnel, two screens, lighting) and one bare main board as a second box; a Linux PC; boards deployed from the code labelled `V0.0.rc-dev`, without the `--clean` option.
- **Reported as passing:** version reporting on every board and in the session files; every screen pattern on both screens; the seven serial-link checks (including *Connect* while the main module starts, and reconnecting without restarting it; a full S2 session without protocol errors); loss of the USB link, a reset and a hang of the main module; the experiment and session folders; the FTDI latency timer on Linux.
- **Not tested by them:** several complete rigs at once; two boxes with one unplugged; switching the main module's power off; Windows (the latency-timer check is marked "TODO"); the nosepoke module (not on their rig).
- Their index of results still lists this record as "in progress".

## Open points

### Build and hardware

| # | Point | Effect on you | State (17 December 2026) |
| --- | --- | --- | --- |
| H1 | The **Master BOM** has no rows for the main-module board (`BB_RPI_shield_V1`) or the nosepoke board, and no tutorial builds the main module | Use {doc}`../hardware/pcbs` and {doc}`../hardware/modules` for those | **Open.** The designers asked for the current component list in order to update it. {doc}`../build/quantities` gives the board and component quantities meanwhile. New finding: the screen-module rows of the Master BOM count one screen, the tutorial counts the two screens of a box |
| H2 | The BOM's source-file column still contains paths from the earlier layout (for example `02_CAD_files/V3/feeder_V3/…`), and some fields are marked with questions or placeholders | Do not treat unresolved rows as purchasing-ready; use {doc}`../hardware/mechanical` to locate files | **Open**, part of the same review. Also found: three identifiers used on two rows each (`FST-M3X8`, `FST-M3X10`, `PCB-PBG-002`), two quantities that are not numbers, one row without an identifier ({doc}`../build/bom`) |
| H3 | Assembly documents have no hardware revision or verification date yet | Treat as draft; report discrepancies | **Open** |
| H4 | Open validation items: final cost benchmark, optimal cable lengths, wall colour for tracking, long-term reliability | Figures on the website are provisional | **Open.** A quote for the final boards is expected from the designers |
| H5 | The relationship between the main-module board and a single-board computer, and the physical link to the PC (USB per the Hardware README; UART0 through a USB-serial adapter per the Software README) need to be described precisely by the designers | Follow the Software README for wiring today | **Partly resolved.** The link to the PC is described consistently by the V0.0.rc documents and the board's netlist: UART0 of the RP2040, through an FTDI USB-serial chip on the board, to a second USB-C connector ({ref}`module-main`). Still open: the documents name the chip FT230X, the board's `bom.csv` names it FT234XD (and gives no LCSC number for it); the role of the single-board-computer connector is still not described |
| H6 | The mapping *tunnel = `IR_BARRIER` module* and *the stages use the feeder sensor, not the nosepoke module* is deduced from the firmware | Please confirm or correct | **Partly confirmed** by the V0.0.rc documents: the specification states that the main module maps the lines of the `IR_BARRIER` module to the application's tunnel inputs, and the roadmap states that a deployed nosepoke module is left unused by default and is untested. Still to confirm by the developers (their roadmap item 3.10): the tunnel firmware reads one beam line while the application has two tunnel inputs |
| H7 | **The final boards have not been manufactured.** The electronics files are declared final at commit `3732b3d` (4 December 2026). On 17 December 2026 the designers reported that they are only now able to order the boards and that a quote will follow | A board order made now is a first production run of the final files. Nobody has yet reported a working box built from them | **New, open** |
| H8 | **The firmware's pin table for the main module does not match the final board** on four lines (clock, user button, one LED, memory-card detect). Details below | No effect on experiments: the serial link and the CAN bus match, and the firmware does not use the clock or the memory card yet. It matters as soon as those are used | **New, open.** For the developers to decide which side changes |
| H9 | **The mechanical files are not final.** The designers are making a last pass and will say when it is done | Parts made from the current files may differ from the final design | **New, open** |
| H10 | **Ordering tutorial pending.** JLCPCB does not let an account share an order, so each builder uploads the files. The designers offered a step-by-step ordering tutorial instead; it has not been received | {doc}`../hardware/ordering-pcbs` walks a first-time buyer through one quote, but gives no order settings | **Partly addressed (21 December 2026).** The manual's maintainers wrote a step-by-step ordering guide from the designers' README: a first quote for the main board, which files to upload for bare or assembled boards, a board-count calculator and checks before paying ({doc}`../hardware/ordering-pcbs`). Still open: the designers' order settings for each board (thickness, assembly sides, parts fitted by hand, minimum quantities) |
| H11 | **LCSC part numbers are incomplete in the board BOMs.** Four of the eight `bom.csv` files hold no LCSC number (the column holds manufacturer references or is empty); every board has rows with an empty column, mostly resistors and capacitors | You choose those parts yourself in the assembly service's selection table | **New, open.** Counts per board in {doc}`../hardware/ordering-pcbs` |
| H12 | **The final main-module board files are on the `main` branch of the Hardware repository since 17 December 2026, but not in a tagged release.** Release `biorxiv-v1` holds the previous revision of `BB_RPI_shield_V1`; the other seven designs and all `bom.csv` and `positions.csv` files are identical in both | Check the revision of `BB_RPI_shield_V1` before ordering ({ref}`pcbs-status`) | **New, partly resolved**: on `main`; open until the next Hardware release |

#### H8 in detail: main-module pins

The table compares, for the RP2040 of the main-module board (U203), the final netlist (`BB_RPI_shield_V1/production/netlist.ipc` at commit `3732b3d`) with the pin table of the firmware (`micropython/libs/bb_pin_map.py`, class `MainModulePins`). The netlist of the previous board revision and the pin table currently on the `main` branch of the GitHub Software repository (changed on 2 December 2026, after release `biorxiv-v1`) are shown as well.

| Signal | Final board (`3732b3d`) | Previous board revision | Firmware V0.0.rc and release `biorxiv-v1` | Firmware, GitHub `main` | Final board against V0.0.rc |
| --- | --- | --- | --- | --- | --- |
| Serial link to the PC, data | GPIO0, GPIO1 (to the FTDI chip) | same | `UART_TX = 0`, `UART_RX = 1` | same | agree |
| Serial link, flow control | GPIO2, GPIO3 (to the FTDI chip) | same | `UART_RTS = 2`, `UART_CTS = 3` (not used by the firmware) | same | agree |
| Memory card, data lines | GPIO4 MISO, GPIO5 CS, GPIO6 clock, GPIO7 MOSI | same | `SD_MISO = 4`, `SD_CS = 5`, `SD_SCLK = 6`, `SD_MOSI = 7` | same | agree |
| CAN controller | GPIO8 MISO, GPIO14 clock, GPIO15 MOSI, GPIO19 CS, GPIO22 interrupt | same | `CAN_MISO = 8`, `CAN_SCK = 14`, `CAN_MOSI = 15`, `CAN_CS = 19`, `CAN_INT = 22` | same | agree |
| CAN controller, other lines | GPIO16 standby, GPIO17 (`CAN.TX0_RST`), GPIO18 reset, GPIO23 (`CAN.RX0_BF`) | same | not in the table | `CAN_STANDBY = 16`, `CAN_RESET = 18` | not in the V0.0.rc table |
| Clock (DS3231), I²C data | GPIO10 | GPIO10 | `RTC_I2C_SDA = 9` | `RTC_I2C_SDA = 10` | **differ** |
| Clock (DS3231), I²C clock | **GPIO11** | GPIO9 | `RTC_I2C_SCL = 10` | `RTC_I2C_SCL = 9` | **differ** |
| User button (SW202) | **GPIO9** | GPIO11 | `USER_BTN = 11` | `USER_BTN = 11` | **differ** |
| Memory card, card-detect | GPIO12 | GPIO12 | `SD_CD = 8` (the same number as `CAN_MISO`) | `SD_CD = 12` | **differ** |
| LEDs | D203 on GPIO27, D204 on GPIO28; GPIO29 goes to resistors (R209, R210), not to an LED | same | `CAN_LED = 28`, `USER_LED = 29` | `CAN_LED = 28`, `USER_LED = 27` | `CAN_LED` agrees, `USER_LED` **differs** |

What can be said without guessing:

- The board revision of 4 December 2026 moved two signals: the clock's I²C clock line (GPIO9 → GPIO11) and the user button (GPIO11 → GPIO9). With the data line on GPIO10, the clock now uses a pin pair that belongs to one hardware I²C block of the RP2040 (I2C1), which the previous pair did not.
- The V0.0.rc pin table matches neither board revision for the clock and the button. The table on the GitHub `main` branch matches the previous revision, so it no longer matches the final board for those two signals.
- In V0.0.rc the main module drives the pin named `USER_LED` (GPIO29) as an output and switches it on when it starts; on the board that pin is connected to resistors, not to an LED. It does not read the user button (only the generic role does), and no code uses the clock or the memory card.
- The developers' roadmap gives "`SD_CD` and `CAN_MISO` are both GPIO 8" as the obstacle to logging on the memory card. On the board, card-detect is on GPIO12.
- Whether the firmware table, the board, or both will change is not known. Do not edit either on the strength of this table: ask the developers.

### Firmware and protocol

| # | Point | Effect on you | State (17 December 2026) |
| --- | --- | --- | --- |
| F1 | The **Firmware repository** is a placeholder that points to the Software repository, where the firmware lives (`micropython/`); it has no release of its own | See {doc}`../software/firmware/index` | **Unchanged** |
| F2 | The project carries **local modifications** to two third-party libraries, so they cannot simply point to their upstream projects. The plan agreed with the developers: copy them as plain folders ("flatten" them) into `micropython/libs/`, then publish them as forks and bring them back as Git submodules. `microPython_MCP2515` (CAN driver; upstream `capella-ben/microPython_MCP2515`, MIT licence, plus six project commits) is now copied this way. `CircuitPython_PCA9955B` (LED driver, used by the lighting module only; upstream `noelanderson/CircuitPython_PCA9955B`, MIT licence) is copied the same way, from the project's MicroPython port (branch `dev_mpy`, commit `f73fbfe`, July 2026), so `deploy_module.py lighting` works on a fresh clone. `beatbox-protocol` and the ILI9341 screen driver are Git submodules, fetched with `--recurse-submodules`. The fork URLs are still to be recorded | Nothing to do for now; see {doc}`../software/firmware/deploy` | **Resolved in V0.0.rc.** The forks exist and are recorded: `github.com/zajili/microPython_MCP2515` and `github.com/zajili/microPython_PCA9955B`. All four libraries are Git submodules in V0.0.rc. The GitHub Software repository keeps the plain copies until its next release; from then on a clone without submodules deploys no board |
| F3 | The **left/right screen identity** is a one-line edit in `screenmodule.py` (it ships as the right screen) | Follow {doc}`../hardware/flashing-cards` | **Resolved in V0.0.rc**: the side is the board's role (`SCREEN_LEFT`, `SCREEN_RIGHT`), stored on the board; no file is edited. Still required with the published release |
| F4 | **Pattern numbering**: the pattern codes the application sends (4-bit V2 codes) and the numbers the screen program accepts (0–7) do not appear to be translated into each other | Verify each pattern on a real screen | **Confirmed as a fault of the published release, resolved in V0.0.rc.** The developers' roadmap states that before V0.0.rc "some requested patterns were drawn as other ones" and that sessions recorded with that firmware have wrong stimulus information for the patterns concerned. In V0.0.rc the screens use the application's codes, a test keeps the two tables identical, and the developers checked each code on both screens. **If you recorded data with the published release, check which patterns were really shown** |
| F5 | The **CAN specification still differs from the code** for the IR barrier payloads, and does not enumerate the lighting group byte or the screen pattern numbers. The feeder section was corrected on 6 October 2026 and now matches the code. The developers confirmed that **the firmware is the reference** | Follow the code, as listed in section 8 of {doc}`../software/firmware/can-intermodule-protocol` | **Mostly resolved in V0.0.rc**: the specification gives the IR barrier payloads the code sends and lists the screen pattern codes. Remaining: the note on the lighting `TURN_OFF` group byte; a comment in the feeder program that disagrees with its code on the size of a reward step (developers' roadmap 3.9) |
| F6 | Roadmap: the handshake sometimes fails, the main module can drop CAN messages under load, MicroPython can feel laggy with many events, no on-board log storage, repository structure and naming need cleaning | Restart and retry; keep event rates reasonable | **Handshake: resolved in V0.0.rc** (confirmed in both directions, 10 s wait; the serial-link checks pass in the developers' record). **Still open in V0.0.rc**, now with measurements: CAN frames lost on the main module (one overflow in 54 frames, four of five replies to a broadcast, in their bench); a loop round of about 25 ms on the main module; no logging on the memory card; naming |
| F7 | **Tests:** the firmware host tests (`micropython/tests/`) all pass since the developers' update of 6 October 2026 (`test_bb_comm_protocol.py` removed, feeder, IR-barrier and serial-manager tests rewritten). In `pc_app/tests/`, three files (`test_boot_fakes.py`, `test_serial_com.py`, `test_serial_com_threaded.py`) use a pseudo-terminal and run on Linux and macOS only | Run the tests on Linux or macOS for the full suite | **Unchanged for the published release.** V0.0.rc reorganises both suites (new tests for the deploy tool, board identity, screen patterns, handshake, link loss, versions; `test_boot_fakes.py` and `test_serial_com_threaded.py` are gone). Part of the application suite still uses a pseudo-terminal. **The manual's maintainers have not run the V0.0.rc suites** |
| F8 | On the ICM GitLab, the `beatbox-protocol` submodule URL still uses `git://`, whereas the GitHub repository uses `https://`. That library is public, so `https://` works for everyone without an account or key; a request to change the GitLab URL has been sent | None on GitHub clones, which use `https://` | **Resolved in V0.0.rc**: the four submodule addresses in the developers' `.gitmodules` use `https://` |
| F9 | **The boards do not all run the same MicroPython file.** In the developers' rig one board runs a custom build that is not in the repository; the file in the repository is the Adafruit Feather RP2040 v1.28.0 release | Compare the `mpy=` value your boards print when they start; ask the developers which file to use before flashing | **New, open** (developers' roadmap 3.1) |
| F10 | **Event times are taken by the PC and are coarse.** The developers measured V0.0.rc: an event time is typically about 50 ms late, and they give a resolution of the order of 100 ms, with outliers of several hundred milliseconds. Not measured: the published release, Windows, macOS, a complete experiment | Do not use response times for analyses that need better than about 100 ms ({doc}`../software/data-output`) | **New, open** (developers' roadmap 1.2 and 1.3). The figures are the developers'; not reproduced by the manual's maintainers |
| F11 | **Peripheral modules are not supervised.** The `RESET` command is parsed but only prints; a module that stops or restarts is not detected; the application knows only the main module's version | A silent module shows as missing events, not as an error | **New, open** (developers' roadmap 2.4 and 3.8) |
| F12 | **V0.0.rc is on the `main` branch of the GitHub Software repository since 17 December 2026, but not in a tagged release.** The developers' user guide, which their other documents refer to as the repository `README.md`, is not among the files of the `V0.0.rc` tag | The V0.0.rc notes in this manual are written from the developer documents and the code | **New, partly resolved**: on `main`; open until the next release. The missing guide is a question for the developers |

### PC application

| # | Point | Effect on you | State (17 December 2026) |
| --- | --- | --- | --- |
| S1 | The settings file is read from inside the application folder, so use an **editable install** | {doc}`../software/install` | **Partly resolved in V0.0.rc**: each experiment folder has its own settings file and the packaged file is never modified. The editable install is still required (a normal install leaves out the default settings and the validation files) |
| S2 | `--n-trials` and `--inter-trial-interval` are accepted but the window shows the file's values | Edit the file | **Resolved in V0.0.rc**: the two options are removed |
| S3 | Each stage section of `experiment.cfg` must repeat all parameters (no inheritance) | {doc}`../software/configuration` | **Open.** Planned with the "stage chains" of the developers' roadmap (0.2) |
| S4 | The validator accepts the pattern letter `d`, but no pattern exists for it | Do not use `d` | **Open** (developers' roadmap 0.5) |
| S5 | In *advanced* mode, no check ensures that one screen shows the correct pattern on each trial | Design sequences carefully | **Open** |
| S6 | Sensor and pin names (`nose_poke`, "V2") are inherited from the previous generation | Names will change | **Open** (developers' roadmap 0.6) |
| S7 | Graph plotting is not implemented yet | Analyse the CSV files | **Open** (developers' roadmap 4.2) |
| S8 | A refactor of the PC application (hardware-neutral names, entry point `beatbox.gui.app`) is in progress on the ICM GitLab branch `pc_app-dev` and is not in this release | None; the commands in this manual match the release | **Done in V0.0.rc**: the entry point is `beatbox.gui.app` and the `beatbox` command is unchanged. Not in the published release |
| S9 | **With several boxes in one window, every box records the same animal.** The start dialog is filled in once and its content is given to every box | **Start one application per box** ({doc}`../software/pc-app`) | **New, open.** First item of the developers' roadmap (0.1) |
| S10 | **S4 has no completion rule**: it runs until stopped. Changing `n_trials` in the window during S2–S4 can make a stage impossible to complete. A misspelled parameter name is not reported and the default is used | Stop S4 yourself; set `n_trials` in the file; read back the settings written at the start of the event log ({doc}`../software/stages`, {doc}`../software/configuration`) | **New, open** (developers' roadmap 0.5). The S4 point is also true of the published release; earlier versions of this manual said that S4 ends like S3 |
| S11 | **The FTDI latency timer is set to 1 ms on Linux only.** On Windows and macOS incoming data can wait up to 16 ms in the driver, and the session file says `unknown` | On Windows, set it by hand in the Device Manager ({doc}`../software/install`) | **New, open** (developers' roadmap 1.7) |
| S12 | `--protocol 3` (module commands) is accepted by the application but the main module does nothing with it. A protocol version mismatch between the application and the main module only produces a warning | Leave `--protocol` at its default; heed the warning | **New, open** (developers' roadmap 2.1 and 2.5) |

### Documentation

| # | Point | State (17 December 2026) |
| --- | --- | --- |
| D1 | The installation and deployment instructions were written from the repository files and **have not yet been run end-to-end on a clean machine** — feedback is welcome | **Open.** The V0.0.rc notes added in December 2026 are likewise written from the tagged sources, not from a run on a box |
| D2 | The interface screenshots in the manual were taken with a **simulated box**; screenshots from a real session would be better (the older images in the repository show the previous-generation software) | **Open.** The screenshots also predate V0.0.rc |
| D3 | Flashing and software walk-through videos are not yet available; captions or transcripts for the assembly videos are pending | **Open.** The designers' board-ordering tutorial is also pending (H10) |
| D4 | Protocol templates and validation datasets are not yet published ({doc}`../protocols/index`) | **Open** |
| D5 | The release `biorxiv-v1` was published on 9 November 2026 on the Hardware, Software and Documentation repositories and archived on Zenodo (Hardware [10.5281/zenodo.24080048](https://doi.org/10.5281/zenodo.24080048), Software [10.5281/zenodo.24080479](https://doi.org/10.5281/zenodo.24080479), Documentation [10.5281/zenodo.24080481](https://doi.org/10.5281/zenodo.24080481)); it accompanies the bioRxiv preprint. The preprint is posted on bioRxiv ([10.64898/2026.11.07.765109](https://doi.org/10.64898/2026.11.07.765109)); its DOI is in the READMEs, the `CITATION.cff` files and this manual ({doc}`repositories`). | **Unchanged.** `biorxiv-v1` remains the published release; V0.0.rc and the final board files are not released on GitHub yet |
| D6 | The **MATLAB/Arduino implementation**, the **analysis code** and the **behavioural dataset** behind the preprint's results are not yet public. They are to be released with a licence and a Zenodo DOI before preprint v2 | **Unchanged** |
| D7 | **This manual describes two software versions side by side** (the published release and V0.0.rc), with notes marked *From V0.0.rc* | **New.** To be simplified when V0.0.rc is released on GitHub |
| D8 | **Which documents are final.** The designers name the Markdown files of their code folder, "broadly", as the documentation that goes with V0.0.rc. Their `05_BOM` folder is an empty template | **New.** This manual follows those files for V0.0.rc; the Master BOM remains the one in this repository |

## How to help

Everything above can be tackled by contributors: testing the instructions on your machine, confirming the points marked *please confirm*, improving the BOM, adding screenshots, or sending a fix. See {doc}`../contributing`.
