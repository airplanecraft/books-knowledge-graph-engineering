"""Check a request replay and a conflicting purchase.
Book: Chapter 5, section 5.4
Run: python -m ch05.solutions.conflict demo
"""
from pathlib import Path
import sys
from local_db import check_db, connect, load
from ch05.lesson import count_order, deliver, protect


def check(session):
    protect(session)
    for destination in ("EX5-P1", "EX5-P1", "EX5-P2"):
        outcome = session.execute_write(deliver, "EX5-R", "EX5-B",
                                        "Bay Electric", destination)
        print(destination, outcome)
    edges = [count_order(session, "EX5-B", key) for key in ("EX5-P1", "EX5-P2")]
    assert edges == [1, 0]
    print("purchase edges", *edges)


if __name__ == "__main__":
    folder = Path("runs") / sys.argv[1]
    state = load(folder)
    with connect(folder, state) as driver, driver.session(database="neo4j") as session:
        check_db(session, state)
        check(session)
