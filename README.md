# Labor Supplier Risk Archive｜劳务供应商风险档案系统

[![tests](https://github.com/pesyou-droid/labor-supplier-risk-archive/actions/workflows/tests.yml/badge.svg)](https://github.com/pesyou-droid/labor-supplier-risk-archive/actions/workflows/tests.yml)

[English](#english) · [中文](#中文)

## English

Independent, open-source, local-first risk archive for German labor /
staffing suppliers (Arbeitnehmerüberlassung under the AÜG), built for
compliance professionals, LLM agents, personal assistants and agent
harnesses. Not affiliated with the Bundesagentur für Arbeit or any employer.
No proprietary model, account or API key required; core CLI is Python
3.10+ standard library only.

## What it does

One CSV ledger (33 columns) per supplier portfolio: legal identity,
commercial-register data, AÜG permit status and expiry, the formal-review
"six-piece set" (business registration, AÜG permit, social-security
clearance, tax clearance, minimum-wage commitment, contract clauses),
contract status, sites, dispatched vs. social-insured headcount, review
and spot-check dates/results, evidence path, owner. On top of the ledger:

- **Expiry check** — expired / expiring-within-30-days certificates and
  overdue formal reviews; one OK line when nothing is due.
- **Per-supplier Markdown report** — six-piece status, risk hints,
  next actions.
- **Traffic-light scoring** — green/yellow/orange/red rubric
  (`skills/labor-supplier-risk-archive/references/rubric.md`). Hints only;
  the compliance owner decides.
- **Exports** — styled XLSX workbook with dropdowns (optional `openpyxl`)
  and followthemoney Company JSON (optional `followthemoney`, plain-JSON
  fallback).

The shipped `suppliers.csv` contains **one fictional sample row only**.
Keep your real ledger outside the repo (`--data-dir` /
`SUPPLIER_RISK_DATA_DIR`) or in a git-ignored file; never commit real
supplier data or evidence to a public repository.

## 1. Agent skill / plugin (preferred)

A portable Agent Plugins manifest is at `plugin.json`; the Agent Skill is
at `skills/labor-supplier-risk-archive/SKILL.md`. Install/import that
directory with your agent's skill or plugin mechanism. The skill uses MCP
first when configured, then the CLI scripts, otherwise the CSV directly.
It is not bound to any specific assistant, LLM or harness, and it is not a
hosting service.

## 2. CLI — Python 3.10+, no third-party packages

```sh
python3 scripts/check_due.py [--data-dir DIR] [--csv PATH]
python3 scripts/supplier_report.py <name keyword> [output.md]
python3 scripts/make_xlsx.py            # optional: pip install openpyxl
python3 scripts/ftm_export.py [out.json] # optional followthemoney, else plain JSON
```

Data directory resolution: `--csv` > `--data-dir` >
`$SUPPLIER_RISK_DATA_DIR` > repository root. Core logic is importable
(`scripts/common.py`: `load`, `risk_hints`, `top_level`;
`scripts/check_due.py`: `check_due_items`;
`scripts/supplier_report.py`: `report`).

## 3. Model Context Protocol (MCP) — local stdio

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements-mcp.txt
SUPPLIER_RISK_DATA_DIR=/path/to/your/data .venv/bin/python scripts/mcp_server.py
```

For clients using the common `mcpServers` structure:

```json
{
  "mcpServers": {
    "labor-supplier-risk-archive": {
      "command": "/absolute/path/to/labor-supplier-risk-archive/.venv/bin/python",
      "args": ["/absolute/path/to/labor-supplier-risk-archive/scripts/mcp_server.py"],
      "env": {"SUPPLIER_RISK_DATA_DIR": "/path/to/your/data"}
    }
  }
}
```

Tools: `check_due()`, `supplier_report(name_keyword)`, `list_suppliers()`.
No hosted MCP endpoint is provided; supplier data never leaves your machine.

## Workflow and rubric summary

Intake (official BA permit-holder list + commercial register, one company
at a time) → collect the six-piece set into `evidence/<supplier-id>/` →
score green/yellow/orange/red → weekly expiry checks, yearly formal
review, quarterly spot checks (random 5–10 on-site workers). Yellow =
remind and cure within 10 business days; orange = remediation plan +
pause new deployments; red = legal involvement (falsification, refusal,
systematic non-payment, register deletion). Remediate first, sanction
last. Full rubric: `skills/labor-supplier-risk-archive/references/rubric.md`.

## Privacy and red lines

- Supplier data stays local. Never commit real supplier CSVs, evidence
  scans or XLSX outputs to a public repo (see `.gitignore`); personal
  data minimization — fill Geschäftsführer names only when necessary,
  redact unrelated persons in spot-check material.
- Handelsregister: official limit 60 searches/retrievals per hour;
  single-company queries only, no bulk scraping, no parallel register.
- OpenSanctions data is CC BY-NC 4.0 (non-commercial only); screening
  inside a for-profit business requires a commercial licence.

## Legal disclaimer

Screening/archive aid only — **not legal advice** and not a licence
verdict. Check AÜG permit status against the official Bundesagentur für
Arbeit permit-holder list: https://www.spitzenverbaende.arbeitsagentur.de/
(updated daily). A match is not a licence confirmation; absence is not
proof of illegality; binding status comes only from the competent
Agentur für Arbeit. For automated register screening see the companion
project **pesyou-droid/aueg-register-screen** (this repo deliberately
does not duplicate it). Verify legal citations against official sources
(gesetze-im-internet.de, EUR-Lex) before formal use.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

Tests run on fictional data only. No real supplier data, credentials or
internal work material is included in this repository.

## License

MIT — see `LICENSE`. The licence covers this project's original code and
documentation, not third-party register or authority content.

Version 0.1.0; use at your own discretion. Contributions welcome via
issues and pull requests.

---

## 中文

**劳务供应商风险档案系统**是面向合规从业者、LLM 智能体、个人助理及
Agent Harness 的独立、开源、本地优先工具，管理德国劳务派遣/外包供应商
（AÜG 框架）的风险档案。与德国联邦就业局（Bundesagentur für Arbeit）
及任何雇主均无隶属关系。不需要特定模型、账号或密钥；核心 CLI 仅用
Python 3.10+ 标准库。

### 功能

一份 CSV 台账（33 列）管全部供应商：法人身份、商业登记、AÜG 许可状态
与到期日、形式审查六件套（①营业登记 ②AÜG 许可 ③社保无欠费证明
④税务无欠费证明 ⑤最低工资承诺 ⑥合同条款）、合同状态、服务网点、
派遣与社保缴纳人数、审查/抽查日期与结果、证据路径、负责人。台账之上：

- **到期检查**：已过期/30 天内到期证件与超期未审，无事项只输出一行。
- **单家档案**：Markdown 报告，含六件套状态、风险提示、下一步动作。
- **四级评分**：绿/黄/橙/红（规则见
  `skills/labor-supplier-risk-archive/references/rubric.md`），脚本只作
  提示，结论由合规负责人定。
- **导出**：带下拉的 XLSX 台账（可选 openpyxl）、followthemoney
  Company JSON（可选 followthemoney，无则纯 JSON 同结构）。

仓库自带的 `suppliers.csv` **只有一家虚构样本**。真实台账请放在仓库外
（`--data-dir` / `SUPPLIER_RISK_DATA_DIR`）或 git 忽略的文件里，绝不把
真实供应商数据和证据提交到公开仓库。

### 1. Agent Skill / 插件（优先）

`plugin.json` 为可移植 Agent Plugins 清单，技能在
`skills/labor-supplier-risk-archive/SKILL.md`，用你的智能体技能/插件
机制导入。技能优先走 MCP，其次 CLI 脚本，最后直接读 CSV。不绑定任何
特定助理、LLM 或 harness，不提供托管服务。

### 2. CLI 命令行 — Python 3.10+，无第三方依赖

```sh
python3 scripts/check_due.py [--data-dir DIR] [--csv PATH]
python3 scripts/supplier_report.py <名称关键词> [输出.md]
python3 scripts/make_xlsx.py             # 可选：pip install openpyxl
python3 scripts/ftm_export.py [out.json] # 可选 followthemoney，无则纯 JSON
```

数据目录解析：`--csv` > `--data-dir` > `$SUPPLIER_RISK_DATA_DIR` >
仓库根目录。核心逻辑可直接 import（`scripts/common.py` 的 `load` /
`risk_hints` / `top_level` 等）。

### 3. MCP — 本地 stdio

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements-mcp.txt
SUPPLIER_RISK_DATA_DIR=/你的数据目录 .venv/bin/python scripts/mcp_server.py
```

工具：`check_due()`、`supplier_report(name_keyword)`、
`list_suppliers()`。无托管 MCP 地址，供应商数据不出本机。客户端配置
示例见英文部分。

### 流程与评分摘要

录入（官方许可名录初查 + 商业登记逐家单查）→ 六件套收齐存
`evidence/<供应商编号>/` → 绿/黄/橙/红评分 → 每周到期检查、每年形式
审查、每季度抽查（现场随机 5–10 人）。黄=提醒 10 个工作日内补齐；
橙=整改计划+暂停新增派工；红=法务介入（造假、拒绝配合、系统性未缴
社保、登记注销）。先整改后处罚。完整规则见
`skills/labor-supplier-risk-archive/references/rubric.md`。

### 隐私与红线

- 供应商数据只存本地；真实 CSV、证据扫描件、XLSX 输出绝不提交公开
  仓库（见 `.gitignore`）；个人数据最小化，Geschäftsführer 姓名非
  必要不填，抽查材料无关人员打码。
- 商业登记（Handelsregister）官方上限 60 次/小时，逐家单查，禁止
  批量抓取建册。
- OpenSanctions 数据为 CC BY-NC 4.0，仅限非商用；企业内部筛查须另
  购商业授权，不得用研究数据替代。

### 法律声明

本工具只是筛查/档案辅助，**不构成法律意见**，也不是许可裁判。AÜG
许可状态请到 Bundesagentur für Arbeit 官方许可持有人名单核查：
https://www.spitzenverbaende.arbeitsagentur.de/ （每日更新）。名单
匹配不等于许可确认，查不到不等于违法，有约束力的确认只能由主管
Agentur für Arbeit 给。名录自动筛查见配套项目
**pesyou-droid/aueg-register-screen**，本仓库不重复造该轮子。正式引用
法律请回官方来源核对（gesetze-im-internet.de、EUR-Lex）。

### 测试与许可

```sh
python3 -m unittest discover -s tests -v
```

测试只用虚构数据；仓库不含真实供应商资料、账号密码或内部工作材料。
MIT 许可证见 `LICENSE`，仅涵盖本项目原创代码与文档，不代表第三方
名录/机关内容的再许可。

当前版本 0.1.0。欢迎通过 Issues 和 Pull Requests 贡献。

## Glama

Listed on [Glama MCP servers](https://glama.ai/mcp/servers/pesyou-droid/labor-supplier-risk-archive) — browse its tools, check its quality score, and test it online with the [MCP Inspector](https://glama.ai/mcp/inspector).

## Paid toolkit

Need the applied layer? The [German Labour & Privacy Toolkit: AÜG + GDPR](https://www.agensi.io/skills/german-labour-privacy-toolkit-a-g-gdpr) on Agensi adds the full AÜG supplier audit playbook (formal review + anti-rehearsal sampling), GDPR enforcement patterns, and templates.
