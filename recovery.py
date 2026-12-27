"""Transfer one stopped Neo4j database to a new lab.
Book: Chapter 18, section 18.3
Run: python lab.py restore rebuilt --run demo
"""
import hashlib
import os
import re
import shutil
import subprocess
from local_db import JAVA, admin, load, require


def offline(home, operation, path):
    key = "to" if operation=="dump" else "from"
    args = [home/"bin/neo4j-admin","database",operation,"neo4j",f"--{key}-path={path}"]
    env = dict(os.environ,JAVA_HOME=str(JAVA),NEO4J_HOME=str(home),NEO4J_CONF=str(home/"conf"))
    subprocess.run(args,env=env,check=True,capture_output=True)


def copy_database(source, target):
    require(not admin(source,"status"),"Stop the source first.")
    home = target/"db"
    require(not (home/"data/databases/neo4j").exists(),"Target database already exists.")
    backup = target/"backup"
    backup.mkdir()
    offline(source/"db","dump",backup)
    with (backup/"neo4j.dump").open("rb") as f:
        checksum = hashlib.file_digest(f,"sha256").hexdigest()
    (backup/"sha256.txt").write_text(checksum+"\n")
    offline(home,"load",backup)
    if (source/"release").is_dir():
        shutil.copytree(source/"release",target/"release")


def restore(source, name):
    from startup import launch
    require(re.fullmatch("[a-z][a-z0-9-]{0,31}",name or ""),"Choose a new run name.")
    require(load(source)["step"]=="18.3","Finish 18.2 first.")
    require(not admin(source,"status"),"Stop the source first.")
    launch(source.parent/name,"18",source)
