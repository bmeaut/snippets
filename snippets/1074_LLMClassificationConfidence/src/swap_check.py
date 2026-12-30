"""Címkesorrend-ellenőrzés: eredeti (A = igen) és felcserélt (A = nem, B = igen) válaszbetűk."""
import collections
import json

from sklearn.metrics import average_precision_score, roc_auc_score

from analyze import ROOT, choose, load, metrics, split

items = load()
swap = {r["id"]: r for r in map(json.loads, open(ROOT / "results" / "logprobs_swap.jsonl", encoding="utf-8"))}
other = [{**r, "z": swap[r["id"]]["lp_b"] - swap[r["id"]]["lp_a"]} for r in items]  # most a B jelenti az igent
out = {"missing": sum(r["a_missing"] or r["b_missing"] for r in swap.values()),
       "min_mass": min(r["mass"] for r in swap.values())}
_, yv, zv = split(items, "val")
original_cuts = choose(yv, zv)
for name, data in [("eredeti", items), ("felcserélt", other)]:
    _, y, z = split(data, "test")
    _, v_y, v_z = split(data, "val")
    out[name] = {"roc_auc": roc_auc_score(y, z), "ap": average_precision_score(y, z),
                 "p05": metrics(y, z, 0.0),
                 "eredeti_kuszobokkel": {k: metrics(y, z, t) for k, t in original_cuts.items()},
                 "uj_kuszobok": {k: {"z": float(t), **metrics(y, z, t)} for k, t in choose(v_y, v_z).items()}}
changed = [(a["category"], a["label"], a["z"] > 0) for a, b in zip(items, other) if (a["z"] >= 0) != (b["z"] >= 0)]
out["changed_at_p05"] = len(changed)
out["changed_by"] = dict(collections.Counter(f"{c}/{'igen->nem' if yes else 'nem->igen'}" for c, _, yes in changed))
(ROOT / "results" / "swap.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
