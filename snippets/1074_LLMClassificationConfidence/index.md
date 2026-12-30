---
layout: default
codename: LLMClassificationConfidence
title: "LLM-alapú osztályozás: a log-valószínűségtől a döntési stratégiáig"
tags: snippets mieset
authors: Kovács Nóra Anna
---

# LLM-alapú osztályozás: a log-valószínűségtől a döntési stratégiáig

Ha egy nyelvi modellel szövegeket szűrünk, az „igen/nem” válasz mögött a modell egy számszerű pontszámot is ad: azt, hogy mekkora valószínűséget rendelt az egyik, illetve a másik válaszbetűhöz (ennek logaritmusa a log-valószínűség). Azt néztem meg, mire használható ez a pontszám egy egyszerű feladaton. A modellnek egy rövid, kutatási kivonatra hasonlító szövegről kell eldöntenie, hogy az leír-e valóban megtörtént gyógyszermellékhatást (és nem csak feltételez, tagad vagy általában említ ilyet).

## Tanulságok

- A döntési küszöb az a pontszám, amely fölött a válasz „igen”. Hogy hol érdemes meghúzni, az a céltól függ. Ugyanazzal a modellel a teszthalmazon elérhető volt 1,00 recall 0,73 precision mellett, vagy 1,00 precision 0,47 recall mellett.
- A modell pontszámai erősen a két szélsőérték köré koncentrálódnak: a „p = 0,5” körüli bizonytalan sáv alig tartalmaz szöveget, a hibák egy része mégis 99% feletti „bizonyossággal” született (4 a 105-ből).
- Ezért a két válaszlehetőségre normalizált tokenvalószínűség nem tekinthető automatikusan a pozitív osztályhoz tartozás kalibrált valószínűségének; a küszöböt címkézett adaton kell beállítani.
- A vizsgált példákban elsősorban a feltételes megfogalmazások („ha … jelentkezik”, „előfordulhat”) okoztak hibát, nem a tagadás.
- A közvetlenül kért bizonyossági értékek kevésbé differenciáltak: a 70 kérdésre mindössze ötféle számot adott.

- A válaszbetűk **felcserélése** (A = nem, B = igen) eltolta a pontszámokat: az eredetileg választott küszöbök nem vihetők át, és a fenti kompromisszum számai is promptfüggők.

## A kísérlet

**Adatok:** 210 szintetikus magyar mini-absztrakt, ebből 60 pozitív, 7 kategóriában: egyértelmű és közvetett mellékhatás, tagadás, hipotetikus állítás, gyógyszer mellékhatás nélkül, nem gyógyszer okozta tünet, egyértelmű negatív. A validációs és a teszthalmaz (105–105) különböző mondatsablonokból készült ([src/make_dataset.py](src/make_dataset.py), [data/abstracts.csv](data/abstracts.csv)).

**Modell:** `gemma3:12b`, Ollama, `temperature=0`, `seed=1074`, egyetlen generált token, `top_logprobs=20`.

    Feladat: döntsd el, hogy a szöveg beszámol-e ténylegesen megfigyelt gyógyszermellékhatásról.
    Nem számít: tagadott, feltételezett vagy csak lehetséges mellékhatás, illetve nem gyógyszer okozta tünet.
    Válasz egyetlen betűvel: A = igen, B = nem.

    Szöveg: {text}

    Válasz:

**Pontszám:** `z = logp(A) − logp(B)`, ebből `p = 1 / (1 + e^(−z))`. Mind a 210 esetben mindkét betű szerepelt a jelöltek között, együttes valószínűségük legalább 0,999 volt, a normalizálás során tehát csak elhanyagolható maradék valószínűségi tömeget hagytam figyelmen kívül.

A képlet magyarázata: a modell megadja az A („igen”) és a B („nem”) betű log-valószínűségét, `logp(A)` és `logp(B)`. A kettő különbsége a `z` pontszám: pozitív, ha a modell az A felé hajlik, nulla, ha a kettő egyforma. A `p` ugyanezt 0 és 1 közé vetíti: `P(A) / (P(A) + P(B))`, ami átrendezve a fenti képlet. A küszöb az a `z` (vagy a neki megfelelő `p`) érték, amelytől kezdve a szöveget pozitívnak tekintem.

**Küszöbök** (a validációs halmazon választottam ki őket, majd változtatás nélkül alkalmaztam a teszthalmazon):

| Stratégia | Szabály | z küszöb | p küszöb |
|---|---|---|---|
| alapértelmezett | p = 0,5 | 0 | 0,5 |
| recall-központú | a legmagasabb küszöb, ahol recall ≥ 0,96 | −4,90 | 0,0074 |
| F1-központú | maximális F1 | 4,72 | 0,991 |
| precision-központú | a legalacsonyabb küszöb, ahol precision ≥ 0,95 | 10,96 | 0,99998 |

## Eredmények a teszthalmazon

Küszöbtől független mérőszámok:

- ROC-AUC: 0,990. Annak a valószínűsége, hogy egy véletlen pozitív szöveg magasabb pontszámot kap, mint egy véletlen negatív (1 a tökéletes, 0,5 a véletlen).
- Average Precision (AP): 0,980. A precision–recall görbét egyetlen számban összegzi: a küszöbönkénti precision értékek átlaga a recall növekményével súlyozva (a trapézszabállyal számolt PR-AUC ettől kissé eltérhet).
- Brier-pontszám: 0,085. A `p` érték és a valós címke négyzetes eltérésének átlaga (minél kisebb, annál jobb).

A validációs halmazon ugyanezek: 0,963, 0,898 és 0,095.

A táblázat oszlopai: az accuracy a helyes döntések aránya; a precision azt mutatja, hogy a pozitívnak jelöltek közül mennyi valóban pozitív; a recall azt, hogy a valódi pozitívok közül mennyit talált meg; az F1 a precision és a recall harmonikus átlaga; az FPR a tévesen riasztott negatívok, az FNR a kihagyott pozitívok aránya.

| Stratégia | Accuracy | Precision | Recall | F1 | FPR | FNR |
|---|---|---|---|---|---|---|
| alapértelmezett | 0,905 | 0,763 | 0,967 | 0,853 | 0,120 | 0,033 |
| recall-központú | 0,895 | 0,732 | **1,000** | 0,845 | 0,147 | 0,000 |
| F1-központú | 0,933 | 0,871 | 0,900 | **0,885** | 0,053 | 0,100 |
| precision-központú | 0,848 | **1,000** | 0,467 | 0,636 | 0,000 | 0,533 |

![Precision, recall és F1 a küszöb függvényében](image/kuszob_gorbek.png)

*Széles tartományban alig változik semmi; a precision-központú küszöb már a meredek szakaszon van, ezért érzékeny.*

![PR-görbe](image/pr_gorbe.png)

*A három választott működési pont a precision–recall görbén.*

![ROC-görbe](image/roc_gorbe.png)

*Ugyanezek a pontok a ROC-görbén; a magas AUC önmagában nem mondja meg, hol érdemes dönteni.*

![Tévesztési mátrixok](image/tevesztesi_matrixok.png)

*A küszöb emelésével a hamis pozitívok eltűnnek, a kihagyott mellékhatások száma viszont nő.*

A precision-központú küszöb jól mutatja a validáció korlátját: a validációs halmazon 0,23 recallt adott, a teszten 0,47-et. A szélső küszöbökhöz tartozó teljesítmény néhány minta besorolására is érzékeny.

## Emberi ellenőrzési sáv

![A pontszámok eloszlása](image/pontszam_eloszlas.png)

*A két osztály nagy része jól elkülönül; a keveredés a sárga sávon belül van.*

| Sáv a teszthalmazon | Emberhez kerül | Automatikus | Hiba az automatikus részben |
|---|---|---|---|
| a recall- és precision-küszöb között | 27 (26%) | 78 | **0** |
| „bizonytalan”: 0,1 < p < 0,9 | 5 (5%) | 100 | 7 |

A kézenfekvőnek tűnő „0,1 és 0,9 között nézze meg ember” szabály itt szinte semmit nem szűr ki. A validációs adaton választott sáv a szövegek negyedét küldi emberhez, és a maradékban a teszten nem maradt hiba (a validációs halmazon egy hibás eset maradt).

## Kalibráció és szöveges bizonyosság

![Megbízhatósági diagram](image/megbizhatosag.png)

*A p értékek a két szélre tömörülnek; a legfelső sávban a modell átlagosan 0,99-et jelez, de a szövegeknek csak 78%-a pozitív. A narancs négyzetek a Platt-kalibráció utáni értékek.*

Külön kérdésben 0–100 közötti számot is kértem az adathalmaz egyharmadára (minden harmadik szövegre, összesen 70-re). Az utasítás eleje megegyezett az osztályozóéval, a vége ez volt:

    Mennyire vagy biztos abban, hogy a válasz igen? Egyetlen egész számot írj 0 és 100 között.

    Szöveg: {text}

    Szám:

A kérdés tehát nem a modell saját döntésének helyességére, hanem az „igen” válaszra vonatkozik, ezért a számot a pozitív osztály pontszámaként értékeltem. A megfogalmazás ettől még félreérthető lehet a modell számára. A válaszok csak ezek voltak: 0, 20, 60, 75, 95. A 95-öt kapott 28 szövegből 8 negatív volt. Ugyanezen a 70 szövegen a ROC-AUC a szöveges számmal 0,92, a log-valószínűséggel 0,98.

A legfelső sáv 36 szövege mutatja a túlzott magabiztosságot: 0,99 körüli átlagos p mellett a valódi pozitívok aránya 0,78. A középső sávokban 2–2 példa van, ezekből nem lehet következtetni.

### Javítható-e a kalibráció?

Platt-kalibrációt is kipróbáltam: a validációs halmazon egy egyváltozós logisztikus regressziót illesztettem a `z` pontszámra (`p_kal = 1 / (1 + e^(−(0,282·z − 1,164)))`), majd a teszthalmazon alkalmaztam.

| Teszthalmaz | Eredeti p | Kalibrált p |
|---|---|---|
| Brier-pontszám | 0,085 | 0,043 |
| Log-veszteség | 0,389 | 0,153 |

Mindkét mérőszám nagyjából a felére vagy az alá csökkent. A kalibráció a szövegek sorrendjét nem változtatja meg, ezért a ROC-AUC, az AP és a megfelelően átszámolt küszöbökkel hozott döntések ugyanazok maradnak; a `p` értelmezhetősége javul. A javulás nem jelent teljes kalibráltságot: a felső sávban a kalibrált átlag 0,87, miközben ott mind a 26 szöveg pozitív, a középső sávokban pedig csak 3–5 példa van.

## Mi történik, ha felcseréljük a betűket?

Ugyanazt a 210 szöveget lefuttattam úgy is, hogy a promptban `A = nem, B = igen` szerepelt. p = 0,5 küszöbnél 210-ből 15 döntés változott meg, **mind „nem”-ről „igen”-re**. A modell tehát nem közömbös arra, melyik betű mit jelent (a betű és a felsorolásban elfoglalt hely hatását ez a próba nem választja szét).

| Teszthalmaz | eredeti: precision / recall | felcserélt: precision / recall |
|---|---|---|
| p = 0,5 | 0,763 / 0,967 | 0,698 / 1,000 |
| recall-központú, az eredeti küszöbbel | 0,732 / 1,000 | 0,667 / 1,000 |
| recall-központú, újraválasztott küszöbbel | 0,732 / 1,000 | 0,935 / 0,967 |
| precision-központú, újraválasztott küszöbbel | 1,000 / 0,467 | 1,000 / 0,867 |

A felcserélt változat ROC-AUC értéke 0,998 (eredeti: 0,990), az AP 0,995 (0,980), és saját validációs küszöbökkel jóval kedvezőbb a kompromisszum. A fő eredményeket ennek ellenére az előre rögzített, eredeti prompttal közlöm: a jobb változatot a teszthalmaz alapján utólag kiválasztani torzítás volna. A tanulság az, hogy a válaszbetűk kiosztását is a validációs halmazon érdemes kipróbálni, és a küszöb mindig egy konkrét prompthoz tartozik.

## Hibaelemzés

A p = 0,5 küszöbnél a 10 teszthibából 8 hipotetikus mondat. A legmagabiztosabb tévedések:

| Szöveg (valódi címke: nem) | z |
|---|---|
| „Az irányelv a ibuprofen alkalmazásakor rendszeres ellenőrzést javasol a mellékhatások megelőzésére.” | 7,2 |
| „Amennyiben a ciszplatin szedése közben hasmenés jelentkezik, a beteg forduljon orvoshoz.” | 6,0 |
| „A betegeket tájékoztattuk, hogy a vankomicin mellett QT-megnyúlás is előfordulhat.” | 5,9 |

A tagadó mondatok egyikét sem osztályozta rosszul. A közvetett pozitívok (pl. „a laborértékek romlottak, leállítás után normalizálódtak”) a magas küszöböknél vesznek el először.

## Gyakorlati ajánlás

- Irodalomszűrés, ahol nem szabad kihagyni semmit: recall-központú küszöb, a találatokat ember nézi át.
- Automatikus riasztás, ahol a téves jelzés drága: magas küszöb, és tudomásul kell venni a kihagyásokat.
- Vegyes folyamat: két küszöb, a köztes sáv emberhez.
- A küszöböt modell-, prompt- vagy adatváltáskor újra kell választani.
- A teszten látott hibátlan automatikus rész 78 döntésre vonatkozik; ez nem garancia, az automatikusan kezelt szövegekből is érdemes rendszeresen mintát ellenőrizni.

## Korlátok

- A szövegek sablonból készültek, rövidek és egyszerűek, néhol névelőhibásak („a ibuprofen”); valódi absztraktokon gyengébb eredmény várható.
- A 105 elemű halmazokon egyetlen példa 3 százalékpontot mozgat a recallon.
- Egyetlen modell, egyetlen prompt, egy futás. Az A/B kiosztás hatását egyetlen cserével vizsgáltam.
- A p kalibráció nélkül nem olvasható a pozitív osztály valószínűségeként; a Platt-illesztés is csak 105 példán alapul.

## Reprodukálás

```bash
python src/make_dataset.py
python src/run_model.py
python src/run_model.py verbal
python src/run_model.py swap
python src/analyze.py
python src/swap_check.py
```

Szükséges: Python (`numpy`, `matplotlib`, `scikit-learn`), Ollama a `gemma3:12b` modellel. Egy osztályozás átlagosan 6 s volt egy laptopon. A nyers kimenetek a [results](results) mappában vannak.
