"""Apply ordered corrections to a local supply graph projection.
Book: Chapter 13, section 13.1
Run: python lab.py run 13.1 --run demo
"""
import json
from pathlib import Path
import sqlite3
# Each row names a source assertion, a module and its product.
ROUTES = [('S1', 'M1', 'Q7'), ('S2', 'M2', 'Q7')]
EVENTS = [(1, 'E1', 'N1'), (2, 'E2', 'S1'), (3, 'E3', 'S2')]
def receive(db, event):
    seq, key, target = event
    prior = db.execute('SELECT seq,target FROM inbox WHERE id=?', (key,)).fetchone()
    if prior == (seq, target):
        return 'duplicate'
    if prior or db.execute('SELECT 1 FROM inbox WHERE seq=?', (seq,)).fetchone():
        db.execute('INSERT OR IGNORE INTO conflict VALUES(?,?,?)', event)
        return 'conflict'
    db.execute('INSERT INTO inbox VALUES(?,?,?)', event)
    return 'queued'
def level(db):
    return db.execute('SELECT n FROM cursor').fetchone()[0]
def apply_next(db, interrupt=False):
    with db:
        seq = level(db) + 1
        row = db.execute('SELECT target FROM inbox WHERE seq=?', (seq,)).fetchone()
        if row is None:
            return False
        target = row[0]
        if target == 'N1':
            db.execute("INSERT INTO active VALUES('N1')")
            db.executemany('INSERT INTO path VALUES(?,?,?)', ROUTES)
        else:
            db.execute('DELETE FROM active WHERE source=?', (target,))
            db.execute('DELETE FROM path WHERE source=?', (target,))
        if interrupt:
            raise RuntimeError('simulated interruption')
        db.execute('UPDATE cursor SET n=?', (seq,))
    return True
def snapshot(db):
    def column(sql):
        return [row[0] for row in db.execute(sql)]
    return dict(watermark=level(db), mappings=column('SELECT entry FROM mapping'),
                assertions=column('SELECT source FROM active ORDER BY source'),
                paths=column("SELECT 'A/'||module||'/'||product FROM path ORDER BY module"),
                orders=column('SELECT DISTINCT o.id FROM path p JOIN orders o USING(product) ORDER BY o.id'),
                qualifications=column('SELECT entry FROM qualification ORDER BY entry'))

def seed(db):
    db.executescript("""
        CREATE TABLE cursor(n INTEGER);
        INSERT INTO cursor VALUES(0);
        CREATE TABLE inbox(seq INTEGER UNIQUE, id TEXT PRIMARY KEY, target TEXT);
        CREATE TABLE conflict(seq INTEGER, id TEXT, target TEXT, UNIQUE(seq,id,target));
        CREATE TABLE active(source TEXT PRIMARY KEY);
        INSERT INTO active VALUES('S1'),('S2');
        CREATE TABLE path(source TEXT PRIMARY KEY, module TEXT, product TEXT);
        CREATE TABLE orders(product TEXT, id TEXT);
        INSERT INTO orders VALUES('Q7','O7');
        CREATE TABLE mapping(entry TEXT); INSERT INTO mapping VALUES('vendor-a=A');
        CREATE TABLE qualification(entry TEXT); INSERT INTO qualification VALUES('B/M2');
    """)

def rebuild(events):
    # Fold the accepted prefix into evidence, then join the original route catalog.
    evidence = {'S1', 'S2'}
    for seq, _, target in events:
        if seq == 1:
            evidence.add(target)
        else:
            evidence.discard(target)
    routes = sorted('A/'+m+'/'+p for source,m,p in ROUTES if 'N1' in evidence and source in evidence)
    return dict(watermark=len(events), mappings=['vendor-a=A'], assertions=sorted(evidence),
                paths=routes, orders=['O7'] if any(r.endswith('/Q7') for r in routes) else [],
                qualifications=['B/M2'])

def run(part, folder, driver):
    file = folder / 'ch13.sqlite'
    if part == 1 and file.exists():
        file.unlink()  # Reset only this chapter's disposable projection.
    with sqlite3.connect(file) as db:
        if part == 1:
            seed(db)
            results = [receive(db, e) for e in [EVENTS[0], EVENTS[0], (1,'E1','S2')]]
            db.commit()
            assert results == ['queued','duplicate','conflict']
            assert apply_next(db) and level(db) == 1
            print('E1:', *results, '| watermark', level(db))
        elif part == 2:
            receive(db, EVENTS[2])
            db.commit()
            assert not apply_next(db) and level(db) == 1
            receive(db, EVENTS[1])
            db.commit()
            before = snapshot(db)
            try:
                apply_next(db, interrupt=True)
            except RuntimeError:
                pass
            assert before == snapshot(db)
            print('E3 waits for E2 | interrupted E2 rolled back | watermark', level(db))
        elif part == 3:
            for step in range(3):
                if step:
                    assert apply_next(db)
                view = snapshot(db)
                assert len(view['paths']) == 2-step
                assert view['orders'] == (['O7'] if step < 2 else [])
                print('watermark', level(db), '| assertions', ','.join(view['assertions']),
                      '| paths', len(view['paths']), '| orders', len(view['orders']))
        else:
            rows = db.execute('SELECT seq,id,target FROM inbox WHERE seq<=? ORDER BY seq',
                              (level(db),)).fetchall()
            assert [r[0] for r in rows] == list(range(1,level(db)+1))
            incremental, rebuilt = snapshot(db), rebuild(rows)
            for name, data in [('incremental',incremental),('rebuilt',rebuilt)]:
                (folder / ('ch13-'+name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
            assert level(db) == 3 and incremental == rebuilt
            print('watermark 3 | six fields equal | qualifications', ','.join(rebuilt['qualifications']))
