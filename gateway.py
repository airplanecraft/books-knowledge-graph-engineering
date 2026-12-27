"""Run a pinned local model on two fictional examples only.
Book: Chapter 11, section 11.3
Run: python gateway.py 11.3
"""
from http.client import HTTPConnection
import json
from datetime import datetime, timezone
from pathlib import Path
import sys

MODEL = "qwen2.5:0.5b"
DIGEST = "a8b0c51577010a279d933d14c2a8ab4b268079d44c5c8830c0a93900f1827c67"
ROOT = Path(__file__).resolve().parent
PROMPTS = {
    "11.3": (
        "Quote only the exact sentence that confirms a production pause. "
        "Return a JSON object with string fields plant and quote. "
        "Notice N1: Plant A paused production on April 2. Plant B did not pause."
    ),
    "16.2": (
        "Which order should the buyer check? Write one short sentence. "
        "Cite [R1] in your sentence. Do not predict delivery. "
        "[R1] Plant A paused production. Plant A supplies P7 for order O1."
    ),
}


def local(path, data=None):
    connection = HTTPConnection("127.0.0.1",11434,timeout=90)
    try:
        body = json.dumps(data) if data else None
        connection.request("POST" if data else "GET", "/api/"+path, body,
                           {"Content-Type":"application/json"})
        response = connection.getresponse()
        if response.status != 200:
            raise SystemExit(f"Local service returned {response.status}. Use the recording.")
        return json.loads(response.read())
    finally:
        connection.close()


def generate(task):
    if task not in PROMPTS:
        raise SystemExit("Choose 11.3 or 16.2.")
    tags = local("tags")["models"]
    if not any(m["name"]==MODEL and m["digest"]==DIGEST for m in tags):
        raise SystemExit("Pinned local model unavailable. Use the recording.")
    body = dict(model=MODEL, stream=False, options=dict(temperature=0,seed=7,num_predict=120),
                messages=[dict(role="user",content=PROMPTS[task])])
    if task=="11.3":
        body["format"] = "json"
    reply = local("chat",body)
    usage = dict(user="local-reader", feature=task, model=MODEL, digest=DIGEST,
                 at=datetime.now(timezone.utc).isoformat(), cost_usd=0,
                 input_tokens=reply.get("prompt_eval_count"), output_tokens=reply.get("eval_count"))
    runs = ROOT/"runs"
    runs.mkdir(exist_ok=True)
    with (runs/"usage.jsonl").open("a") as log:
        print(json.dumps(usage),file=log)
    text = reply["message"]["content"].strip()
    if not text or reply.get("done_reason")!="stop":
        raise SystemExit("Incomplete candidate. Use the recording.")
    if task=="11.3":
        result = json.loads(text)
        if not isinstance(result,dict) or set(result)!={"plant","quote"} or not all(
            isinstance(v,str) and v for v in result.values()
        ):
            raise SystemExit("Invalid fields. Use the recording.")
    return dict(usage=usage,prompt=PROMPTS[task],response=text)


if __name__=="__main__":
    try:
        print(json.dumps(generate(sys.argv[1] if len(sys.argv)==2 else ""),indent=2))
    except (OSError,ValueError,KeyError) as exc:
        raise SystemExit("Local generation failed. Use the recording.") from exc
