"""Verify the native supply backup in a new local database home.
Book: Chapter 19, section 19.4
Run: python ch19/transfer.py supply receiving
"""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from neo4j.exceptions import ServiceUnavailable
from ch19.lesson import DATA, digest, graph, inspect, projection, read, save
from local_db import JAVA, ROOT, admin, connect, load
from recovery import offline
from startup import launch


def transfer(source, target):
    package = source/"submission/handoff"
    native = package/"native"
    if admin(source,"status") or target.exists() or native.exists():
        raise SystemExit("Stop the source and use a fresh receiving name and backup directory.")
    manifest = read(package/"manifest.json")
    for name in ("backup.json","policy.json","envelope.json","acceptance.json"):
        if digest(package/name) != manifest.get(name):
            raise ValueError("External manifest mismatch")
    native.mkdir()
    offline(source/"db","dump",native)
    save(native/"sha256.json",{"neo4j.dump":digest(native/"neo4j.dump")})
    launch(target,"19")
    admin(target,"stop")
    home = target/"db"
    if digest(native/"neo4j.dump") != read(native/"sha256.json")["neo4j.dump"]:
        raise ValueError("Dump digest mismatch")
    env = dict(os.environ,JAVA_HOME=str(JAVA),NEO4J_HOME=str(home),NEO4J_CONF=str(home/"conf"))
    subprocess.run([home/"bin/neo4j-admin","database","load","neo4j",f"--from-path={native}",
                    "--overwrite-destination=true"],env=env,check=True,capture_output=True)
    admin(target,"start")
    try:
        with connect(target,load(target)) as driver:
            for attempt in range(90):
                try:
                    driver.verify_connectivity()
                    break
                except ServiceUnavailable:
                    if attempt == 89:
                        raise
                    time.sleep(1)
            with driver.session(database="neo4j") as session:
                rows, before = inspect(session,source.name)
                report = read(package/"acceptance.json")
                if rows != sorted(read(package/"backup.json")) or before != report["before"]:
                    raise ValueError("Restored native graph differs from submission")
                envelope = read(package/"envelope.json")
                if envelope != read(DATA/"envelope.json"):
                    raise ValueError("Unrecognized correction")
                for iteration in range(2):
                    rows = [r for r in rows if r[0] != envelope["withdraw"]]
                    graph(session,source.name,rows)
                    _, paths = inspect(session,source.name)
                    buyer = projection(session,target.name,rows,{"D1",envelope["buyer_revoke"]})
                    if paths != report["corrected"] or buyer["orders"] != report["buyer"]:
                        raise ValueError("Correction failed receiving checks")
                print("Native restore and repeated correction verified.")
    finally:
        admin(target,"stop")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("target")
    args = parser.parse_args()
    if not all(re.fullmatch("[a-z][a-z0-9-]{0,31}", name) for name in (args.source,args.target)):
        parser.error("Use lowercase run names.")
    transfer(ROOT/"runs"/args.source, ROOT/"runs"/args.target)
