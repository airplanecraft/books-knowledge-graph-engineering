"""Check candidate production pauses against versioned notices.
Book: Chapter 11, section 11.1
Run: python lab.py run 11.1 --run demo
"""
import json
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEXT = "Plant A paused production on April 2. Plant B did not pause."
MAPPING = {"version": "v2", "plants": {"Plant A": "NORTH-17", "Plant B": "WEST-08"}}
OBSERVED = date(2026, 4, 3)
# Independently marked by a reader, for the confirmed-pause task only.
GOLD = {("Plant A", TEXT[:37])}


def locate(text, quote):
    if text.count(quote) != 1 or not quote:
        raise ValueError("Expected one exact occurrence")
    start = text.index(quote)
    return start, start + len(quote)


def identify(plant, version):
    if version != MAPPING["version"]:
        raise ValueError("Wrong mapping version")
    return MAPPING["plants"][plant]


# region: classify
def classify(sentence, as_of):
    if "did not pause" in sentence:
        return "denied"
    if "plans to pause" in sentence:
        return "planned"
    if "paused production on April 2." in sentence:
        return "confirmed" if as_of >= date(2026, 4, 2) else "after cutoff"
    return "review"
# endregion


def review(row, text):
    if set(row) != {"plant", "quote"} or not all(isinstance(v, str) for v in row.values()):
        return False
    plant, quote = row["plant"], row["quote"]
    if plant not in MAPPING["plants"] or not quote.startswith(plant + " "):
        return False
    try:
        start, end = locate(text, quote)
    except ValueError:
        return False
    return (start == 0 or text[:start].endswith(". ")) and (
        quote.endswith(".") and "." not in quote[:-1]
        and (end == len(text) or text[end:].startswith(" "))
    ) and classify(quote, OBSERVED) == "confirmed"


def run(part, folder, driver):
    quote = TEXT[:37]
    start, end = locate(TEXT, quote)
    if part == 1:
        previous = folder / "mapping-v2.json"
        mapping = json.loads(previous.read_text()) if previous.exists() else {"A":"F1","B":"F1","C":"F2","D":"F1"}
        assert mapping["A"] == "F1" and mapping["C"] == "F2"
        try:
            identify("Plant A", "v1")
        except ValueError:
            rejected = True
        else:
            rejected = False
        assert rejected and TEXT[start:end] == quote
        print(f"N1 v1 [{start},{end}) plant={identify('Plant A', 'v2')} mapping=v2")
    elif part == 2:
        rows = [quote, TEXT[38:], "Plant B plans to pause on April 8."]
        states = [classify(s, OBSERVED) for s in rows]
        assert states == ["confirmed", "denied", "planned"]
        print(" | ".join(states))
    elif part == 3:
        recording = json.loads((HERE / "recording.json").read_text())
        row = json.loads(recording["response"])
        assert TEXT in recording["prompt"] and TEXT[start + 1:end] != quote
        accepted = {(row["plant"], row["quote"])} if review(row, TEXT) else set()
        missed = GOLD - accepted
        assert len(missed) == 1 and not accepted
        print(f"returned=1 accepted={len(accepted)} missed={len(missed)} shifted_span=rejected")
    elif part == 4:
        row = {"plant": "Plant A", "quote": quote}
        assert review(row, TEXT)
        with driver.session(database="neo4j") as session:
            record = session.run("""
                MERGE (s:Ch11Site {id:$site})
                MERGE (n:Ch11Notice {id:'N1', version:'v1'})
                SET n.body=$text
                MERGE (a:Ch11Assertion {id:'N1-v1-A-pause'})
                SET a.start=$start, a.end=$end, a.mapping='v2', a.state='confirmed'
                MERGE (s)-[:HAS_ASSERTION]->(a)
                MERGE (a)-[:EVIDENCED_BY]->(n)
                RETURN s.id AS site, n.body AS body, a.start AS lo, a.end AS hi
            """, site=identify("Plant A", "v2"), text=TEXT, start=start, end=end).single(strict=True)
        assert record["body"][record["lo"]:record["hi"]] == quote
        print(f"site={record['site']} assertion=N1-v1-A-pause evidence=N1/v1[{start},{end})")
    else:
        raise ValueError("Choose a section from 1 through 4")
