"""Nyolc szintetikus tesztdokumentum és a hozzájuk tartozó referencia előállítása."""
import io
import json
import random
from pathlib import Path

import fitz
import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
FONTS = Path("C:/Windows/Fonts")
W, H = 595, 842


def new_page():
    doc = fitz.open()
    page = doc.new_page(width=W, height=H)
    page.insert_font(fontname="reg", fontfile=str(FONTS / "arial.ttf"))
    page.insert_font(fontname="bold", fontfile=str(FONTS / "arialbd.ttf"))
    page.insert_font(fontname="math", fontfile=str(FONTS / "cambria.ttc"))
    return doc, page


def put(page, rect, text, size=11, font="reg", align=0):
    left = page.insert_textbox(fitz.Rect(*rect), text, fontsize=size, fontname=font, align=align, lineheight=1.3)
    if left < 0:
        raise ValueError(f"Nem fér el: {text[:40]}")


def flow(page, blocks, x0=60, x1=535, y=60):
    """Blokkok egymás alá; a referencia ugyanezekből a blokkokból készül."""
    for kind, text in blocks:
        size, font = {"h1": (16, "bold"), "h2": (12.5, "bold"), "p": (11, "reg"), "m": (12, "math")}[kind]
        width = x1 - x0
        per_line = width / (size * 0.50)
        lines = sum(int(len(part) / per_line) + 1 for part in text.split("\n"))
        height = lines * size * 1.45 + 10
        put(page, (x0, y, x1, y + height), text, size, font)
        y += height + 4
    return y


def table(page, rows, x, y, widths, size=10.5, row_h=22):
    for i, row in enumerate(rows):
        cx = x
        for cell, w in zip(row, widths):
            page.draw_rect(fitz.Rect(cx, y, cx + w, y + row_h), width=0.6)
            put(page, (cx + 4, y + 3, cx + w - 2, y + row_h + 4), cell, size, "bold" if i == 0 else "reg")
            cx += w
        y += row_h
    return y


def doc_simple():
    doc, page = new_page()
    blocks = [
        ("h1", "A hulladékhő hasznosítása adatközpontokban"),
        ("p", "Az adatközpontok a felvett villamos energia túlnyomó részét hővé alakítják. Ezt a hőt többnyire a környezetbe engedik, pedig egy közeli lakónegyed fűtésére is alkalmas lehet."),
        ("p", "A hasznosítás legfőbb akadálya az alacsony hőmérsékletszint. A léghűtéses rendszerekből kilépő levegő ritkán melegebb 35 foknál, ezért hőszivattyú nélkül a távhőhálózatba nem táplálható be."),
        ("p", "A folyadékhűtés ezen javít: a visszatérő közeg 45 és 60 fok közötti, így a hőszivattyú kisebb hőmérséklet-különbséget hidal át, és kevesebb áramot fogyaszt."),
        ("h2", "Gazdasági feltételek"),
        ("p", "A beruházás akkor térül meg, ha a hőfelhasználó legfeljebb néhány kilométerre van, és az év nagy részében igényli a hőt. Uszodák és kórházak ezért kedvezőbb partnerek, mint a csak télen fűtött épületek."),
    ]
    flow(page, blocks)
    return doc, blocks, None


def doc_two_column():
    doc, page = new_page()
    title = ("h1", "Talajnedvesség becslése olcsó szenzorhálózattal")
    left = [
        ("h2", "1. Bevezetés"),
        ("p", "Az öntözés időzítése a gazdálkodók egyik legnehezebb döntése. A túl korai öntözés vizet pazarol, a túl késői terméskiesést okoz."),
        ("p", "Vizsgálatunkban kapacitív szenzorokat telepítettünk egy kukoricatábla tizenkét pontjára, két mélységben. A mérés tízpercenként történt."),
        ("h2", "2. Módszer"),
        ("p", "A nyers jelet talajmintákkal kalibráltuk. A kalibrációt minden talajtípusra külön végeztük el, mert az agyagtartalom erősen befolyásolja a kapacitást."),
    ]
    right = [
        ("h2", "3. Eredmények"),
        ("p", "A kalibrált szenzorok átlagos eltérése a laboratóriumi méréstől 2,8 térfogatszázalék volt. Kalibráció nélkül ez az érték 7,4 százalék."),
        ("p", "A legnagyobb hibát a tábla mélyebben fekvő részén tapasztaltuk, ahol eső után napokig pangott a víz."),
        ("h2", "4. Következtetés"),
        ("p", "Az olcsó szenzor öntözési jelzésre alkalmas, ha helyben kalibrálják. Tudományos pontosságú vízmérleghez további referencia szükséges."),
    ]
    put(page, (60, 50, 535, 95), title[1], 16, "bold", 1)
    flow(page, left, 50, 285, 110)
    flow(page, right, 310, 545, 110)
    return doc, [title] + left + right, None


def doc_table():
    doc, page = new_page()
    head = [("h1", "Félévi laborfoglaltság"), ("p", "Az alábbi táblázat a három mérőlabor kihasználtságát mutatja a tavaszi félévben.")]
    y = flow(page, head)
    rows = [["Labor", "Férőhely", "Csoportok", "Kihasználtság"],
            ["Jelfeldolgozás", "16", "7", "87,5%"],
            ["Beágyazott rendszerek", "12", "9", "91,7%"],
            ["Hálózatok", "20", "4", "62,0%"],
            ["Összesen", "48", "20", "79,4%"]]
    y = table(page, rows, 60, y + 10, [170, 90, 90, 100])
    tail = [("p", "A hálózati labor alacsony értékét a februári felújítás magyarázza.")]
    flow(page, tail, y=y + 16)
    return doc, head + tail, rows


def doc_figure():
    doc, page = new_page()
    a = [("h1", "Akkumulátorok öregedése"), ("p", "A lítiumionos cellák kapacitása a töltési ciklusok számával csökken. A csökkenés üteme erősen függ a hőmérséklettől.")]
    y = flow(page, a)
    page.draw_line((90, y + 160), (460, y + 160))
    page.draw_line((90, y + 10), (90, y + 160))
    for color, drop in (((0.1, 0.3, 0.6), 60), ((0.8, 0.35, 0.1), 115)):
        pts = [(90 + i * 37, y + 25 + drop * (i / 10) ** 0.8) for i in range(11)]
        page.draw_polyline(pts, color=color, width=2)
    cap = ("p", "1. ábra. Kapacitásvesztés 25 fokon (kék) és 45 fokon (narancs), 1000 cikluson át.")
    flow(page, [cap], y=y + 172)
    b = [("p", "Magasabb hőmérsékleten az elektrolit bomlása gyorsul, ezért a járművek hőkezelő rendszere a cellák élettartamát is meghatározza."),
         ("p", "A gyorstöltés hatása kisebb, ha a cella előzőleg 20 és 30 fok közé melegedett.")]
    flow(page, b, y=y + 220)
    return doc, a + [cap] + b, None


def doc_accents():
    doc, page = new_page()
    blocks = [
        ("h1", "Árvíztűrő tükörfúrógép: ékezetpróba"),
        ("p", "Az őszi esőzések után a völgyben fekvő községek útjai járhatatlanná váltak. A tűzoltók és önkéntesek éjjel-nappal dolgoztak a gátak megerősítésén."),
        ("p", "Győző bácsi szerint ilyen magas vízállást utoljára ötven éve látott. A szőlősgazdák pincéiből szivattyúzták a vizet, a hűtőházak működését áramszünet bénította meg."),
        ("p", "ÁRVÍZVÉDELMI KÖZLEMÉNY: a Kőröshegyi út lezárva, a Sűrű-dűlő felől kerülhető. Ügyelet: hétfőtől péntekig, fél nyolctól négyig."),
        ("p", "Hasonló szavak, eltérő jelentés: kor, kór, kör, kőr; örült és őrült; hát, hat, hát."),
    ]
    flow(page, blocks)
    return doc, blocks, None


def doc_math():
    doc, page = new_page()
    blocks = [
        ("h1", "Logisztikus regresszió röviden"),
        ("p", "A modell a pozitív osztály valószínűségét a szigmoid függvénnyel adja meg:"),
        ("m", "p(y=1 | x) = 1 / (1 + e^(−(wᵀx + b)))"),
        ("p", "A tanítás során a negatív log-likelihood értékét minimalizáljuk:"),
        ("m", "L(w) = −Σᵢ [ yᵢ·log pᵢ + (1 − yᵢ)·log(1 − pᵢ) ] + λ‖w‖²"),
        ("p", "A gradiens egyszerű alakú:"),
        ("m", "∂L/∂w = Σᵢ (pᵢ − yᵢ)·xᵢ + 2λw"),
        ("p", "Itt λ ≥ 0 a regularizáció erőssége, a lépésköz pedig η ≈ 0,01. Ha |∇L| < ε, az iteráció leáll."),
    ]
    flow(page, blocks)
    return doc, blocks, None


def doc_scan():
    doc, page = new_page()
    blocks = [
        ("h1", "Karbantartási jegyzőkönyv (minta)"),
        ("p", "A 3. számú szellőzőgép éves felülvizsgálata megtörtént. A szíjfeszesség a gyári tartományon belül van, a csapágyak zajszintje nem változott."),
        ("p", "A szűrőbetétet cseréltük. A nyomáskülönbség csere előtt 240 Pa, csere után 95 Pa volt."),
        ("p", "Megállapított hiba: a kondenzvíz-elvezető cső részben eldugult. A tisztítás a helyszínen megtörtént, a következő ellenőrzés hat hónap múlva esedékes."),
        ("p", "Megjegyzés: a vezérlőszekrény kulcsa a portán vehető át."),
    ]
    flow(page, blocks)
    pix = page.get_pixmap(dpi=110)
    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("L")
    img = img.rotate(2.2, resample=Image.BICUBIC, fillcolor=255).filter(ImageFilter.GaussianBlur(0.7))
    rng = np.random.default_rng(1073)
    arr = np.asarray(img, dtype=float) * 0.88 + 18 + rng.normal(0, 16, (img.height, img.width))
    img = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=45)
    scan = fitz.open()
    scan.new_page(width=W, height=H).insert_image(fitz.Rect(0, 0, W, H), stream=buf.getvalue())
    return scan, blocks, None


def doc_header_footer():
    doc, page = new_page()
    header = "Belső szabályzat · SZ-2024/07 · 2. változat"
    footer = "Szintetikus tesztdokumentum · 3. oldal / 12"
    put(page, (60, 22, 535, 40), header, 9)
    page.draw_line((60, 42), (535, 42), width=0.5)
    blocks = [
        ("h1", "4. A kutatási adatok megőrzése"),
        ("p", "A projekt során keletkezett nyers adatokat a lezárástól számított tíz évig kell megőrizni. A feldolgozott adatokra ugyanez a határidő vonatkozik."),
        ("h2", "4.1. Tárolás"),
        ("p", "Az adatokat két, fizikailag elkülönített helyen kell tárolni. A hordozható eszközön tárolt példány nem minősül biztonsági másolatnak."),
        ("h2", "4.2. Hozzáférés"),
        ("p", "Személyes adatot tartalmazó állományhoz kizárólag a témavezető által kijelölt munkatársak férhetnek hozzá. A hozzáféréseket naplózni kell."),
        ("h2", "4.3. Törlés"),
        ("p", "A megőrzési idő lejártakor a törlésről jegyzőkönyv készül, amelyet az intézet titkársága iktat."),
    ]
    flow(page, blocks, y=60)
    put(page, (60, 805, 535, 825), footer, 9, align=1)
    return doc, [("p", header)] + blocks + [("p", footer)], None


DOCS = {
    "d1_egyszeru": doc_simple, "d2_kethasabos": doc_two_column, "d3_tablazat": doc_table,
    "d4_abra": doc_figure, "d5_ekezet": doc_accents, "d6_keplet": doc_math,
    "d7_szkennelt": doc_scan, "d8_fejlec": doc_header_footer,
}

if __name__ == "__main__":
    random.seed(1073)
    (DATA / "pdf").mkdir(parents=True, exist_ok=True)
    (DATA / "png").mkdir(exist_ok=True)
    reference = {}
    for name, make in DOCS.items():
        doc, blocks, rows = make()
        doc.subset_fonts()
        doc.save(DATA / "pdf" / f"{name}.pdf", garbage=4, deflate=True)
        doc[0].get_pixmap(dpi=150).save(DATA / "png" / f"{name}.png")
        reference[name] = {"blocks": [{"type": k, "text": t} for k, t in blocks], "table": rows}
    (DATA / "reference.json").write_text(json.dumps(reference, ensure_ascii=False, indent=1), encoding="utf-8")
    print("kész:", len(reference))
