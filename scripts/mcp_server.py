"""Local stdio MCP server for labor-supplier-risk-archive.

Requires the official Python MCP SDK (see requirements-mcp.txt).
Tools read the local suppliers.csv only; nothing is uploaded.
Set SUPPLIER_RISK_DATA_DIR to point at the directory holding your real
suppliers.csv if it lives outside this repository.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_due import check_due_items
from common import load, top_level
from supplier_report import report

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("labor-supplier-risk-archive")


@mcp.tool()
def check_due() -> list[str]:
    """List expired / expiring-within-30-days supplier certificates and
    overdue formal reviews from the local ledger. Empty list = all clear."""
    return check_due_items(load())


@mcp.tool()
def supplier_report(name_keyword: str) -> str:
    """Markdown archive report for suppliers whose name contains the keyword,
    including six-piece formal-review status and risk hints (hints only,
    not a legal verdict)."""
    rows = [r for r in load() if name_keyword in (r.get("供应商名称") or "")]
    if not rows:
        return f"未找到名称含「{name_keyword}」的供应商"
    return "\n".join(report(r) for r in rows)


@mcp.tool()
def list_suppliers() -> list[dict]:
    """List suppliers in the local ledger with contract status, formal-review
    result and current risk-hint level (绿/黄/橙/红)."""
    return [{"id": r.get("供应商编号"), "name": r.get("供应商名称"),
             "contract_status": r.get("合同状态"),
             "formal_review": r.get("形式审查结果"),
             "risk_hint": top_level(r)} for r in load()]


if __name__ == "__main__":
    mcp.run(transport="stdio")
