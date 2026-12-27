"""Write missing reference submissions for the fictional insurance case.
Book: Chapter 20, section 20.1
Run: python ch20/solutions/submit.py claims
"""
import argparse
import json
from pathlib import Path


def install(folder):
    folder.mkdir(exist_ok=True)
    files = {
        "keys": dict(case=["C7"], applicant=["A1","A2"], account=["J9"],
                     identity=["H1","H2"], payout=["T1","T2"]),
        "edges": [["F1","C7","A1"],["F2","C7","A2"],["B1","A1","J9"],
                  ["B2","A2","J9"],["I1","A1","H1"],["I2","A2","H2"]],
        "reconcile": {
            "v1": dict(paths=300, amounts=100, case=200, owners={"H1":200}, payments=["T1","T2"]),
            "v2": dict(paths=200, amounts=100, case=200, owners={"H1":100,"H2":100}, payments=["T1","T2"]),
            "v3": dict(paths=100, amounts=100, case=100, owners={"H1":100}, payments=["T1"]),
        },
        "review": dict(case="C7",version="v3",role="desk",payments=["T1"],cents=100,
                       citations=["F1","E1","T1"],status="review",question="verify-authority"),
    }
    for name, value in files.items():
        path = folder / (name + ".json")
        try:
            with path.open("x") as stream:
                json.dump(value, stream, indent=2)
                stream.write("\n")
        except FileExistsError:
            continue


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("name")
    name = parser.parse_args().name
    root = Path("runs") / name
    if not root.is_dir():
        parser.error("Start the named run first.")
    install(root / "submission")
