---
layout: default
codename: AIConsistentFigureGeneration
title: "Tudományos ábrák egységes stílusú generálása AI segítségével"
tags: snippets mieset
authors: Kovács Nóra Anna
---

# Tudományos ábrák egységes stílusú generálása AI segítségével: színvilág, betűméret, feliratozás és elrendezés összehangolása

Egy cikk vagy előadás hat ábrája könnyen hatféle lesz, ha mindegyiket külön kérjük a modelltől. Három munkamódot hasonlítottam össze ugyanazon az adaton: A – ábránként külön utasítás; B – szintén ábránként külön utasítás, de mindegyik végén ugyanaz a részletes stílusleírás; C – egyszer megírt, központi stílusfájl és rajzoló függvények.

## Tanulságok

- A részletes stílusleírás egységesebb megjelenést eredményezett, ugyanakkor ebben a kísérletben több futási hiba is előfordult: B-ben 6-ból 3 ábra futott le, A-ban 4.
- A lefutott kód sem biztos, hogy helyes: a B hőtérkép felcserélte a tengelyeket, és a feliratok rossz cellákra kerültek. Ezt csak megnézni vagy adatból ellenőrizni lehet.
- Az AI-t nem hat képre, hanem egy újrahasználható stílusrendszerre érdemes használni, amit egyszer átnézünk.
- Ezután a sötét változat, a prezentációs méret vagy az új paletta néhány sor módosításával, egyetlen helyen elvégezhető.

## A kísérlet

**Adatok:** kitalált (szintetikus) öntözési vizsgálat három kezeléssel: hozam, növénymagasság, talajnedvesség, vízfelhasználás és a folyamat öt lépése ([src/make_data.py](src/make_data.py), [data/study.json](data/study.json)). Hat ábra: oszlop, vonal, pont, hőtérkép, doboz, folyamatábra.

### Az A és a B változat

A két változat csak egyben tér el: A-ban a modell csak a feladatot és az adatot kapja, a megjelenésről semmit; B-ben ugyanez egy kötött stílusleírással egészül ki.

Mindkét esetben a helyi `gemma3:12b` (Ollama, `temperature=0`, `seed=1076`) írt ábránként Matplotlib-kódot. A generált kódot javítás nélkül futtattam (Matplotlib 3.11.2). Az utasítások és a kódok a [generated](generated) mappában vannak. A B változat kiegészítése:

    Kötelező vizuális stílus:
    - színpaletta: #0072B2, #E69F00, #009E73 (hőtérképen: viridis)
    - betűtípus: DejaVu Sans; cím 11 pt félkövér, balra igazítva; tengelyfelirat 9.5 pt; beosztás és jelmagyarázat 8.5 pt
    - vonalvastagság 1.8; jelölőméret 4.5
    - fehér háttér, szöveg és tengely #222222; csak vízszintes rács #D9D9D9; felső és jobb keret nélkül
    - jelmagyarázat bal felül, keret nélkül
    - ábraméret 4.8 x 3.2 hüvelyk, constrained_layout; mentés 200 dpi PNG

### A C változat

[src/style.json](src/style.json) és [src/figures.py](src/figures.py). Ezt AI kódasszisztens (Claude) segítségével írtam, és az ábrák megnézése után javítottam. A C tehát nem egy másik modell eredménye ugyanazon a teszten, hanem egy másik munkamód: átnézett, javított, központi kód.

![A stíluslap](image/stiluslap.png)

*A közös szabályok. A narancs kontrasztja fehéren 3:1 alatt van, ezért a vonaldiagramon eltérő jelölők is megkülönböztetik a csoportokat.*

## Eredmények

![A három sorozat](image/harom_sorozat.png)

*Soronként egy munkamód. A szürke mező azt jelzi, hogy a generált kód hibával leállt.*

A méréseket magukból az ábra-objektumokból végeztem ([src/measure.py](src/measure.py)):

| Mérés | A | B | C |
|---|---|---|---|
| Elsőre lefutott | 4/6 | 3/6 | 6/6 |
| Adat helyesen ábrázolva (a lefutottakból) | 4/4 | 2/3 | 6/6 |
| Azonos ábraméret | 3/4 | 3/3 | 6/6 |
| Azonos tengelyfelirat-méret | 4/4 | 2/3 | 4/4 |
| Felső és jobb keret nélkül | 0/4 | 3/3 | 5/5 |
| Az előírt palettát használja | 1/4 | 3/3 | 5/6* |

\* A folyamatábrán a paletta a dobozok keretszíne, amit a mérőszkript nem néz. A folyamatábrán nincs tengely, ezért a tengelyes sorok nevezője kisebb.

Az A sorozat lefutott ábrái egymáshoz képest egységesnek tűnnek, de csak azért, mert a Matplotlib alapbeállításait használják.

### A hibák változatonként

- A (2 hiba): a dobozdiagramnál a telepített verzióból már eltávolított `boxplot(labels=…)` paraméter, a folyamatábránál a nem létező `plt.pi`.
- B (3 hiba): a vonaldiagramnál a hibás `plt.title.set_color` hívás, a dobozdiagramnál ugyanaz a `labels` paraméter, a folyamatábránál a nem létező `markerSize`.
- C: mind a hat ábra lefutott.

A B változat két kódja az első próbánál félbemaradt, mert a válasz hosszát túl szűkre szabtam; nagyobb kerettel újrageneráltam őket, a táblázat ezt az eredményt mutatja.

![Előtte és utána](image/elotte_utana.png)

*Fent a lefutott, de hibás B hőtérkép, lent az egyenetlen stílusú A vonaldiagram, mellettük a központi stílussal készült változat.*

## Módosítás: itt látszik a különbség

![Stílusváltozatok](image/stilusvaltozatok.png)

*Ugyanaz a két ábra négy változatban; az ábrák kódja nem változott.*

| Változtatás | C-ben | Külön generált ábráknál |
|---|---|---|
| Prezentációs méret | 3 beállítás egy helyen | minden fájl átírása vagy újragenerálása |
| Sötét háttér | 4 beállítás | ugyanígy |
| Új paletta | 2 beállítás | ugyanígy |
| Hetedik ábra | egy rövid függvény, stíluskód nélkül | új utasítás, teljes stílusleírással |

A B kódokban fájlonként 12–18 sor állít be valamilyen stílusjellemzőt, így egy változtatás hat fájlban, sok helyen jelenik meg. A jobb oldali oszlopot nem mértem időben, csak a kód szerkezetéből következik.

Egy diaoldal több ábrából, a prezentációs változattal:

![Diaoldal](image/diaoldal.png)

*Az ábrák azonos színeket, betűket és méreteket örökölnek, utólagos igazítás nélkül.*

## Ajánlott munkafolyamat

1. Először a stílusszabályt írassuk le és rögzítsük fájlban (színek, méretek, vonalak), a kontrasztot is ellenőrizve.
2. A modell a rajzoló függvényeket írja meg, amelyek nem tartalmaznak saját stílust.
3. Az adat maradjon külön fájlban, a modell ne gépelje be.
4. Minden ábrát nézzünk meg, és az adatot gépileg is ellenőrizzük.
5. Változatot mindig a központi fájlban módosítsunk.

## Korlátok

- Egyetlen, közepes méretű helyi modell, ábránként egy próbálkozás; fejlettebb modell valószínűleg kevesebb hibát vét.
- A és B eredménye nem tartalmaz hibajavító visszakérdezést, pedig a gyakorlatban az is szokásos.
- A C változat más eszközzel és emberi átnézéssel készült, ezért az A/B-vel való számszerű összevetés nem tiszta.
- Az olvashatóságot és az elrendezést nem pontoztam külső értékelőkkel; színtévesztés-szimulációt nem futtattam, a paletta a közismert Okabe–Ito színekből való.

## Reprodukálás

```bash
python src/make_data.py
python src/generate_ab.py     # a meglévő kódokat nem írja felül
python src/figures.py
python src/measure.py
python src/report_figures.py
```

Szükséges: Python (`numpy`, `matplotlib`); az A/B kódok újragenerálásához Ollama. A generált kódot futtatás előtt érdemes átnézni.
