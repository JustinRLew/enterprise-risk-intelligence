import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from risk import build, level, signal
from sample import write


class TestPortfolio(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root=Path(folder.name)
        write(self.root)

    def row(self,key="R01",**kw):
        return next(r for r in build(self.root,**kw)["rows"] if r["id"]==key)

    def edit(self,name,old,new):
        f=self.root/(name+".csv")
        content=f.read_text()
        self.assertIn(old,content)
        f.write_text(content.replace(old,new))

    def test_lead_case(self):
        row=self.row()
        self.assertEqual(row["rating"],"Low")
        self.assertEqual(row["priority"],"Challenge")
        self.assertEqual(row["overdue"],["F101","F102"])
        self.assertEqual(row["counts"][-3:],[1,2,3])
        self.assertEqual(row["questions"][0]["refs"],["R01","R01/2026-06","F101","F102"])

    def test_summary(self):
        rows=build(self.root)["rows"]
        self.assertEqual(sum(r["priority"]=="Challenge" for r in rows),2)
        self.assertEqual(sum(r["status"]=="Breach" for r in rows),3)
        self.assertEqual(sum(len(r["overdue"]) for r in rows),3)

    def test_bands(self):
        self.assertEqual([level(i) for i in [4,5,9,10,15,16]],
                         ["Low","Moderate","Moderate","High","High","Critical"])

    def test_boundaries(self):
        self.assertEqual(signal(self.row(),8),"Breach")
        self.assertEqual(signal(self.row("R03"),99.95),"Watch")
        self.assertEqual(signal(self.row("R03"),99.90),"Breach")

    def test_missing_is_not_green(self):
        self.edit("readings","R05,2026-06,3\n","")
        row=self.row("R05")
        self.assertEqual((row["status"],row["priority"]),("Missing","Verify"))
        self.assertFalse(row["trend"])

    def test_trend_direction(self):
        self.assertTrue(self.row("R04")["trend"])
        self.assertFalse(self.row("R07")["trend"])

    def test_due_today_not_late(self):
        self.assertEqual(self.row("R07")["overdue"],[])

    def test_closed_on_cutoff(self):
        self.edit("findings","2026-06-21","2026-06-30")
        self.assertEqual(self.row("R07")["counts"][-1],1)

    def test_no_lookahead(self):
        may=self.row("R07",month="2026-05")
        self.assertEqual(may["findings"][0]["closed"],"")
        self.assertEqual(may["overdue"],["F701"])
        self.assertEqual(self.row(month="2026-05")["values"][-1],7)

    def test_duplicate_reading(self):
        self.edit("readings","R01,2026-05","R01,2026-06")
        with self.assertRaises(ValueError): build(self.root)

    def test_orphan_finding(self):
        self.edit("findings","F101,R01","F101,R99")
        with self.assertRaises(ValueError): build(self.root)

    def test_nonfinite(self):
        self.edit("readings","R01,2026-06,12","R01,2026-06,nan")
        with self.assertRaises(ValueError): build(self.root)

    def test_invalid_dates(self):
        self.edit("findings","2026-04-30","2026-02-30")
        with self.assertRaises(ValueError): build(self.root)

    def test_inverted_thresholds(self):
        self.edit("assessments","up,4,8","up,9,8")
        with self.assertRaises(ValueError): build(self.root)

    def test_model_cannot_change_score(self):
        row=self.row(model="stub",call=lambda model,payload:payload["questions"][-1]["id"])
        self.assertEqual(row["priority"],"Challenge")
        self.assertEqual(row["score"],4)
        self.assertEqual(row["focus"],row["questions"][-1]["id"])

    def test_model_failure_and_invalid_ids(self):
        for fn in (Mock(side_effect=OSError()),Mock(return_value="R99-Q1")):
            self.assertIsNone(self.row(model="stub",call=fn)["focus"])

    def test_deterministic(self):
        self.assertEqual(build(self.root),build(self.root))
