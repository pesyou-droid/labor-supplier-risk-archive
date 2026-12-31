---
name: labor-supplier-risk-archive
description: Maintain a local risk archive for German labor/staffing suppliers (Arbeitnehmerüberlassung / AÜG): intake checks, formal-review six-piece set, green/yellow/orange/red scoring, certificate expiry checks and per-supplier reports. Use when onboarding or auditing a staffing supplier, checking which supplier certificates expire soon, or generating a supplier compliance file. Local data only; screening aid, not legal advice.
---

# Labor Supplier Risk Archive｜劳务供应商风险档案

Portable skill for any LLM agent / harness. Prefer the MCP tools when
configured (`check_due`, `supplier_report`, `list_suppliers`), otherwise
run the CLI scripts in `scripts/`, otherwise work from `suppliers.csv`
directly and say so. Supplier data stays local — never upload a real
supplier ledger to third-party services, and never commit real supplier
CSVs or evidence files to a public repository.

## Workflow

1. **Intake （录入）** — before signing or deploying workers:
   - Screen the official BA permit-holder list
     (https://www.spitzenverbaende.arbeitsagentur.de/ , updated daily) by
     full legal name; the companion project
     `pesyou-droid/aueg-register-screen` automates this. A match is not a
     licence confirmation; absence is not proof of illegality. Unresolved
     status → hold contract execution and deployment until verified with
     the competent Agentur für Arbeit.
   - Check the commercial register (Handelsregister) one company at a
     time; record registration number, court, status, seat.
2. **Formal review six-piece set （形式审查六件套）** — collect and file
   under `evidence/<supplier-id>/`: ① business registration, ② AÜG permit
   (Erlaubnisbescheid + expiry), ③ social-security clearance
   (Krankenkasse, issued within 3 months), ④ tax clearance, ⑤ minimum-wage
   / working-time commitment (MiLoG/ArbZG/AEntG), ⑥ contract clauses
   (audit rights, document duties, joint-liability indemnity, fraud
   termination, subcontracting control, § 12 AÜG permit declaration +
   immediate notice if the permit lapses).
3. **Scoring （评分）** — apply `references/rubric.md`: green/yellow/orange/
   red. Script hints only; the compliance owner decides, orange/red is
   escalated. Remediate first, sanction last; red lines are falsification
   and refusal to cooperate.
4. **Due checks （到期检查）** — run `check_due` weekly: expired or
   expiring-within-30-days certificates and overdue formal reviews.
   Formal review at signing + yearly; spot checks quarterly (random
   5–10 on-site workers per supplier); new suppliers reviewed at signing
   with an extra spot check in month one.

## Commands

```sh
python3 scripts/check_due.py [--data-dir DIR]
python3 scripts/supplier_report.py <name keyword> [output.md]
python3 scripts/make_xlsx.py            # optional: needs openpyxl
python3 scripts/ftm_export.py [out.json] # followthemoney if installed, else plain JSON
```

Real data can live outside the repo: set `SUPPLIER_RISK_DATA_DIR` or pass
`--data-dir` / `--csv`.

## Red lines

- **Handelsregister**: official limit 60 searches/retrievals per hour;
  single-company queries only, no bulk scraping, no parallel register.
- **OpenSanctions data** is CC BY-NC 4.0 — non-commercial use only.
  Screening suppliers inside a for-profit business requires a commercial
  data licence; never substitute research datasets for enterprise screening.
- **Personal data minimization**: fill Geschäftsführer names etc. only when
  necessary; redact unrelated persons in spot-check material; keep
  evidence local.
- **Not legal advice**: this is a screening/archive aid. Binding AÜG
  permit status comes only from the competent Agentur für Arbeit;
  verify citations against official sources (gesetze-im-internet.de,
  EUR-Lex) before formal use.
