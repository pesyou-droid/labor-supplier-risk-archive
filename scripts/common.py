"""Shared columns, loading and risk hints for labor-supplier-risk-archive.

Stdlib only. Data location resolution order:
1. explicit path argument to load()
2. SUPPLIER_RISK_DATA_DIR environment variable (directory holding suppliers.csv)
3. repository root (parent of this scripts/ directory)
"""
import csv
import datetime
import os

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def data_dir(explicit=None):
    if explicit:
        return os.path.abspath(explicit)
    env = os.environ.get("SUPPLIER_RISK_DATA_DIR")
    if env:
        return os.path.abspath(env)
    return REPO_ROOT


def csv_path(explicit_dir=None):
    return os.path.join(data_dir(explicit_dir), "suppliers.csv")


COLUMNS = [
    "供应商编号", "供应商名称", "法律形式", "商业登记号", "登记法院", "登记状态",
    "住所", "经营范围含派遣或外包",
    "①营业登记状态", "②AÜG许可状态", "AÜG发证机关", "AÜG到期日",
    "③社保无欠费状态", "社保证明出具日", "社保证明到期日",
    "④税务无欠费状态", "税务证明到期日",
    "⑤最低工资承诺状态", "⑥合同条款状态",
    "合同状态", "服务网点", "派遣人数约", "派驻人员中社保缴纳人数约",
    "形式审查结果", "风险等级", "最近审查日", "下次审查日",
    "最近抽查日", "抽查结果", "证据文件路径", "负责人",
    "Geschäftsführer姓名（最小化，非必要不填）", "备注",
]

DATE_FIELDS = ["AÜG到期日", "社保证明到期日", "税务证明到期日", "下次审查日"]
CERT_LABELS = {"AÜG到期日": "AÜG派遣许可", "社保证明到期日": "社保无欠费证明",
               "税务证明到期日": "税务无欠费证明", "下次审查日": "形式审查"}

SIX_PIECE = ["①营业登记状态", "②AÜG许可状态", "③社保无欠费状态",
             "④税务无欠费状态", "⑤最低工资承诺状态", "⑥合同条款状态"]


def load(path=None):
    """Load supplier rows from CSV. Defaults to <data_dir>/suppliers.csv."""
    path = path or csv_path()
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def parse_date(s):
    s = (s or "").strip()
    if not s:
        return None
    try:
        return datetime.date.fromisoformat(s)
    except ValueError:
        return None


def risk_hints(row, today=None):
    """Return list of (level, reason), worst first. Levels: 绿/黄/橙/红
    (green/yellow/orange/red). Hints only — the decision stays with the
    responsible compliance owner. See references/rubric.md."""
    today = today or datetime.date.today()
    hints = []
    name = row.get("供应商名称", "")
    if "虚构" in name:
        hints.append(("绿", "虚构样本，仅演示格式"))
    aug = (row.get("②AÜG许可状态") or "").strip()
    if aug in ("无许可", "缺失"):
        hints.append(("橙", "无AÜG许可：不得以派遣形式用工，改外包结构或停用"))
    for field, label in CERT_LABELS.items():
        d = parse_date(row.get(field))
        if d and d < today:
            lvl = "橙" if field == "AÜG到期日" else "黄"
            hints.append((lvl, f"{label}已过期（{d}），书面提醒10个工作日内补齐"))
        elif d and (d - today).days <= 30:
            hints.append(("黄", f"{label}30天内到期（{d}），提前向供应商索取新件"))
    if (row.get("登记状态") or "").strip() in ("注销", "解散", "异常"):
        hints.append(("红", f"商业登记状态异常：{row.get('登记状态')}，法务介入评估"))
    try:
        dispatched = float(row.get("派遣人数约") or 0)
        insured = float(row.get("派驻人员中社保缴纳人数约") or 0)
        if dispatched >= 10 and insured:
            ratio = insured / dispatched
            if ratio < 0.5:
                hints.append(("橙", f"派驻人员社保缴纳比例约{ratio:.0%}，明显不符，加倍抽查"))
            elif ratio < 0.8:
                hints.append(("黄", f"派驻人员社保缴纳比例约{ratio:.0%}，抽查时重点核对"))
    except ValueError:
        pass
    spot = (row.get("抽查结果") or "").strip()
    if spot in ("造假", "拒绝提供", "系统性未缴社保"):
        hints.append(("红", f"抽查结果：{spot}，启动解约条款评估"))
    elif spot in ("查无社保", "低于最低工资"):
        hints.append(("橙", f"抽查结果：{spot}，书面说明+整改计划，暂停新增派工"))
    if not hints:
        hints.append(("绿", "无触发项，按节奏季度抽查"))
    order = {"红": 0, "橙": 1, "黄": 2, "绿": 3}
    return sorted(hints, key=lambda h: order[h[0]])


def top_level(row, today=None):
    return risk_hints(row, today)[0][0]
