"""Verify archives and connect to a named run.
Book: Chapter 1, section 1.2
Run: python lab.py doctor
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import socket
import subprocess
import time
from neo4j import GraphDatabase

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".cache"
JAVA = CACHE / "jdk/Contents/Home"
PACKAGES = {
    "neo": ("https://dist.neo4j.org/neo4j-community-5.26.35-unix.tar.gz",
            "974b2233bcfe9e7527dbe9aa2e4e5bb648f84156af55d8e986b946dcbb07822b"),
    "jdk": ("https://corretto.aws/downloads/resources/21.0.13.1.2/amazon-corretto-21.0.13.1.2-macosx-aarch64.tar.gz",
            "3e566c5b2760dc4f2199ac68b09a1b7c5381f228a336f3514a1aad4c113d474a")
}
if os.sys.platform.startswith("linux"):
    JAVA = Path(os.getenv("JAVA_HOME","/usr/lib/jvm/default-java"))
    del PACKAGES["jdk"]
STEPS = [f"{n}.{i}" for n in (2, 3) for i in range(1, 5)] + ["4.1"]


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def unpack(name, target):
    target.mkdir()
    subprocess.run(["tar", "xzf", CACHE / (name+".tar.gz"), "-C", target,
                    "--strip-components", "1"], check=True)


def doctor(setup=False):
    CACHE.mkdir(exist_ok=True)
    for key, (url, digest) in PACKAGES.items():
        file = CACHE / (key+".tar.gz")
        if setup and not file.exists():
            subprocess.run(["curl", "-fsSL", "--retry", "3", url, "-o", file], check=True)
        require(file.exists(), "Run python lab.py setup first.")
        with file.open("rb") as f:
            require(hashlib.file_digest(f, "sha256").hexdigest() == digest,
                    f"Move {file.name} out of .cache and retry setup.")
    if setup and "jdk" in PACKAGES and not JAVA.exists():
        unpack("jdk", CACHE / "jdk")
    require((JAVA / "bin/java").exists(), "Run setup first.")
    if "jdk" not in PACKAGES:
        v = subprocess.run([JAVA/"bin/java","-version"], capture_output=True,text=True)
        require('version "21.' in v.stderr, "Set JAVA_HOME to your JDK 21 directory.")
        print("Ready: Neo4j Community 5.26.35 and system Java 21")
    else:
        print("Ready: Neo4j Community 5.26.35 and Corretto 21")


def admin(folder, action):
    home = folder / "db"
    env = dict(os.environ, JAVA_HOME=str(JAVA), NEO4J_HOME=str(home), NEO4J_CONF=str(home/"conf"))
    proc = subprocess.run([home/"bin/neo4j", action], env=env, capture_output=True, text=True)
    if proc.returncode and action != "status":
        raise SystemExit(proc.stdout + proc.stderr)
    return proc.returncode == 0


def save(folder, state):
    tmp = folder / "manifest.tmp"
    tmp.write_text(json.dumps(state, indent=2))
    tmp.replace(folder / "manifest.json")


def load(folder):
    file = folder / "manifest.json"
    require(file.is_file(), "Unknown run. Start a fresh run.")
    state = json.loads(file.read_text())
    require(state["name"] == folder.name, "Wrong run folder.")
    return state


def uri(state):
    return f"bolt://127.0.0.1:{state['bolt']}"


def connect(folder, state):
    password = (folder/".env").read_text().strip().split("=", 1)[1]
    return GraphDatabase.driver(uri(state), auth=("neo4j", password))


def check_db(s, state):
    marker = s.run("MATCH (m:Lab) RETURN m.name, m.uid").values()
    require(marker == [[state["name"], state["uid"]]], "Run marker mismatch.")


def seed(tx, chapter):
    tx.run((ROOT/f"ch0{chapter}/seed.cypher").read_text()).consume()


def info(folder, state):
    print(f"Browser http://127.0.0.1:{state['http']}/browser/")
    print(f"Bolt {uri(state)}")
    print(f"Database neo4j | User neo4j | Password in runs/{folder.name}/.env")
    print(f"Run {folder.name} | Next {state['step']}")


