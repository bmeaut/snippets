"""Checks the quoted sources of the strict-prompt runs: is the quoted text really on the page that was named?
A quote counts as found if at least 90 % of its words (and all of its numbers) appear on that page."""
import json, re, subprocess, os, sys
PARTS = ["AS-IMU6", "BRX-3", "CVD-6X", "DX-IMU20"]
def norm(s):
    s = s.replace("−", "-").replace("–", "-").replace("µ", "u").replace("μ", "u").replace("²", "2").replace("×", "x")
    return re.sub(r"\s+", " ", s.lower())
PAGES = {p: [norm(subprocess.run(["pdftotext", "-layout", "-f", str(i), "-l", str(i), f"datasheets/{p}.pdf", "-"],
              capture_output=True, text=True).stdout) for i in range(1, 5)] for p in PARTS}
def check(part, src):
    pairs = re.findall(r'page\s*(\d+)[^"]*?"([^"]{2,})"', src or "", re.I)
    if not pairs: return "no_quote"
    worst = "ok"
    for pg, q in pairs:
        pg = int(pg)
        words = re.findall(r"[a-z0-9.+\-/]+", norm(q))
        if not words or not 1 <= pg <= 4: return "bad_page"
        sc = lambda t: sum(1 for w in words if w in t) / len(words)
        if sc(PAGES[part][pg - 1]) >= 0.9: continue
        if any(sc(t) >= 0.9 for t in PAGES[part]): worst = "wrong_page" if worst == "ok" else worst
        else: worst = "not_found"
    return worst
if __name__ == "__main__":
    out = []
    for rf in ["runs.json", "runs2.json"]:
        for r in json.load(open(rf)):
            if r["cond"] != "strict" or r.get("kind") == "scan": continue
            p = os.path.join(r["dir"], "result.json")
            if not os.path.exists(p): continue
            res = json.load(open(p))
            items = [(r["part"], res)] if r["part"] != "ALL" else [(k, res.get(k, {})) for k in PARTS]
            for part, sub in items:
                for f, e in sub.items():
                    if not isinstance(e, dict): continue
                    v = str(e.get("value", ""))
                    if re.search(r"not stated", v, re.I): continue
                    out.append(dict(run=r["id"], model=r["model"], part=part, field=f, verdict=check(part, e.get("source", "")), source=e.get("source", "")))
    json.dump(out, open("quote_checks.json", "w"), indent=1)
    from collections import Counter
    print(len(out), Counter(o["verdict"] for o in out))
    for m in ["haiku", "sonnet", "opus"]: print(m, Counter(o["verdict"] for o in out if o["model"] == m))
