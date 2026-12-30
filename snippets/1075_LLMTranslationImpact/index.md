---
layout: default
codename: LLMTranslationImpact
title: "Gépi fordítás hatása az LLM-alapú információkinyerésre"
tags: snippets mieset
authors: Kovács Nóra Anna
---

# Gépi fordítás hatása az LLM-alapú információkinyerésre: eredeti magyar és bolgár szövegek összehasonlítása angol fordításukkal

Gyakori ötlet, hogy a kis nyelven írt dokumentumot előbb angolra fordítsuk, és csak utána nyerjük ki belőle az adatokat, mert a nyelvi modellek angolul erősebbek. Megnéztem, hogy egy helyben futtatott modellel (`gemma3:12b`, Ollama) ez segít-e magyar és bolgár orvosi jellegű szövegeken.

Három eljárást vetettem össze: A – kinyerés közvetlenül az eredeti szövegből; B – gépi fordítás angolra, majd kinyerés a fordításból; C – kinyerés úgy, hogy a modell az eredetit és a fordítást is megkapja.

## Tanulságok

- Ezen a mintán a fordítás nem javított: magyarul 0,985 → 0,977, bolgárul 0,977 → 0,970 volt az F1. A különbség néhány elem, ebből rangsor nem állítható fel.
- A fordított ágon a legrosszabb hiba a megfordult tagadás volt: a „magas káliumszint nem igazolódott” mondatból fellépett tünet lett, pedig a fordítás helyes volt.
- A fordítás a neveket eltorzíthatja: a bolgár „Тисабряг” klinikából „Tiszaegrzég” lett.
- A fordítás után a kinyert értékek alig kereshetők vissza az eredetiben, ami megnehezíti az ellenőrzést.
- Ha az eredetit és a fordítást együtt adtam át (C), az volt a legjobb vagy közel a legjobb, de ehhez szövegenként kétszer annyi modellhívás kell.

## A kísérlet

**Adatok:** 10 saját, szintetikus, párhuzamos magyar és bolgár szöveg (3–4 mondat), kitalált intézményekkel és esetekkel. Tudatosan tartalmaznak tagadást, feltételes mondatot („ha a tünet fennmarad…”), rövidítést (MTX, NMH, RA) és megtévesztő részletet („heti 15 mg, nem napi”). A referenciaértékek a [src/dataset.py](src/dataset.py) fájlban vannak.

![A három eljárás](image/folyamat.png)

*A: közvetlen kinyerés; B: fordítás, majd kinyerés; C: kinyerés az eredetiből és a fordításból együtt.*

**Modell és beállítás:** mindhárom lépés `gemma3:12b`, `temperature=0`, `seed=1075`, a kinyerésnél JSON-kimenet. A kinyerő utasítás (angol, mindhárom ágban azonos):

    Extract information from the medical text. Return only JSON with exactly these keys:
    {"org": "clinic, pharmacy or doctor name", "date": "YYYY-MM-DD",
     "drugs": ["every medication mentioned"], "dose": "single dose amount with unit",
     "effects": ["symptoms or adverse events that actually occurred as a reaction or finding"],
     "negated": ["symptoms or findings explicitly stated as absent"]}

A fordító utasítás: `Translate the following medical text into English. Return only the translation.`

**Pontozás:** mezőnként helyes, hiányzó és téves elemek, ebből precision (a kinyert elemek közül mennyi helyes), recall (a keresett elemek közül mennyit talált meg) és a kettő harmonikus átlaga, az F1. A listaelemeket fogalmakra képeztem (pl. „hasmenés”, „диария” és „diarrhea” ugyanaz), az intézménynév bármelyik ismert átírása elfogadott, az adagnál a számnak és a mértékegységnek is egyeznie kell.

A referencián az első pontozás után javítanom kellett: két tagadás hiányzott belőle („nem ájult el”, „gyomorpanasza nem volt”), a fertőzés okozta láz nem szerepelt leletként, és több helyes szinonima, illetve átírás nem volt a szótárban (pl. „epistaxis”, „afebrile”, „Momina Salza”). Javítás előtt az F1 ez volt: magyar A 0,924 / B 0,922 / C 0,946; bolgár A 0,938 / B 0,868 / C 0,908. A bolgár fordított ág látszólagos hátrányának nagy része tehát nem a modell hibája volt, hanem abból adódott, hogy a pontozás helyes válaszokat is hibásnak számolt.

## Eredmények

| Nyelv | Eljárás | Precision | Recall | F1 | Hívás / szöveg | Idő / szöveg |
|---|---|---|---|---|---|---|
| magyar | A: eredeti | 0,971 | 1,000 | 0,985 | 1 | 29 s |
| magyar | B: fordítás | 0,985 | 0,970 | 0,977 | 2 | 49 s |
| magyar | C: mindkettő | 1,000 | 1,000 | 1,000 | 2 | 52 s |
| bolgár | A: eredeti | 0,970 | 0,985 | 0,977 | 1 | 30 s |
| bolgár | B: fordítás | 0,970 | 0,970 | 0,970 | 2 | 48 s |
| bolgár | C: mindkettő | 0,985 | 0,985 | 0,985 | 2 | 54 s |

![F1 nyelv és eljárás szerint](image/f1_nyelv.png)

*A különbségek 10 szövegen 1–2 elemnek felelnek meg.*

![Mezőnkénti F1](image/mezo_f1.png)

*A tagadott és a fellépett tünetek, valamint a bolgár intézménynév és dátum a gyenge pontok.*

![Hibatípusok](image/hibatipusok.png)

*A tagadott tünet fellépettként való rögzítése csak a fordított ágban fordult elő. A magyar C eljárásnak nem volt hibája, ezért ott nincs oszlop.*

### Páros összevetés

Ugyanazt a 66–66 referenciaelemet nézve az A és a B ág szinte mindig egyformán teljesít:

![Páros kategóriák](image/paros.png)

*A fordítás egy elemnél segített (bolgár dátum), négynél rontott.*

A B ág négy hibája közül egy fordítási (eltorzult klinikanév), három kinyerési: az angol szöveg helyes volt, a modell mégis elhagyta vagy félreértette a tagadást. A fordítás egyetlen előnye: a bolgár eredetiből a modell április 2-át február 4-ének olvasta, az angolból helyesen.

## Példák

![Eredeti, fordítás és kinyerés](image/peldak.png)

*Az első két példában a fordítás helyes, a hiba a kinyerésben keletkezik; a harmadikban már a fordítás rontja el a nevet.*

**Számok és egységek:** a fordításokban a számok és mértékegységek megmaradtak (egyetlen „2×500 mg” lett szavakkal „twice daily at 500 mg”). Az „NMH” rövidítés egyszer angolul is „NMH” maradt.

**Visszakereshetőség:** a kinyert listaelemek közül szó szerint megtalálható az eredeti szövegben:

| | A | B | C |
|---|---|---|---|
| magyar | 72% | 26% | 58% |
| bolgár | 84% | 3% | 36% |

## Gyakorlati ajánlás

1. Alapértelmezésként az eredeti szövegből érdemes kinyerni: fele annyi hívás, és az eredmény ellenőrizhető a forrásban.
2. A fordítás akkor indokolt, ha az emberi ellenőrző nem olvassa a forrásnyelvet. Ilyenkor az eredetit is érdemes a modell elé tenni (C).
3. A tagadásokat és a neveket mindkét esetben külön kell ellenőrizni.
4. Saját adaton, saját nyelvpárral mérni kell; az „angolul jobb” nem vehető adottnak.

## Korlátok

- 10 rövid, jól szerkesztett, saját készítésű szöveg; valódi leletek zajosabbak, hosszabbak. Az F1-értékek közel vannak az elméleti maximumhoz, és a kis mintaméret nem teszi lehetővé a módszerek megbízható rangsorolását.
- A fordító és a kinyerő ugyanaz a modell; külön fordítómotor más eredményt adhat.
- A magyar és bolgár szövegeket nem anyanyelvi lektor ellenőrizte.
- A szótárat és a referenciát a kimenetek megtekintése után javítottam, ami torzíthat; ezért közöltem a javítás előtti számokat is.
- Az utasítás és a kulcsnevek angolul voltak, ez a modellt az angol válasz felé tolhatja (A ágban a tünetek egy része angolul jött vissza).

## Reprodukálás

```bash
cd src
python run_model.py
python evaluate.py
python analyze.py
```

Szükséges: Python (`numpy`, `matplotlib`), Ollama a `gemma3:12b` modellel. A nyers válaszok és fordítások: [results/outputs.jsonl](results/outputs.jsonl).
