"""Az index.md ábrái a results/ tényleges kimeneteiből."""
import csv
import re
import textwrap
from difflib import SequenceMatcher
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pymupdf

ROOT = Path(__file__).resolve().parent.parent
RES, IMG = ROOT / "results", ROOT / "image"
IMG.mkdir(exist_ok=True)
LABEL = {"pdf_text": "PDF-kinyerés", "ocr": "Windows OCR", "llm_altalanos": "LLM, általános",
         "llm_szigoru": "LLM, szigorú", "hibrid": "OCR + LLM"}
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.dpi": 170, "savefig.bbox": "tight"})


def read(method, doc):
    return (RES / method / f"{doc}.txt").read_text(encoding="utf-8-sig")


def rich_text(ax, text, truth_words, width=62, size=7.6):
    """Az átirat kiírása; a referenciában nem szereplő szavak pirossal."""
    ax.axis("off")
    fig = ax.figure
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    y = 0.99
    step = size * 1.55 / (ax.get_window_extent().height * 72 / fig.dpi)
    for paragraph in text.splitlines():
        if not paragraph.strip():
            continue
        for line in textwrap.wrap(paragraph, width):
            x = 0.0
            for word in line.split():
                parts = re.findall(r"\w+", word.lower())
                wrong = any(p not in truth_words for p in parts)
                t = ax.text(x, y, word + " ", transform=ax.transAxes, va="top", fontsize=size,
                            color="#b3261e" if wrong else "#222222", fontweight="bold" if wrong else "normal")
                x += t.get_window_extent(renderer).width / ax.get_window_extent().width
            y -= step
        y -= step * 0.35


def side_by_side():
    page = pymupdf.open(ROOT / "data" / "pdf" / "d2_kethasabos.pdf")[0]
    truth = set(re.findall(r"\w+", page.get_text().lower()))
    pix = page.get_pixmap(dpi=130, clip=pymupdf.Rect(30, 30, 565, 520))
    image = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 6.2), gridspec_kw={"width_ratios": [1.05, 1]})
    a.imshow(image)
    a.set_title("Eredeti PDF-oldal", loc="left")
    a.set_xticks([]), a.set_yticks([])
    b.set_title("LLM, általános utasítás (piros: eltérő szó)", loc="left")
    rich_text(b, read("llm_altalanos", "d2_kethasabos"), truth)
    fig.savefig(IMG / "eredeti_es_atirat.png")
    plt.close(fig)


def reading_order():
    page = pymupdf.open(ROOT / "data" / "pdf" / "d2_kethasabos.pdf")[0]
    pix = page.get_pixmap(dpi=110, clip=pymupdf.Rect(30, 30, 565, 520))
    image = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)
    scale = 110 / 72
    headings = ["1. Bevezetés", "2. Módszer", "3. Eredmények", "4. Következtetés"]
    spots = [page.search_for(h)[0] for h in headings]
    methods = ["pdf_text", "ocr", "llm_altalanos", "llm_szigoru"]
    fig, axes = plt.subplots(1, 4, figsize=(11, 3.4))
    for ax, method in zip(axes, methods):
        text = read(method, "d2_kethasabos").lower()
        order = sorted(range(4), key=lambda i: text.find(headings[i].lower()))
        points = [((spots[i].x0 - 30) * scale + 40, (spots[i].y0 - 30) * scale + 55) for i in order]
        ok = order == [0, 1, 2, 3]
        color = "#1b6e53" if ok else "#b3261e"
        ax.imshow(image, alpha=0.45)
        for p, q in zip(points, points[1:]):
            ax.annotate("", q, p, arrowprops={"arrowstyle": "->", "color": color, "lw": 1.8})
        for n, (x, y) in enumerate(points, 1):
            ax.text(x, y, str(n), ha="center", va="center", color="white", fontweight="bold",
                    bbox={"boxstyle": "circle", "fc": color, "ec": color})
        ax.set_title(f"{LABEL[method]}: {'helyes' if ok else 'felcserélt'}", fontsize=9)
        ax.set_xticks([]), ax.set_yticks([])
    fig.savefig(IMG / "olvasasi_sorrend.png")
    plt.close(fig)


def metrics():
    HU = {"egyszeru": "egyszerű", "kethasabos": "kéthasábos", "tablazat": "táblázat", "abra": "ábrás",
          "ekezet": "ékezetes", "keplet": "képletes", "szkennelt": "szkennelt", "fejlec": "fejléces"}
    rows = list(csv.DictReader(open(RES / "metrics.csv", encoding="utf-8")))
    methods = list(LABEL)
    docs = sorted({r["dokumentum"] for r in rows})
    cer = np.array([[float(next(r for r in rows if r["modszer"] == m and r["dokumentum"] == d)["CER"])
                     for d in docs] for m in methods])
    wer = np.array([[float(next(r for r in rows if r["modszer"] == m and r["dokumentum"] == d)["WER"])
                     for d in docs] for m in methods])
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 3.8), gridspec_kw={"width_ratios": [1, 1.35]}, layout="constrained")
    x = np.arange(len(methods))
    for offset, values, name, color in ((-0.2, cer, "CER", "#2f5d8a"), (0.2, wer, "WER", "#c98a2b")):
        bars = a.bar(x + offset, values.mean(1), 0.4, label=name, color=color)
        a.bar_label(bars, fmt="%.2f", fontsize=7.5)
    a.set_xticks(x, [LABEL[m] for m in methods], rotation=30, ha="right")
    a.set_ylabel("átlagos hibaarány (8 dokumentum)")
    a.legend(frameon=False)
    b.imshow(np.clip(cer, 0, 0.4), cmap="Oranges", aspect="auto")
    b.set_xticks(range(len(docs)), [HU[d.split("_", 1)[1]] for d in docs], rotation=30, ha="right")
    b.set_yticks(x, [LABEL[m] for m in methods])
    for (i, j), v in np.ndenumerate(cer):
        b.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=8, color="white" if v > 0.25 else "black")
    b.set_title("CER dokumentumonként", loc="left")
    fig.savefig(IMG / "cer_wer.png")
    plt.close(fig)


def error_examples():
    examples = [
        ("Folyékony, de téves mondat (LLM, szigorú)", "a túl késői terméskiesést okoz", "a túl késői természetes stresszt okoz"),
        ("Hozzáadott ábraleírás (LLM, általános)", "(az ábrán nincs ilyen felirat)",
         "[Grafikon, ami két vonalat ábrázol: … mindkettő 1000 ciklus átlósága szerint.]"),
        ("Átírt képlet (OCR + LLM)", "p = 1 / (1 + e^(−(wᵀx + b)))", "p = 1 / (1 + exp(-w*x - b))"),
        ("Kitalált szó szkennelt oldalon (OCR + LLM)", "a gyári tartományon belül", "a gyűrű tartományon belül"),
        ("Szétesett táblázat (Windows OCR)", "Jelfeldolgozás | 16 | 7 | 87,5%", "Jelfeldolgozás / Beágyazott … / 16 / 12 / 20 …"),
    ]
    fig, ax = plt.subplots(figsize=(10, 3.4))
    ax.axis("off")
    ax.text(0.34, 1.0, "Eredeti", fontweight="bold", va="bottom")
    ax.text(0.63, 1.0, "Kimenet", fontweight="bold", va="bottom")
    for i, (kind, original, output) in enumerate(examples):
        y = 0.86 - i * 0.2
        ax.axhline(y + 0.1, color="#cccccc", lw=0.6)
        ax.text(0.0, y, textwrap.fill(kind, 36), va="center")
        ax.text(0.34, y, textwrap.fill(original, 34), va="center", bbox={"fc": "#e8f1ec", "ec": "none"})
        ax.text(0.63, y, textwrap.fill(output, 46), va="center", bbox={"fc": "#f8e5e2", "ec": "none"})
    ax.set(xlim=(0, 1), ylim=(-0.05, 1.05))
    fig.savefig(IMG / "jellemzo_hibak.png")
    plt.close(fig)


if __name__ == "__main__":
    side_by_side()
    reading_order()
    metrics()
    error_examples()
