"""CER, WER és strukturális mutatók a results/<módszer>/*.txt átiratokra."""
import csv
import json
import re
import time
import unicodedata
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
METHODS = ["pdf_text", "ocr", "llm_altalanos", "llm_szigoru", "hibrid"]


def extract_pdf_text():
    out = RES / "pdf_text"
    out.mkdir(parents=True, exist_ok=True)
    for pdf in sorted((ROOT / "data" / "pdf").glob("*.pdf")):
        start = time.time()
        text = pymupdf.open(pdf)[0].get_text()
        (out / f"{pdf.stem}.txt").write_text(text, encoding="utf-8")
        (out / f"{pdf.stem}.time").write_text(f"{time.time() - start:.3f}")


def normalize(text):
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"^```\w*$", "", text, flags=re.M)
    text = re.sub(r"(\*\*|^#+\s*|^\s*\|?[-: |]+\|[-: |]*$)", "", text, flags=re.M)
    text = text.replace("|", " ")
    return " ".join(text.split())


def distance(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def locate(block, text):
    """A blokk kezdőhelye és egyező karaktereinek aránya az átiratban."""
    parts = [m for m in SequenceMatcher(None, block, text, autojunk=False).get_matching_blocks() if m.size >= 8]
    if not parts:
        return None, 0.0
    longest = max(parts, key=lambda m: m.size)
    lo = max(0, longest.b - longest.a - 20)
    window = text[lo:lo + len(block) + 40]
    matched = sum(m.size for m in SequenceMatcher(None, block, window, autojunk=False).get_matching_blocks())
    return longest.b - longest.a, matched / len(block)


def evaluate(name, ref, raw):
    truth = normalize(" ".join(b["text"] for b in ref["blocks"]))
    if ref["table"]:
        # a táblázat a fejrész (2 blokk) után áll
        head = [b["text"] for b in ref["blocks"][:2]]
        cells = [" ".join(r) for r in ref["table"]]
        truth = normalize(" ".join(head + cells + [b["text"] for b in ref["blocks"][2:]]))
    hyp = normalize(raw)
    tw, hw = truth.split(), hyp.split()
    found = [locate(normalize(b["text"]), hyp) for b in ref["blocks"]]
    positions = [p for p, score in found if score >= 0.5]
    pairs = list(zip(positions, positions[1:]))
    words = lambda s: Counter(re.findall(r"\w+", s.lower()))
    row = {
        "dokumentum": name,
        "CER": distance(truth, hyp) / len(truth),
        "WER": distance(tw, hw) / len(tw),
        "sorrend": sum(a < b for a, b in pairs) / len(pairs) if pairs else 0.0,
        "blokk": sum(score >= 0.95 for _, score in found) / len(found),
        "hianyzo_szo": sum((words(truth) - words(hyp)).values()),
        "tobblet_szo": sum((words(hyp) - words(truth)).values()),
        "tabla_sor": "",
    }
    if ref["table"]:
        lines = [" ".join(line.replace("|", " ").split()) for line in raw.splitlines()]
        row["tabla_sor"] = sum(any(" ".join(r) in line for line in lines) for r in ref["table"]) / len(ref["table"])
    return row


if __name__ == "__main__":
    extract_pdf_text()
    reference = json.loads((ROOT / "data" / "reference.json").read_text(encoding="utf-8"))
    rows = []
    for method in METHODS:
        for name, ref in reference.items():
            path = RES / method / f"{name}.txt"
            if not path.exists():
                continue
            row = {"modszer": method, **evaluate(name, ref, path.read_text(encoding="utf-8-sig"))}
            timing = path.with_suffix(".time")
            row["ido_s"] = float(timing.read_text()) if timing.exists() else ""
            rows.append(row)
    with open(RES / "metrics.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    for method in METHODS:
        sel = [r for r in rows if r["modszer"] == method]
        if sel:
            mean = lambda k: sum(r[k] for r in sel) / len(sel)
            print(f"{method:14} n={len(sel)} CER={mean('CER'):.3f} WER={mean('WER'):.3f} sorrend={mean('sorrend'):.2f} "
                  f"blokk={mean('blokk'):.2f} többlet={sum(r['tobblet_szo'] for r in sel)} hiány={sum(r['hianyzo_szo'] for r in sel)}")
