"""Lefuttatja az A, B és C ábrakódokat, és magukból az ábra-objektumokból méri a stílust és az adatokat."""
import csv
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = json.loads((ROOT / "src" / "style.json").read_text(encoding="utf-8"))
D = json.loads((ROOT / "data" / "study.json").read_text(encoding="utf-8"))
NAMES = ["1_oszlop", "2_vonal", "3_pont", "4_hoterkep", "5_doboz", "6_folyamat"]


def inspect(fig, name):
    import numpy as np
    from matplotlib.colors import to_hex

    ax = fig.axes[0]
    title = next(t for t in (ax.title, ax._left_title, ax._right_title) if t.get_text() or t is ax._right_title)
    labels = [a.label for a in (ax.xaxis, ax.yaxis) if a.label.get_text()]
    ticks = ax.get_yticklabels() or ax.get_xticklabels()
    colors = set()
    for p in ax.patches:
        colors.add(to_hex(p.get_facecolor()))
    for line in ax.lines:
        colors.add(to_hex(line.get_color()))
    for c in ax.collections:
        if len(c.get_facecolor()) == 1:
            colors.add(to_hex(c.get_facecolor()[0]))
    allowed = {c.lower() for c in SPEC["palette"]}
    row = {
        "meret": "x".join(f"{v:g}" for v in fig.get_size_inches()),
        "cim_pt": title.get_fontsize() if title.get_text() else "",
        "tengely_pt": labels[0].get_fontsize() if labels and ax.axison else "",
        "beosztas_pt": ticks[0].get_fontsize() if ticks and ax.axison else "",
        "hatter": to_hex(ax.get_facecolor()),
        "betu": fig.texts[0].get_fontname() if fig.texts else title.get_fontname(),
        "keret_nelkul": not (ax.spines["top"].get_visible() or ax.spines["right"].get_visible()) if ax.axison else "",
        "palettabol": bool(colors & allowed) if name != "4_hoterkep" else (bool(ax.images or ax.collections) and (ax.images or ax.collections)[0].get_cmap().name == SPEC["sequential"]),
    }
    close = lambda a, b: np.shape(a) == np.shape(b) and np.allclose(a, b, atol=0.011)
    groups = list(D["water_use"].values())
    if name == "1_oszlop":
        ok = close([p.get_height() for p in ax.patches], D["yield_mean"])
    elif name == "2_vonal":
        ys = [line.get_ydata() for line in ax.lines]
        ok = all(any(close(y, ref) for y in ys) for ref in D["height"].values())
    elif name == "3_pont":
        ok = any(close(c.get_offsets(), np.c_[D["moisture"], D["plot_yield"]]) for c in ax.collections)
    elif name == "4_hoterkep":
        art = (ax.images or ax.collections)[0]
        ok = close(np.asarray(art.get_array()).reshape(-1), np.ravel(D["soil"])) and \
            [t.get_text() for t in ax.get_yticklabels()][:4] == D["depths"] and ax.get_xlim()[1] >= 4
    elif name == "5_doboz":
        flat = [np.asarray(line.get_ydata(), float) for line in ax.lines]
        ok = all(any(len(y) == 2 and close(y, [np.median(g)] * 2) for y in flat) for g in groups)
    else:
        shown = " ".join(t.get_text() for t in ax.texts).replace("\n", " ")
        ok = all(step in shown for step in D["workflow"])
    row["adat_helyes"] = bool(ok)
    return row


def child(script, target, name):
    import runpy

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.figure import Figure

    original = Figure.savefig
    result = {}

    def save(self, *args, **kwargs):
        self.canvas.draw()
        result.update(inspect(self, name), dpi=kwargs.get("dpi", "alap"))
        original(self, target, dpi=kwargs.get("dpi", "figure"))

    Figure.savefig = save
    plt.show = lambda *a, **k: None
    runpy.run_path(script, init_globals={"data": {}, "OUTPUT": target})
    print(json.dumps(result))


def main():
    rows = []
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
    for variant in ("A", "B"):
        out = ROOT / "output" / variant
        out.mkdir(parents=True, exist_ok=True)
        for name in NAMES:
            script = ROOT / "generated" / variant / f"{name}.py"
            with tempfile.TemporaryDirectory() as tmp:
                run = subprocess.run([sys.executable, __file__, "child", str(script), str(out / f"{name}.png"), name],
                                     capture_output=True, text=True, encoding="utf-8", cwd=tmp, env=env, timeout=120)
            row = {"valtozat": variant, "abra": name, "lefutott": run.returncode == 0}
            if run.returncode == 0:
                row.update(json.loads(run.stdout.strip().splitlines()[-1]))
            else:
                row["hiba"] = run.stderr.strip().splitlines()[-1][:160]
            rows.append(row)

    sys.path.insert(0, str(ROOT / "src"))
    import figures
    import matplotlib.pyplot as plt
    figures.apply("alap")
    for name in NAMES:
        fig, ax = plt.subplots()
        figures.FIGURES[name](ax)
        fig.canvas.draw()
        rows.append({"valtozat": "C", "abra": name, "lefutott": True, **inspect(fig, name), "dpi": SPEC["dpi"]})
        plt.close(fig)

    fields = ["valtozat", "abra", "lefutott", "adat_helyes", "meret", "dpi", "cim_pt", "tengely_pt",
              "beosztas_pt", "betu", "hatter", "keret_nelkul", "palettabol", "hiba"]
    (ROOT / "results").mkdir(exist_ok=True)
    with open(ROOT / "results" / "metrics.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, restval="")
        writer.writeheader()
        writer.writerows(rows)
    for r in rows:
        print({k: r.get(k) for k in fields if r.get(k, "") != ""})
    # sorozaton belüli egységesség: a leggyakoribb értéket hány ábra veszi fel (le nem futott ábra nem számít bele)
    for variant in "ABC":
        sel = [r for r in rows if r["valtozat"] == variant]
        scores = {}
        for key in ("meret", "dpi", "cim_pt", "tengely_pt", "beosztas_pt", "keret_nelkul"):
            values = [str(r[key]) for r in sel if r.get(key, "") != ""]
            scores[key] = f"{Counter(values).most_common(1)[0][1]}/{len(values)}" if values else "-"
        print(variant, "lefutott", sum(r["lefutott"] for r in sel), "adat", sum(r.get("adat_helyes") is True for r in sel), scores)


if __name__ == "__main__":
    if sys.argv[1:2] == ["child"]:
        child(*sys.argv[2:])
    else:
        main()
