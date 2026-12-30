---
layout: default
codename: LLMBasedOCR
title: LLM-alapú szövegkinyerés összetett PDF-dokumentumokból
tags: snippets mieset
authors: Kovács Nóra Anna
---

# LLM-alapú szövegkinyerés összetett PDF-dokumentumokból

Egy PDF-ből kinyert szöveg akkor is lehet használhatatlan, ha minden betűje megvan: összekeveredhetnek a hasábok, szétesik a táblázat, eltűnik a képlet. Azt vizsgáltam, hogy egy helyben futtatott multimodális nyelvi modell (`gemma3:12b`, Ollama) mennyire őrzi meg a dokumentum szerkezetét és tartalmát a hagyományos eszközökhöz képest.

## Tanulságok

- A legalacsonyabb átlagos karakterhibát a szigorú utasítással futtatott képes LLM adta (CER 0,028). A CER a karakterhibaarány: minél kisebb, annál pontosabb az átirat. Ugyanaz a modell általános utasítással rosszabb volt a Windows beépített szövegfelismerőjénél (Windows OCR; 0,118, illetve 0,072). A módszerek és a mérőszámok leírása lejjebb, „A kísérlet” részben található.
- A modell olykor nyelvileg helyes, de az eredetitől eltérő szöveget állít elő. Például az egyik tesztoldalon a nyelvi modell a „terméskiesést okoz” szövegrész helyett azt írta, hogy „természetes stresszt okoz”. A mondat így is értelmesnek látszik, ezért az eredeti nélkül a hiba nem vehető észre.
- A szigorú utasítás megengedte, hogy a modell a bizonytalan helyekre `[?]` jelet tegyen, mégsem jelölt bizonytalanságot, a hibás szavaknál sem. A jelölés hiánya nem garancia.
- Szövegréteggel rendelkező, egyszerű szerkezetű digitális PDF-eknél a közvetlen szövegkinyerés bizonyult a legjobb választásnak: gyors, és a nyelvi modellek hallucinációja sem okozhat gondot. Szkennelt oldalon viszont semmit nem talál.
- Az OCR utáni LLM-javítás néhol kijavítja a folyószöveg hibáit, de a szétesett táblázatot nem állítja helyre, a sérült képletet pedig átírja.

## A kísérlet

**Kérdés:** melyik megközelítés adja vissza legpontosabban, az eredetinek megfelelően a dokumentumot, és milyen új hibákat hoz be a nyelvi modell?

**Adatok:** nyolc saját, szintetikus egyoldalas PDF: egyhasábos, kéthasábos, táblázatos, ábrás, ékezetes, képletes, szkennelt (elforgatott, zajos) és fejléces-lábléces. A referencia ugyanabból a forrásból készül, mint a PDF ([src/make_dataset.py](src/make_dataset.py), [data/reference.json](data/reference.json)).

| Módszer | Eszköz |
|---|---|
| PDF-kinyerés | PyMuPDF `get_text()` |
| OCR | Windows beépített OCR, magyar nyelvi csomag, 150 dpi kép |
| LLM, általános / szigorú | `gemma3:12b`, 150 dpi kép, `temperature=0`, `seed=1073` |
| OCR + LLM (hibrid) | ugyanaz a modell, bemenete csak az OCR szövege |

A használt utasítások:

    Általános: Olvasd ki a képen látható dokumentum szövegét. Csak a szöveget add vissza.

    Szigorú:   Írd át a képen látható dokumentum szövegét betűhűen, olvasási sorrendben.
               Semmit ne javíts, ne egészíts ki, ne foglalj össze és ne találj ki.
               Ha egy részlet nem olvasható biztosan, írd a helyére: [?]. A táblázat
               sorait külön sorba, a cellákat | jellel elválasztva írd.

A hibrid prompt a [src/run_llm.py](src/run_llm.py) fájlban olvasható.

**Mérőszámok:** CER és WER (karakter-, illetve szószintű szerkesztési távolság a referenciához képest, a szóközök és a Markdown-jelölés egységesítése után); olvasási sorrend (a helyes sorrendben álló szomszédos blokkok aránya); blokk-megőrzés (a legalább 95%-ban egyben visszakapott bekezdések és címek aránya); hiányzó és többlet szavak; táblázatnál a teljes, egy sorban visszaadott sorok aránya.

## Eredmények

| Módszer | CER | WER | Sorrend | Blokk | Hiányzó szó | Többlet szó | Idő / oldal |
|---|---|---|---|---|---|---|---|
| PDF-kinyerés | 0,127 | 0,138 | 0,88 | 0,86 | 64 | 3 | < 0,1 s |
| Windows OCR | 0,072 | 0,122 | 1,00 | 0,94 | 38 | 30 | ~0,1 s |
| LLM, általános | 0,118 | 0,190 | 0,99 | 0,90 | 47 | 65 | ~110 s |
| LLM, szigorú | **0,028** | **0,089** | 1,00 | 0,89 | 35 | 38 | ~111 s |
| OCR + LLM | 0,065 | 0,111 | 1,00 | 0,94 | 21 | 24 | ~82 s |

Az átlagok mögött nagyon eltérő dokumentumok vannak. A PDF-kinyerés hibája szinte teljesen a szkennelt oldalból ered (nélküle a CER 0,002 körüli). A tesztanyag szintetikus, és az átlag erősen függ attól, milyen arányban szerepelnek benne a dokumentumtípusok; valós gyűjteményen ezért más értékek várhatók.

![CER és WER módszerenként és dokumentumonként](image/cer_wer.png)

*A táblázatos oldalon az OCR és a hibrid oszloponként olvasta ki a cellákat, ezért magas a hibájuk, pedig egyetlen szó sem hiányzik.*

A táblázatot csak a képes LLM adta vissza soronként (mindkét utasítással hibátlanul). A többi módszer minden cellát megtartott, de a sorok közötti kapcsolat elveszett.

## Példák és hibaelemzés

![Eredeti oldal és rekonstrukció](image/eredeti_es_atirat.png)

*Az átirat folyamatos, jól olvasható szöveg; a piros szavak nélkül az eredetitől való eltérés rejtve maradna.*

![Olvasási sorrend a kéthasábos oldalon](image/olvasasi_sorrend.png)

*Általános utasítással a modell a jobb hasáb tetejét a bal hasáb alja elé vette; a szigorú utasítás ezt megszüntette.*

![Jellemző hibák](image/jellemzo_hibak.png)

*A hibák nem olvashatatlan karakterek, hanem hihető helyettesítések, ezért utólag nehéz kiszűrni őket.*

Két megfigyelés, amely a számokból nem látszik:

- A CER alulbecsüli a képlethibákat. A hibrid módszer néhány karakternyi eltéréssel más képletet írt, például `Σ` helyett `E[...]` jelölést.
- Az LLM a képleteket más jelöléssel (`w^T`, `_i`) adja vissza. Ez növeli a CER-t akkor is, ha a jelentés helyes.

## Gyakorlati ajánlás

| Dokumentum | Javasolt megoldás |
|---|---|
| Digitális PDF, folyószöveg | közvetlen PDF-kinyerés |
| Szkennelt folyószöveg | klasszikus OCR; LLM-javítás csak az eredeti megőrzése mellett |
| Táblázat | képes LLM szigorú utasítással, a számok ellenőrzésével |
| Képletek | egyik sem megbízható ellenőrzés nélkül |
| Idézendő, jogi vagy orvosi szöveg | LLM- és OCR-kimenet összevetése, majd ellenőrzés az eredeti alapján (mindkettő hibázhat, akár ugyanott) |

A két független átirat (OCR és képalapú LLM) szavankénti összevetése segíthet az ellenőrzendő szövegrészek automatikus azonosításában.

## Korlátok

A mérés nyolc, saját készítésű, egyoldalas dokumentumon, egyetlen futtatással készült, ezért a számok csak irányjelzők. A szkennelést szimuláltam, valódi papír gyűrődése és kézírás nem szerepel. Egyetlen, közepes méretű, nyílt súlyú modellt vizsgáltam, korszerűbb, nagyobb teljesítményű modellek eredménye eltérhet. A futási idő egy 4 GB-os videókártyás laptopon, többnyire CPU-n mért érték.

## Reprodukálás

```bash
python src/make_dataset.py
powershell -ExecutionPolicy Bypass -File src/windows_ocr.ps1
python src/run_llm.py
python src/evaluate.py
python src/plots.py
```

Szükséges: Python (`pymupdf`, `pillow`, `numpy`, `matplotlib`), Ollama a `gemma3:12b` modellel, Windows magyar OCR nyelvi csomag. A nyers átiratok a [results](results) mappában vannak, a számok a [results/metrics.csv](results/metrics.csv) fájlban.
