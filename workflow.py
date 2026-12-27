"""Run one exercise and commit its checkpoint.
Book: Chapter 4, section 4.1
Run: python lab.py run 4.1 --run demo
"""
import contextlib
import importlib
import io
import json
import re
import traceback
from local_db import check_db, connect, load, require, save


def next_step(step):
    require(re.fullmatch(r"([4-9]|1[0-9]|20)\.[1-4]",step or ""), "Invalid section.")
    n, i = map(int,step.split("."))
    if i < 4:
        return f"{n}.{i+1}"
    return f"{n+1}.1" if n < 18 else "complete"


def initialize(folder, chapter):
    if chapter in ("19","20"):
        (folder/"submission").mkdir()
    from local_db import ROOT
    from shutil import copyfile
    previous = {"5":"ch04/vocabulary.json", "8":"ch07/events.ttl", "9":"ch08/assertions.ttl",
                "16":"ch15/evidence.json"}
    if chapter in previous:
        source = ROOT/previous[chapter]
        copyfile(source,folder/source.name)


def advance(folder, step):
    state = load(folder)
    require(step == state["step"], f"Next: {state['step']}")
    following = next_step(step)
    n, part = map(int,step.split("."))
    lesson = importlib.import_module(f"ch{n:02}.lesson")
    target = folder/step
    target.mkdir(exist_ok=True)
    with connect(folder,state) as driver, driver.session(database="neo4j") as session:
        check_db(session,state)
        query = "MATCH (m:Lab {uid:$uid, step:$step}) "
        keys = dict(uid=state["uid"], step=step)
        require(session.run(query+"RETURN m", **keys).single(), "Checkpoint mismatch.")
        output = io.StringIO()
        try:
            with contextlib.redirect_stdout(output):
                lesson.run(part,folder,driver)
        except BaseException as error:
            (target/"failure.txt").write_text(output.getvalue()+traceback.format_exc())
            print(output.getvalue(),end="")
            if isinstance(error, FileNotFoundError) and error.filename:
                raise SystemExit(f"Missing {error.filename}. Prepare it and retry {step}.") from None
            if isinstance(error, json.JSONDecodeError):
                raise SystemExit(f"Check JSON line {error.lineno}, column {error.colno}. Retry {step}.") from None
            raise
        result = session.run(query+"SET m.step=$new RETURN m.step",new=following,**keys)
        require(result.single(), "Lost checkpoint. Restart with a new name.")
    text = output.getvalue()
    (target/"output.txt").write_text(text)
    state["step"] = following
    save(folder,state)
    print(text,end="")
    print("Accepted",step)
