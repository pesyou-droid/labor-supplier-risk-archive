#!/usr/bin/env python3
"""Export suppliers as followthemoney Company entities (JSON).

Uses the followthemoney library when installed; otherwise falls back to
plain JSON with the same structure. Stdlib-only in fallback mode.

Usage:
  python3 scripts/ftm_export.py [output.json] [--data-dir DIR] [--csv PATH]
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import csv_path, load


def entity(row):
    props = {"name": [row["供应商名称"]], "jurisdiction": ["de"]}
    if row.get("商业登记号"):
        props["registrationNumber"] = [row["商业登记号"]]
    if row.get("住所"):
        props["address"] = [row["住所"]]
    if row.get("法律形式"):
        props["legalForm"] = [row["法律形式"]]
    return {"id": row.get("供应商编号") or row["供应商名称"],
            "schema": "Company", "properties": props}


def export(rows):
    """Return (entities, mode). mode is 'followthemoney' or 'plain-json'."""
    try:
        from followthemoney import model
    except ImportError:
        return [entity(r) for r in rows], "plain-json（未装 followthemoney）"
    out = []
    for r in rows:
        e = model.make_entity("Company")
        e.id = entity(r)["id"]
        for k, v in entity(r)["properties"].items():
            e.add(k, v)
        out.append(e.to_dict())
    return out, "followthemoney"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", nargs="?", help="optional output .json file")
    p.add_argument("--data-dir", help="directory holding suppliers.csv")
    p.add_argument("--csv", help="explicit suppliers.csv path")
    args = p.parse_args(argv)
    rows = load(args.csv or csv_path(args.data_dir))
    out, mode = export(rows)
    text = json.dumps(out, ensure_ascii=False, indent=2)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        print(f"已导出 {len(out)} 家（{mode}）到 {args.output}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
