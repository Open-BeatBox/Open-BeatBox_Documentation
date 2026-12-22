"""Render a searchable, filterable HTML Master BOM table directly from BOM.csv."""

from __future__ import annotations

import csv
import io
import json
import re
from html import escape
from pathlib import Path

from docutils import nodes
from docutils.parsers.rst import Directive
from sphinx.application import Sphinx

PLACEHOLDER_PATTERNS = (
    "file to path",
    "path to file",
    "add any relevant",
    "supplier?",
    "product if?",
    "link for shopping",
    "tbc",
    "?",
)

TRACKING_PARAMS = re.compile(
    r"([?&])(?:gclid|gad_source|gad_campaignid|gbraid|gclsrc|cjdata|cjevent|cm_mmc|srsltid|utm_[^=&]+|matchtype|searchId)=[^&]*",
    re.IGNORECASE,
)


def _clean_url(raw: str) -> str:
    raw = raw.strip()
    if not raw.startswith(("http://", "https://")):
        return ""
    cleaned = TRACKING_PARAMS.sub("", raw)
    cleaned = re.sub(r"\?&+", "?", cleaned)
    cleaned = re.sub(r"&{2,}", "&", cleaned)
    return cleaned.rstrip("?&")


def _is_draft_row(row: dict[str, str]) -> bool:
    for field in ("quantity", "revision / specification", "supplier", "source_file_or_url"):
        val = row.get(field, "").strip().lower()
        if any(p in val for p in PLACEHOLDER_PATTERNS):
            return True
    if not row.get("item_id", "").strip():
        return True
    return False


class BomTableDirective(Directive):
    has_content = False

    def run(self) -> list[nodes.Node]:
        env = self.state.document.settings.env
        bom_path = Path(env.srcdir) / "build" / "assembly-tutorials" / "BOM.csv"
        if not bom_path.exists():
            return [nodes.paragraph(text="Master BOM CSV not found.")]

        text = bom_path.read_bytes().decode("utf-8-sig")
        raw_rows = list(csv.DictReader(io.StringIO(text)))

        rows: list[dict[str, str | bool]] = []
        modules: set[str] = set()
        for r in raw_rows:
            cleaned = {(k or "").strip(): (v or "").strip() for k, v in r.items()}
            if not any(cleaned.values()):
                continue
            item_id = cleaned.get("item_id", "")
            module = cleaned.get("module", "") or "unspecified"
            modules.add(module)
            src = cleaned.get("source_file_or_url", "")
            note = cleaned.get("notes", "")
            url = _clean_url(src) or _clean_url(note)
            rows.append(
                {
                    "id": item_id or "(missing ID)",
                    "module": module,
                    "category": cleaned.get("category", ""),
                    "description": cleaned.get("description", ""),
                    "qty": cleaned.get("quantity", ""),
                    "unit": cleaned.get("unit", ""),
                    "spec": cleaned.get("revision / specification", ""),
                    "req": cleaned.get("required_or_optional", "").replace("optionl", "optional"),
                    "make_buy": cleaned.get("make_or_buy", ""),
                    "supplier": cleaned.get("supplier", ""),
                    "supplier_id": cleaned.get("supplier_id", ""),
                    "url": url,
                    "draft": _is_draft_row(cleaned),
                }
            )

        mod_options = "".join(
            f'<option value="{escape(m, quote=True)}">{escape(m)}</option>'
            for m in sorted(modules)
        )

        body_rows = []
        for item in rows:
            draft_badge = ' <span class="bom-badge bom-badge-draft">Needs review</span>' if item["draft"] else ""
            link_html = (
                f'<a href="{escape(str(item["url"]), quote=True)}" target="_blank" rel="noopener noreferrer">Link ↗</a>'
                if item["url"]
                else "—"
            )
            supplier_label = escape(str(item["supplier"])) if item["supplier"] and str(item["supplier"]).lower() != "na" else "—"
            if item["supplier_id"] and str(item["supplier_id"]).lower() not in ("na", "product if?"):
                supplier_label += f" ({escape(str(item['supplier_id']))})"

            search_blob = " ".join(
                str(item[k]) for k in ("id", "module", "category", "description", "spec", "supplier", "supplier_id")
            ).lower()
            body_rows.append(
                f'<tr data-module="{escape(str(item["module"]), quote=True)}" '
                f'data-makebuy="{escape(str(item["make_buy"]).lower(), quote=True)}" '
                f'data-search="{escape(search_blob, quote=True)}">'
                f'<td><code>{escape(str(item["id"]))}</code>{draft_badge}</td>'
                f'<td>{escape(str(item["module"]))}</td>'
                f'<td>{escape(str(item["description"]))}</td>'
                f'<td class="bom-num">{escape(str(item["qty"]))}</td>'
                f'<td>{escape(str(item["make_buy"]))}</td>'
                f'<td>{supplier_label}</td>'
                f'<td>{link_html}</td>'
                "</tr>"
            )

        total_count = len(rows)
        draft_count = sum(1 for r in rows if r["draft"])
        html = f"""
<div class="bom-explorer" id="bom-explorer">
  <div class="bom-toolbar">
    <input type="search" id="bom-search" class="bom-input" placeholder="Search item ID, part, spec, or supplier..." aria-label="Search Master BOM">
    <select id="bom-module" class="bom-select" aria-label="Filter by module">
      <option value="">All modules</option>
      {mod_options}
    </select>
    <select id="bom-makebuy" class="bom-select" aria-label="Filter make or buy">
      <option value="">Make &amp; Buy</option>
      <option value="buy">Buy</option>
      <option value="make">Make (3D print / laser / PCB)</option>
    </select>
    <span class="bom-count" id="bom-count">Showing {total_count} of {total_count} rows ({draft_count} flagged for review)</span>
  </div>
  <div class="bom-table-wrap">
    <table class="bom-table">
      <thead>
        <tr>
          <th>Item ID</th>
          <th>Module</th>
          <th>Description</th>
          <th>Qty</th>
          <th>Make / Buy</th>
          <th>Supplier / Ref</th>
          <th>Link</th>
        </tr>
      </thead>
      <tbody id="bom-tbody">
        {"".join(body_rows)}
      </tbody>
    </table>
  </div>
</div>
<script>
(function () {{
  var search = document.getElementById("bom-search");
  var mod = document.getElementById("bom-module");
  var mb = document.getElementById("bom-makebuy");
  var tbody = document.getElementById("bom-tbody");
  var count = document.getElementById("bom-count");
  if (!tbody) return;
  var rows = Array.prototype.slice.call(tbody.querySelectorAll("tr"));
  var total = rows.length;
  var drafts = {json.dumps(draft_count)};
  function filter() {{
    var q = (search.value || "").trim().toLowerCase();
    var m = mod.value;
    var k = mb.value;
    var visible = 0;
    rows.forEach(function (tr) {{
      var ok = (!m || tr.dataset.module === m)
        && (!k || tr.dataset.makebuy === k)
        && (!q || (tr.dataset.search || "").indexOf(q) !== -1);
      tr.style.display = ok ? "" : "none";
      if (ok) visible++;
    }});
    count.textContent = "Showing " + visible + " of " + total + " rows (" + drafts + " flagged for review)";
  }}
  search.addEventListener("input", filter);
  mod.addEventListener("change", filter);
  mb.addEventListener("change", filter);
}})();
</script>
"""
        return [nodes.raw("", html, format="html")]


def setup(app: Sphinx) -> dict[str, object]:
    app.add_directive("bom-table", BomTableDirective)
    return {
        "version": "1.0",
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
