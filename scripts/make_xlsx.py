#!/usr/bin/env python3
"""Generate suppliers.xlsx from suppliers.csv (styled header, filters,
dropdowns, frozen panes). Requires openpyxl (optional dependency);
exits with a clear message when it is not installed.

Usage:
  python3 scripts/make_xlsx.py [--data-dir DIR] [--csv PATH] [--out PATH]
"""
import argparse
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import COLUMNS, csv_path, data_dir

DROPDOWNS = {
    "风险等级": "绿,黄,橙,红",
    "合同状态": "已签约,签约中,已到期,已解约,未签约",
    "形式审查结果": "通过,有条件通过,不通过,未审查",
    "①营业登记状态": "已核实,待核实,异常",
    "②AÜG许可状态": "有效,无许可,不适用（纯外包）,待核实",
    "③社保无欠费状态": "已交,待交,已过期,不适用",
    "④税务无欠费状态": "已交,待交,已过期,不适用",
    "⑤最低工资承诺状态": "已签,待签",
    "⑥合同条款状态": "齐全,待补签审计权,待核实",
    "登记状态": "aktuell,注销,解散,异常,待核实",
    "抽查结果": "通过,文件迟交,查无社保,低于最低工资,造假,拒绝提供,系统性未缴社保,未抽查",
}


def make_xlsx(rows, out_path):
    """Write rows (list of dicts) to out_path. Raises ImportError without openpyxl."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    wb = Workbook()
    ws = wb.active
    ws.title = "供应商台账"
    ws.append(COLUMNS)
    fill = PatternFill("solid", fgColor="1F4E79")
    for c in ws[1]:
        c.font = Font(color="FFFFFF", bold=True)
        c.fill = fill
        c.alignment = Alignment(horizontal="center", wrap_text=True)
    for r in rows:
        ws.append([r.get(col, "") for col in COLUMNS])
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(COLUMNS))}{max(len(rows) + 1, 2)}"
    for i, col in enumerate(COLUMNS, 1):
        ws.column_dimensions[get_column_letter(i)].width = min(max(len(col) * 2 + 4, 14), 34)
        if col in DROPDOWNS:
            dv = DataValidation(type="list", formula1=f'"{DROPDOWNS[col]}"',
                                allow_blank=True, showDropDown=False)
            ws.add_data_validation(dv)
            dv.add(f"{get_column_letter(i)}2:{get_column_letter(i)}200")
    wb.save(out_path)
    return out_path


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", help="directory holding suppliers.csv")
    p.add_argument("--csv", help="explicit suppliers.csv path")
    p.add_argument("--out", help="output .xlsx path (default <data-dir>/suppliers.xlsx)")
    args = p.parse_args(argv)
    src = args.csv or csv_path(args.data_dir)
    with open(src, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    out = args.out or os.path.join(data_dir(args.data_dir), "suppliers.xlsx")
    try:
        make_xlsx(rows, out)
    except ImportError:
        print("openpyxl 未安装，无法生成 xlsx。安装：pip install openpyxl"
              "（或见 requirements-optional.txt）。CSV 台账本身不受影响。",
              file=sys.stderr)
        return 2
    print(f"已生成 {out}（{len(rows)} 行数据）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
