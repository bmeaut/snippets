"""A snippet ábrái: összehasonlító montázs, stíluslap, stílusváltozatok, diaoldal. A measure.py után futtatandó."""
import csv

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

import figures
from figures import FIGURES, ROOT, S

IMAGE = ROOT / "image"
NAMES = ["1_oszlop", "2_vonal", "3_pont", "4_hoterkep", "5_doboz", "6_folyamat"]
TITLES = ["oszlop", "vonal", "pont", "hőtérkép", "doboz", "folyamat"]


def rows():
    with open(ROOT / "results" / "metrics.csv", encoding="utf-8") as f:
        return {(r["valtozat"], r["abra"]): r for r in csv.DictReader(f)}


def save(fig, name):
    fig.savefig(IMAGE / name, dpi=170)
    plt.close(fig)


def cell(ax, path, note=""):
    ax.set_xticks([])
    ax.set_yticks([])
    ax.grid(False)
    ax.set_box_aspect(2 / 3)
    ax.set_anchor("N")
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("#BBBBBB")
    if path and path.exists():
        ax.imshow(plt.imread(path))
    else:
        ax.set_facecolor("#F4F4F4")
        ax.text(0.5, 0.5, note, ha="center", va="center", transform=ax.transAxes, fontsize=8, wrap=True)


def montage():
    figures.apply("alap")
    data = rows()
    labels = ["A: külön utasítások", "B: közös stílusleírás", "C: központi stílusfájl"]
    fig, axes = plt.subplots(3, 6, figsize=(15, 6.6))
    for r, variant in enumerate("ABC"):
        for c, name in enumerate(NAMES):
            folder = "C_alap" if variant == "C" else variant
            ok = data[(variant, name)]["lefutott"] == "True"
            path = ROOT / "output" / folder / f"{name}.png" if ok else None
            cell(axes[r, c], path, "a generált kód\nnem futott le")
            if r == 0:
                axes[r, c].set_title(TITLES[c], loc="center")
        axes[r, 0].set_ylabel(labels[r], fontweight="bold")
    save(fig, "harom_sorozat.png")


def pairs():
    """Ugyanaz az adat kétféleképpen: ahol a generált ábra lefutott, de hibás vagy eltérő."""
    figures.apply("alap")
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.6))
    for r, (bad, name, text) in enumerate([("B", "4_hoterkep", "B: felcserélt tengelyek"),
                                           ("A", "2_vonal", "A: alapértelmezett stílus")]):
        cell(axes[r, 0], ROOT / "output" / bad / f"{name}.png", "nem futott le")
        axes[r, 0].set_title(text)
        cell(axes[r, 1], ROOT / "output" / "C_alap" / f"{name}.png")
        axes[r, 1].set_title("C: központi stílus")
    save(fig, "elotte_utana.png")


def style_guide():
    figures.apply("alap")
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 3.4), width_ratios=[1.1, 1])
    for ax in (left, right):
        ax.axis("off")
        ax.set(xlim=(0, 1), ylim=(0, 1))
    left.set_title("Színek és kontraszt a fehér háttérhez")
    for i, color in enumerate(S["palette"]):
        y = 0.72 - i * 0.28
        left.add_patch(Rectangle((0, y), 0.22, 0.2, color=color))
        left.text(0.26, y + 0.1, f"{color}   {contrast(color, S['background']):.1f} : 1", va="center", fontsize=11)
    right.set_title("Betűméretek és vonalak")
    size = S["size"]
    for y, text, points in [(0.8, "Cím", size["title"]), (0.62, "Tengelyfelirat", size["label"]),
                            (0.46, "Beosztás, jelmagyarázat", size["tick"])]:
        right.text(0, y, f"{text}: {points} pt", fontsize=points, fontweight="bold" if text == "Cím" else "normal")
    right.plot([0, 0.35], [0.27, 0.27], color=S["foreground"], linewidth=S["line_width"], marker="o")
    right.text(0.4, 0.27, f"vonal {S['line_width']} pt, jelölő {S['marker_size']} pt", va="center")
    right.text(0, 0.08, f"{S['font']} · {S['figsize'][0]} × {S['figsize'][1]} hüvelyk · {S['dpi']} dpi")
    save(fig, "stiluslap.png")


def contrast(a, b):
    def luminance(color):
        channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]
    high, low = sorted([luminance(a), luminance(b)], reverse=True)
    return (high + 0.05) / (low + 0.05)


def variants():
    figures.apply("alap")
    names = {"alap": "alap", "prezentacio": "prezentáció", "sotet": "sötét", "paletta": "új paletta"}
    fig, axes = plt.subplots(2, 4, figsize=(13, 4.6))
    for c, (key, label) in enumerate(names.items()):
        for r, name in enumerate(["2_vonal", "4_hoterkep"]):
            cell(axes[r, c], ROOT / "output" / f"C_{key}" / f"{name}.png")
        axes[0, c].set_title(label, loc="center")
    save(fig, "stilusvaltozatok.png")


def slide():
    figures.apply("prezentacio")
    fig = plt.figure(figsize=(13.33, 7.5))
    grid = fig.add_gridspec(2, 3, height_ratios=[1.25, 1])
    fig.suptitle("Szenzoros öntözés: nagyobb hozam, kevesebb víz (szintetikus adat)", fontsize=22, fontweight="bold")
    for position, name in [(grid[0, 0], "1_oszlop"), (grid[0, 1], "5_doboz"), (grid[0, 2], "2_vonal"),
                           (grid[1, :], "6_folyamat")]:
        FIGURES[name](fig.add_subplot(position))
    fig.savefig(IMAGE / "diaoldal.png", dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    IMAGE.mkdir(exist_ok=True)
    montage()
    pairs()
    style_guide()
    variants()
    slide()
    print({c: round(contrast(c, "#FFFFFF"), 2) for c in figures.BASE["palette"]})
