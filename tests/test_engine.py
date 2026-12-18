import unittest
from backup_recovery_planner.engine import analyze
from backup_recovery_planner.reporting import render_html


class RecoveryTests(unittest.TestCase):
    def test_dependency(self):
        a=dict(name="a",backup_age_hours=0,size_gb=10,restore_gb_per_hour=10,validation_hours=0,rpo=1,rto=1,mtd=4)
        b=dict(a,name="b",depends_on=["a"])
        r=analyze({"services":[a,b]})
        self.assertEqual(r["rows"][1]["finish_hours"],2)
        self.assertEqual(r["rows"][1]["status"],"RTO")
    def test_cycle(self):
        a=dict(name="a",backup_age_hours=0,size_gb=1,restore_gb_per_hour=1,validation_hours=0,rpo=1,rto=1,mtd=2,depends_on=["a"])
        with self.assertRaises(ValueError):analyze({"services":[a]})

    def setUp(self):
        self.default = dict(backup_age_hours=0, size_gb=10, restore_gb_per_hour=10,
                            validation_hours=0, rpo=1, rto=1, mtd=4)

    def test_longest_chain_uses_latest_dependency(self):
        a = dict(self.default, name="a", size_gb=20)
        b = dict(self.default, name="b")
        c = dict(self.default, name="c", depends_on=["b", "a"])
        result = analyze({"services": [a, b, c]})
        self.assertEqual(result["critical_path"], ["a", "c"])
        self.assertEqual(result["rows"][2]["waiting_on"], "a")
        self.assertEqual(result["rows"][2]["start_hours"], 2)
        self.assertFalse(result["rows"][1]["on_critical_path"])
        self.assertEqual(result["metrics"]["overall_finish_hours"], 3)

    def test_tie_follows_first_dependency(self):
        records = [
            dict(self.default, name="b"), dict(self.default, name="a"),
            dict(self.default, name="c", depends_on=["a", "b"]),
        ]
        self.assertEqual(analyze({"services": records})["critical_path"], ["a", "c"])

    def test_mtd_gap_and_empty_plan(self):
        row = analyze({"services": [dict(self.default, name="a", size_gb=60)]})["rows"][0]
        self.assertEqual(row["mtd_gap"], 2)
        self.assertIn("MTD", row["status"])
        self.assertEqual(analyze({"services": []})["critical_path"], [])

    def test_unknown_dependency_returns_error(self):
        with self.assertRaisesRegex(ValueError, "Unknown dependency"):
            analyze({"services": [dict(self.default, name="a", depends_on=["missing"])]})
