# Master bill of materials

The latest Master BOM is maintained alongside the modular assembly tutorials. It covers purchased components, custom parts, fasteners, tools, supplier references, fabrication files, quantities, and revision notes.

## Download

- {download}`BOM.xlsx — editable working file <assembly-tutorials/BOM.xlsx>`
- {download}`BOM.csv — portable version <assembly-tutorials/BOM.csv>`
- [Preview the CSV on GitHub](https://github.com/Open-BeatBox/Open-BeatBox_Documentation/blob/main/source/build/assembly-tutorials/BOM.csv)
- [Identifier conventions](https://github.com/Open-BeatBox/Open-BeatBox_Documentation/blob/main/source/build/assembly-tutorials/conventions.md)

The item IDs in the BOM, such as `PRT-FDR-001` and `PCB-SCR-002`, are the references used throughout the module tutorials. Proposed changes should preserve those IDs unless the physical item or compatibility contract changes.

Building more than one box? {doc}`quantities` multiplies the boards, their electronic components and the Master BOM rows for 4, 8 and 12 boxes, and lists the rows that cannot be multiplied yet.

```{admonition} Validation required before ordering
:class: warning
The current BOM still contains fields marked with questions, placeholder paths or suppliers, and duplicate identifiers. Pierre's technical review of the XLSX remains required before the BOM is tagged as a release. Do not treat unresolved rows as purchasing-ready.
```

```{admonition} Review in progress (17 December 2026)
:class: note
The designers (the ICM fab lab) asked for the current component list so that they can update it. What the current files contain, read from `BOM.csv`:

- no row for the main-module board (`BB_RPI_shield_V1`) or the nosepoke board;
- three identifiers used on two rows each: `FST-M3X8`, `FST-M3X10` and `PCB-PBG-002` (once for a circuit board, once for a cable);
- the screen-module rows count the parts of **one** screen, while the screen tutorial and {doc}`../hardware/pcbs` count the two screens of a box;
- two rows whose quantity is not a number (`CMP-ENC-FOOT`: "na"; `TBC-TAPE`: "as required"), one last row without an identifier, and 29 empty rows;
- source-file paths from an earlier folder layout, and board names that do not match the board folders (for example `BB_Feeder_main_V1.1` given for the tunnel controller and for the screen board).

The details are in {doc}`quantities` and {doc}`../project/status` (H1, H2).
```

## Required release checks

- Every required row has a quantity, specification, make/buy value, and supplier or fabrication source.
- Every custom part points to an existing, correctly cased CAD/PCB file.
- Each identifier is unique and matches every tutorial that uses it.
- Hardware and document revisions are stated.
- Required and optional items are clearly separated.
- The CSV and XLSX contain equivalent data.

Corrections belong in the [Documentation repository](https://github.com/Open-BeatBox/Open-BeatBox_Documentation/tree/main/source/build/assembly-tutorials), where the BOM is kept next to the manual. Each manual release therefore matches the exact tutorial and BOM source it was built from.
