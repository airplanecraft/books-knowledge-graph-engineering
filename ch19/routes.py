"""Read and project the submitted graph.
Book: Chapter 19, section 19.2
Run: python lab.py run 19.2 --run supply
"""
import sqlite3
import re


def graph(session, scope, rows):
    def replace(tx):
        tx.run("MATCH (n:Ch19 {scope:$scope}) DETACH DELETE n", scope=scope).consume()
        tx.run("""
        UNWIND $rows AS r
        MERGE (a:Ch19 {scope:$scope,id:r[3]})
        MERGE (b:Ch19 {scope:$scope,id:r[5]})
        CREATE (a)-[:CH19 {id:r[0],source:r[1],text:r[2],kind:r[4]}]->(b)
        """, scope=scope, rows=rows).consume()
    session.execute_write(replace)

def inspect(session, scope):
    rows = session.run("""
    MATCH (a:Ch19 {scope:$s})-[x:CH19]->(b)
    RETURN [x.id,x.source,x.text,a.id,x.kind,b.id] AS row ORDER BY x.id
    """, s=scope).value()
    paths = session.run("""
    MATCH (:Ch19 {scope:$s})-[x:CH19]->()-[y:CH19]->()-[z:CH19]->(o)
    WHERE x.kind='stops' AND y.kind='feeds' AND z.kind='open'
    RETURN [x.id,y.id,z.id,o.id] ORDER BY x.id
    """, s=scope).value()
    return rows, paths

def projection(session, scope, rows, hidden):
    visible = [row for row in rows if row[0] not in hidden]
    graph(session, scope, visible)
    records, paths = inspect(session, scope)
    edges = {row[0] for row in records}
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE receipt(id TEXT, source TEXT, excerpt TEXT, a TEXT, kind TEXT, b TEXT)")
        db.executemany("INSERT INTO receipt VALUES(?,?,?,?,?,?)", records)
        sql_ids = [r[0] for r in db.execute("SELECT id FROM receipt ORDER BY id")]
    alias = {"azure": "Blue"}["azure"]
    vocab = ("blue", "component", "pump")
    query = (1, 0, 0)
    def score(text):
        words = re.findall(r"[a-z]+", text.lower())
        return sum(words.count(word) * w for word,w in zip(vocab, query))
    return {
        "sql": sql_ids, "lookup": sorted(edges), "alias": sorted(row[0] for row in records if alias in (row[3],row[5])),
        "keyword": sorted(row[0] for row in records if "Blue" in row[2]),
        "vector": sorted(row[0] for row in records if score(row[2]) > 0),
        "paths": paths, "orders": sorted({p[-1] for p in paths}),
        "citations": [p[:3] for p in paths],
    }

