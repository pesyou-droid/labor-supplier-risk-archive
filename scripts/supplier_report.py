#!/usr/bin/env python3
"""Per-supplier Markdown archive report.

Usage:
  python3 scripts/supplier_report.py <name keyword> [output.md]
                                     [--data-dir DIR] [--csv PATH]
"""
import argparse
import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import SIX_PIECE, csv_path, load, risk_hints, top_level


def report(row, today=None):
    """Render one supplier row as a Markdown archive report."""
    today = today or datetime.date.today()
    name = row.get("供应商名称", "?")
    lines = [f"# 供应商档案：{name}", "",
             f"生成日：{today}｜风险提示等级：**{top_level(row, today)}**"
             "（脚本提示，结论由合规负责人定）", ""]
    if "虚构" in name:
        lines += ["> ⚠️ 虚构样本，仅演示格式，不得当真实供应商。", ""]
    lines += ["## 基本信息", ""]
    for k in ["供应商编号", "法律形式", "商业登记号", "登记法院", "登记状态",
              "住所", "经营范围含派遣或外包", "合同状态", "服务网点",
              "派遣人数约", "派驻人员中社保缴纳人数约", "负责人"]:
        lines.append(f"- {k}：{row.get(k) or '（未填）'}")
    lines += ["", "## 形式审查六件套", ""]
    for k in SIX_PIECE:
        lines.append(f"- {k}：{row.get(k) or '（未填）'}")
    lines += [f"- AÜG发证机关：{row.get('AÜG发证机关') or '（未填）'}，到期：{row.get('AÜG到期日') or '（未填）'}",
              f"- 社保证明出具：{row.get('社保证明出具日') or '（未填）'}，到期：{row.get('社保证明到期日') or '（未填）'}",
              f"- 税务证明到期：{row.get('税务证明到期日') or '（未填）'}",
              f"- 形式审查结果：{row.get('形式审查结果') or '（未填）'}"
              f"（最近审查 {row.get('最近审查日') or '—'}，下次 {row.get('下次审查日') or '—'}）",
              f"- 最近抽查：{row.get('最近抽查日') or '—'}，结果：{row.get('抽查结果') or '（未填）'}",
              "", "## 风险提示", ""]
    hints = risk_hints(row, today)
    for lvl, reason in hints:
        lines.append(f"- [{lvl}] {reason}")
    lines += ["", "## 证据清单", "",
              f"- 证据文件路径：{row.get('证据文件路径') or '（未填，文件放 evidence/<供应商编号>/）'}",
              "", "## 下一步动作", ""]
    if hints[0][0] == "绿":
        lines.append("- 按节奏：每季度现场抽查 5–10 人（从现场在岗名单随机抽），形式审查每年一次。")
    else:
        for lvl, reason in hints:
            if lvl != "绿":
                lines.append(f"- [{lvl}] {reason}。处置节奏与采购共同决定，避免单点断供。")
    if row.get("备注"):
        lines += ["", f"备注：{row['备注']}"]
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("keyword", help="substring of the supplier name")
    p.add_argument("output", nargs="?", help="optional output .md file")
    p.add_argument("--data-dir", help="directory holding suppliers.csv")
    p.add_argument("--csv", help="explicit suppliers.csv path")
    args = p.parse_args(argv)
    rows = [r for r in load(args.csv or csv_path(args.data_dir))
            if args.keyword in (r.get("供应商名称") or "")]
    if not rows:
        sys.exit(f"未找到名称含「{args.keyword}」的供应商")
    text = "\n".join(report(r) for r in rows)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"已写 {args.output}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
