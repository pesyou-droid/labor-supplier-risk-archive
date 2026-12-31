#!/usr/bin/env python3
"""Expiry check: list expired / expiring-within-30-days certificates and
overdue formal reviews. Prints a single OK line when nothing is due.

Usage:
  python3 scripts/check_due.py [--data-dir DIR] [--csv PATH]
Data dir defaults to $SUPPLIER_RISK_DATA_DIR or the repository root.
"""
import argparse
import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CERT_LABELS, csv_path, load, parse_date


def check_due_items(rows, today=None):
    """Return list of human-readable due/expired items (empty = all clear)."""
    today = today or datetime.date.today()
    items = []
    for row in rows:
        name = row.get("供应商名称", "?")
        for field, label in CERT_LABELS.items():
            d = parse_date(row.get(field))
            if not d:
                continue
            delta = (d - today).days
            if delta < 0:
                items.append(f"🔴 已过期 {-delta} 天：{name} — {label}（到期 {d}）")
            elif delta <= 30:
                items.append(f"🟡 {delta} 天内到期：{name} — {label}（到期 {d}）")
    return sorted(items)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", help="directory holding suppliers.csv")
    p.add_argument("--csv", help="explicit suppliers.csv path")
    args = p.parse_args(argv)
    rows = load(args.csv or csv_path(args.data_dir))
    today = datetime.date.today()
    items = check_due_items(rows, today)
    if not items:
        print(f"✅ {today} 到期检查：无已过期或30天内到期事项。")
    else:
        print(f"到期检查 {today}，共 {len(items)} 项：")
        print("\n".join(items))
    return 0


if __name__ == "__main__":
    sys.exit(main())
