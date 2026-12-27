"""Provide a checked driver session for Exercise 5.2.
Book: Chapter 5, section 5.4
Run: python -m ch05.practice demo
"""
import argparse
from local_db import ROOT, load, check_db, connect
from ch05.lesson import deliver, count_order


def practice(session):
    # Replace the line below with your calls and inspection.
    # session.execute_write(deliver, request_id, buyer_id, name, purchase_id)
    # count_order(session, buyer_id, purchase_id)
    print("Session ready. Edit practice() and run this command again.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("run")
    args = parser.parse_args()
    folder = ROOT / "runs" / args.run
    if folder.parent != ROOT / "runs" or folder.name != args.run or args.run in (".",".."):
        parser.error("Supply a run name.")
    state = load(folder)
    with connect(folder,state) as driver, driver.session(database="neo4j") as session:
        check_db(session,state)
        practice(session)
