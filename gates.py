"""Try a short route without changing another run.
Book: Chapter 1, section 1.2
Run: python lab.py gate 10
"""
from secrets import token_hex
from local_db import ROOT, admin, connect, load, require
from startup import launch


def gate(chapter):
    require(chapter in ("10","12","15"),"Choose gate 10, 12 or 15.")
    card = ROOT/"gates"/chapter
    folder = ROOT/"runs"/("gate-"+token_hex(4))
    launch(folder,"1")
    try:
        with connect(folder,load(folder)) as driver,driver.session(database="neo4j") as s:
            s.run("CREATE (:Probe {id:'O1'}), (:Probe {id:'O2'})").consume()
            query = (card/"probe.cypher").read_text()
            rows = s.run(query, key="O2").values()
            require(rows == [["O2"]], "Review 5.1 before proceeding.")
            print("Parameter check",rows)
            print((card/"check.txt").read_text())
    finally:
        admin(folder,"stop")
        print("Stopped",folder.name)
