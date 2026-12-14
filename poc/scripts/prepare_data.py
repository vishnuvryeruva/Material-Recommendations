#!/usr/bin/env python3
"""Rebuild poc/data from the root Excel datasets."""

from __future__ import annotations

import csv
import json
import random
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[2]
POC_DATA = Path(__file__).resolve().parents[1] / "data"
MASTER = ROOT / "3. SAP Material Master.xlsx"
ITEM_TEXT = ROOT / "1. item-text.xlsx"

random.seed(42)


def norm(s: str) -> str:
    return re.sub(r"[^A-Z0-9]+", " ", s.upper()).strip()


def main() -> int:
    if not MASTER.exists():
        print(f"Missing {MASTER}", file=sys.stderr)
        return 1

    POC_DATA.mkdir(parents=True, exist_ok=True)

    wb = load_workbook(MASTER, read_only=True, data_only=True)
    ws = wb["MASTER DATA"]
    it = ws.iter_rows(values_only=True)
    header = next(it)
    idx = {h: i for i, h in enumerate(header)}

    by_group: dict[str, list[dict]] = defaultdict(list)
    for row in it:
        mg = str(row[idx["Material Group"]] or "").strip()
        desc = str(row[idx["Material Description"]] or "").strip()
        if not mg or not desc:
            continue
        by_group[mg].append(
            {
                "material": str(row[idx["Material"]]),
                "material_type": str(row[idx["Material type"]] or "").strip(),
                "material_group": mg,
                "description": desc,
                "uom": str(row[idx["Base Unit of Measure"]] or "").strip(),
                "ext_material_group": str(row[idx["Ext. Material Group"]] or "").strip(),
            }
        )
    wb.close()

    group_names: dict[str, str] = {}
    wb = load_workbook(MASTER, read_only=True, data_only=True)
    for r in list(wb["MATERIAL GROUP"].iter_rows(values_only=True))[1:]:
        if r[1]:
            group_names[str(r[1]).strip()] = str(r[2] or r[1]).strip()
    wb.close()

    if ITEM_TEXT.exists():
        wb = load_workbook(ITEM_TEXT, read_only=True, data_only=True)
        for r in list(wb["Sheet1"].iter_rows(values_only=True))[1:]:
            if r[1]:
                group_names[str(r[1]).strip()] = str(r[2] or r[1]).strip()
        wb.close()

    db_path = POC_DATA / "materials.db"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE materials (
          material TEXT PRIMARY KEY,
          material_type TEXT,
          material_group TEXT,
          group_name TEXT,
          description TEXT,
          uom TEXT,
          ext_material_group TEXT,
          desc_norm TEXT
        )
        """
    )
    c.execute("CREATE INDEX idx_group ON materials(material_group)")
    c.execute("CREATE INDEX idx_desc ON materials(desc_norm)")

    batch = []
    for g, items in by_group.items():
        gn = group_names.get(g, g)
        for rec in items:
            batch.append(
                (
                    rec["material"],
                    rec["material_type"],
                    rec["material_group"],
                    gn,
                    rec["description"],
                    rec["uom"],
                    rec["ext_material_group"],
                    norm(rec["description"]),
                )
            )
            if len(batch) >= 5000:
                c.executemany("INSERT OR REPLACE INTO materials VALUES (?,?,?,?,?,?,?,?)", batch)
                batch = []
    if batch:
        c.executemany("INSERT OR REPLACE INTO materials VALUES (?,?,?,?,?,?,?,?)", batch)
    conn.commit()
    count = c.execute("SELECT COUNT(*) FROM materials").fetchone()[0]
    conn.close()

    context = []
    top = sorted(by_group, key=lambda g: -len(by_group[g]))
    for i, g in enumerate(top):
        take = min(4 if i < 150 else 1, len(by_group[g]))
        for rec in random.sample(by_group[g], take):
            context.append(
                {
                    "description": rec["description"][:200],
                    "material_type": rec["material_type"],
                    "uom": rec["uom"],
                    "material_group": rec["material_group"],
                }
            )
    if len(context) > 900:
        context = random.sample(context, 900)

    with (POC_DATA / "rpt_context.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["description", "material_type", "uom", "material_group"])
        w.writeheader()
        w.writerows(context)

    groups_meta = []
    for g, items in sorted(by_group.items(), key=lambda x: -len(x[1])):
        groups_meta.append(
            {
                "material_group": g,
                "group_name": group_names.get(g, g),
                "count": len(items),
                "sample_descriptions": [i["description"] for i in items[:5]],
            }
        )
    (POC_DATA / "groups.json").write_text(json.dumps(groups_meta, indent=2), encoding="utf-8")

    sample_q: list[str] = []
    if ITEM_TEXT.exists():
        wb = load_workbook(ITEM_TEXT, read_only=True, data_only=True)
        texts = []
        for r in wb["Total"].iter_rows(values_only=True):
            if r and r[0] and len(str(r[0]).strip()) > 10:
                texts.append(str(r[0]).strip())
        wb.close()
        sample_q = random.sample(texts, min(30, len(texts))) if texts else []
    (POC_DATA / "sample_queries.json").write_text(json.dumps(sample_q, indent=2), encoding="utf-8")

    print(f"materials.db rows={count}")
    print(f"rpt_context.csv rows={len(context)}")
    print(f"groups.json groups={len(groups_meta)}")
    print(f"sample_queries={len(sample_q)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
