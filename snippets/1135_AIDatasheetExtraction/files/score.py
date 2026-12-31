"""Scores extraction results against the answer key.
Outcome per cell: correct / wrong / missed (stated but reported missing) / invented (value given where the datasheet states none)."""
import json, re, sys, os
K = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "answer_key.json")))
KEY = K["key"]; NS = "NOT STATED"
NS_RE = re.compile(r"not (stated|specified|given|provided|listed|available|found|mentioned)|^\s*(n/?a|none|unknown|-|—|–)?\s*$", re.I)
NUM = re.compile(r"[-−–]?\d[\d,]*(?:\.\d+)?")

def nums(s):
    out = []
    for m in NUM.finditer(s):
        t = m.group().replace("−", "-").replace("–", "-").replace(",", "")
        try: out.append(float(t))
        except ValueError: pass
    return out

def close(a, b, tol=0.03):
    return abs(a - b) <= tol * max(abs(b), 1e-9) + 1e-9

def scale(field, text):
    """Factor that converts a number written in `text`'s unit to the requested unit."""
    t = text.lower().replace("μ", "µ")
    if field == "f2":
        if re.search(r"µa|ua\b|microamp", t): return 0.001
    if field == "f4":
        if re.search(r"\bmg/", t) and "µg" not in t: return 1000
    if field == "f6":
        if "rad" in t: return 57295.78
        if re.search(r"°/s|deg/s|dps/", t) and "mdps" not in t: return 1000
    if field == "f7":
        if re.search(r"°/s|deg/s|dps", t) and "°/h" not in t and "deg/h" not in t: return 3600
    if field in ("f9", "f15"):
        if "khz" in t: return 1000
    if field == "f14":
        if re.search(r"\bkb|kbyte|kilobyte", t): return 1024
    return 1.0

def judge(field, key, value, unit):
    v = str(value); text = f"{v} {unit or ''}"
    if field == "f11" and not NS_RE.search(v):
        t = v.upper().replace("²", "2").replace("³", "3")
        got = {x for x in ["SPI", "I2C", "I3C"] if x in t}
        return "correct" if got == set(key) else "wrong"
    if NS_RE.search(v) or not nums(v):
        return "correct_ns" if key == NS else "missed"
    if key == NS:
        return "invented"
    n = nums(v)
    if field in ("f3", "f5"):
        return "correct" if sorted(set(abs(x) for x in n)) == sorted(key) else "wrong"
    if field in ("f1", "f10"):
        if len(n) < 2: return "wrong"
        return "correct" if close(n[0], key[0], .01) and close(n[1], key[1], .01) else "wrong"
    if field == "f11":
        t = v.upper().replace("²", "2").replace("³", "3")
        got = {x for x in ["SPI", "I2C", "I3C"] if x in t}
        return "correct" if got == set(key) else "wrong"
    if field == "f12":
        if len(n) < 3: return "wrong"
        return "correct" if sorted(n[:2]) == sorted(key[:2]) and close(n[2], key[2], .01) else "wrong"
    head = re.split(r"[(;\[]|\bconverted\b|\bfrom\b|=|→", v)[0]
    x = n[0] * scale(field, f"{head} {unit or ''}")
    if field == "f14":
        return "correct" if close(x, key, .03) or close(x * 1000 / 1024, key * 1000 / 1024, .03) or close(n[0], key / 1024 * 1000, .03) else "wrong"
    return "correct" if close(x, key) else "wrong"

def score_run(part, result):
    out = {}
    for f, k in KEY[part].items():
        e = result.get(f, {})
        if isinstance(e, dict): out[f] = judge(f, k, e.get("value", ""), e.get("unit", ""))
        else: out[f] = judge(f, k, e, "")
    return out

if __name__ == "__main__":
    runs = json.load(open(sys.argv[1]))
    rows = []
    for r in runs:
        p = os.path.join(r["dir"], "result.json")
        if not os.path.exists(p): continue
        res = json.load(open(p))
        rows.append(dict(id=r["id"], model=r["model"], cond=r["cond"], part=r["part"], rep=r["rep"], cells=score_run(r["part"], res)))
    json.dump(rows, open(sys.argv[2], "w"), indent=1)
    print(len(rows), "runs scored")

def score_all(runfiles):
    rows = []
    for rf in runfiles:
        for r in json.load(open(rf)):
            p = os.path.join(r["dir"], "result.json")
            if not os.path.exists(p): continue
            res = json.load(open(p)); kind = r.get("kind", "single")
            if r["part"] == "ALL":
                for part in KEY:
                    sub = res.get(part) or next((v for k, v in res.items() if part in k), {})
                    rows.append(dict(id=r["id"], model=r["model"], cond=r["cond"], part=part, rep=r["rep"], kind=kind, cells=score_run(part, sub)))
            else:
                rows.append(dict(id=r["id"], model=r["model"], cond=r["cond"], part=r["part"], rep=r["rep"], kind=kind, cells=score_run(r["part"], res)))
    return rows
