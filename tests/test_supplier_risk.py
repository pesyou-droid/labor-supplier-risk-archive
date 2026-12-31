"""Unit tests on fictional data only. Run: python3 -m unittest discover -s tests -v"""
import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "scripts"))
from check_due import check_due_items
from common import COLUMNS, load, risk_hints, top_level
from ftm_export import entity, export
from supplier_report import report

TODAY = datetime.date(2026, 12, 31)


def row(**kw):
    r = {c: "" for c in COLUMNS}
    r.update({"供应商编号": "SUP-T", "供应商名称": "Test Personal GmbH（虚构）",
              "②AÜG许可状态": "有效", "登记状态": "aktuell"})
    r.update(kw)
    return r


class CheckDueTests(unittest.TestCase):
    def test_all_clear(self):
        r = row(AÜG到期日="2027-06-30", 社保证明到期日="2027-03-15")
        self.assertEqual(check_due_items([r], TODAY), [])

    def test_expired_and_expiring(self):
        r = row(社保证明到期日="2026-12-01", AÜG到期日="2027-01-20")
        items = check_due_items([r], TODAY)
        self.assertEqual(len(items), 2)
        self.assertTrue(any("已过期 30 天" in i for i in items))
        self.assertTrue(any("20 天内到期" in i for i in items))

    def test_blank_dates_ignored(self):
        self.assertEqual(check_due_items([row()], TODAY), [])


class RiskHintTests(unittest.TestCase):
    def test_no_permit_is_orange(self):
        self.assertEqual(top_level(row(**{"②AÜG许可状态": "无许可"}), TODAY), "橙")

    def test_expired_permit_is_orange(self):
        self.assertEqual(top_level(row(AÜG到期日="2026-01-01"), TODAY), "橙")

    def test_falsification_is_red(self):
        self.assertEqual(top_level(row(抽查结果="造假"), TODAY), "红")

    def test_low_insured_ratio(self):
        r = row(派遣人数约="100", 派驻人员中社保缴纳人数约="30")
        self.assertEqual(top_level(r, TODAY), "橙")
        r = row(派遣人数约="100", 派驻人员中社保缴纳人数约="70")
        self.assertEqual(top_level(r, TODAY), "黄")

    def test_clean_is_green(self):
        r = row(供应商名称="Sauber GmbH", AÜG到期日="2027-06-30")
        self.assertEqual(top_level(r, TODAY), "绿")
        self.assertTrue(risk_hints(r, TODAY))


class ReportAndExportTests(unittest.TestCase):
    def test_report_contains_six_piece_and_disclaimer(self):
        text = report(row(), TODAY)
        self.assertIn("形式审查六件套", text)
        self.assertIn("虚构样本", text)
        self.assertIn("风险提示", text)

    def test_ftm_entity_shape(self):
        e = entity(row(商业登记号="HRB 1（虚构）", 法律形式="GmbH"))
        self.assertEqual(e["schema"], "Company")
        self.assertEqual(e["properties"]["registrationNumber"], ["HRB 1（虚构）"])
        out, mode = export([row()])
        self.assertEqual(len(out), 1)

    def test_shipped_csv_is_fictional_sample_only(self):
        rows = load()
        self.assertEqual(len(rows), 1)
        self.assertIn("虚构", rows[0]["供应商名称"])
        self.assertEqual(list(rows[0].keys()), COLUMNS)


if __name__ == "__main__":
    unittest.main()
