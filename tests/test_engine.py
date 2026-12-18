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
