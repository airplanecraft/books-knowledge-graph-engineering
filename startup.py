"""Launch Neo4j.
Book: Chapter 1, section 1.2
Run: python lab.py doctor
"""
import os,secrets,socket,time
from neo4j import GraphDatabase
from local_db import admin,check_db,connect,doctor,info,load,require,save,seed,unpack,uri

def launch(folder, chapter=None, restore_from=None):
    if chapter:
        require(not folder.exists(), "Run exists. Use resume or a new name.")
        doctor()
        folder.mkdir(parents=True, mode=0o700)
        (folder/"manual").mkdir()
        unpack("neo", folder/"db")
        state = dict(name=folder.name, uid=secrets.token_hex(12),
                     step="manual" if chapter=="1" else chapter+".1",
                     version=1, source=f"ch{int(chapter):02}")
        from workflow import initialize
        initialize(folder,chapter)
        if restore_from:
            from recovery import copy_database
            copy_database(restore_from,folder)
            state.update(step="18.3",restored_from=restore_from.name)
    else:
        state = load(folder)
        require(not admin(folder, "status"), "Already running. Use info.")
    with socket.socket() as a, socket.socket() as b:
        for sock, key in [(a,"bolt"),(b,"http")]:
            sock.bind(("127.0.0.1", 0))
            state[key] = sock.getsockname()[1]
    (folder/"db/conf/neo4j.conf").write_text(f"""server.default_listen_address=127.0.0.1
server.bolt.enabled=true
server.bolt.listen_address=127.0.0.1:{state['bolt']}
server.http.enabled=true
server.http.listen_address=127.0.0.1:{state['http']}
server.https.enabled=false
dbms.security.auth_enabled=true
dbms.usage_report.enabled=false
server.memory.heap.initial_size=256m
server.memory.heap.max_size=512m
server.memory.pagecache.size=128m
""")
    if chapter:
        secret = secrets.token_urlsafe(24)
        with (folder/".env").open("x") as f:
            os.fchmod(f.fileno(), 0o600)
            f.write(f"NEO4J_PASSWORD={secret}\n")
    admin(folder,"start")
    try:
        for _ in range(90):
            try:
                with socket.create_connection(("127.0.0.1",state["bolt"]), timeout=1):
                    break
            except OSError:
                time.sleep(1)
        else:
            raise SystemExit("Startup timeout. Inspect db/logs/neo4j.log.")
        if chapter:
            with GraphDatabase.driver(uri(state), auth=("neo4j", "neo4j")) as driver:
                with driver.session(database="system") as s:
                    s.run("ALTER CURRENT USER SET PASSWORD FROM $old TO $new",
                          old="neo4j", new=secret).consume()
        with connect(folder,state) as driver, driver.session(database="neo4j") as s:
            if restore_from:
                old=load(restore_from)
                check_db(s,old)
                row=s.run("MATCH (m:Lab {uid:$old, step:'18.3'}) "
                          "SET m.uid=$uid, m.name=$name RETURN m.name",
                          old=old["uid"],uid=state["uid"],name=folder.name).single()
                require(row,"Backup marker mismatch.")
            elif chapter:
                s.run("CREATE (:Lab {name:$name, uid:$uid, step:$step})", **{k:state[k] for k in ("name","uid","step")}).consume()
                if chapter in ("2","3"):
                    s.execute_write(seed,chapter)
            check_db(s,state)
        save(folder,state)
    except BaseException:
        admin(folder,"stop")
        raise
    info(folder,state)


