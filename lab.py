"""Check section results.
Book: Chapter 1, section 1.2
Run: python lab.py doctor
"""
import argparse,json,re
from workflow import advance
from startup import launch
from local_db import ROOT,STEPS,admin,check_db,connect,doctor,info,load,require,save,seed

def submit(folder, step):
    state = load(folder)
    require(step in STEPS[:-1] and step == state["step"], f"Next: {state['step']}")
    path = folder / "manual" / (step+".cypher")
    require(path.is_file(), f"Missing manual/{path.name}")
    query = path.read_text()
    expected = (ROOT / ("ch0"+step[0]) / path.name).read_text()
    following = STEPS[STEPS.index(step)+1]
    with connect(folder,state) as driver, driver.session(database="neo4j") as s:
        check_db(s,state)
        with s.begin_transaction() as tx:
            result = tx.run(query)
            rows = result.data()
            require(result.consume().query_type == "r", "Submit a read-only query.")
            require(rows == tx.run(expected).data(), "Results differ. Check rows, fields and order.")
            record = tx.run("MATCH (m:Lab {uid:$uid, step:$step}) SET m.step=$new RETURN m.step",
                            uid=state["uid"], step=step, new=following).single()
            require(record, "State mismatch. Restart the chapter under a fresh name.")
            if step == "2.4":
                seed(tx,"3")
            tx.commit()
    output = json.dumps(rows, ensure_ascii=False, sort_keys=True)
    (folder / (step+".json")).write_text(output+"\n")
    state["step"] = following
    save(folder,state)
    print(output)
    print("Accepted", step)


def main():
    require(__debug__, "Python assertions are required. Run without -O or PYTHONOPTIMIZE.")
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["restore","gate","setup","doctor","start","stop","resume","info","run"])
    parser.add_argument("value", nargs="?")
    parser.add_argument("--run")
    args = parser.parse_args()
    if args.action in ("setup","doctor"):
        return doctor(args.action=="setup")
    if args.action=="gate":
        from gates import gate
        return gate(args.value)
    require(re.fullmatch("[a-z][a-z0-9-]{0,31}", args.run or ""), "Use --run with a lowercase name.")
    folder = ROOT / "runs" / args.run
    if args.action == "start":
        require(args.value in map(str,range(1,21)), "Choose chapter 1 through 20.")
        return launch(folder,args.value)
    state = load(folder)
    if args.action=="restore":
        from recovery import restore
        return restore(folder,args.value)
    if args.action == "resume":
        launch(folder)
    elif args.action == "stop":
        admin(folder,"stop")
        print("Stopped",folder.name)
    elif args.action == "info":
        info(folder,state)
    else:
        if state["step"] in STEPS[:-1]:
            submit(folder,args.value)
        else:
            advance(folder,args.value)


if __name__ == "__main__":
    main()
