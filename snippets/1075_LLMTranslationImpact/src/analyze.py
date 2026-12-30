"""Páros elemzés (A és B), hibatípusok, számok megőrzése és az ábrák. Az evaluate.py szabályait használja."""
import json
import re
from collections import Counter

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch

from dataset import DOCS
from evaluate import FIELDS, LISTS, concepts, dose, load, prf, score
from run_model import ROOT

GOLD = {d["id"]: d["gold"] for d in DOCS}
IMAGE = ROOT / "image"
BLUE, ORANGE, GREEN, GREY = "#0072B2", "#E69F00", "#009E73", "#BBBBBB"
LANG = {"hu": "magyar", "bg": "bolgár"}
PIPE = {"A": "A: eredeti", "B": "B: fordítás", "C": "C: mindkettő"}
FIELD = {"org": "intézmény/orvos", "date": "dátum", "drugs": "gyógyszer", "dose": "adag",
         "effects": "fellépett tünet", "negated": "tagadott tünet"}


def elements(record):
    """Referenciaelemenként: sikerült-e."""
    gold, pred = GOLD[record["id"]], json.loads(record["raw"])
    out = {}
    for field in FIELDS:
        if field in LISTS:
            items = pred.get(field) or []
            got = set().union(*(concepts(i) for i in (items if isinstance(items, list) else [items])))
            for c in gold[field]:
                out[(field, c)] = c in got
        else:
            out[(field, "")] = score(gold, record["raw"])[0][field][0] == 1
    return out


def error_types(record):
    gold, pred = GOLD[record["id"]], json.loads(record["raw"])
    result, _ = score(gold, record["raw"])
    flips = sum(1 for i in (pred.get("effects") or []) if concepts(i) & set(gold["negated"]))
    return Counter({
        "tagadott tünet fellépettként": flips,
        "egyéb téves listaelem": sum(result[f][2] for f in LISTS) - flips,
        "hiányzó listaelem": sum(result[f][1] for f in LISTS),
        "hibás név, dátum vagy adag": sum(result[f][1] for f in ("org", "date", "dose")),
    })


def numbers(text):
    return Counter(re.findall(r"\d+", text))


def save(fig, name):
    fig.savefig(IMAGE / name, dpi=170)
    plt.close(fig)


def main():
    records = load()
    by = {(r["id"], r["lang"], r["pipeline"]): r for r in records}
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "figure.constrained_layout.use": True})
    IMAGE.mkdir(exist_ok=True)
    stats = {"f1": {}, "paired": {}, "errors": {}, "numbers_lost": [], "literal": {}}

    for lang in LANG:
        for p in PIPE:
            sel = [by[(d["id"], lang, p)] for d in DOCS]
            totals = np.sum([np.sum(list(score(GOLD[r["id"]], r["raw"])[0].values()), axis=0) for r in sel], axis=0)
            stats["f1"][f"{lang}-{p}"] = [round(float(v), 3) for v in prf(*totals)]
            stats["errors"][f"{lang}-{p}"] = dict(sum((error_types(r) for r in sel), Counter()))
            # a kinyert listaelemek hány %-a szerepel szó szerint az eredeti szövegben
            items = [(i, next(d for d in DOCS if d["id"] == r["id"])[lang]) for r in sel
                     for f in LISTS for i in (json.loads(r["raw"]).get(f) or [])]
            stats["literal"][f"{lang}-{p}"] = round(sum(str(i).casefold() in t.casefold() for i, t in items) / len(items), 2)
        cats = Counter()
        for d in DOCS:
            a, b = elements(by[(d["id"], lang, "A")]), elements(by[(d["id"], lang, "B")])
            for key in a:
                cats[(a[key], b[key])] += 1
                if a[key] != b[key]:
                    print(lang, d["id"], key, "csak A" if a[key] else "csak B")
        stats["paired"][lang] = [cats[(True, True)], cats[(True, False)], cats[(False, True)], cats[(False, False)]]
        for d in DOCS:
            lost = numbers(d[lang]) - numbers(by[(d["id"], lang, "B")]["translation"])
            if lost:
                stats["numbers_lost"].append([lang, d["id"], dict(lost)])

    # 1. folyamatábra
    fig, ax = plt.subplots(figsize=(8, 2.8))
    ax.axis("off")
    ax.set(xlim=(0, 10), ylim=(0, 4))
    def box(x, y, text, color):
        return ax.add_patch(FancyBboxPatch((x - 0.95, y - 0.38), 1.9, 0.76, boxstyle="round,pad=0.03",
                                           fc="white", ec=color, lw=1.6)), ax.text(x, y, text, ha="center", va="center")
    src = box(1.1, 2, "eredeti szöveg\n(magyar / bolgár)", "#444444")[0]
    tr = box(4.3, 1.1, "gépi fordítás\nangolra", ORANGE)[0]
    ex_a = box(7.9, 3.3, "A: kinyerés", BLUE)[0]
    ex_b = box(7.9, 1.1, "B: kinyerés", ORANGE)[0]
    ex_c = box(7.9, 2.2, "C: kinyerés", GREEN)[0]
    for start, end, color in [(src, ex_a, BLUE), (src, tr, ORANGE), (tr, ex_b, ORANGE), (src, ex_c, GREEN), (tr, ex_c, GREEN)]:
        ax.annotate("", (end.get_x() + 0.95, end.get_y() + 0.38), (start.get_x() + 0.95, start.get_y() + 0.38),
                    arrowprops={"arrowstyle": "->", "color": color, "lw": 1.4, "patchA": start, "patchB": end})
    save(fig, "folyamat.png")

    # 2. F1 nyelv és eljárás szerint
    fig, ax = plt.subplots(figsize=(6, 3.2))
    x = np.arange(2)
    for k, (p, color) in enumerate(zip(PIPE, (BLUE, ORANGE, GREEN))):
        values = [stats["f1"][f"{lang}-{p}"][2] for lang in LANG]
        bars = ax.bar(x + (k - 1) * 0.26, values, 0.24, label=PIPE[p], color=color)
        ax.bar_label(bars, labels=[f"{v:.2f}".replace(".", ",") for v in values], padding=2)
    ax.set(xticks=x, xticklabels=LANG.values(), ylim=(0, 1.12), ylabel="F1")
    ax.legend(ncols=3, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    save(fig, "f1_nyelv.png")

    # 3. mezőnkénti F1
    keys = [f"{lang}-{p}" for lang in LANG for p in PIPE]
    matrix = np.array([[prf(*np.sum([score(GOLD[d["id"]], by[(d["id"], k[:2], k[3])]["raw"])[0][f] for d in DOCS], axis=0))[2]
                        for k in keys] for f in FIELDS])
    fig, ax = plt.subplots(figsize=(7, 3.4))
    image = ax.imshow(matrix, cmap="viridis", vmin=0.5, vmax=1, aspect="auto")
    ax.set(xticks=range(6), xticklabels=[f"{LANG[k[:2]]}\n{k[3]}" for k in keys],
           yticks=range(len(FIELDS)), yticklabels=[FIELD[f] for f in FIELDS])
    for (i, j), v in np.ndenumerate(matrix):
        ax.text(j, i, f"{v:.2f}".replace(".", ","), ha="center", va="center", color="black" if v > 0.82 else "white")
    fig.colorbar(image, ax=ax, label="F1")
    save(fig, "mezo_f1.png")

    # 4. hibatípusok és 5. páros kategóriák
    fig, ax = plt.subplots(figsize=(7.5, 3.2))
    left = np.zeros(6)
    for name, color in zip(["tagadott tünet fellépettként", "egyéb téves listaelem", "hiányzó listaelem",
                            "hibás név, dátum vagy adag"], ["#D55E00", ORANGE, BLUE, GREY]):
        values = np.array([stats["errors"][k].get(name, 0) for k in keys])
        ax.barh(range(6), values, left=left, label=name, color=color)
        left += values
    ax.set(yticks=range(6), yticklabels=[f"{LANG[k[:2]]} {k[3]}" for k in keys], xlabel="hibák száma (10 szövegen)")
    for row in np.flatnonzero(left == 0):
        ax.text(0.04, row, "nincs hiba", va="center")
    ax.invert_yaxis()
    ax.legend(ncols=2, frameon=False, loc="lower center", bbox_to_anchor=(0.45, 1.0))
    save(fig, "hibatipusok.png")

    fig, ax = plt.subplots(figsize=(7.5, 2.4))
    names = ["mindkettő helyes", "csak az eredeti (A)", "csak a fordított (B)", "mindkettő hibás"]
    for i, lang in enumerate(LANG):
        start = 0
        for value, name, color in zip(stats["paired"][lang], names, [GREY, BLUE, ORANGE, "#444444"]):
            ax.barh(i, value, left=start, color=color, label=name if i == 0 else None)
            if value:
                ax.text(start + value / 2, i, value, ha="center", va="center", color="black" if color in (GREY, ORANGE) else "white")
            start += value
    ax.set(yticks=range(2), yticklabels=LANG.values(), xlabel="referenciaelemek száma")
    ax.invert_yaxis()
    ax.legend(ncols=4, frameon=False, loc="lower center", bbox_to_anchor=(0.45, 1.0), fontsize=8)
    save(fig, "paros.png")

    # 6. példák: eredeti, fordítás, két kinyerés
    fig, axes = plt.subplots(3, 1, figsize=(9, 5))
    examples = [("d07", "hu", "effects", "Magas káliumszint nem igazolódott.", "Elevated potassium levels were not confirmed."),
                ("d02", "hu", "negated", "Lázas nem volt, fejfájásról nem számolt be.", "He was afebrile and denied headache."),
                ("d05", "bg", "org", "в клиника „Тисабряг“", "at the \"Tiszaegrzég\" clinic")]
    for ax, (doc, lang, field, original, translated) in zip(axes, examples):
        assert original in next(d for d in DOCS if d["id"] == doc)[lang] and translated in by[(doc, lang, "B")]["translation"]
        ax.axis("off")
        a, b = (json.loads(by[(doc, lang, p)]["raw"])[field] for p in "AB")
        for y, label, value, color in [(0.85, "eredeti", original, "black"), (0.6, "fordítás", translated, "black"),
                                       (0.35, f"A – {FIELD[field]}", a, BLUE), (0.1, f"B – {FIELD[field]}", b, "#D55E00")]:
            ax.text(0, y, label, color=color, fontweight="bold", transform=ax.transAxes)
            ax.text(0.2, y, value if isinstance(value, str) else ", ".join(value), color=color, transform=ax.transAxes)
    save(fig, "peldak.png")

    (ROOT / "results" / "analysis.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == "__main__":
    main()
