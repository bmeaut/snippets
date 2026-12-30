"""A és B változat: a helyi gemma3:12b ábránként külön Matplotlib-kódot ír.

A = csak a feladat; B = feladat + azonos szöveges stílusleírás. A kód futtatás előtt kézzel átnézendő.
"""
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data" / "study.json").read_text(encoding="utf-8"))

TASKS = {
    "1_oszlop": ("Oszlopdiagram: átlagos hozam (t/ha) kezelésenként, szórás hibasávval.", ["groups", "yield_mean", "yield_sd"]),
    "2_vonal": ("Vonaldiagram: növénymagasság (cm) 12 héten át a három kezelésben.", ["weeks", "height"]),
    "3_pont": ("Pontdiagram: talajnedvesség (térf.%) és parcellahozam (t/ha), lineáris illesztéssel.", ["moisture", "plot_yield"]),
    "4_hoterkep": ("Hőtérkép: talajnedvesség (térf.%) mélység (sor) és hónap (oszlop) szerint, értékekkel a cellákban.", ["depths", "months", "soil"]),
    "5_doboz": ("Dobozdiagram: szezonális vízfelhasználás (mm) a három kezelésben.", ["water_use"]),
    "6_folyamat": ("Folyamatábra: az öntözési ciklus öt lépése nyilakkal, körfolyamatként.", ["workflow"]),
}
STYLE = """Kötelező vizuális stílus:
- színpaletta: #0072B2, #E69F00, #009E73 (hőtérképen: viridis)
- betűtípus: DejaVu Sans; cím 11 pt félkövér, balra igazítva; tengelyfelirat 9.5 pt; beosztás és jelmagyarázat 8.5 pt
- vonalvastagság 1.8; jelölőméret 4.5
- fehér háttér, szöveg és tengely #222222; csak vízszintes rács #D9D9D9; felső és jobb keret nélkül
- jelmagyarázat bal felül, keret nélkül
- ábraméret 4.8 x 3.2 hüvelyk, constrained_layout; mentés 200 dpi PNG
"""


def prompt(task, keys, styled):
    data = {k: D[k] for k in keys}
    return (f"Írj futtatható Python Matplotlib kódot. {task}\n"
            f"Az adatokat pontosan így használd, változtatás nélkül, a kódban a `data` szótárként már adottak:\n"
            f"data = {json.dumps(data, ensure_ascii=False)}\n"
            f"Ne definiáld újra a `data` változót. A kép mentése: plt.savefig(OUTPUT). "
            f"Az OUTPUT változó már adott.\n{STYLE if styled else ''}Csak a kódot add vissza.")


if __name__ == "__main__":
    for variant in ("A", "B"):
        out = ROOT / "generated" / variant
        out.mkdir(parents=True, exist_ok=True)
        for name, (task, keys) in TASKS.items():
            target = out / f"{name}.py"
            if target.exists():
                continue
            text = prompt(task, keys, variant == "B")
            (out / f"{name}.prompt.txt").write_text(text, encoding="utf-8")
            body = {"model": "gemma3:12b", "prompt": text, "stream": False,
                    "options": {"temperature": 0, "seed": 1076, "num_predict": 1800, "num_ctx": 4096}}
            req = urllib.request.Request("http://localhost:11434/api/generate", json.dumps(body).encode(),
                                         {"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=3600) as r:
                response = json.load(r)["response"]
            match = re.search(r"```(?:python)?\s*(.*?)```", response, re.S)
            target.write_text(match.group(1) if match else response, encoding="utf-8")
            print(variant, name, flush=True)
