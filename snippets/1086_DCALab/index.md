---
layout: default
codename: DCALab
title: DCA Lab - Költségátlagoláson alapuló befektetési stratégiákat vizsgáló alkalmazás
tags: finance investing dca
authors: Hartmann Ábel
---

# DCA Lab - Költségátlagoláson alapuló befektetési stratégiákat vizsgáló alkalmazás

***Mi az a DCA?***

Az ún. Dollar Cost Averaging alapvetően egy olyan tőke injekciót érintő befektetési megközelítés, amely során azonos időközönként, azonos értékű tőkét helyezünk egy befektetési eszközbe.
Egy már jól kidolgozott, diverz portfólió bővítése vagy egy befektetési alapban való részesedésünk növelése esetén, kimutathatóan ez az egyik leghatékonyabb módszer a várható hozam maximalizálására, hosszú távon.
Habár önfegyelem szükséges az alkalmazásához, további előnye, hogy egyszerűen végrehajtható és előre tervezhető.
A fontos szabály az, hogy ne nagyon térjünk el a befektetés ütemétől, és se ne parkoltassuk az adott időszakban befektetésre szánt készpénzt, se ne költsük el előre a következő időszakra szánt összeget.
A módszer leginkább olyan befektetési eszközök esetén hatékony, ahol az adott értékpapír összesített hozama, természeténél fogva, nagy bizonyossággal növekszik hosszú távon. Ilyenek lehetnek pl. a széles diverzifikációjú index követő alapok, kötvények, arany, stb.

## Motiváció

A DCA módszer leginkább közkeletű alkalmazása, ha a fizetésünk egy előre meghatározott részéből havonta veszünk S&P500 index követő befektetési alapot.
Ha csak ezt az egy értékpapírt vásároljuk, a DCA stratégia történelmileg az egyik leghatékonyabb módszer, amellyel hosszú távon szinte tökéletesen megközelítjük a részvényindex hozamát.

Na de mi van akkor, ha egy hosszabb időszakon keresztül esik a részvénypiac? Nem lehet valahogy kicselezni ezt a veszteséget? Lehet-e vajon úgy alakítani az alap DCA stratégiát, hogy jobb hozamot sajtoljunk ki vele, mindenféle cégelemzési ismeret nélkül? Mi van, ha adaptíve tartalékolunk vagy túlköltekezünk bizonyos esetekben és így alakítunk a DCA szabályokon? Bizonyos időközönként mindig van piaci esés, mi lenne, ha a hosszú emelkedések időtartamától tennénk függővé, mennyit fektetünk be?

Ezekre a kérdésekre nehéz válaszolni, főleg, hogy sosem tudhatjuk mit hoz a jövő. Bármely stratégia tesztelésére az egyetlen lehetőség, ha a történelmi adatokon vizsgáljuk a módszerünket.
Egy alapos vizsgálathoz azonban rengeteg esetet és beállítást érdemes kipróbálnunk, amey a nagy adahalmazok miatt, manuálisan lassú volna.
Persze igénybe vehetünk AI segítséget arra, hogy egy adott problémával kapcsolatban kérdést tegyünk fel, de ha számtalan esetet kell megvizsgálnunk, az AI keresőmotorként való használata nem elegendő.

Az ötlet az, hogy készítsünk egy olyan alkalmazást, amely Úgy képes általános kimutatásokat és eredményeket közölni bizonyos DCA alapú stratégiák között, hogy ráadásul a stratégia algoritmusa egyszerűen, futásidőben scriptelhető!

## Az alkalmazás specifikációja

Szerettem volna úgy nekiállni a vibe codingnak, hogy az alkalmazás képességei már az első körben a lehető legrészletesebben specifikáltak legyenek. Ezek a fontos szempontok nagyvonalakban a következőképpen listázhatók:

- A program a DCA stratégia köré épüljön elsősorban, a háttérben futó számítások bemeneti igényei is ehhez mértek, az alkalmazásnak képesnek kell lennie hiteles historikus pénzügyi adatokat megszerezni a vizsgált pénzügyi eszközhöz, a felhasználónak legyen lehetősége ezeket manuálisan is feltölteni.
- A számítások kontextusát a felhasználó határozza meg, ide értve a vizsgálat időtartomány kezdő- és végpontját, a DCA stratégia befektetési frekvenciáját, a rendszeresen befektetendő pénz menniységét, a vizsgálatban részt vevő eszközöket és a stratégia scriptelhető leírását.
- A rendszeresen befektetendő pénz mennyiségére legyen opció az inflációs tényező mértékével való rendszeres növelésre
- A scriptelés úgy működjön, hogy a felhasználó akár több soros kifejezést is implementálhat, ami a befektetési disztribúciós algoritmus törzse lesz. Az aktuális befektetésre lehessenek befolyással a felhasználó által megfogalmazható trigger események. A scripteléshez tartozzon részletes útmutató is.
- A vizsgálatok konfigurációja, eredménye, legyen menthető és előhívhaó.
- A vizsgálat eredményeképp legyen lehetőség különféle stratégiák összehasonlítására, az eredmény tartalmazza az összes gyakori pénzügyi/befektetési és kockázati mutatót, az időbeli lefolyás szempontjából érdekes metrikák pedig legyenek grafikonon is ábrázolva.
- Legyen néhány beépített konfigurációs preset a leggyakoribb viszonyítási alapként szolgáló eszközökhöz, mint S&P 500, Nasdaq 100, Russel 2000, 1 éves US diszkont kincstárjegy, 5/10/20/30 éves US államkötvények, arany, ezüst.
- A validáció és az utólagos vizsgálhatóság érdekében, álljon rendelkezésre egy részletes report az alkalmazáson belül, az alkalmazás alkalmazott módszereinek, az eredmény metrikák pontos számításának matematikai hátteréről.
- A felsoroltak legyenek vezérelve egy könnyen kezelhető, grafikus UI által, amelyen mentén megadhatók a bemenetek, megírhatók a scriptek, ábrázolható az összes eredmény, megtekinthetőek a fontos dokumentációk és menthetők a konfigurációk.
- Legyen opcionálisan egy VS Code Dev Container konfiguráció is, amivel megfelelő környezetet lehet teremteni az alkalmazás számára.

## DCS Lab Alkalmazás fejlesztése

### *Prompt*

Az első utasítást a kiadása előtt AI segítségével igyekeztem finomítani és javítani, ennek eredményeképpen a következő prompt került átadásra a Claude AI-nak.

USER:
```
[Role]
You are an expert quantitative finance developer, investment analyst, and full-stack Python software engineer specializing in algorithmic trading and portfolio analysis applications.

[Objective]
Create a production-ready, Python-based interactive web application (using a framework like Streamlit, Gradio, or Dash) along with a corresponding SDK for backtesting, testing, and analyzing Dollar-Cost Averaging (DCA) investment strategies.

[Technical & Architectural Requirements]
1. **Interactive Web UI & SDK:**
   - Provide a clean, intuitive web interface alongside a modular Python SDK.
   - Include a run button to execute the analysis pipeline based on current configurations, displaying comprehensive results upon completion.
   - Configuration Management: Add buttons to save current configurations (accessible via a dropdown menu), save analysis results, and delete or clear previously saved configs/results individually or in bulk.
   - Dynamic Visualization: Include toggleable plots/charts visually illustrating single or multiple strategy results simultaneously for comparative analysis.
   - Historical Data Upload: Allow users to upload custom historical asset price data in a pre-determined CSV/JSON format as a valid reference.

2. **Documentation / User Guide:**
   - Integrate a dedicated user guide section explaining the application's motivation, operational rules, and all optional settings—with a particular focus on the inline scripting engine.

[Base Strategy of DCA]
- **Timeline:** Starts at a user-defined start date and ends at a user-defined end date. Regular investments occur at fixed intervals (frequency options: daily, weekly, monthly, yearly), using the closing price of each respective period.
- **Contributions & Inflation:** The base invested amount remains constant or optionally scales annually according to the historical US inflation rate. Capital can be diversified across multiple assets.
- **Evaluation:** Calculate the Compound Annual Growth Rate (CAGR), standard performance metrics, and risk metrics (Volatility, Beta, Sharpe ratio, Sortino ratio, Maximum Drawdown, Value at Risk) at the ending time.

[Pipeline and User Parameters]

1. **Inputs & Timeline:**
   - Starting date & Ending date (validation required: block execution and trigger a warning if historical data falls outside this range).
   - Investing frequency (daily, weekly, monthly, yearly).
   - Invested base amount (USD) with an optional toggle for annual compounding inflation adjustment.

2. **Asset Additions & Presets:**
   - Custom ticker support via APIs (e.g., Yahoo Finance) or manual CSV/file upload.
   - Built-in default presets: S&P 500, NASDAQ 100, Russell 2000, US 1-Year Treasury Bill, US 5-Year Bond, US 10-Year Bond, US 30-Year Bond, Gold, Silver.

3. **Investment Diversification & Inline Scripting:**
   - **Inline Scripts:** Enable runtime Python inline scripts for each asset to determine the precise capital allocation per period. Scripts can reference parameters such as `tet` (trigger elapsed time, starting from 0 at the beginning of the period) or current gross investment amounts.
   - **Validation:** The sum of all asset allocation script results per step must equal the total active investment amount; otherwise, output a clear warning.
   - **Triggers & Inter-Asset References:** Allow users to define trigger reset conditions (e.g., based on absolute return thresholds over a specified period to simulate bull/bear market detection). Expose all user-defined parameters as variables usable within inline scripts. Assets may reference each other's current formula outputs (e.g., asset 2 allocation referencing asset 1 as `1 - a1`).

4. **Results & Output Metrics:**
   - Results are evaluated and reported at the holistic strategy level rather than isolated asset parts.
   - Core metrics: CAGR, Volatility, Beta, Sharpe ratio, Sortino ratio, Maximum Drawdown, Value at Risk (VaR), etc.
   - **Methodology Transparency:** Generate and display a detailed report of all mathematical formulas used in the analysis for verification.
   ```

MI:
Az eredmény log alapján egy könnyen futtatható, python alapú, webes UI-jal ellátott alkalmazást kaptunk, amely tartalmazza a kért dokmuentációt is, a scripteléshez tartozó útmutatókkal, a konfigurációk menthetőségét, trigger esemény létrehozhatóságát, eredménykimutatások, azok grafikus ábrázolását, mondhatni mindazt alapvetően, amit a specifikáció mentén megfogalmaztunk, plusz VS Codehoz alkalmas Dev Container konfigurációt is.

Itt az ideje kipróbálni működés közben!

### *Első teszt és visszajelzés*

![Kezdőképernyő teteje](image/dca_1.png){width=1080}
![Kezdőképernyő alja](image/dca_2.png){width=1080}
![Scripting útmutató](image/dca_3.png){width=1080}

***Ábra:** Az alkalmazás első iterációjának kezdőképernyője, két részletben, a felső két képen, alatta a beépített scriptelési útmutató látható. Látható, hogy az alkalmazás részletesen konfigurálható, a kívánalmaknak nagyrészt megfelel.*

Az alkalmazás sikeresen feléleszthető volt, az alap funkciók megfelelően működtek, így elkezdtem végigpróbálni az összes bonyolultabb konfigurációkal script lehetőségeket, eredmény leolvashatóságokat. Szerettem volna megtudni, hogy elegendő volt-e a specifikáció, vagy szükséges még kiegészíteni néhány megkötéssel?

Elsőként két olyan működésbeli hiányosságot találtam, amelyek nem egészen elégítik ki az eredeti elképzeléseinket.
Az egyik az, hogy az alkalmazás hibát jelez, amennyiben az adott időben allokálandó pénzek összege nem egyezik a befektetésre szánt névleges értékkel. Azonban a stratégiák bővíthetősége szempontjából mégis szeretnénk, ha valamennyire eltérhetnénk a névleges összegtől, ezért specifikáljunk egy olyan megoldást, hogy egy kapcsolóval állítható legyen, hogy szigorúan be szeretnénk-e tartani a pontos névleges összeg elköltését.
A másik gyanúra okot adó dolog pedig, hogy a tikcer alapján, a részvényindex presetek esetén a teljesítmény osztlékfizető és nem azt visszaforgató alapokat vesz figyelembe.
Második iteráció gyanánt ezek javítására utasítottam az AI-t.

USER:
```
Your provided solution works well technically, but I would like to request the following refinements:

1. **Allocation Validation Toggle:** 
   - Add a configuration switch allowing users to enable or disable warnings/errors when the sum of the asset allocation formula results does not match the base investment amount. Users should have the flexibility to either strictly enforce this match or allow allocations to differ from the base amount.

2. **Accumulating Dividend Presets:** 
   - Ensure that the default asset presets utilize accumulating funds and ETFs (total return indices that automatically reinvest dividends back into the asset) where applicable.
```

MI:
Az eredmény log alapján a kért hibák javításra kerültek, egyértelmű differenciálás született a névleges rendszeres befektetési összegés az alkalmazni kívánt közt és a referenciaként alkalmazott új eszközök is a  tickerek alapján megfelelőnek bizonyultak.


### *Második teszt és visszajelzés*

Az újabb utasítás hatására valóban megjavultak a felfedezett hibajelenségek, így mélyebben beleástam magam a scriptelés tesztelésébe.
Egyszerű stratégiákat könnyedén ki tudtam próbálni, főleg, hogy az alkalmazás a rendelkezésünkre bocsát stratégia preseteket is, amelyek egyébként sokat segítenek az elindulásban, hogyan is kell pontosan elvégezni a scriptek írását.

Már az alkalmazás első verziójával kaptunk lehetőséget paraméterek létrehozására, hasonlóan a trigger események definiálásához, ezek a paraméterek azonban lokális változóként működnek minden ciklusban, így átívelően nem használhatók több script hívás közt. Hasznos lenne, ha valamilyen globális változók képében erre is volna megoldás.

Ami feltűnt, hogy ugyan léteznek előre definiát, kitűntetett globális változók az vizsgálati folyamat teljes íve során kezelt értékekre, mint az eddigi befektetett összeg, de például nem létezik globális változó a használt instrumentumokba fektetett eddigi összegekről, ami gyakori hivatkozási alap lehetne.
Továbbá nem minden stratégiai hivatkozás fedhető le előre kitalált globális változókkal, amit az alkalmazás automatikusan generál, szükség volna olyan lehetőségre is, hogy ne csak trigger eseményt definiálhasson a felhasználó, hanem globális változót is.

Mindezeket figyelembe véve, újabb utasítással igyekeztem bővíteni a specifikációk listáját.

USER:
```
Your provided solution works well technically, but I would like to request a few additional refinements:

1. **Asset-Specific Cumulative Investment Variables:**
   - In addition to the global `invested` variable (which tracks the total money invested across the entire strategy to date), automatically expose asset-specific variables in the format `invested_<asset_name>` (e.g., `invested_sp500`). These should track the cumulative amount invested into that specific asset up to the current timestep.

2. **Persistent Global User-Defined Variables:**
   - Allow users to define custom global variables outside the script editor (or initialize them globally) that persist across the entire simulation loop. If a script updates the value of one of these global variables during an execution step, the updated value must be retained for all subsequent timesteps until it is modified again.
```

MI:
Az alkalmazáson belüli dokumentációt olvasva rájöttem, hogy egyrészt hiányoznak a beépített változók közül az egyes eszköz szeletek aktuális piaci értékének lekérdezési lehetőségei. Ezen kívül jó volna lehetővé tenni, hogy egy script kimenete negatív allokációt is engedélyezzen, azaz lehessen eladni az adott eszköz állományából, de negatív ne lehessen az állomány.

Teszt nélkül újabb specifikációt adtam át az AI részére.

USER:
```
Your provided solution works well technically, but I would like to request a few additional refinements:

* Add built in variables available in scripts not only returning with total portfolio market value (marked by 'pv' currently), but market value of particular assets too.
* There must be a switch to optionally allow negative allocation for a script output of a step while negative market value, negative total allocation of a particular asset in the portfolio is not allowed.
```

MI:
A kért változtatásokat az AI elvégezte. Amit talán nem említettem és a program elég körültekintően segíti a scriptek debugolását különféle figyelmeztetésekkel. A teszt során ilyen hibajelenségre akadtam, ugyanis a legutolsó specifikáció mentén nemcsak a negatív allokáció lehetősége épült be a rendszerbe, de ehhez limitációk is születtek, mégpedig az, hogy sem a piaci érték (tehát a valós állományérték), se pedig a nettó tőke bázis értékw nem mehet nulla alá. Előbbi érthető, utóbbi viszont pont akadálya annak, hogy teljesen eladjuk egy eszköz állományát. Elég volna csak arra limitálni az eladásokat, hogy az állományérték ne legyen negatív (hitel, opciós shortolás nem érdekel bennünket ebben az alkalmazásban).

USER:
```
Your provided solution works well technically, but I would like to request a few additional refinements:

* Last time you introduced a rule for negative allocation enabling mode that negative allocation (sell) at a step must cap with minimum of invested net amount and market value of the particular asset. Actually, sell must cap only with market value but not with net invested amount. I know it would cause negative net invested amount in your calculations but solve these data representations somehow reasonably.
```

### *Teszt példa - Full S&P 500 vs 1-year T-Bill buffer*

**Stratégia alapötlete:** Az egyéves USA kincstárjegy vásárlásával megközelítőleg a kockázatmentes hozamráta mellett halmozhatunk készpénzt, hiszen ezen eszköz volatilitása csekélynek mondható.
A rendszeres befektetés alkalmával ne kizárólag S&P 500-ba fektessünk, hanem az összeg 20%-át (*buffer_rate*) kincstárjegybe. Ez a 0-s állapot (*state*). Amennyiben a legutóbbi visszaesés óta már eltelt 4 év, "kezdjünk el félni", és halmozzuk a kincstárjegy állományt, amennyiben a teljes portfólió értékünknek kevesebb, mint 20%-át teszi ki.
Definiáljunk egy trigger eseményt, ha egy éves időablakon belül legalább 20%-ot esett az S&P 500 árfolyama, onnantól kezdve a rendszeres keret teljes egészét S&P 500-ba fektetjük, és az eddig félretett kincstárjegy állomány (*mv_2_dd*) értékének 5%-át (*reallocation*) S&P 500-ba csoportosítjuk át. Ez az 1-es állapot.
Ennél drasztikusabb trigger esemény, ha az S&P 500 visszaesése 30%, akkor kezdjünk el havi 10% kincstárjegy állomány átcsoportosítani.
Definiáljunk egy másik trigger eseményt, amennyiben egy éves távon 25%-ot emelkedett az S&P 500 árfolyama, váltsunk vissza a 0-s állapotba, hogy ezzel reagálni tudjunk a visszaesés utáni visszapattanásra.
A befektetendő rendszeres összeget inflációval korrigáljuk, és a vizsgálati időtáv szóljon az elmúlt 30 évre, havi rendszerességű befektetés mellett.

**Trigger események, globális változók, paraméterek**

![Idő beállítások](image/dca_4.png){width=1080}
![Változók, triggerek](image/dca_5.png){width=1080}

**Script az S&P 500 eszközhöz (asset #1)**

```
if fired_ddsp500:
   state = 1
   mv_2_dd = pv_tbill_1y
if fired_upsp500:
   state = 0
if fired_tiltsp500:
    state = 2
    mv_2_dd = pv_tbill_1y
if state == 0:
   buffer_rate = 0.2
   if (tet_ddsp500 > 48) and (pv_tbill_1y < (pv_sp500*0.2)):
      buffer_rate = 1.0
   w_1 = 1.0 - buffer_rate
   w_2 = 0.0
if state == 1:
   w_1 = 1.0
   w_2 = aggression_rate
if state == 2:
    w_1 = 1.0
    w_2 = tilt_rate
reallocation = w_2 * mv_2_dd
if reallocation > pv_tbill_1y:
   reallocation = pv_tbill_1y
reallocation = min(reallocation, min(pv_tbill_1y, invested_tbill_1y))
w_1 * amount + reallocation
```

**Script az 1 éves kincstárjegy eszközhöz (asset #2)**
```
if state == 0:
   w = buffer_rate
else:
   w = 0.0
w * amount - reallocation
```

**Eredmények, kimutatások**

![Éves megtérülés](image/dca_6.png){width=1080}
![Visszaesések](image/dca_7.png){width=1080}
![Volatilitás](image/dca_8.png){width=1080}
![Eredmény metrikák](image/dca_9.png){width=1080}

Az sárga színnel ábrázolt, tiszta S&P 500 befektetéshez képest azt figyelhetjük meg elsősorban, hogy bár nem teszteltük időablakok sorozatára, hogy minden esetben igaz-e, de nagy valószínűséggel az S&P 500 teljesítményét, szimplán előre eltervezett mechanikus módszerrel szinte lehetetlen felülmúlni. A fő CAGR mérőszám azt mutatja, hogy évesített szinten 0.3 százalékpontos hátrányban van a saját stratégiánk, hozam tekintetében, ami egyben 5-10%-os hozamkülönbséget jelent 30 éves távlatban. Ezért a hátrányért cserébe viszont jelentős volatilitás csökkenést mutattunk ki a saját stratégiánk javára, ami azt jelenti, hogy a válaság időszakok során láthatóan közel 10%-kal (nem százalékponttal) kisebb kockázati szintünk. Az alkalmazás ezáltal akár segíthet passzív befektetési stratégiák egyéni kockázati szintjének beállításában.


## Tanulságok

- Az elkészült alkalmazás egyszerűen futtatható, azonban a scriptelhetőségi igény miatt van némi íves tanulási görbéje a használatának.
- A specifikációk kidolgozása és az ebből való utasítás készítés közepes mennyiségű időt vett igénybe (két másik hasonló jellegű, vibe codeolt alkalmazásomhoz viszonyítva), viszont cserébe a mérőszámok, kimutatások bőségesek és helyesnek tűnnek, egyszerű kutatásokhoz használható a program.
- A globális változók létrehozhatósága segít kitágítani a DCA kereteit, alkalmassá válik tőle a szoftver arra is, hogy adott időintervallumokban tőke áthelyezést végezzünk, ne csak a rendszeres, befektetésre szánt összeget osszuk el minden ciklusban. Valójában olyannyira eltérhetűnk a DCA stratégiától, hogy az már közel sem nevezhető annak, az egyetlen nyoma a kötelező rendszerességű, előre megszabott befektetés képében marad meg, de igazság szerint ezt is átalakíthatjuk, hiszen globális változóban akár készpénzként is félretehetjük az időszakos összegeket.
- Az alkalmazás korlátai ott érhetők tetten, hogy ciklikus műveletvégzésre lett felépítve, emiatt igazi stop-loss jellegű, hirtelen reakciót igénylő stratégiai komponensek implementálására nem alkalmas jelen formájában, bár valószínűleg alkalmassá lehetne tenni 1-2 fejlesztési iterációval. Mivel napi gyakoriságú befektetési lehetőségünk is van, ezért nehézkesen, de akár napi mintavétel mentén viszonylag reagens stratégiákat is implementálhatunk, de az sem éri el a daytrading szintű reakciós időt. Persze az eredeti cél inkább eszközosztályok vizsgálatát tűzte ki célul, ahol ezen hirtelen reakciós lehetőségek ritkán érdekesek, az alkalmazás mindenesetre egyelőre nem univerzális.
- Első továbbfejlesztési lehetőségként a leghasznosabb fejlőséd az lenne, ha nemcsak egy időablakra tudnánk vizsgálódni egyszerre, hanem időablak sorozatra is, hogy akár mozgóátlagokra is tudjunk eloszlásokat és időbeli változásokat kimutatni.

***Van-e értelme/előnye az alkalmazásnak?***

Felmerülhet a kérdés, hogy van-e valódi haszna egy ilyen alkalmazás elkészítésének, hiszen egyelőre a képességei a DCA köré limitáltak, nem beszélve arról, hogy tulajdonképpen a működés nem szól másról, mint komplex lekérdezésekről, historikus árfolyam adatok alapján. Erre a feladatra akár a Perplexity promptolása is elegendő lehetne, kell-e egyáltalán külön alkalmazást fejleszteni?

Erre az volna a válaszom, hogy az alkalmazás erőssége a fix keretrendszerbe épített scriptelési lehetőség, amellyel egyrészt biztosíthatjuk azt, hogy azonos körülmények mentén végezzük az összehasonlításokat, ne függjünk a promptolt AI modell aktuális találataitól, másrészt a vizsgálatok utasításainak nagy része állandó lenne, az alkalmazás során pedig szinte csak a scriptek megírásával kell törődnünk. A skill készítése az alkalmazás helyett ugyan középút lehetne, de a biztos eredmény érdekében előfordulhat, hogy amellett is pontosabb kontextust kell megadnunk, nemcsak egyszerűen a scriptet.

Az alkamazáls letölthető [innen](resource/dca_lab.zip).