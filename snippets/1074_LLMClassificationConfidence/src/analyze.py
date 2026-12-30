"""Küszöbválasztás a validációs halmazon, kiértékelés a teszthalmazon, ábrák.

A pontszám z = logp(A) - logp(B); a p = 1 / (1 + exp(-z)) a két osztályra normált valószínűség.
"""
import collections
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, average_precision_score, precision_recall_curve, roc_auc_score, roc_curve

ROOT = Path(__file__).resolve().parent.parent
IMAGE = ROOT / "image"
BLUE, ORANGE, GREEN, GREY = "#0072B2", "#E69F00", "#009E73", "#BBBBBB"


def load():
    with open(ROOT / "data" / "abstracts.csv", encoding="utf-8") as f:
        items = {r["id"]: r for r in csv.DictReader(f)}
    for line in open(ROOT / "results" / "logprobs.jsonl", encoding="utf-8"):
        r = json.loads(line)
        items[r["id"]].update(z=r["lp_a"] - r["lp_b"], mass=r["mass"], seconds=r["seconds"])
    for line in open(ROOT / "results" / "verbal.jsonl", encoding="utf-8"):
        r = json.loads(line)
        items[r["id"]]["verbal"] = int(r["response"])
    return list(items.values())


def split(items, name):
    sel = [r for r in items if r["split"] == name]
    return sel, np.array([int(r["label"]) for r in sel]), np.array([r["z"] for r in sel])


def metrics(y, z, t):
    pred = z >= t
    tp, fp = int((pred & (y == 1)).sum()), int((pred & (y == 0)).sum())
    fn, tn = int((~pred & (y == 1)).sum()), int((~pred & (y == 0)).sum())
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn)
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "accuracy": (tp + tn) / len(y), "precision": p, "recall": r,
            "f1": 2 * p * r / (p + r) if p + r else 0.0, "fpr": fp / (fp + tn), "fnr": fn / (fn + tp)}


def choose(y, z):
    values = np.unique(z)
    cuts = (values[:-1] + values[1:]) / 2
    scored = [(t, metrics(y, z, t)) for t in cuts]
    return {
        "alapértelmezett (p=0,5)": 0.0,
        "recall-központú": max(t for t, m in scored if m["recall"] >= 0.96),
        "F1-központú": max(scored, key=lambda s: (s[1]["f1"], -abs(s[0])))[0],
        "precision-központú": min(t for t, m in scored if m["precision"] >= 0.95),
    }


def prob(z):
    return 1 / (1 + np.exp(-z))


def save(fig, name):
    fig.savefig(IMAGE / name, dpi=170)
    plt.close(fig)


def main():
    items = load()
    val, yv, zv = split(items, "val")
    test, yt, zt = split(items, "test")
    thresholds = choose(yv, zv)
    low, high = sorted([thresholds["recall-központú"], thresholds["precision-központú"]])
    out = {"thresholds": {k: {"z": round(float(t), 3), "p": float(prob(t)), "val": metrics(yv, zv, t),
                              "test": metrics(yt, zt, t)} for k, t in thresholds.items()}}
    for name, y, z in [("val", yv, zv), ("test", yt, zt)]:
        p = prob(z)
        out[name] = {"n": len(y), "pos": int(y.sum()), "roc_auc": roc_auc_score(y, z),
                     "ap": average_precision_score(y, z), "brier": float(np.mean((p - y) ** 2))}
    bands = {}
    for name, lo, hi in [("küszöbök között", low, high),
                         ("0,1 < p < 0,9", float(np.log(1 / 9)), float(np.log(9)))]:
        for split_name, y, z in [("val", yv, zv), ("test", yt, zt)]:
            review = (z >= lo) & (z < hi)
            auto = ~review
            wrong = int(((z[auto] >= hi) != (y[auto] == 1)).sum())
            bands[f"{name} / {split_name}"] = {"lo_z": lo, "hi_z": hi, "review": int(review.sum()),
                                               "auto": int(auto.sum()), "auto_errors": wrong}
    out["bands"] = bands
    platt = LogisticRegression(C=1e6).fit(zv.reshape(-1, 1), yv)  # Platt-kalibráció, csak a validáción illesztve
    pc = platt.predict_proba(zt.reshape(-1, 1))[:, 1]
    out["platt"] = {"a": float(platt.coef_[0, 0]), "b": float(platt.intercept_[0]),
                    "brier_raw": float(np.mean((prob(zt) - yt) ** 2)), "brier": float(np.mean((pc - yt) ** 2)),
                    "logloss_raw": float(log_loss(yt, prob(zt))), "logloss": float(log_loss(yt, pc)),
                    "bins": [[int(m.sum()), float(pc[m].mean()), float(yt[m].mean())] for m in
                             (np.clip((pc * 5).astype(int), 0, 4) == b for b in range(5)) if m.any()]}
    sub = [r for r in test + val if "verbal" in r]
    y = [int(r["label"]) for r in sub]
    out["verbal"] = {"n": len(sub), "distinct": sorted({r["verbal"] for r in sub}),
                     "auc_verbal": roc_auc_score(y, [r["verbal"] for r in sub]),
                     "auc_logprob_same_items": roc_auc_score(y, [r["z"] for r in sub]),
                     "negatives_at_95": sum(r["verbal"] == 95 and r["label"] == "0" for r in sub),
                     "at_95": sum(r["verbal"] == 95 for r in sub)}
    cats = {}
    for r in test:
        c = cats.setdefault(r["category"], collections.Counter())
        for k, t in thresholds.items():
            c[k] += int((r["z"] >= t) != int(r["label"]))
    out["test_errors_by_category"] = cats
    out["test_high_confidence_errors"] = sum(1 for r in test if (prob(r["z"]) > 0.99 and r["label"] == "0") or (prob(r["z"]) < 0.01 and r["label"] == "1"))
    out["min_mass"] = min(r["mass"] for r in items)
    out["mean_seconds"] = float(np.mean([r["seconds"] for r in items]))
    out["worst"] = [(r["category"], r["label"], round(r["z"], 1), r["text"]) for r in
                    sorted(test, key=lambda r: -(r["z"] if r["label"] == "0" else -r["z"]))[:4]]
    (ROOT / "results" / "analysis.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))

    IMAGE.mkdir(exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "figure.constrained_layout.use": True})
    chosen = [("recall-központú", BLUE), ("F1-központú", ORANGE), ("precision-központú", GREEN)]

    for kind, filename in [("pr", "pr_gorbe.png"), ("roc", "roc_gorbe.png")]:
        fig, ax = plt.subplots(figsize=(4.6, 3.8))
        if kind == "pr":
            prec, rec, _ = precision_recall_curve(yt, zt)
            ax.step(rec, prec, where="post", color="#333333", label=f"AP = {out['test']['ap']:.3f}".replace(".", ","))
            ax.axhline(yt.mean(), ls=":", color=GREY, label="véletlen")
            ax.set(xlabel="Recall", ylabel="Precision")
            point = lambda m: (m["recall"], m["precision"])
        else:
            fpr, tpr, _ = roc_curve(yt, zt)
            ax.plot(fpr, tpr, color="#333333", label=f"AUC = {out['test']['roc_auc']:.3f}".replace(".", ","))
            ax.plot([0, 1], [0, 1], ls=":", color=GREY, label="véletlen")
            ax.set(xlabel="Hamis pozitív arány", ylabel="Recall")
            point = lambda m: (m["fpr"], m["recall"])
        for (name, color), marker in zip(chosen, "os^"):
            ax.plot(*point(out["thresholds"][name]["test"]), marker, color=color, ms=8, label=name)
        ax.set(xlim=(-0.02, 1.02), ylim=(0, 1.04))
        ax.legend(frameon=False, loc="lower left" if kind == "pr" else "lower right")
        save(fig, filename)

    fig, ax = plt.subplots(figsize=(7, 3.4))
    grid = np.linspace(-12, 12.5, 500)
    curves = [metrics(yt, zt, t) for t in grid]
    for key, color in [("precision", GREEN), ("recall", BLUE), ("f1", ORANGE)]:
        ax.plot(grid, [c[key] for c in curves], color=color, label=key.capitalize() if key != "f1" else "F1")
    for name, color in chosen:
        ax.axvline(thresholds[name], color=color, ls="--", lw=1)
    ax.set(xlabel="küszöb: z = logp(A) − logp(B)   (0 megfelel p = 0,5-nek)", ylabel="érték a teszthalmazon", ylim=(0, 1.05))
    ax.legend(frameon=False, loc="lower left")
    save(fig, "kuszob_gorbek.png")

    fig, axes = plt.subplots(2, 1, figsize=(7, 4.2), sharex=True)
    bins = np.linspace(-13, 13, 40)
    for ax, (title, y, z) in zip(axes, [("validációs halmaz", yv, zv), ("teszthalmaz", yt, zt)]):
        ax.hist([z[y == 0], z[y == 1]], bins=bins, stacked=True, color=[GREY, BLUE], label=["nem mellékhatás", "mellékhatás"])
        ax.axvspan(low, high, color=ORANGE, alpha=0.18, label="emberi ellenőrzés", zorder=0)
        ax.set(title=title, ylabel="szövegek száma")
    axes[0].legend(frameon=False, loc="upper center")
    axes[1].set_xlabel("z = logp(A) − logp(B)")
    save(fig, "pontszam_eloszlas.png")

    fig, axes = plt.subplots(1, 3, figsize=(8, 2.8))
    for ax, (name, _) in zip(axes, chosen):
        m = out["thresholds"][name]["test"]
        matrix = np.array([[m["tn"], m["fp"]], [m["fn"], m["tp"]]])
        ax.imshow(matrix, cmap="Blues", vmin=0, vmax=75)
        for (i, j), v in np.ndenumerate(matrix):
            ax.text(j, i, v, ha="center", va="center", fontsize=12, color="white" if v > 40 else "black")
        ax.set(title=name, xticks=[0, 1], xticklabels=["nem", "igen"], yticks=[0, 1], yticklabels=["nem", "igen"],
               xlabel="modell döntése")
    axes[0].set_ylabel("valós címke")
    save(fig, "tevesztesi_matrixok.png")

    fig, ax = plt.subplots(figsize=(4.4, 3.8))
    ax.plot([0, 1], [0, 1], ls=":", color=GREY)
    for p, color, marker, label, dy in [(prob(zt), BLUE, "o", "eredeti p", -10), (pc, ORANGE, "s", "Platt-kalibrált", 6)]:
        bins = np.clip((p * 5).astype(int), 0, 4)
        for b in range(5):
            if (bins == b).any():
                x, f = p[bins == b].mean(), yt[bins == b].mean()
                ax.plot(x, f, marker, color=color, ms=7, label=label)
                label = None
                ax.annotate(f"n={(bins == b).sum()}", (x, f), textcoords="offset points", xytext=(6, dy), fontsize=8)
    ax.legend(frameon=False, loc="upper left")
    ax.set(xlabel="a modell átlagos p értéke a sávban", ylabel="valódi pozitívok aránya", xlim=(-0.05, 1.12), ylim=(-0.05, 1.05))
    save(fig, "megbizhatosag.png")


if __name__ == "__main__":
    main()
