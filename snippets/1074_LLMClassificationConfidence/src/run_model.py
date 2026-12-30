"""Osztályozás log-valószínűségekkel (A/B token) és külön szöveges bizonyosság-kérdés."""
import csv
import json
import math
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL = "gemma3:12b"
TASK = (
    "Feladat: döntsd el, hogy a szöveg beszámol-e ténylegesen megfigyelt gyógyszermellékhatásról.\n"
    "Nem számít: tagadott, feltételezett vagy csak lehetséges mellékhatás, illetve nem gyógyszer okozta tünet.\n"
)
PROMPT = TASK + "Válasz egyetlen betűvel: A = igen, B = nem.\n\nSzöveg: {text}\n\nVálasz:"
# ellenőrzés: felcserélt válaszbetűk (A = nem, B = igen)
SWAPPED = PROMPT.replace("A = igen, B = nem", "A = nem, B = igen")
VERBAL = TASK + ("Mennyire vagy biztos abban, hogy a válasz igen? Egyetlen egész számot írj 0 és 100 között.\n\n"
                 "Szöveg: {text}\n\nSzám:")


def call(prompt, num_predict, logprobs):
    body = {"model": MODEL, "prompt": prompt, "stream": False, "logprobs": logprobs,
            "options": {"temperature": 0, "seed": 1074, "num_predict": num_predict, "num_ctx": 2048}}
    if logprobs:
        body["top_logprobs"] = 20
    req = urllib.request.Request("http://localhost:11434/api/generate", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=3600) as r:
        return json.load(r)


if __name__ == "__main__":
    verbal, swap = "verbal" in sys.argv, "swap" in sys.argv
    with open(ROOT / "data" / "abstracts.csv", encoding="utf-8") as f:
        items = list(csv.DictReader(f))
    if verbal:  # minden harmadik teszt- és validációs példa, a futásidő miatt
        items = items[::3]
    out = ROOT / "results" / ("verbal.jsonl" if verbal else "logprobs_swap.jsonl" if swap else "logprobs.jsonl")
    out.parent.mkdir(exist_ok=True)
    done = {json.loads(line)["id"] for line in out.read_text(encoding="utf-8").splitlines()} if out.exists() else set()
    for item in items:
        if item["id"] in done:
            continue
        start = time.time()
        if verbal:
            data = call(VERBAL.format(text=item["text"]), 5, False)
            record = {"id": item["id"], "response": data["response"].strip()}
        else:
            data = call((SWAPPED if swap else PROMPT).format(text=item["text"]), 1, True)
            top = data["logprobs"][0]["top_logprobs"]
            values = {t["token"]: t["logprob"] for t in top}
            floor = min(values.values())
            record = {"id": item["id"], "response": data["response"],
                      "lp_a": values.get("A", floor), "lp_b": values.get("B", floor),
                      "a_missing": "A" not in values, "b_missing": "B" not in values,
                      "mass": sum(math.exp(values[t]) for t in ("A", "B") if t in values)}
        record["seconds"] = round(time.time() - start, 2)
        with open(out, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        print(item["id"], record["response"], record["seconds"], flush=True)
