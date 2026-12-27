"""Run all six exercise checks and the cross-chapter submission path.
Book: Chapter 3, section 3.4
Run: python -m unittest discover -s tests
"""
import re
import secrets
import shutil
import subprocess
import sys
import unittest
from local_db import ROOT, admin, connect, load, STEPS
from startup import launch
from lab import submit
from ch03.check import reconcile


class Lab(unittest.TestCase):
    def fresh(self, chapter):
        folder = ROOT / "runs" / ("test-" + secrets.token_hex(4))
        launch(folder, chapter)
        self.addCleanup(admin, folder, "stop")
        return folder

    def test_first(self):
        folder = self.fresh("1")
        with connect(folder, load(folder)) as driver, driver.session(database="neo4j") as s:
            repair = (ROOT/"ch01/solutions/repair.md").read_text()
            with s.begin_transaction() as tx:
                create, read = re.findall(r"```cypher\n(.*?)\n```", repair, re.S)
                tx.run(create).consume()
                self.assertEqual(tx.run(read).values(), [["M2","B3"]])
                tx.rollback()
            s.run((ROOT/"ch01/first.cypher").read_text()).consume()
            query = (ROOT/"ch01/solutions/reverse.cypher").read_text()
            self.assertEqual(s.run(query).values(), [["P8","B"]])
            for case, expected in [("a","O1"),("b","O2")]:
                rows = s.run((ROOT/f"ch01/query-{case}.cypher").read_text()).data()
                self.assertEqual(rows[0]["order_id"],expected)
        with self.assertRaises(SystemExit):
            launch(folder,"1")

    def test_chain(self):
        folder = self.fresh("2")
        target = folder/"manual/2.1.cypher"
        for wrong in ["RETURN 0", "CREATE (:Mistake)"]:
            target.write_text(wrong)
            with self.assertRaises(SystemExit):
                submit(folder,"2.1")
            self.assertEqual(load(folder)["step"],"2.1")
        for step in STEPS[:-1]:
            file = ROOT/f"ch0{step[0]}/{step}.cypher"
            shutil.copy(file,folder/"manual")
            submit(folder,step)
        with self.assertRaises(SystemExit):
            submit(folder,"2.4")
        with connect(folder, load(folder)) as driver, driver.session(database="neo4j") as s:
            issuer = (ROOT/"ch02/solutions/issuer.cypher").read_text()
            self.assertEqual(s.run(issuer).values(), [["Annex","31","2026-04-08"]])
            one = (ROOT/"ch03/solutions/one-hop.cypher").read_text()
            self.assertEqual(s.run(one).values(), [["M1",1,None],["M2",1,None]])
            self.assertEqual(s.run((ROOT/"ch03/3.4.cypher").read_text()).values(), [[2,1400]])
            self.assertEqual(s.run("MATCH (n) WHERE 'Mistake' IN labels(n) RETURN count(n)").single()[0],0)

    def test_stints(self):
        out = subprocess.check_output([sys.executable,ROOT/"ch02/solutions/stints.py"],text=True)
        self.assertIn("Signed review -> ('Personnel', '11')",out)

    def test_ledger(self):
        self.assertEqual(reconcile(ROOT/"ch03/ledger.csv"),(2,1400))
        self.assertEqual(reconcile(ROOT/"ch03/solutions/split.csv"),(3,1400))
