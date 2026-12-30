"""C változat: minden ábra a style.json-ból örökli a megjelenést.

Használat: python figures.py [változat ...]   (alap, prezentacio, sotet, paletta)
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data" / "study.json").read_text(encoding="utf-8"))
BASE = json.loads((Path(__file__).parent / "style.json").read_text(encoding="utf-8"))

# Egy stílusváltozat csak az alaptól való eltérést írja le.
VARIANTS = {
    "alap": {},
    "prezentacio": {"size": {"title": 15, "label": 13, "tick": 12, "legend": 12}, "line_width": 2.8, "marker_size": 7},
    "sotet": {"background": "#14181F", "foreground": "#EDEDED", "grid": "#343B47",
              "palette": ["#56B4E9", "#F0C24B", "#3DD6A3"]},
    "paletta": {"palette": ["#5E3C99", "#D95F02", "#1B9E77"], "sequential": "cividis"},
}
S = dict(BASE)


def apply(variant):
    S.clear()
    S.update({**BASE, **VARIANTS[variant]})
    fg, bg, size = S["foreground"], S["background"], S["size"]
    plt.rcdefaults()
    plt.rcParams.update({
        "font.family": S["font"], "font.size": size["tick"],
        "axes.titlesize": size["title"], "axes.titleweight": "bold", "axes.titlelocation": "left",
        "axes.labelsize": size["label"], "xtick.labelsize": size["tick"], "ytick.labelsize": size["tick"],
        "legend.fontsize": size["legend"], "legend.frameon": False,
        "lines.linewidth": S["line_width"], "lines.markersize": S["marker_size"],
        "figure.facecolor": bg, "axes.facecolor": bg, "savefig.facecolor": bg,
        "text.color": fg, "axes.labelcolor": fg, "axes.edgecolor": fg, "xtick.color": fg, "ytick.color": fg,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "axes.grid.axis": "y", "grid.color": S["grid"], "axes.axisbelow": True,
        "axes.prop_cycle": plt.cycler(color=S["palette"]),
        "figure.figsize": S["figsize"], "figure.constrained_layout.use": True,
    })


def bar(ax):
    ax.bar(D["groups"], D["yield_mean"], yerr=D["yield_sd"], color=S["palette"], capsize=3,
           error_kw={"ecolor": S["foreground"]})
    ax.set(title="Terméshozam kezelésenként", ylabel="Hozam (t/ha), átlag ± SD")


def line(ax):
    for (name, values), marker in zip(D["height"].items(), "os^"):
        ax.plot(D["weeks"], values, marker=marker, label=name)
    ax.set(title="Növénymagasság", xlabel="Hét", ylabel="Magasság (cm)", xticks=D["weeks"])
    ax.legend(loc="upper left")


def scatter(ax):
    x, y = np.array(D["moisture"]), np.array(D["plot_yield"])
    ax.scatter(x, y, s=S["marker_size"] ** 2, color=S["palette"][0], label="parcella")
    k, b = np.polyfit(x, y, 1)
    xs = np.array([x.min(), x.max()])
    ax.plot(xs, k * xs + b, color=S["palette"][1], label=f"illesztés: {k:.2f} t/ha/%")
    ax.set(title="Talajnedvesség és hozam", xlabel="Talajnedvesség (térf.%)", ylabel="Hozam (t/ha)")
    ax.legend(loc="upper left")


def heatmap(ax):
    values = np.array(D["soil"])
    image = ax.imshow(values, cmap=S["sequential"], aspect="auto")
    ax.set(title="Talajnedvesség mélység szerint", xticks=range(5), xticklabels=D["months"],
           yticks=range(4), yticklabels=D["depths"])
    ax.grid(False)
    for (i, j), v in np.ndenumerate(values):
        dark = v < values.min() + 0.55 * np.ptp(values)
        ax.text(j, i, f"{v:.0f}", ha="center", va="center", color="white" if dark else "black")
    ax.figure.colorbar(image, ax=ax, label="térf.%")


def box(ax):
    parts = ax.boxplot(list(D["water_use"].values()), tick_labels=D["groups"], patch_artist=True,
                       medianprops={"color": "black", "linewidth": S["line_width"]},
                       whiskerprops={"color": S["foreground"]}, capprops={"color": S["foreground"]},
                       flierprops={"markeredgecolor": S["foreground"]})
    for patch, color in zip(parts["boxes"], S["palette"]):
        patch.set_facecolor(color)
    ax.set(title="Vízfelhasználás", ylabel="Víz (mm/szezon)")


def flow(ax):
    ax.axis("off")
    ax.set(xlim=(0, 10), ylim=(0, 10))
    ax.set_title("A szenzoros öntözés folyamata")
    spots = [(1.7, 7.5), (5, 7.5), (8.3, 7.5), (6.6, 3), (3.4, 3)]
    boxes = []
    for (x, y), label in zip(spots, D["workflow"]):
        boxes.append(ax.add_patch(FancyBboxPatch((x - 1.3, y - 0.9), 2.6, 1.8, boxstyle="round,pad=0.05",
                     facecolor=S["background"], edgecolor=S["palette"][0], linewidth=S["line_width"])))
        ax.text(x, y, label.replace(" ", "\n"), ha="center", va="center", fontsize=S["size"]["tick"])
    for i, start in enumerate(spots):
        j = (i + 1) % len(spots)
        ax.annotate("", spots[j], start, arrowprops={"arrowstyle": "->", "color": S["foreground"],
                                                     "patchA": boxes[i], "patchB": boxes[j]})


def histogram(ax):
    """A utólag hozzáadott hetedik ábra: csak a tartalmat írja le, stílust nem."""
    ax.hist(D["plot_yield"], bins=10, color=S["palette"][2], edgecolor=S["background"])
    ax.set(title="Parcellahozamok eloszlása", xlabel="Hozam (t/ha)", ylabel="Parcellák száma")


FIGURES = {"1_oszlop": bar, "2_vonal": line, "3_pont": scatter, "4_hoterkep": heatmap,
           "5_doboz": box, "6_folyamat": flow, "7_hisztogram": histogram}


def render(variant):
    apply(variant)
    out = ROOT / "output" / f"C_{variant}"
    out.mkdir(parents=True, exist_ok=True)
    for name, draw in FIGURES.items():
        fig, ax = plt.subplots()
        draw(ax)
        fig.savefig(out / f"{name}.{S['format']}", dpi=S["dpi"])
        plt.close(fig)


if __name__ == "__main__":
    for variant in sys.argv[1:] or VARIANTS:
        render(variant)
