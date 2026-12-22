#!/usr/bin/env python3
"""Generate the standalone interactive Open-BEATBox assembly checklist HTML.

Single source of truth: reads the six versioned module Markdown guides under
`source/build/assembly-tutorials/modules/` and the video/image map in
`source/_ext/assembly_videos.py`, then emits a self-contained interactive bench
guide in the canonical 7-step build order:

  Step 1 - Frame & enclosure (sections 1-4)
  Step 2 - Water bottle mount
  Step 3 - Feeder module
  Step 4 - Light ring module
  Step 5 - Photobeam gate
  Step 6 - Screen modules
  Step 7 - Final enclosure integration (frame section 5)

Usage:
  python tools/build_interactive_tutorial.py --out path/to/beatbox-assembly-tutorial.html
  python tools/build_interactive_tutorial.py --check path/to/beatbox-assembly-tutorial.html

Standard library only.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MODULES_DIR = REPO / "source" / "build" / "assembly-tutorials" / "modules"
DOC_REPO_URL = "https://github.com/Open-BeatBox/Open-BeatBox_Documentation"

MODULE_SPECS = [
    {
        "step_number": 1,
        "id": "MOD-FRM-1",
        "slug": "frame-structure",
        "title": "Step 1 — Frame and enclosure structure",
        "summary": "Build the base, corner pillars, fixed walls, and access door. Leave final module installation and the top panel for Step 7.",
        "file": "mod-frm-assembly.md",
        "section_filter": "before_5",
        "video_id": "HBbVKG4gRxM",
        "video_title": "Frame and enclosure assembly",
        "image": "/images/BB_V3_Material.jpg",
        "image_alt": "Open-BEATBox V3 enclosure and frame parts prepared for assembly",
        "manual_href": "/docs/manual/build/assembly-tutorials/modules/mod-frm-assembly.html",
    },
    {
        "step_number": 2,
        "id": "MOD-BMT",
        "slug": "bottle-mount",
        "title": "Step 2 — Water bottle mount",
        "summary": "Prepare the printed bracket, install its two threaded inserts from the outside face, and verify bottle fit.",
        "file": "mod-bmt-assembly.md",
        "section_filter": "all",
        "video_id": "RXxm7rT6lU0",
        "video_title": "Water bottle mount assembly",
        "image": "/images/BB_water-holder.jpg",
        "image_alt": "Open-BEATBox water bottle holder mounted on the enclosure",
        "manual_href": "/docs/manual/build/assembly-tutorials/modules/mod-bmt-assembly.html",
    },
    {
        "step_number": 3,
        "id": "MOD-FDR",
        "slug": "feeder",
        "title": "Step 3 — Feeder module",
        "summary": "Assemble the feeder housing, IR pellet-barrier board, stepper motor, main PCB, rotor, and front cover.",
        "file": "mod-fdr-assembly.md",
        "section_filter": "all",
        "video_id": "1d9mzp3T70M",
        "video_title": "Feeder module assembly",
        "image": "/images/Feeder.jpg",
        "image_alt": "Assembled Open-BEATBox feeder module",
        "manual_href": "/docs/manual/build/assembly-tutorials/modules/mod-fdr-assembly.html",
    },
    {
        "step_number": 4,
        "id": "MOD-LGT",
        "slug": "light-ring",
        "title": "Step 4 — Light ring module",
        "summary": "Install the threaded inserts, LED ring PCB, housing cap, and light diffuser.",
        "file": "mod-lgt-assembly.md",
        "section_filter": "all",
        "video_id": "wTm9mv17IuQ",
        "video_title": "Light ring module assembly",
        "image": "/images/Light_top.jpg",
        "image_alt": "Assembled Open-BEATBox light ring module with diffuser",
        "manual_href": "/docs/manual/build/assembly-tutorials/modules/mod-lgt-assembly.html",
    },
    {
        "step_number": 5,
        "id": "MOD-PBG",
        "slug": "photobeam-gate",
        "title": "Step 5 — Photobeam gate",
        "summary": "Install the threaded inserts, both IR beam-break boards, controller PCB, internal cables, and back covers.",
        "file": "mod-pbg-assembly.md",
        "section_filter": "all",
        "video_id": "AdGC6oDXmxQ",
        "video_title": "Photobeam gate assembly",
        "image": "/images/Tunnel.jpg",
        "image_alt": "Assembled Open-BEATBox photobeam gate",
        "manual_href": "/docs/manual/build/assembly-tutorials/modules/mod-pbg-assembly.html",
    },
    {
        "step_number": 6,
        "id": "MOD-SCR",
        "slug": "screen-module",
        "title": "Step 6 — Screen modules (×2)",
        "summary": "Build both display modules: solder TFT headers, install IR light-curtain boards, route cables, mount the screen PCB, and close the cover.",
        "file": "mod-scr-assembly.md",
        "section_filter": "all",
        "video_id": "XW58EGUCWNA",
        "video_title": "Screen module assembly",
        "image": "/images/Screens/BB_Screen-1.jpg",
        "image_alt": "Open-BEATBox screen module assembly",
        "manual_href": "/docs/manual/build/assembly-tutorials/modules/mod-scr-assembly.html",
    },
    {
        "step_number": 7,
        "id": "MOD-FRM-2",
        "slug": "final-integration",
        "title": "Step 7 — Final enclosure integration",
        "summary": "Mount all completed sub-modules onto the walls, place the bin and photobeam gate, and secure the clear top panel.",
        "file": "mod-frm-assembly.md",
        "section_filter": "only_5",
        "video_id": "HBbVKG4gRxM",
        "video_title": "Frame and enclosure integration",
        "image": "/images/BB_Full-1.jpg",
        "image_alt": "Completed Open-BEATBox front view",
        "manual_href": "/docs/manual/build/assembly-tutorials/modules/mod-frm-assembly.html#install-the-additional-modules",
    },
]


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    meta: dict[str, str] = {}
    body = text
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip('"').strip("'")
        body = text[m.end() :]
    return meta, body


def parse_parts_table(body: str) -> list[list[str]]:
    parts: list[list[str]] = []
    in_table = False
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip().strip("`") for c in s.strip("|").split("|")]
            if not in_table:
                if cells and cells[0].lower() == "item_id":
                    in_table = True
                continue
            if all(set(c) <= set("-: ") for c in cells):
                continue
            if len(cells) >= 4:
                parts.append(cells[:4])
        elif in_table:
            break
    return parts


def parse_phases(body: str, section_filter: str) -> list[dict]:
    phases: list[dict] = []
    current_h2 = ""
    current_phase: dict | None = None
    in_parts = False

    def include_h2(h2_text: str) -> bool:
        if section_filter == "all":
            return True
        is_sec5 = bool(re.match(r"^5\.", h2_text.strip()))
        return (not is_sec5) if section_filter == "before_5" else is_sec5

    def start_phase(title: str) -> dict:
        p = {"title": title, "steps": [], "checkpoints": [], "notes": []}
        phases.append(p)
        return p

    for raw_line in body.splitlines():
        line = raw_line.rstrip()
        s = line.strip()
        if not s or s == "---":
            continue

        if s.startswith("## "):
            heading = s[3:].strip()
            if heading.lower().startswith("parts and tools"):
                in_parts = True
                current_phase = None
                continue
            in_parts = False
            current_h2 = heading
            if include_h2(current_h2):
                current_phase = start_phase(heading)
            else:
                current_phase = None
            continue

        if in_parts:
            continue

        if s.startswith("### "):
            if current_h2 and not include_h2(current_h2):
                continue
            sub = s[4:].strip()
            if current_phase is not None and not current_phase["steps"] and not current_phase["checkpoints"]:
                current_phase["title"] = sub
            else:
                current_phase = start_phase(sub)
            continue

        if current_phase is None:
            continue

        # Blockquote cautions / notes
        if s.startswith("> "):
            note_text = s[2:].strip()
            kind = "caution" if "**Caution:**" in note_text or "Caution:" in note_text else "note"
            clean = re.sub(r"^\*\*(?:Caution|Note):\*\*\s*", "", note_text)
            if kind == "caution":
                current_phase["steps"].append({"text": clean, "level": "caution"})
            else:
                current_phase["notes"].append(clean)
            continue

        if s.startswith("**Checkpoint:**"):
            cp = s[len("**Checkpoint:**") :].strip()
            current_phase["checkpoints"].append(cp)
            continue

        # Top-level numbered steps
        m_num = re.match(r"^(\d+)\.\s+(.*)$", line)
        if m_num:
            text = m_num.group(2).strip()
            level = "caution" if any(w in text.lower() for w in ("do not overtighten", "do not force", "caution")) else "normal"
            current_phase["steps"].append({"text": text, "level": level})
            continue

        # Indented sub-steps or bullets appended to previous step
        m_sub = re.match(r"^\s+(?:[-*]|\d+\.)\s+(.*)$", line)
        if m_sub and current_phase["steps"]:
            current_phase["steps"][-1]["text"] += " — " + m_sub.group(1).strip()
            continue

    return [p for p in phases if p["steps"] or p["checkpoints"]]


def build_data() -> dict:
    modules_out = []
    for spec in MODULE_SPECS:
        md_path = MODULES_DIR / spec["file"]
        raw = md_path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw)
        parts = parse_parts_table(body) if spec["section_filter"] != "only_5" else []
        phases = parse_phases(body, spec["section_filter"])
        modules_out.append(
            {
                "stepNumber": spec["step_number"],
                "id": spec["id"],
                "slug": spec["slug"],
                "title": spec["title"],
                "summary": spec["summary"],
                "version": meta.get("document_version", "0.1-draft"),
                "sourceUrl": f"{DOC_REPO_URL}/blob/main/source/build/assembly-tutorials/modules/{spec['file']}",
                "manualHref": spec["manual_href"],
                "videoId": spec["video_id"],
                "videoTitle": spec["video_title"],
                "image": spec["image"],
                "imageAlt": spec["image_alt"],
                "parts": parts,
                "phases": phases,
            }
        )
    return {
        "generatedFrom": f"{DOC_REPO_URL}/tree/main/source/build/assembly-tutorials",
        "issuesUrl": f"{DOC_REPO_URL}/issues",
        "modules": modules_out,
    }


HTML_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Interactive, 7-step Open-BEATBox assembly checklist generated directly from the canonical Open-BEATBox Documentation manual.">
  <title>Build Your Own Open-BEATBox | Interactive Assembly Checklist</title>
  <link rel="icon" href="/favicon.png">
  <style>
    :root {
      color-scheme: light;
      --bg: #f1f5f9;
      --surface: #ffffff;
      --surface-soft: #f8fafc;
      --ink: #0f172a;
      --muted: #475569;
      --line: #cbd5e1;
      --accent: #0891b2;
      --accent-dark: #0e7490;
      --accent-soft: #ecfeff;
      --navy: #0f172a;
      --warning: #92400e;
      --warning-bg: #fffbeb;
      --warning-line: #f59e0b;
      --critical: #991b1b;
      --critical-bg: #fef2f2;
      --shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
      --radius: 10px;
    }
    :root[data-theme="dark"] {
      color-scheme: dark;
      --bg: #0b1120;
      --surface: #111827;
      --surface-soft: #1e293b;
      --ink: #f8fafc;
      --muted: #cbd5e1;
      --line: #334155;
      --accent: #22d3ee;
      --accent-dark: #67e8f9;
      --accent-soft: rgba(34, 211, 238, 0.14);
      --navy: #020617;
      --warning: #fcd34d;
      --warning-bg: rgba(245, 158, 11, 0.14);
      --warning-line: #f59e0b;
      --critical: #fca5a5;
      --critical-bg: rgba(239, 68, 68, 0.16);
      --shadow: 0 8px 24px rgba(2, 6, 23, 0.45);
    }

    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; scroll-padding-top: 72px; }
    body {
      margin: 0;
      overflow-x: hidden;
      background: var(--bg);
      color: var(--ink);
      font: 15px/1.55 system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    button, input, select { font: inherit; }
    a { color: var(--accent-dark); }
    :focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }

    .skip-link {
      position: fixed; left: 16px; top: -80px; z-index: 200;
      background: var(--navy); color: #fff; padding: 10px 14px; border-radius: var(--radius);
    }
    .skip-link:focus { top: 12px; }

    .topbar {
      position: sticky; top: 0; z-index: 100;
      background: var(--surface); border-bottom: 1px solid var(--line);
      padding: 10px 20px;
    }
    .topbar-inner {
      max-width: 1460px; margin: 0 auto;
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;
    }
    .topbar-brand {
      display: inline-flex; align-items: center; gap: 10px;
      text-decoration: none; color: var(--ink); font-weight: 800; font-size: 1rem;
    }
    .topbar-links {
      display: flex; flex-wrap: wrap; align-items: center; gap: 14px; font-size: 0.88rem;
    }
    .topbar-links a {
      text-decoration: none; color: var(--muted); font-weight: 600; white-space: nowrap;
    }
    .topbar-links a:hover { color: var(--accent-dark); }
    .theme-btn {
      min-height: 34px; padding: 4px 10px; border: 1px solid var(--line);
      border-radius: 999px; background: var(--surface-soft); color: var(--ink);
      cursor: pointer; font-size: 0.82rem; font-weight: 700;
    }

    .layout {
      display: grid;
      grid-template-columns: 300px minmax(0, 1fr);
      gap: 22px;
      max-width: 1460px;
      margin: 0 auto;
      padding: 20px;
    }
    aside {
      position: sticky; top: 68px; align-self: start;
      max-height: calc(100vh - 86px); overflow-y: auto;
      background: var(--surface); border: 1px solid var(--line);
      border-radius: var(--radius); box-shadow: var(--shadow); padding: 16px;
    }
    main { min-width: 0; }

    .mobile-controls-toggle {
      display: none; width: 100%; margin-bottom: 10px;
      min-height: 42px; border: 1px solid var(--line); border-radius: var(--radius);
      background: var(--surface); color: var(--ink); font-weight: 700; cursor: pointer;
    }
    .progress-label { display: flex; justify-content: space-between; gap: 12px; font-weight: 700; }
    .progress-track { height: 10px; margin-top: 8px; overflow: hidden; background: var(--surface-soft); border: 1px solid var(--line); border-radius: 999px; }
    .progress-fill { display: block; width: 0; height: 100%; background: var(--accent); transition: width 180ms ease; }
    .stats { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin: 12px 0; }
    .stat { background: var(--surface-soft); border: 1px solid var(--line); border-radius: 8px; padding: 8px 10px; }
    .stat strong { display: block; font-size: 1.05rem; }
    .stat span { color: var(--muted); font-size: 0.76rem; }
    .search {
      width: 100%; min-height: 40px; border: 1px solid var(--line); border-radius: 8px;
      padding: 8px 10px; color: var(--ink); background: var(--surface-soft);
    }
    .segment {
      display: grid; grid-template-columns: repeat(3, 1fr); gap: 3px;
      margin-top: 8px; padding: 3px; background: var(--surface-soft); border: 1px solid var(--line); border-radius: 8px;
    }
    .segment button { min-height: 32px; border: 0; background: transparent; color: var(--muted); font-size: 0.78rem; font-weight: 700; border-radius: 6px; cursor: pointer; }
    .segment button[aria-pressed="true"] { background: var(--surface); color: var(--ink); box-shadow: 0 1px 3px rgba(0,0,0,.15); }
    .controls { display: grid; grid-template-columns: 1fr 1fr; gap: 7px; margin-top: 10px; }
    .ctrl-btn, .file-label {
      min-height: 36px; border: 1px solid var(--line); border-radius: 8px;
      background: var(--surface); color: var(--ink); padding: 6px 8px;
      font-size: 0.82rem; font-weight: 700; text-align: center; cursor: pointer;
    }
    .ctrl-btn:hover, .file-label:hover { background: var(--surface-soft); }
    .ctrl-btn.primary { grid-column: 1 / -1; border-color: var(--accent); background: var(--accent); color: #0f172a; }
    .ctrl-btn.danger { color: var(--critical); }
    input[type="file"] { display: none; }

    nav.mod-nav { display: grid; gap: 4px; margin-top: 12px; }
    nav.mod-nav a {
      display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 8px; align-items: center;
      padding: 7px 8px; border-radius: 6px; color: var(--ink); text-decoration: none; font-size: 0.84rem;
    }
    nav.mod-nav a:hover, nav.mod-nav a.active { background: var(--accent-soft); color: var(--accent-dark); }
    .nav-progress { color: var(--muted); font-variant-numeric: tabular-nums; font-size: 0.78rem; }

    .hero {
      min-height: 280px; display: flex; align-items: flex-end; position: relative; overflow: hidden;
      border-radius: var(--radius); background: #0f172a url("/images/BB_Full-1.jpg") center 45% / cover no-repeat;
      box-shadow: var(--shadow); color: #fff;
    }
    .hero::before { content: ""; position: absolute; inset: 0; background: linear-gradient(90deg, rgba(11,17,32,.93) 0%, rgba(11,17,32,.75) 55%, rgba(11,17,32,.25) 100%); }
    .hero-copy { position: relative; z-index: 1; max-width: 780px; padding: 28px; }
    .eyebrow { margin: 0 0 8px; font-size: 0.76rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em; color: #67e8f9; }
    .hero h1 { margin: 0; font-size: clamp(1.9rem, 3.6vw, 2.85rem); line-height: 1.08; }
    .hero p { margin: 10px 0 0; color: rgba(255,255,255,.88); font-size: 1rem; }
    .meta-strip { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 16px; }
    .pill { display: inline-flex; align-items: center; padding: 4px 10px; border: 1px solid rgba(255,255,255,.32); border-radius: 999px; background: rgba(0,0,0,.3); font-size: 0.78rem; }

    .intro-panel {
      display: grid; grid-template-columns: 1.2fr 1fr; gap: 18px;
      margin-top: 16px; padding: 18px; border: 1px solid var(--line);
      border-radius: var(--radius); background: var(--surface); box-shadow: var(--shadow);
    }
    .intro-panel h2 { margin: 0 0 6px; font-size: 1.15rem; }
    .intro-panel p { margin: 0; color: var(--muted); font-size: 0.92rem; }
    .source-links { display: grid; gap: 6px; align-content: start; }
    .source-links a { display: flex; justify-content: space-between; gap: 12px; border-bottom: 1px solid var(--line); padding: 6px 0; text-decoration: none; font-weight: 700; font-size: 0.9rem; }
    .source-links a:last-child { border-bottom: 0; }

    .module-card {
      margin-top: 16px; overflow: hidden; border: 1px solid var(--line);
      border-radius: var(--radius); background: var(--surface); box-shadow: var(--shadow);
    }
    .module-card.filtered-out { display: none; }
    .module-header {
      display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 14px; align-items: center;
      padding: 16px 18px; border-bottom: 1px solid var(--line); background: var(--surface-soft);
    }
    .module-title-row { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
    .module-title-row h2 { margin: 0; font-size: 1.2rem; }
    .module-id { padding: 2px 7px; border-radius: 5px; background: var(--navy); color: #f8fafc; font: 700 0.74rem/1.4 ui-monospace, SFMono-Regular, Consolas, monospace; }
    .module-version { color: var(--muted); font-size: 0.78rem; }
    .module-progress { display: flex; align-items: center; gap: 10px; margin-top: 6px; }
    .module-progress .progress-track { width: min(240px, 45vw); margin: 0; }
    .module-progress span { color: var(--muted); font-size: 0.78rem; }
    .module-actions { display: flex; flex-wrap: wrap; gap: 6px; }
    .module-body { padding: 18px; }
    .module-body.collapsed { display: none; }
    .module-summary { margin: 0 0 14px; color: var(--muted); }
    .media-grid { display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(240px, .65fr); gap: 14px; margin-bottom: 16px; }
    .video-frame, .reference-image { margin: 0; overflow: hidden; border: 1px solid var(--line); border-radius: 8px; background: #0f172a; }
    .video-shell { position: relative; aspect-ratio: 16 / 9; }
    .video-shell iframe { width: 100%; height: 100%; border: 0; display: block; }
    .video-placeholder { width: 100%; height: 100%; border: 0; background: linear-gradient(135deg, #0f172a, #0e7490); color: #fff; font-weight: 700; font-size: 0.96rem; cursor: pointer; padding: 14px; }
    .media-caption { display: flex; justify-content: space-between; gap: 10px; padding: 8px 10px; background: var(--surface); color: var(--muted); font-size: 0.78rem; }
    .media-caption a { font-weight: 700; white-space: nowrap; }
    .reference-image { background: var(--surface); }
    .reference-image img { display: block; width: 100%; aspect-ratio: 16 / 9; object-fit: cover; }

    details.parts { margin-bottom: 14px; border: 1px solid var(--line); border-radius: 8px; background: var(--surface-soft); }
    details.parts > summary { cursor: pointer; padding: 10px 12px; font-weight: 700; }
    .table-scroll { overflow-x: auto; border-top: 1px solid var(--line); background: var(--surface); }
    table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
    th, td { padding: 8px 10px; text-align: left; border-bottom: 1px solid var(--line); vertical-align: top; }
    th { background: var(--surface-soft); color: var(--muted); font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.04em; }
    th:last-child, td:last-child { width: 70px; text-align: right; }
    code { padding: 2px 5px; border-radius: 4px; background: var(--surface-soft); color: var(--ink); font: 0.84em ui-monospace, SFMono-Regular, Consolas, monospace; white-space: nowrap; }

    .phase { margin: 12px 0 0; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; }
    .phase-header { display: flex; justify-content: space-between; gap: 12px; align-items: center; padding: 10px 12px; border-bottom: 1px solid var(--line); background: var(--surface-soft); }
    .phase h3 { margin: 0; font-size: 0.98rem; }
    .step-list { list-style: none; margin: 0; padding: 0; }
    .step-row { display: grid; grid-template-columns: 22px minmax(0, 1fr); gap: 10px; padding: 10px 12px; border-bottom: 1px solid var(--line); }
    .step-row:last-child { border-bottom: 0; }
    .step-row.filtered-out { display: none; }
    .step-row input { width: 18px; height: 18px; margin: 2px 0 0; accent-color: var(--accent); }
    .step-row label { cursor: pointer; }
    .step-row.completed label { color: var(--muted); text-decoration: line-through; }
    .step-row.caution { background: var(--warning-bg); border-left: 3px solid var(--warning-line); }
    .step-meta { display: inline-block; margin-left: 6px; padding: 1px 6px; border-radius: 4px; background: var(--warning-line); color: #0f172a; font-size: 0.68rem; font-weight: 800; text-transform: uppercase; }
    .phase-note { margin: 0; padding: 9px 12px; border-top: 1px solid var(--line); background: var(--surface-soft); color: var(--muted); font-size: 0.86rem; }
    .checkpoint { margin: 0; padding: 9px 12px; border-top: 1px solid var(--line); background: var(--accent-soft); color: var(--accent-dark); font-weight: 700; font-size: 0.88rem; }
    .checkpoint::before { content: "Checkpoint: "; }
    .empty-state { margin-top: 16px; padding: 22px; text-align: center; border: 1px dashed var(--line); color: var(--muted); background: var(--surface); border-radius: var(--radius); }
    .hidden { display: none !important; }
    footer { padding: 20px 4px 8px; color: var(--muted); font-size: 0.82rem; }

    @media (max-width: 980px) {
      .layout { grid-template-columns: 1fr; padding: 14px; }
      main { order: 1; }
      aside { order: 2; position: static; max-height: none; }
      .mobile-controls-toggle { display: block; }
      aside.mobile-collapsed .sidebar-body { display: none; }
      .intro-panel, .media-grid { grid-template-columns: 1fr; }
    }
    @media print {
      body { background: #fff; color: #000; }
      .topbar, aside, .module-actions, .video-frame { display: none !important; }
      .layout { display: block; max-width: none; padding: 0; }
      .hero { min-height: auto; background: #fff; color: #000; border: 1px solid #aaa; box-shadow: none; }
      .hero::before { display: none; }
      .hero p, .pill { color: #222; }
      .module-body.collapsed { display: block; }
    }
  </style>
</head>
<body>
  <a class="skip-link" href="#tutorial">Skip to tutorial</a>
  <header class="topbar">
    <div class="topbar-inner">
      <a class="topbar-brand" href="/">← Open-BEATBox</a>
      <div class="topbar-links">
        <a href="/docs/manual/">Manual</a>
        <a href="/docs/manual/build/">Build Guide</a>
        <a href="/docs/manual/build/bom.html">Master BOM</a>
        <a href="/docs/manual/hardware/flashing-cards.html">Flashing</a>
        <a href="https://github.com/Open-BeatBox/Open-BeatBox_Documentation/issues" target="_blank" rel="noopener noreferrer">Report Issue ↗</a>
        <button class="theme-btn" type="button" id="themeToggle">Theme</button>
      </div>
    </div>
  </header>

  <div class="layout">
    <aside id="sidebar" class="mobile-collapsed" aria-label="Checklist controls">
      <button class="mobile-controls-toggle" type="button" id="mobileToggle" aria-expanded="false">Checklist progress &amp; filters ▾</button>
      <div class="sidebar-body">
        <div class="progress-label"><span>Overall progress</span><span id="progressText">0%</span></div>
        <div class="progress-track" aria-hidden="true"><span class="progress-fill" id="progressBar"></span></div>
        <div class="stats">
          <div class="stat"><strong id="doneCount">0</strong><span>completed</span></div>
          <div class="stat"><strong id="totalCount">0</strong><span>steps</span></div>
          <div class="stat"><strong id="cautionLeft">0</strong><span>cautions left</span></div>
          <div class="stat"><strong id="moduleCount">7</strong><span>build stages</span></div>
        </div>
        <label class="hidden" for="search">Search tutorial</label>
        <input id="search" class="search" type="search" placeholder="Search part ID, step, or module">
        <div class="segment" role="group" aria-label="Step filter">
          <button type="button" data-filter="all" aria-pressed="true">All</button>
          <button type="button" data-filter="open" aria-pressed="false">Open</button>
          <button type="button" data-filter="caution" aria-pressed="false">Cautions</button>
        </div>
        <div class="controls">
          <button class="ctrl-btn primary" type="button" id="resume">Resume next step</button>
          <button class="ctrl-btn" type="button" id="expandAll">Expand all</button>
          <button class="ctrl-btn" type="button" id="collapseAll">Collapse all</button>
          <button class="ctrl-btn" type="button" id="exportProgress">Export JSON</button>
          <label class="file-label" for="importFile">Import JSON</label>
          <input type="file" id="importFile" accept="application/json,.json">
          <button class="ctrl-btn" type="button" id="printPage">Print</button>
          <button class="ctrl-btn danger" type="button" id="resetAll">Reset</button>
        </div>
        <nav class="mod-nav" id="nav" aria-label="Build stages"></nav>
      </div>
    </aside>

    <main id="tutorial">
      <section class="hero">
        <div class="hero-copy">
          <p class="eyebrow">Open-BEATBox · Interactive Bench Guide</p>
          <h1>Build Your Own Open-BEATBox</h1>
          <p>Canonical 7-step assembly checklist generated directly from the Open-BEATBox Documentation manual, with persistent local progress, parts lists, and video walkthroughs.</p>
          <div class="meta-strip">
            <span class="pill">7 canonical steps (V3 target)</span>
            <span class="pill">Auto-synced with Sphinx manual</span>
            <span class="pill">Flash boards before closing modules</span>
          </div>
        </div>
      </section>

      <section class="intro-panel" aria-labelledby="before-title">
        <div>
          <h2 id="before-title">Before you start</h2>
          <p>Read the safety notes, check the Master BOM, and <strong>flash every circuit board before installing it inside its housing</strong>. Progress is saved locally in your browser and can be exported to JSON at any time.</p>
        </div>
        <div class="source-links">
          <a href="/docs/manual/build/assembly-tutorials/tutorials_index.html">Written module guides in Manual <span>→</span></a>
          <a href="/docs/manual/build/bom.html">Master Bill of Materials (BOM) <span>→</span></a>
          <a href="/docs/manual/hardware/flashing-cards.html">Flashing the module boards <span>→</span></a>
          <a href="__ISSUES_URL__" target="_blank" rel="noopener noreferrer">Report a build discrepancy <span>↗</span></a>
        </div>
      </section>

      <div id="modules"></div>
      <div id="emptyState" class="empty-state hidden">No checklist step matches the current search and filter.</div>
      <footer>Generated automatically from <a href="__SOURCE_URL__" target="_blank" rel="noopener noreferrer">Open-BeatBox_Documentation</a>. Videos load from <code>youtube-nocookie.com</code> only when you select them.</footer>
    </main>
  </div>

  <script>
    const TUTORIAL = __DATA_JSON__;
    const STORAGE_KEY = "open-beatbox-interactive-checklist-v2";
    const THEME_KEY = "beatbox-theme";

    function escapeHtml(str) {
      return String(str).replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
    }
    function renderInline(str) {
      let out = escapeHtml(str);
      out = out.replace(/`([^`]+)`/g, "<code>$1</code>");
      out = out.replace(/\\*\\*([^*]+)\\*\\*/g, "<strong>$1</strong>");
      out = out.replace(/\\[([^\\]]+)\\]\\((https?:\\/\\/[^)]+)\\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
      return out;
    }

    function applyTheme(t) {
      document.documentElement.dataset.theme = t;
      const btn = document.getElementById("themeToggle");
      if (btn) btn.textContent = t === "dark" ? "☀️ Light" : "🌙 Dark";
    }
    const storedTheme = localStorage.getItem(THEME_KEY);
    applyTheme(storedTheme === "dark" || storedTheme === "light" ? storedTheme : (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"));
    document.getElementById("themeToggle").addEventListener("click", () => {
      const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      localStorage.setItem(THEME_KEY, next);
      applyTheme(next);
    });

    const sidebar = document.getElementById("sidebar");
    const mobileToggle = document.getElementById("mobileToggle");
    mobileToggle.addEventListener("click", () => {
      const collapsed = sidebar.classList.toggle("mobile-collapsed");
      mobileToggle.setAttribute("aria-expanded", String(!collapsed));
    });

    let completed = {};
    try { completed = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}") || {}; } catch { completed = {}; }
    const saveState = () => localStorage.setItem(STORAGE_KEY, JSON.stringify(completed));

    let currentFilter = "all";
    const modulesEl = document.getElementById("modules");
    const navEl = document.getElementById("nav");

    TUTORIAL.modules.forEach((mod) => {
      const card = document.createElement("section");
      card.className = "module-card";
      card.id = mod.slug;

      const partsRows = (mod.parts || []).map((p) =>
        `<tr><td><code>${escapeHtml(p[0])}</code></td><td>${escapeHtml(p[1])}</td><td>${escapeHtml(p[2])}</td><td>${escapeHtml(p[3])}</td></tr>`
      ).join("");
      const partsHtml = partsRows
        ? `<details class="parts"><summary>Parts and tools (${mod.parts.length} items)</summary><div class="table-scroll"><table><thead><tr><th>Item ID</th><th>Category</th><th>Description</th><th>Qty</th></tr></thead><tbody>${partsRows}</tbody></table></div></details>`
        : "";

      let stepIdx = 0;
      const phasesHtml = mod.phases.map((phase, pIdx) => {
        const rows = phase.steps.map((st) => {
          const sid = `${mod.slug}__${pIdx}__${stepIdx++}`;
          const checked = completed[sid] ? "checked" : "";
          const cls = `step-row${st.level === "caution" ? " caution" : ""}${checked ? " completed" : ""}`;
          const badge = st.level === "caution" ? '<span class="step-meta">Caution</span>' : "";
          return `<li class="${cls}" data-step-id="${sid}" data-level="${st.level}" data-search="${escapeHtml((mod.title + " " + phase.title + " " + st.text).toLowerCase())}"><input type="checkbox" id="${sid}" ${checked}><label for="${sid}">${renderInline(st.text)}${badge}</label></li>`;
        }).join("");
        const notes = (phase.notes || []).map((n) => `<p class="phase-note"><strong>Note:</strong> ${renderInline(n)}</p>`).join("");
        const cps = (phase.checkpoints || []).map((c) => `<p class="checkpoint">${renderInline(c)}</p>`).join("");
        return `<div class="phase"><div class="phase-header"><h3>${escapeHtml(phase.title)}</h3></div><ul class="step-list">${rows}</ul>${notes}${cps}</div>`;
      }).join("");

      card.innerHTML = `
        <div class="module-header">
          <div>
            <div class="module-title-row">
              <span class="module-id">${escapeHtml(mod.id)}</span>
              <h2>${escapeHtml(mod.title)}</h2>
              <span class="module-version">${escapeHtml(mod.version)}</span>
            </div>
            <div class="module-progress">
              <div class="progress-track"><span class="progress-fill" data-mod-bar="${mod.slug}"></span></div>
              <span data-mod-text="${mod.slug}">0 / 0</span>
            </div>
          </div>
          <div class="module-actions">
            <a class="ctrl-btn" href="${escapeHtml(mod.manualHref)}">Manual page</a>
            <button class="ctrl-btn" type="button" data-toggle-mod="${mod.slug}">Collapse</button>
          </div>
        </div>
        <div class="module-body" data-mod-body="${mod.slug}">
          <p class="module-summary">${escapeHtml(mod.summary)}</p>
          <div class="media-grid">
            <figure class="video-frame">
              <div class="video-shell">
                <button class="video-placeholder" type="button" data-video="${escapeHtml(mod.videoId)}" data-video-title="${escapeHtml(mod.videoTitle)}">▶ Load ${escapeHtml(mod.videoTitle)} video</button>
              </div>
              <figcaption class="media-caption"><span>720p assembly walkthrough</span><a href="https://youtu.be/${escapeHtml(mod.videoId)}" target="_blank" rel="noopener noreferrer">Watch on YouTube ↗</a></figcaption>
            </figure>
            <figure class="reference-image">
              <img src="${escapeHtml(mod.image)}" alt="${escapeHtml(mod.imageAlt)}" loading="lazy">
              <figcaption class="media-caption"><span>Reference photo</span><a href="${escapeHtml(mod.sourceUrl)}" target="_blank" rel="noopener noreferrer">Markdown source ↗</a></figcaption>
            </figure>
          </div>
          ${partsHtml}
          ${phasesHtml}
        </div>`;
      modulesEl.appendChild(card);

      const navLink = document.createElement("a");
      navLink.href = `#${mod.slug}`;
      navLink.innerHTML = `<span>${escapeHtml(mod.title)}</span><span class="nav-progress" data-nav-prog="${mod.slug}">0/0</span>`;
      navEl.appendChild(navLink);
    });

    function refreshStats() {
      const allSteps = Array.from(document.querySelectorAll(".step-row"));
      const done = allSteps.filter((el) => el.querySelector("input").checked).length;
      const total = allSteps.length;
      const cautionsLeft = allSteps.filter((el) => el.dataset.level === "caution" && !el.querySelector("input").checked).length;
      const pct = total ? Math.round((done / total) * 100) : 0;
      document.getElementById("doneCount").textContent = String(done);
      document.getElementById("totalCount").textContent = String(total);
      document.getElementById("cautionLeft").textContent = String(cautionsLeft);
      document.getElementById("moduleCount").textContent = String(TUTORIAL.modules.length);
      document.getElementById("progressText").textContent = `${pct}%`;
      document.getElementById("progressBar").style.width = `${pct}%`;

      TUTORIAL.modules.forEach((mod) => {
        const mSteps = Array.from(document.querySelectorAll(`#${mod.slug} .step-row`));
        const mDone = mSteps.filter((el) => el.querySelector("input").checked).length;
        const mTotal = mSteps.length;
        const mPct = mTotal ? Math.round((mDone / mTotal) * 100) : 0;
        const bar = document.querySelector(`[data-mod-bar="${mod.slug}"]`);
        const txt = document.querySelector(`[data-mod-text="${mod.slug}"]`);
        const navp = document.querySelector(`[data-nav-prog="${mod.slug}"]`);
        if (bar) bar.style.width = `${mPct}%`;
        if (txt) txt.textContent = `${mDone} / ${mTotal}`;
        if (navp) navp.textContent = `${mDone}/${mTotal}`;
      });
    }

    function applyFilter() {
      const q = document.getElementById("search").value.trim().toLowerCase();
      let anyVisible = false;
      TUTORIAL.modules.forEach((mod) => {
        const card = document.getElementById(mod.slug);
        let modVisible = 0;
        card.querySelectorAll(".step-row").forEach((row) => {
          const isChecked = row.querySelector("input").checked;
          const matchFilter = currentFilter === "all" || (currentFilter === "open" && !isChecked) || (currentFilter === "caution" && row.dataset.level === "caution");
          const matchQuery = !q || (row.dataset.search || "").includes(q);
          const show = matchFilter && matchQuery;
          row.classList.toggle("filtered-out", !show);
          if (show) modVisible++;
        });
        card.classList.toggle("filtered-out", modVisible === 0);
        if (modVisible > 0) anyVisible = true;
      });
      document.getElementById("emptyState").classList.toggle("hidden", anyVisible);
    }

    modulesEl.addEventListener("change", (ev) => {
      if (ev.target.matches('input[type="checkbox"]')) {
        const row = ev.target.closest(".step-row");
        completed[ev.target.id] = ev.target.checked;
        if (!ev.target.checked) delete completed[ev.target.id];
        row.classList.toggle("completed", ev.target.checked);
        saveState();
        refreshStats();
        applyFilter();
      }
    });

    modulesEl.addEventListener("click", (ev) => {
      const vbtn = ev.target.closest("[data-video]");
      if (vbtn) {
        const iframe = document.createElement("iframe");
        iframe.src = `https://www.youtube-nocookie.com/embed/${vbtn.dataset.video}?autoplay=1`;
        iframe.title = vbtn.dataset.videoTitle || "Assembly video";
        iframe.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";
        iframe.allowFullscreen = true;
        vbtn.replaceWith(iframe);
        return;
      }
      const tbtn = ev.target.closest("[data-toggle-mod]");
      if (tbtn) {
        const body = document.querySelector(`[data-mod-body="${tbtn.dataset.toggleMod}"]`);
        const collapsed = body.classList.toggle("collapsed");
        tbtn.textContent = collapsed ? "Expand" : "Collapse";
      }
    });

    document.getElementById("search").addEventListener("input", applyFilter);
    document.querySelectorAll(".segment button").forEach((btn) => {
      btn.addEventListener("click", () => {
        currentFilter = btn.dataset.filter;
        document.querySelectorAll(".segment button").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
        applyFilter();
      });
    });
    document.getElementById("expandAll").addEventListener("click", () => {
      document.querySelectorAll("[data-mod-body]").forEach((b) => b.classList.remove("collapsed"));
      document.querySelectorAll("[data-toggle-mod]").forEach((b) => (b.textContent = "Collapse"));
    });
    document.getElementById("collapseAll").addEventListener("click", () => {
      document.querySelectorAll("[data-mod-body]").forEach((b) => b.classList.add("collapsed"));
      document.querySelectorAll("[data-toggle-mod]").forEach((b) => (b.textContent = "Expand"));
    });
    document.getElementById("resume").addEventListener("click", () => {
      const next = document.querySelector('.step-row:not(.filtered-out) input:not(:checked)');
      if (next) {
        const body = next.closest("[data-mod-body]");
        if (body) body.classList.remove("collapsed");
        next.scrollIntoView({ behavior: "smooth", block: "center" });
        next.focus();
      }
    });
    document.getElementById("printPage").addEventListener("click", () => window.print());
    document.getElementById("exportProgress").addEventListener("click", () => {
      const blob = new Blob([JSON.stringify({ completed, exportedAt: new Date().toISOString() }, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "open-beatbox-assembly-progress.json";
      a.click();
    });
    document.getElementById("importFile").addEventListener("change", (ev) => {
      const file = ev.target.files && ev.target.files[0];
      if (!file) return;
      file.text().then((txt) => {
        const parsed = JSON.parse(txt);
        completed = parsed.completed || parsed || {};
        saveState();
        document.querySelectorAll('.step-row input[type="checkbox"]').forEach((inp) => {
          inp.checked = Boolean(completed[inp.id]);
          inp.closest(".step-row").classList.toggle("completed", inp.checked);
        });
        refreshStats();
        applyFilter();
      }).catch(() => alert("Could not read JSON progress file."));
    });
    document.getElementById("resetAll").addEventListener("click", () => {
      if (!confirm("Reset all saved assembly checklist progress?")) return;
      completed = {};
      saveState();
      document.querySelectorAll('.step-row input[type="checkbox"]').forEach((inp) => {
        inp.checked = false;
        inp.closest(".step-row").classList.remove("completed");
      });
      refreshStats();
      applyFilter();
    });

    refreshStats();
    applyFilter();
  </script>
</body>
</html>
"""


def render_html() -> str:
    data = build_data()
    data_json = json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return (
        HTML_TEMPLATE.replace("__DATA_JSON__", data_json)
        .replace("__SOURCE_URL__", html.escape(data["generatedFrom"], quote=True))
        .replace("__ISSUES_URL__", html.escape(data["issuesUrl"], quote=True))
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path, help="Write generated HTML to this path")
    group.add_argument("--check", type=Path, help="Verify that the target file matches generated output")
    args = parser.parse_args()

    rendered = render_html()
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8", newline="\n")
        print(f"Wrote {args.out} ({len(rendered):,} bytes)")
        return 0

    if not args.check.exists():
        print(f"MISSING: {args.check}", file=sys.stderr)
        return 1
    existing = args.check.read_text(encoding="utf-8")
    if existing != rendered:
        print(f"OUT OF DATE: {args.check} differs from generated output", file=sys.stderr)
        return 1
    print(f"OK: {args.check} is up to date")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
