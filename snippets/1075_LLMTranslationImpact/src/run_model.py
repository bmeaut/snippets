"""A: eredeti -> kinyerés; B: eredeti -> angol fordítás -> kinyerés; C: eredeti + fordítás -> kinyerés."""
import json
import time
import urllib.request
from pathlib import Path

from dataset import DOCS

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "outputs.jsonl"
MODEL = "gemma3:12b"
EXTRACT = (
    "Extract information from the medical text. Return only JSON with exactly these keys:\n"
    '{"org": "clinic, pharmacy or doctor name", "date": "YYYY-MM-DD", '
    '"drugs": ["every medication mentioned"], "dose": "single dose amount with unit", '
    '"effects": ["symptoms or adverse events that actually occurred as a reaction or finding"], '
    '"negated": ["symptoms or findings explicitly stated as absent"]}\n\nText:\n{text}'
)
HYBRID_HEADER = "The same text is given twice: original and English translation. The original is authoritative.\n\n"
TRANSLATE = "Translate the following medical text into English. Return only the translation.\n\n"


def call(prompt, as_json=False):
    body = {"model": MODEL, "prompt": prompt, "stream": False,
            "options": {"temperature": 0, "seed": 1075, "num_predict": 500, "num_ctx": 2048}}
    if as_json:
        body["format"] = "json"
    req = urllib.request.Request("http://localhost:11434/api/generate", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    start = time.time()
    with urllib.request.urlopen(req, timeout=3600) as r:
        return json.load(r)["response"].strip(), round(time.time() - start, 1)


def save(record):
    with open(OUT, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(record["id"], record["lang"], record["pipeline"], record["seconds"], flush=True)


if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    done = set()
    if OUT.exists():
        done = {(r["id"], r["lang"], r["pipeline"]) for r in map(json.loads, OUT.read_text(encoding="utf-8").splitlines())}
    for doc in DOCS:
        for lang in ("hu", "bg"):
            key = lambda p: (doc["id"], lang, p)
            base = {"id": doc["id"], "lang": lang}
            text = doc[lang]
            if key("A") not in done:
                raw, sec = call(EXTRACT.replace("{text}", text), True)
                save({**base, "pipeline": "A", "raw": raw, "seconds": sec, "calls": 1})
            translation, t_sec = call(TRANSLATE + text)
            if key("B") not in done:
                raw, sec = call(EXTRACT.replace("{text}", translation), True)
                save({**base, "pipeline": "B", "raw": raw, "translation": translation,
                      "seconds": round(sec + t_sec, 1), "calls": 2})
            if key("C") not in done:
                both = HYBRID_HEADER + "ORIGINAL:\n" + text + "\n\nENGLISH:\n" + translation
                raw, sec = call(EXTRACT.replace("{text}", both), True)
                save({**base, "pipeline": "C", "raw": raw, "seconds": round(sec + t_sec, 1), "calls": 2})
