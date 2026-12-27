"""Prepare the supply case reference submission.
Book: Chapter 19, section 19.1
Run: python ch19/solutions/submit.py supply
"""
import argparse
import hashlib
import json
from pathlib import Path

CHAPTER = Path(__file__).resolve().parents[1]


def write(path, value):
    if path.exists():
        return
    with path.open("x") as stream:
        stream.write(json.dumps(value, indent=2) + "\n")


def prepare(sub):
    if not sub.is_dir():
        raise SystemExit("Start the named run first.")
    inputs = CHAPTER / "data"
    rows = json.loads((inputs/"receipts.json").read_text())
    paths = [["N7a","A4","L1","O51"],["N7b","B4","L1","O51"]]
    write(sub/"baseline.json", {"rows":rows,"conflict":["N7","D1","unconfirmed"]})
    write(sub/"findings.json", {"paths":paths,"orders":["O51"],"qualification":["Q1"]})
    write(sub/"answer.json", {"status":"potential exposure","claims":[[p[-1],p[:3]] for p in paths],
                            "qualification":["V","Amber","Q1"],"pending":["stock","delivery date"]})
    package = sub/"handoff"
    package.mkdir(exist_ok=True)
    write(package/"backup.json", rows)
    for name in ("policy.json","envelope.json"):
        write(package/name,json.loads((inputs/name).read_text()))
    write(package/"acceptance.json", {"owner":"supplier desk","before":paths,"corrected":paths[1:],
                                     "buyer":[],"old_cache_usable":False})
    names = ["backup.json","policy.json","envelope.json","acceptance.json"]
    write(package/"manifest.json", {n:hashlib.sha256((package/n).read_bytes()).hexdigest() for n in names})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("run")
    args = parser.parse_args()
    if Path(args.run).name != args.run or args.run in (".",".."):
        parser.error("Supply a run name.")
    prepare(CHAPTER.parent/"runs"/args.run/"submission")
