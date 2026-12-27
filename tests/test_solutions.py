"""Check the worked answers on the installed lab.
Book: Chapter 4, section 4.4
Run: python -m unittest discover -s tests
"""
import sys,subprocess,unittest
from local_db import ROOT,admin,connect,load
from startup import launch
from secrets import token_hex


class Solutions(unittest.TestCase):
    def test_equipment(self):
        self.assertIn("Part",(ROOT/"ch04/solutions/equipment.md").read_text())
        self.assertIn("24 V",(ROOT/"ch04/solutions/compatibility.md").read_text())
        rules=(ROOT/"ch04/solutions/equipment.csv").read_text().splitlines()
        self.assertEqual(rules[1:],["CALIBRATES,Technician,Gauge","MEASURES,Gauge,Part"])

    def test_import(self):
        folder = ROOT/"runs"/("buyer-"+token_hex(4))
        launch(folder,"5")
        self.addCleanup(admin,folder,"stop")
        with connect(folder,load(folder)) as driver, driver.session(database="neo4j") as s:
            query=(ROOT/"ch05/solutions/rename.cypher").read_text()
            for stmt in query.split(";"):
                if stmt.strip():
                    rows=s.run(stmt).values()
            self.assertEqual(rows,[[1,["Bay Electric"]]])
        module="ch05/solutions/conflict.py".replace("/",".")[:-3]
        subprocess.run([sys.executable,"-m",module,folder.name],check=True)

    def test_sources(self):
        for name in ("ch06/solutions/missing.py","ch06/solutions/late.py"):
            subprocess.run([sys.executable,name],check=True)

    def test_evidence(self):
        for name in ("ch07/solutions/missing.py","ch07/solutions/postings.py",
                     "ch08/solutions/boundary.py","ch08/solutions/transfer.py",
                     "ch09/solutions/dates.py","ch09/solutions/voucher.py"):
            subprocess.run([sys.executable,name],check=True)

    def test_reviews(self):
        for name in ("ch10/solutions/cost.py","ch10/solutions/source.py",
                     "ch11/solutions/withdraw.py","ch11/solutions/conflict.py"):
            subprocess.run([sys.executable,name],check=True)

    def test_paths(self):
        for name in ("ch12/solutions/cycle.py","ch12/solutions/boundary.py",
                     "ch14/solutions/intermediate.py","ch14/solutions/withdraw.py"):
            subprocess.run([sys.executable,name],check=True)

    def test_updates(self):
        for name in ("ch13/solutions/position.py","ch13/solutions/middle.py"):
            subprocess.run([sys.executable,name],check=True)

    def test_retrieval(self):
        for name in ("ch15/solutions/scale.py","ch15/solutions/withdraw.py",
                     "ch17/solutions/duplicates.py","ch17/solutions/fanout.py"):
            subprocess.run([sys.executable,name],check=True)

    def test_answers(self):
        for name in ("ch16/solutions/limited.py","ch16/solutions/withdraw.py"):
            subprocess.run([sys.executable,name],check=True)

    def test_release(self):
        for name in ("ch18/solutions/gap.py","ch18/solutions/roles.py"):
            subprocess.run([sys.executable,name],check=True)

    def test_delivery(self):
        for name in ("ch19/solutions/conflict.py","ch19/solutions/receipt.py"):
            subprocess.run([sys.executable,name],check=True)

    def test_case(self):
        for name in ("ch20/solutions/instalment.py","ch20/solutions/support.py"):
            subprocess.run([sys.executable,name],check=True)
