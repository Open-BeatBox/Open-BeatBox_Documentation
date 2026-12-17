#!/usr/bin/env python3
"""Quantity planner for Open-BEATBox: boards and parts for 1, 4, 8 and 12 boxes.

Reads three inputs kept in this repository:

  source/build/quantities/boards_per_box.csv     how many of each board one box uses
  source/build/quantities/board-boms/*.bom.csv   unmodified copies of each board's
                                                 production/bom.csv (SOURCE.json records
                                                 the source commit and Git blob ids)
  source/build/assembly-tutorials/BOM.csv        the Master BOM

and writes, in source/build/quantities/generated/:

  boards_to_order.csv              boards for 1/4/8/12 boxes
  electronic_components.csv        consolidated components of the assembled boards
  master_bom_quantities.csv        Master BOM rows with a numeric quantity, multiplied
  master_bom_not_multiplied.csv    Master BOM rows that cannot be multiplied
  planner.json                     the same data, for the page's calculator
  *.inc, calculator.html           tables and calculator included by quantities.md

Quantities are exact multiples. No spares, no minimum order quantities.
Nothing is guessed: a quantity that is not a whole number is listed, not multiplied.

Usage:
  python tools/quantity_planner.py           regenerate the files
  python tools/quantity_planner.py --check   verify that the files are up to date
                                             and that the board BOM copies match
                                             the recorded Git blob ids (exit 1 if not)

Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
QUANT = REPO / "source" / "build" / "quantities"
BOARDS_PER_BOX = QUANT / "boards_per_box.csv"
BOARD_BOMS = QUANT / "board-boms"
SOURCE_JSON = BOARD_BOMS / "SOURCE.json"
MASTER_BOM = REPO / "source" / "build" / "assembly-tutorials" / "BOM.csv"
TUTORIALS = REPO / "source" / "build" / "assembly-tutorials" / "modules"
OUT = QUANT / "generated"

BOX_COUNTS = (1, 4, 8, 12)
LCSC_RE = re.compile(r"^C\d+$")          # an LCSC part number: C followed by digits
WHOLE_RE = re.compile(r"^\d+$")


# ----------------------------------------------------------------------------- inputs

def read_csv(path: Path) -> list[dict]:
    text = path.read_bytes().decode("utf-8-sig")
    return [{(k or "").strip(): (v or "").strip() for k, v in row.items()}
            for row in csv.DictReader(io.StringIO(text))]


def git_blob_id(data: bytes) -> str:
    data = data.replace(b"\r\n", b"\n")
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def load_boards() -> list[dict]:
    boards = read_csv(BOARDS_PER_BOX)
    for b in boards:
        if not WHOLE_RE.match(b["quantity_per_box"]):
            raise SystemExit(f"boards_per_box.csv: quantity of {b['board']} is not a whole number")
        b["per_box"] = int(b["quantity_per_box"])
    return boards


def load_source() -> dict:
    return json.loads(SOURCE_JSON.read_text(encoding="utf-8"))


def verify_board_boms(source: dict, boards: list[dict]) -> list[str]:
    """Problems with the board BOM copies (empty list = all match the recorded blobs)."""
    problems = []
    listed = {b["board"] for b in boards}
    recorded = set(source["boards"])
    for name in sorted(listed - recorded):
        problems.append(f"{name}: in boards_per_box.csv but not in SOURCE.json")
    for name in sorted(recorded - listed):
        problems.append(f"{name}: in SOURCE.json but not in boards_per_box.csv")
    for name, info in sorted(source["boards"].items()):
        path = BOARD_BOMS / info["file"]
        if not path.exists():
            problems.append(f"{info['file']}: missing")
        elif git_blob_id(path.read_bytes()) != info["git_blob"]:
            problems.append(f"{info['file']}: content differs from Git blob {info['git_blob']} "
                            f"recorded for commit {source['source_commit'][:7]}")
    return problems


# ------------------------------------------------------------------- electronic parts

def board_bom_rows(source: dict, board: str) -> list[dict]:
    rows = []
    for r in read_csv(BOARD_BOMS / source["boards"][board]["file"]):
        designators = [d.strip() for d in r["Designator"].split(",") if d.strip()]
        if not WHOLE_RE.match(r["Quantity"]):
            raise SystemExit(f"{board}: quantity of {r['Designator']} is not a whole number")
        lcsc_text = r["LCSC Part #"]
        rows.append({
            "designators": designators,
            "footprint": r["Footprint"],
            "quantity": int(r["Quantity"]),
            "value": r["Value"],
            "lcsc_text": lcsc_text,
            "lcsc": lcsc_text if LCSC_RE.match(lcsc_text) else "",
            "designator_count_matches": len(designators) == int(r["Quantity"]),
        })
    return rows


def consolidate(boards: list[dict], source: dict):
    """Group component rows by LCSC number, else by value + footprint."""
    groups: dict[tuple, dict] = {}
    summary = []
    lcsc_by_value_fp: dict[tuple, set] = {}
    all_rows = []
    for b in boards:
        rows = board_bom_rows(source, b["board"])
        with_lcsc = sum(1 for r in rows if r["lcsc"])
        other = sum(1 for r in rows if not r["lcsc"] and r["lcsc_text"])
        blank = sum(1 for r in rows if not r["lcsc_text"])
        summary.append({
            "board": b["board"],
            "bom_rows": len(rows),
            "rows_with_lcsc_number": with_lcsc,
            "rows_with_other_text_in_lcsc_column": other,
            "rows_with_empty_lcsc_column": blank,
            "components_per_board": sum(r["quantity"] for r in rows),
            "rows_where_quantity_differs_from_designator_count":
                sum(1 for r in rows if not r["designator_count_matches"]),
        })
        for r in rows:
            all_rows.append((b, r))
            if r["lcsc"]:
                lcsc_by_value_fp.setdefault((r["value"], r["footprint"]), set()).add(r["lcsc"])
    for b, r in all_rows:
        key = ("lcsc", r["lcsc"]) if r["lcsc"] else ("value+footprint", r["value"], r["footprint"])
        g = groups.setdefault(key, {
            "grouped_by": key[0], "lcsc_part_number": r["lcsc"],
            "values": [], "footprints": [], "lcsc_column_text": [],
            "boards": {}, "per_box": 0,
        })
        for field, item in (("values", r["value"]), ("footprints", r["footprint"])):
            if item not in g[field]:
                g[field].append(item)
        if not r["lcsc"] and r["lcsc_text"] and r["lcsc_text"] not in g["lcsc_column_text"]:
            g["lcsc_column_text"].append(r["lcsc_text"])
        g["boards"][b["board"]] = g["boards"].get(b["board"], 0) + r["quantity"]
        g["per_box"] += r["quantity"] * b["per_box"]
    components = []
    for key, g in groups.items():
        note = ""
        if g["grouped_by"] == "value+footprint":
            same = sorted(lcsc_by_value_fp.get((key[1], key[2]), ()))
            if same:
                note = ("same value and footprint carry LCSC " + ", ".join(same)
                        + " on other boards; not merged")
        components.append({
            "grouped_by": g["grouped_by"],
            "lcsc_part_number": g["lcsc_part_number"],
            "value": " / ".join(g["values"]),
            "footprint": " / ".join(g["footprints"]),
            "text_in_lcsc_column": " / ".join(g["lcsc_column_text"]),
            "boards": "; ".join(f"{name} x{qty}" for name, qty in g["boards"].items()),
            **{f"qty_{n}_box" if n == 1 else f"qty_{n}_boxes": g["per_box"] * n for n in BOX_COUNTS},
            "note": note,
        })
    components.sort(key=lambda c: (c["grouped_by"] != "lcsc",
                                   int(c["lcsc_part_number"][1:]) if c["lcsc_part_number"] else 0,
                                   c["value"].lower(), c["footprint"].lower()))
    return components, summary


# -------------------------------------------------------------------------- Master BOM

def tutorial_quantities() -> dict[str, list[tuple[str, str]]]:
    """item_id -> [(tutorial file, quantity text)] from each tutorial's parts table."""
    found: dict[str, list[tuple[str, str]]] = {}
    for path in sorted(TUTORIALS.glob("mod-*.md")):
        in_parts = False
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("## "):
                in_parts = line.strip().lower() == "## parts and tools"
                continue
            if not in_parts or not line.startswith("|"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            m = re.fullmatch(r"`([^`]+)`", cells[0])
            if m and len(cells) >= 4:
                found.setdefault(m.group(1), []).append((path.name, cells[-1]))
    return found


def master_bom():
    rows = read_csv(MASTER_BOM)
    tutorials = tutorial_quantities()
    ids = [r["item_id"] for r in rows if r["item_id"]]
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    numeric, other, blank = [], [], 0
    for line_no, r in enumerate(rows, start=2):          # line 1 is the header
        if not any(r.values()):
            blank += 1
            continue
        base = {
            "csv_line": line_no,
            "item_id": r["item_id"],
            "module": r["module"],
            "category": r["category"],
            "description": r["description"],
            "unit": r["unit"],
            "required_or_optional": r["required_or_optional"],
        }
        tut = tutorials.get(r["item_id"], [])
        tut_numeric = [int(q) for _, q in tut if WHOLE_RE.match(q)]
        tut_total = sum(tut_numeric) if tut and len(tut_numeric) == len(tut) else ""
        remarks = []
        if r["item_id"] in duplicates:
            remarks.append("identifier used on more than one row")
        if not r["item_id"]:
            reason = "no item_id"
        elif not WHOLE_RE.match(r["quantity"]):
            reason = "quantity is not a whole number"
        else:
            reason = ""
        if reason:
            other.append({**base, "quantity_as_written": r["quantity"], "reason": reason,
                          "tutorial_quantities": "; ".join(f"{f}: {q}" for f, q in tut)})
            continue
        qty = int(r["quantity"])
        if tut_total != "" and r["item_id"] not in duplicates and tut_total != qty:
            remarks.append(f"tutorial parts tables add up to {tut_total}")
        numeric.append({
            **base,
            **{f"qty_{n}_box" if n == 1 else f"qty_{n}_boxes": qty * n for n in BOX_COUNTS},
            "tutorial_total_per_box": tut_total,
            "remark": "; ".join(remarks),
        })
    board_rows = {"main module board (BB_RPI_shield_V1)": "shield", "nosepoke board (BB_nosepoke_V1)": "nosepoke"}
    missing = [label for label, word in board_rows.items()
               if not any(word in (r["description"] + " " + r["source_file_or_url"]).lower()
                          and r["category"] == "circuit board" for r in rows)]
    facts = {"rows_total": len(rows), "blank_rows": blank, "rows_multiplied": len(numeric),
             "rows_not_multiplied": len(other), "duplicate_item_ids": duplicates,
             "boards_without_a_row": missing}
    return numeric, other, facts


# ----------------------------------------------------------------------------- outputs

def qty_key(n: int) -> str:
    return "qty_1_box" if n == 1 else f"qty_{n}_boxes"


def to_csv(rows: list[dict], columns: list[str]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=columns, lineterminator="\n", extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def md_cell(value) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def to_table(rows: list[dict], columns: list[tuple[str, str, str]]) -> str:
    """columns: (key, heading, 'l' or 'r'); a key wrapped in backticks when code is True."""
    out = ["| " + " | ".join(h for _, h, _ in columns) + " |",
           "| " + " | ".join("---:" if a == "r" else "---" for _, _, a in columns) + " |"]
    for r in rows:
        out.append("| " + " | ".join(md_cell(r.get(k, "")) for k, _, _ in columns) + " |")
    return "\n".join(out) + "\n"


def code(value: str) -> str:
    return f"`{value}`" if value else ""


CALCULATOR_TEMPLATE = """<div class="bb-calculator">
<p><label for="bb-n"><strong>Number of boxes:</strong></label>
<input id="bb-n" type="number" min="1" max="999" step="1" value="4" style="width:6em">
<span id="bb-n-msg"></span></p>
<p><strong>Boards to order</strong> (exact multiples, no spares)</p>
<table class="docutils"><thead><tr><th>Board</th><th>Per box</th><th>Total</th></tr></thead>
<tbody id="bb-boards"></tbody></table>
<p id="bb-totals"></p>
<details><summary>Electronic components of the assembled boards, for this number of boxes</summary>
<table class="docutils"><thead><tr><th>LCSC part number</th><th>Value</th><th>Footprint</th><th>Total</th></tr></thead>
<tbody id="bb-components"></tbody></table></details>
<details><summary>Master BOM rows with a numeric quantity, for this number of boxes</summary>
<table class="docutils"><thead><tr><th>Item ID</th><th>Description</th><th>Total</th><th>Remark</th></tr></thead>
<tbody id="bb-master"></tbody></table></details>
<noscript><p>The calculator needs JavaScript. The tables below give the same numbers for 1, 4, 8 and 12 boxes.</p></noscript>
<script type="application/json" id="bb-planner-data">__DATA__</script>
<script>
(function () {
  var data = JSON.parse(document.getElementById('bb-planner-data').textContent);
  var input = document.getElementById('bb-n');
  function fill(id, rows) {
    var body = document.getElementById(id);
    while (body.firstChild) { body.removeChild(body.firstChild); }
    rows.forEach(function (cells) {
      var tr = document.createElement('tr');
      cells.forEach(function (text) {
        var td = document.createElement('td');
        td.textContent = text;
        tr.appendChild(td);
      });
      body.appendChild(tr);
    });
  }
  function update() {
    var n = parseInt(input.value, 10);
    var msg = document.getElementById('bb-n-msg');
    if (!(n >= 1 && n <= 999)) { msg.textContent = 'Enter a whole number from 1 to 999.'; return; }
    msg.textContent = '';
    var boards = 0;
    fill('bb-boards', data.boards.map(function (b) {
      boards += b.per_box * n;
      return [b.board, b.per_box, b.per_box * n];
    }));
    document.getElementById('bb-totals').textContent =
      boards + ' boards in total for ' + n + (n === 1 ? ' box.' : ' boxes.');
    fill('bb-components', data.components.map(function (c) {
      return [c.lcsc || '(none)', c.value, c.footprint, c.per_box * n];
    }));
    fill('bb-master', data.master_bom.map(function (m) {
      return [m.item_id, m.description, m.per_box * n, m.remark];
    }));
  }
  input.addEventListener('input', update);
  update();
}());
</script>
</div>
"""


def build() -> dict[str, str]:
    boards = load_boards()
    source = load_source()
    problems = verify_board_boms(source, boards)
    if problems:
        raise SystemExit("Board BOM copies do not match SOURCE.json:\n  " + "\n  ".join(problems))
    components, summary = consolidate(boards, source)
    numeric, other, facts = master_bom()

    board_rows = [{"board": b["board"], "module": b["module"], "used_for": b["used_for"],
                   **{qty_key(n): b["per_box"] * n for n in BOX_COUNTS}} for b in boards]
    total_row = {"board": "Total", "module": "", "used_for": "",
                 **{qty_key(n): sum(r[qty_key(n)] for r in board_rows) for n in BOX_COUNTS}}
    qty_cols = [qty_key(n) for n in BOX_COUNTS]
    qty_heads = [(qty_key(n), "1 box" if n == 1 else f"{n} boxes", "r") for n in BOX_COUNTS]

    files: dict[str, str] = {}
    files["boards_to_order.csv"] = to_csv(board_rows + [total_row],
                                          ["board", "module", "used_for"] + qty_cols)
    comp_cols = ["grouped_by", "lcsc_part_number", "value", "footprint", "text_in_lcsc_column",
                 "boards"] + qty_cols + ["note"]
    files["electronic_components.csv"] = to_csv(components, comp_cols)
    files["board_bom_summary.csv"] = to_csv(summary, list(summary[0].keys()))
    master_cols = ["csv_line", "item_id", "module", "category", "description", "unit",
                   "required_or_optional"] + qty_cols + ["tutorial_total_per_box", "remark"]
    files["master_bom_quantities.csv"] = to_csv(numeric, master_cols)
    other_cols = ["csv_line", "item_id", "module", "category", "description", "quantity_as_written",
                  "unit", "reason", "tutorial_quantities"]
    files["master_bom_not_multiplied.csv"] = to_csv(other, other_cols)

    # MyST tables
    files["boards_to_order.inc"] = to_table(
        [{**r, "board": code(r["board"])} for r in board_rows] + [{**total_row, "board": "**Total**"}],
        [("board", "Board", "l"), ("module", "Module", "l")] + qty_heads)
    files["electronic_components.inc"] = to_table(
        [{**c, "lcsc_part_number": c["lcsc_part_number"] or "—",
          "value": code(c["value"]), "footprint": code(c["footprint"]),
          "remark": "; ".join(x for x in (
              f"LCSC column contains `{c['text_in_lcsc_column']}`" if c["text_in_lcsc_column"] else "",
              c["note"]) if x)} for c in components],
        [("lcsc_part_number", "LCSC part number", "l"), ("value", "Value", "l"),
         ("footprint", "Footprint", "l"), ("boards", "Boards (quantity on one board)", "l")]
        + qty_heads + [("remark", "Remark", "l")])
    files["board_bom_summary.inc"] = to_table(
        [{**s, "board": code(s["board"])} for s in summary],
        [("board", "Board", "l"), ("bom_rows", "Rows in `bom.csv`", "r"),
         ("components_per_board", "Components on one board", "r"),
         ("rows_with_lcsc_number", "Rows with an LCSC number", "r"),
         ("rows_with_other_text_in_lcsc_column", "Rows with other text in the LCSC column", "r"),
         ("rows_with_empty_lcsc_column", "Rows with an empty LCSC column", "r")])
    files["master_bom_quantities.inc"] = to_table(
        [{**m, "item_id": code(m["item_id"]),
          "remark": m["remark"].replace("identifier used on more than one row",
                                        "**identifier used on more than one row**")} for m in numeric],
        [("item_id", "Item ID", "l"), ("module", "Module", "l"), ("description", "Description", "l")]
        + qty_heads + [("tutorial_total_per_box", "Tutorials, per box", "r"), ("remark", "Remark", "l")])
    files["master_bom_not_multiplied.inc"] = to_table(
        [{**o, "item_id": code(o["item_id"]) or "*(none)*"} for o in other],
        [("csv_line", "Line in `BOM.csv`", "r"), ("item_id", "Item ID", "l"),
         ("description", "Description", "l"), ("quantity_as_written", "Quantity as written", "l"),
         ("unit", "Unit", "l"), ("reason", "Why it is not multiplied", "l"),
         ("tutorial_quantities", "Quantity in the tutorials", "l")])

    planner = {
        "generated_by": "tools/quantity_planner.py",
        "box_counts": list(BOX_COUNTS),
        "electronics_source_commit": source["source_commit"],
        "boards": [{"board": b["board"], "module": b["module"], "per_box": b["per_box"]} for b in boards],
        "board_bom_summary": summary,
        "components": [{"lcsc": c["lcsc_part_number"], "value": c["value"], "footprint": c["footprint"],
                        "per_box": c["qty_1_box"]} for c in components],
        "master_bom": [{"item_id": m["item_id"], "description": m["description"],
                        "per_box": m["qty_1_box"], "remark": m["remark"]} for m in numeric],
        "master_bom_not_multiplied": [{"csv_line": o["csv_line"], "item_id": o["item_id"],
                                       "quantity_as_written": o["quantity_as_written"],
                                       "reason": o["reason"]} for o in other],
        "facts": {
            "distinct_electronic_components": len(components),
            "components_grouped_by_lcsc_number": sum(1 for c in components if c["grouped_by"] == "lcsc"),
            "components_grouped_by_value_and_footprint":
                sum(1 for c in components if c["grouped_by"] != "lcsc"),
            "boards_per_box": total_row["qty_1_box"],
            "component_placements_per_box": sum(c["qty_1_box"] for c in components),
            "master_bom": facts,
        },
    }
    files["planner.json"] = json.dumps(planner, indent=2, ensure_ascii=False) + "\n"
    embedded = json.dumps({k: planner[k] for k in ("boards", "components", "master_bom")},
                          ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    files["calculator.html"] = CALCULATOR_TEMPLATE.replace("__DATA__", embedded)
    f = planner["facts"]
    files["facts.inc"] = (
        f"- **{f['boards_per_box']}** boards per box, of {len(boards)} designs.\n"
        f"- **{f['distinct_electronic_components']}** distinct electronic components across the "
        f"{len(boards)} board BOMs: {f['components_grouped_by_lcsc_number']} identified by an LCSC part "
        f"number and {f['components_grouped_by_value_and_footprint']} by value and footprint only.\n"
        f"- **{f['component_placements_per_box']}** component placements per box.\n"
        f"- Master BOM: {facts['rows_multiplied']} rows multiplied, {facts['rows_not_multiplied']} rows "
        f"listed without multiplying, {facts['blank_rows']} empty rows ignored.\n"
    )
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true",
                        help="do not write; exit 1 if the generated files are missing or out of date")
    args = parser.parse_args()
    files = build()
    if args.check:
        stale = []
        for name, text in sorted(files.items()):
            path = OUT / name
            if not path.exists():
                stale.append(f"{name}: missing")
            elif path.read_bytes().decode("utf-8").replace("\r\n", "\n") != text:
                stale.append(f"{name}: out of date")
        extra = sorted(p.name for p in OUT.glob("*") if p.is_file() and p.name not in files) if OUT.exists() else []
        stale += [f"{name}: not produced by this script" for name in extra]
        if stale:
            print("Generated files are not up to date:\n  " + "\n  ".join(stale))
            print("Run: python tools/quantity_planner.py")
            return 1
        print(f"OK: {len(files)} generated files are up to date; board BOM copies match SOURCE.json.")
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in sorted(files.items()):
        (OUT / name).write_bytes(text.encode("utf-8"))
    print(f"Wrote {len(files)} files to {OUT.relative_to(REPO).as_posix()}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
