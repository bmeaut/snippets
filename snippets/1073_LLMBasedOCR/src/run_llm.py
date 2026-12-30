"""Multimodális (kép) és hibrid (OCR-szöveg) átirat a helyi gemma3:12b modellel."""
import base64
import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL = "gemma3:12b"
PROMPTS = {
    "llm_altalanos": "Olvasd ki a képen látható dokumentum szövegét. Csak a szöveget add vissza.",
    "llm_szigoru": (
        "Írd át a képen látható dokumentum szövegét betűhűen, olvasási sorrendben. "
        "Semmit ne javíts, ne egészíts ki, ne foglalj össze és ne találj ki. "
        "Ha egy részlet nem olvasható biztosan, írd a helyére: [?]. "
        "A táblázat sorait külön sorba, a cellákat | jellel elválasztva írd. Csak az átiratot add vissza."
    ),
    "hibrid": (
        "Az alábbi szöveg egy dokumentumoldal OCR-eredménye. Javítsd az egyértelmű karakterfelismerési "
        "hibákat, és állítsd helyre a bekezdéseket. Ne egészítsd ki és ne fogalmazd át a szöveget; "
        "bizonytalan helyre írj [?] jelet. Csak a javított szöveget add vissza.\n\nOCR:\n"
    ),
}


def generate(prompt, image=None):
    body = {"model": MODEL, "prompt": prompt, "stream": False,
            "options": {"temperature": 0, "seed": 1073, "num_predict": 900, "num_ctx": 4096}}
    if image:
        body["images"] = [base64.b64encode(image.read_bytes()).decode()]
    req = urllib.request.Request("http://localhost:11434/api/generate", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    start = time.time()
    with urllib.request.urlopen(req, timeout=3600) as r:
        data = json.load(r)
    return data["response"].strip(), time.time() - start


if __name__ == "__main__":
    modes = sys.argv[1:] or list(PROMPTS)
    for mode in modes:
        out = ROOT / "results" / mode
        out.mkdir(parents=True, exist_ok=True)
        for png in sorted((ROOT / "data" / "png").glob("*.png")):
            target = out / f"{png.stem}.txt"
            if target.exists():
                continue
            if mode == "hibrid":
                ocr = (ROOT / "results" / "ocr" / png.name).with_suffix(".txt").read_text(encoding="utf-8-sig")
                text, sec = generate(PROMPTS[mode] + ocr)
            else:
                text, sec = generate(PROMPTS[mode], png)
            target.write_text(text, encoding="utf-8")
            (out / f"{png.stem}.time").write_text(f"{sec:.1f}")
            print(mode, png.stem, f"{sec:.0f}s", flush=True)
