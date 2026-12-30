"""A kinyerések pontozása a referenciához képest, egységesítés után.

Egységesítés: listaelemek a LEXICON szerinti fogalomra képezve (tőegyezés, kis-nagybetű nem számít);
intézménynév bármelyik elfogadott alakja; dátum ISO alakban; adag = szám + mértékegység (NE = IU = МЕ).
"""
import csv
import json
import re

from dataset import DOCS, LEXICON
from run_model import OUT, ROOT

FIELDS = ["org", "date", "drugs", "dose", "effects", "negated"]
LISTS = ["drugs", "effects", "negated"]


def concepts(text):
    low = str(text).casefold()
    found = set()
    for concept, variants in LEXICON.items():
        for v in [concept, *variants]:
            v = v.casefold()
            # a rövid tövek (asa, láz, mtx) csak szó elején számítanak
            if (re.search(r"(?<!\w)" + re.escape(v), low) if len(v) <= 4 else v in low):
                found.add(concept)
                break
    return found


def dose(text):
    low = str(text).casefold().replace(",", ".")
    units = {"mg": "mg", "мг": "mg", "g": "g", "г": "g", "iu": "iu", "ne": "iu", "ме": "iu", "units": "iu"}
    m = re.search(r"(\d+(?:\.\d+)?)\s*(mg|мг|iu|ne|ме|units|g|г)(?!\w)", low.replace("×", "x"))
    return (float(m.group(1)), units[m.group(2)]) if m else None


def score(gold, raw):
    """Mezőnként (helyes, hiányzó, téves) darabszám."""
    try:
        pred = json.loads(raw)
    except json.JSONDecodeError:
        pred = {}
    result, unknown = {}, []
    for field in FIELDS:
        value = pred.get(field)
        if field in LISTS:
            items = value if isinstance(value, list) else ([value] if value else [])
            got, wrong = set(), 0
            for item in items:
                found = concepts(item)
                if found & set(gold[field]):
                    got |= found & set(gold[field])
                elif str(item).strip():
                    wrong += 1
                    unknown.append((field, item))
            result[field] = (len(got), len(set(gold[field]) - got), wrong)
            continue
        if field == "org":
            ok = any(v.casefold() in str(value).casefold() for v in gold["org"])
        elif field == "date":
            ok = str(value).strip() == gold["date"]
        else:
            ok = dose(value) == dose(gold["dose"])
        result[field] = (1, 0, 0) if ok else (0, 1, 1 if value else 0)
        if not ok:
            unknown.append((field, value))
    return result, unknown


def prf(tp, fn, fp):
    p = tp / (tp + fp) if tp + fp else 0
    r = tp / (tp + fn) if tp + fn else 0
    return p, r, 2 * p * r / (p + r) if p + r else 0


def translation_missing(gold, translation):
    """A fordításban nem megtalálható referenciaelemek (fordítási hiba vagy a szótár hiánya: kézzel ellenőrizendő)."""
    present = concepts(translation)
    return sorted({c for f in LISTS for c in gold[f]} - present)


def load():
    return [json.loads(line) for line in OUT.read_text(encoding="utf-8").splitlines()]


def main():
    gold = {d["id"]: d["gold"] for d in DOCS}
    detail = []
    for r in load():
        result, unknown = score(gold[r["id"]], r["raw"])
        for field, (tp, fn, fp) in result.items():
            detail.append({"id": r["id"], "lang": r["lang"], "pipeline": r["pipeline"], "field": field,
                           "tp": tp, "fn": fn, "fp": fp})
        if unknown:
            print(r["id"], r["lang"], r["pipeline"], "eltérés:", unknown)
        if r["pipeline"] == "B":
            missing = translation_missing(gold[r["id"]], r["translation"])
            if missing:
                print(r["id"], r["lang"], "a fordításban nem található:", missing)
    with open(ROOT / "results" / "scores.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(detail[0]))
        writer.writeheader()
        writer.writerows(detail)
    for lang in ("hu", "bg"):
        for pipeline in "ABC":
            sel = [d for d in detail if d["lang"] == lang and d["pipeline"] == pipeline]
            p, r, f1 = prf(*(sum(d[k] for d in sel) for k in ("tp", "fn", "fp")))
            recs = [x for x in load() if x["lang"] == lang and x["pipeline"] == pipeline]
            print(f"{lang} {pipeline} n={len(recs)} P={p:.3f} R={r:.3f} F1={f1:.3f} "
                  f"idő={sum(x['seconds'] for x in recs) / max(len(recs), 1):.0f}s")


if __name__ == "__main__":
    main()
