---
layout: default
codename: PortfolioTracker
title: "Értékpapír portfólió követés, saját metrikákkal"
tags: finance stock-market
authors: Hartmann Ábel
---


# Értékpapír portfólió követés, saját metrikákkal

***Az alkalmazás github oldala:*** [https://github.com/Gearsetter/portfolio_tracker](https://github.com/Gearsetter/portfolio_tracker)

## Miért van szükség saját alkalmazásra?

Nem is olyan régen még kézzel vezettem magamnak egy olyan táblázatot, amely tartalmazta az értékpapír tranzakcióimat, annak, érdekében, hogy rendelkezésemre álljon egy egyszerűsített kivonat a portfólióm állapotáról, ahhoz képest, mint amit a brókerszámla szolgáltatója biztosít, letölthető activity reportok formájában.

Ahogy a tranzakciók száma bővül, egyre nő a táblázat lapok mérete is, nem beszélve arról, hogy a táblázat frissítése minden tranzakció után jó pár percet igénybe vesz.

Az igényelt egyszerűsített nyilvántartásnak ára is van. A tranzakciós díjak, valutaátváltások nyomán egyre bizonytalanabb a numerikus hibák hatása, mind a készpénzállomány pontos értéke, mind a portfólió teljesítmény megítélése szempontjából.

Kézzel írni parser és kivonatoló alkalmazást valószínűleg így sem érné meg saját célra, de így, hogy most már különféle AI modellek várják, hogy kódot generáltassunk velük, érdemes tenni egy próbát.

### *Kontextus*

A brókerszámlát az Interactive Brokers (IBKR) biztosítja, azon belül adómentes *Tartós Befetetési Számla* alszámlákat használok, állományi díj nincs, a rendszeres havidíj állandó és elhanyagolható, így ezen szempontokat nem is szeretném figyelembe venni a portfólió teljesítmény tekintetében, kivéve a tranzakciós díjakat, mert azok szorosan a befektetési tevékenység részét képezik.
A magyar adóilletőséggel elérhető Tartós Befektetési Számla miatt a brókerszámlák alapdevizája HUF, a befizetések is HUF devizában történnek, míg az értékpapírok többsége USD-ben vásárolt, így a portfólió teljesítmény a deviza árfolyamok változásától is függ rövid távon.
A számlákon való aktivitás befektetési módszertanokat követ, így egy kereskedésre szánt számlához képes kevesebb tranzakcióval kell dolgozni, a tranzakciók teljes listájának archiválása indokolható.

### *Hiányzó metrikák - Mi az, ami nincs, de kéne?*

**USD alapú teljesítmény kimutatás**
A HUF alapdeviza miatt (amit nem szeretnék átállítani) a brókerszámla szolgáltató HUF alapon jelzi a protfólió teljesítményt, miközben az összemérhetőség tekintetében sokkal célszerűbb lenne az USD alapú elszámolás. Szeretném, hogy a tranzakciók pillanatában is és a pillanatnyi teljesítmény értékeléséhez is legyenek USD alapú számítások.

**MWR teljesítménymetrika TWR helyett**
A brókerszámlák a portfólió teljesítmény mérésére TWR (Time Weighted Return) számítást használnak. Ez azt jelenti, hogy a számlára befele és számláról kifele történő készpénzáramok közt időszeleteket definiálnak és ezeken belül mérik a portfólió teljesítményét, majd a részteljesítményeket súlyozottan átlagolják az időszelet hossza szerint. Ez azonban nem megfelelő számunkra, mert inkább méri a döntéseink teljesítményének átlagát, mint a vagyonunk gyarapodásának teljesítményét.
Sokkal megfelelőbb volna az MWR (Money Weighted Return) módszerhez hasonló számítás, amely során minden egyes tőkebeáramlás (esetünkben inkább pozíció vásárlás) alkalmával annak a tőke szeletnek az egyedi teljesítményét méri, majd ezeket átlagolja az alaptőkék szerint súlyozva. Mivel alapvetően nem akarunk készpénzt tartani a számlán huzamos ideig, és a pozítiók teljesítményét külön-külön nem szeretnénk vizsgálni, elegendő, ha a tranzakciók bruttó értékét vesszük tőke be- vagy kiáramlásnak a portfóliót tekintve. Tehát az összesített tőkealapot a tranzakció értékek, eltelt idővel súlyozott előjeles összege kéne jelentse, amit a teljes portfólió aktuális értékéhez viszonyítanánk.

**CAGR**
A hosszú távú teljesítménymérés legfontosabb mértéke az évesített növekedési ráta, szeretnénk ezért egy megbízható számítást a CAGR (Compound Annualized Growth Rate) értékére, forintban és dollárban is.
Ehhez csak annyiban kellene módosítani az imént leírt MWR-hez hasonló számítást, hogy az eltelt idő súlyok évekre legyenek normálva.

**Összevethetőség a piaci teljesítménnyel - Mi lett volna, ha?**
Gyakori jelenség, hogy a befektetők az S&P500 részvényindex teljesítményéhez hasonlítják a sajátjukat, ezért szeretnénk egy igazságos összevetést készíteni a saját teljesítményünkkel.
Induljunk ki abból, hogy mi lett volna, ha minden egyes tranzakciónk tőkealapjából S&P500 részvényindexet vettünk volna vagy adtunk volna el? Mekkora lenne ezzel a módszerrel a portfóliónk jelenlegi értéke? Mi lenne ennek a CAGR értéke? Mindezt USD devizában számolva.
Az indexet befektetési alapok értékpapírjának formájában (ETF) vásárolhatjuk meg, válasszuk most a Vanguard accumulating értékpapírját, amely az osztalékot önmagába visszaforgtja, nem fizeti ki. Ennek ticker szimbóluma VUAA.

## Kódgenerálás AI segítségével

A megoldás 2026.11.03.-án készült el a Claude Sonnet 5.5 modelljével, webes chat mentén futtatva, max efforton.

A saját igényem elsősorban az volt, hogy ne kézzel kelljen többé a saját táblázataimat szerkesztenem, hanem Activity Statement dokumentumokat inputként megadva, bármikor generálhassam magamnak a táblázatot. Éppen ezért, a már meglévő táblázatom formátumát és az ott használt számításokat vettem alapul, hogy az elkalmazás alapvetően ezeket reprodukálja.

### *Prompt*

A specifikációim emiatt elég részletesek, nem szerettem volna a véletlenre bízni a kalkulációk módját és az elrendezést. Egy nyers pontot készítettem, amelyet Google Gemini segítségével finomítottam, majd azt adtam át a Claudenak. Ebből kiderül az is, milyen formai és matematikai specifikációkat fogalmaztam meg:

```
Act as an expert Python developer, financial engineer, and spreadsheet automation specialist.

I invest in stock equities via Interactive Brokers (IBKR). I want a complete, production-ready Python application with a clean graphical user interface (e.g., Streamlit, PyQt, or Gradio) that allows me to upload my IBKR Activity Statements in .csv or .html format. The application should process the data and generate a professionally formatted, formula-driven Excel spreadsheet tailored to my exact rules and organization needs.

[User Profile & Conditions]
- Base currency: HUF (Hungarian Forint). I always deposit in HUF, while my assets are mostly bought in USD or EUR.
- Key requirements: Archive transaction history, dividend payments, deposits, and currency transactions; calculate time-weighted CAGR in both HUF and USD nominal terms; simulate performance compared to an instantaneous investment into the S&P500 stock index (VUAA); and track current portfolio positions, values (refreshable via a button), cash balances, and total portfolio value.

[Spreadsheet Structure & Section Rules]
(Note: Ensure sections are stacked sequentially vertically with proper spacing so they do not overlap.)

1. Section 1: Stock Transactions (Columns A to H)
- Row 1: Header (Name, Ticker, Quantity, Price, Total, Fee, Currency, Date). Labels can also match IBKR terminology (Stock full name, ticker symbol, quantity, transaction price, proceeds/quantity*price, commission, currency symbol, date/time).
- Subsequent rows: Insert each stock transaction chronologically ordered by date/time. Extract transaction currency from the respective sub-header in the activity statement. Sells must have negative signs for quantity/totals accordingly.

2. Section 2: Dividend Payouts (Columns A to H)
- Place this section vertically below Section 1 (leaving 5 empty rows).
- Row 1: Header (Name, Ticker, Quantity, Dividend, Total, Withholding Tax, Currency, Date).
- Subsequent rows: Dividend transactions ordered chronologically by date/time. Include other dividend fees (if any) added to the fee cell. Synchronize corresponding dividends, taxes, and fees by date/time. Currency is obtained from the activity statement sub-header.

3. Section 3: Deposits & Withdrawals (Columns A to E)
- Place this section vertically below Section 2 (leaving 5 empty rows).
- Row 1: Header (Description, Amount, USD.HUF, USD Amount, Date).
- Description: deposit, withdrawal, or monthly fee. Amount: money moved. USD.HUF: closing USD/HUF exchange rate on that date. USD Amount: Amount * USD.HUF. Date: date/time. Ordered chronologically.

4. Section 4: Currency / Forex Transactions (Columns A to H)
- Place this section vertically below Section 3 (leaving 5 empty rows).
- Row 1: Header (Currency Bought, Quantity, Price, Total, Fee, Currency Paid, Date).
- Example: If USD.HUF, USD is bought for HUF. Ordered chronologically based on forex sub-headers.

5. Section 5: Stock Transaction Extensions (Columns J to P added directly to Section 1 rows)
- Column J (Gross): {Total} + {Fee}
- Column K (Current Price): Latest closing price of the stock.
- Column L (Current Total): {Quantity} * {Current Price}
- Column M (USD Total): {Total} converted to USD using the closing exchange rate on the purchase date (remains unchanged if originally USD).
- Column N (USD Gross): {Gross} converted to USD using the closing exchange rate on the purchase date.
- Column O (USD Current Total): {Current Total} converted to USD on the purchase date.
- Column P (VUAA Quantity): Equivalent quantity of VUAA stock worth {USD Total} based on VUAA's closing price on the purchase date.

6. Section 6: Portfolio Positions Summary (Columns J to Q)
- Place this section vertically below Section 5 extensions (leaving 5 empty rows).
- Column J (Ticker): Unique list of all stock tickers bought.
- Column K (Quantity): Net quantity sum for each ticker.
- Column L (Current Price): Last closing price.
- Column M (Value): {Quantity} * {Current Price}
- Column N (Return): {Value} / {Gross}
- Column O (USD Value): {Value} converted to USD based on the latest USD exchange rate.
- Column P (USD Return): {USD Value} / {USD Gross}
- Column Q (CAGR): Leave empty.

7. Section 7: Cash Balances Summary
- Immediately following Section 6 rows, add rows for HUF, USD, EUR, and any currency traded.
- Column J: Currency symbol.
- Column K: Net cash balance computed from deposits, dividends, stock trades, and forex transactions (must match IBKR cash balance statement).
- Columns L, M, N, P, Q: Empty.
- Column O: Converted to USD using the latest closing rate.

8. Section 8: Portfolio Value Summary (USD)
- Leave 1 empty row after Section 7, then create a summary row.
- Column J: 'Summary (USD)'
- Columns K, L, M, N: Empty.
- Column O: Sum of Column O cells in Sections 6 and 7.
- Column P: Column O divided by the sum of USD Amount cells in the Deposit section.
- Column Q: Time-Weighted CAGR = (Column P)^(1 / Weighted Average Elapsed Time Since Deposits), weighted by deposit amounts.

9. Section 9: Portfolio Value Summary (HUF)
- Leave 1 empty row after Section 8.
- Column J: 'Summary (HUF)'
- Columns K, L: Empty.
- Column M: 'Summary (USD)' Column O value converted to HUF using the latest USD/HUF exchange rate.
- Column N: Column M divided by the sum of Amount cells in the Deposit section.
- Columns O, P: Empty.
- Column Q: Time-Weighted CAGR = (Column N)^(1 / Weighted Average Elapsed Time Since Deposits), weighted by deposit amounts in USD.

[Technical Rules & Implementation]
1. Input Handling: Support both `.csv` and `.html` activity statement uploads. If multiple files/formats are provided, merge them cleanly into a single batch, syncing by date/time.
2. Spreadsheet Formatting: Use bold text and clean borders for headers. Maximize the use of formulas and cross-references so the spreadsheet remains fully dynamic and reusable.
3. Python Application & UI: 
- Provide a complete Python application with a user interface.
- Allow users to upload input activity statement files.
- Include a "Refresh Prices" button to update current market data and recalculate portfolio values dynamically without regenerating the entire file from scratch.
- Cache/save found data and session settings from previous sessions where applicable.
- Provide an optional toggle/checkbox allowing the user to export the results as an Excel spreadsheet file.
```
Ezen kívül átadtam mellékletként, mint példa a lehetséges inputokra, egy Activity Statement dokumentumot, ugyanazt *.csv* és *.html* formátumban is.

**MI**: Hosszas kódgenerálás és öntesztelés után visszakaptam egy jól felépített, működőképes kódbázist.

Mivel nem szeretnék később konfigurációs gondokkal foglalkozni, rájöttem, hogy hasznos lenne konténerizált futtatókörnyezet, de akkor már egyúttal álljon rendelkezésre egy VS Code Dev Container konfiguráció is. Az új specifikációt átadtam az AI modell számára is:

```
Create a VS Code devcontainer configuration around your application provided.
```

**MI**: Újabb futtatás után, a kódbázis kiegészült a szükséges konfigurációkkal, hogy ha szeretnénk, dev containeren keresztül is futtatni lehessen az alkalmazást, opcionálisan.

### *Az alkalmazás élesztése*

A README leírásai mentén elindított, python alapú alkalmazás működőképesnek bizonyult, nemcsak egy egyszerű dokumentum feltöltési lehetőség és táblázat exportálhatóság valósult meg, de az adatok mentén egy streamlit alapú dashboard is, többféle nézettel.

**Első Activity Statement feltöltése**
Első próba gyanánt a saját idén nyitott alszámlám historikus adatait töltöttem le a szolgáltató platformjáról, majd töltöttem fel az alkalmazásba.
Az adatok, a kezdeti értékekhez képest, automatikusan frissültek:

![Dashboard kezdőképernyő](image/portfolitracker_4.png){width=1080}
*Ábra: A kezdőképernyő az adatok feltöltése előtt. A menüsoron többféle nézetet is találhatunk, valamint frissíthetjük az adatbázisunkat, belenyúlhatunk kézzel az aktuális árfolyamokba, a 'Refresh Price' gombbal pedig frissíthetjük az adatokat az aktuális árfolyamokkal, yahoo finance vagy az activity statementben szereplő legutóbbi információk alapján.*

**Másik alszámla összerakása több dokumentumból**
A tavaly nyitott alszámlám adatait, mivel egyszerre csak egy évnyi időablakra lehet dokumentumot letölteni, két részletben kellett feltöltenem az alkalmazásnak. Ez egyben ellenőrzési lehetőségként is szolgált a program azon képességére, hogy több dokumentumot megfelelően tudjon összefésülni, ez szemlátomást működőképesnek bizonyult, összehasonlítva a valós adatokkal.

![Mentés, exportálás](image/portfolitracker_2.png){width=1080}
***Ábra:** Amint több alszámla dokumentumait is feltöltjük, alszámlánként saját kimutatást kapunk, amelyek közt legördülő menüben válthatunk. A frissített árfolyamok alapján bármikor menthetjük a legújabb információkat az alkalmazás adatbázisába vagy táblázatként exportálhatjuk az eredményeket.*


```
[...]
Recommendation: Use PowerShell for the simplest Windows-native solution, or Python for a cross-platform, scriptable solution with more control.
[...]
```

### *Bugok*

Az alkalmazás viszonylagos robusztus működése ellenére megjelentek eddig nem kezelt speciális jelenségek, amelyek ugyan nem okoztak drasztikus, működésbeli anomáliákat, de az eredmény pontosságát kis mértékben ronthatják.
A szoftver robusztusságához hozzátartozik, hogy mindezen bugokat az alkalmazás warning jelzésekkel adta tudtomra, így könnyen felderíthettem a problémák mibenlétét.

**Split események kezelése**
Előfordul, hogy időnként egy részvényeket kibocsátó vállalat úgy dönt, hogy több részre osztja a részvény jegyzéseiteit, arányosan hozzáigazítva az árfolyamát is, így nem változik, a pozíció összértéke, csak az egységár, és a darabszám. Az ilyen esemény automatikusan történik, nem egy befektető által kezdeményezett tranzakció, így ha csak azokat összesítjük, ugrásszerű eltérés fog mutatkozni a birtokolt részvények darabszámában, a valódi pozícióhoz képest. Ezt láthatjuk a következő képen is:
![Nem kezelt split esemény hatása](image/portfolitracker_3.png){width=1080}
***Ábra:** Az activity statement összefoglalójában szereplő valós pozíció nagyobb darabszámot mutat, mint az adatbázis tranzakciók összeadásából képzett összege.*

A split eseményt kezelhetnénk az arról készült report bejegyzés valamilyen felismerésével, viszont releváns információt ez nem kimondottan szolgáltat számunkra, az alaptőke összege nem változik a pozíción belül. Éppen ezért sokkal robusztusabb megoldás, ha az aktuális pozíciókra részletezett portfólió összegzést nem a tranzakciókból származtatjuk, hanem a feltöltött, időben legújab activity statement 'Open positions' összegző táblázat részéből, hiszen az az állapot biztosan helyes. Ezt meg kell változtatnuk a számítási módszereken belül.

**Hiányzó árfolyam találat**
A generált megoldás yahoo finance API-t használ a historikus árfolyamok lekérdezésére. Előfordulhat azonban, főleg nem amerikai tőzsdén jegyzett eszközök esetén, hogy az activity statementben szereplő ticker szimbólum nem egyezik meg az API referenciájával.
Mivel alapvetően a teljes portfólió teljesítményét nézzük, és az ilyen eszközben fektetett tőke értéke pontosan dokumentálva van, ebben az esetben, amikor hiányzik az aktuális árfolyam lékrése, lehetőség nyílik kézzel is kitölteni az aktuális árfolyam mezejét. Ez a legrobusztusabb megoldás, hisz akkor is működik, ha az adott papír egyáltalán nem szerepel a yahoo finance-en, ellenben viszont kényelmetlen.

Amennyiben a későbbiekben szükségünk lenne nemcsak az alkalmazás frissítésekor lekért adakot eltárolni és megjeleníteni grafikus formában, hanem szeretnénk a portfóliónk kezdetétől ábrázolni a teljesítményt, akkor szükség lenne vagy arra, hogy kézzel feltölthessük a meghatározott formátumú árfolyam táblázatokat, vagy pedig lehetővé kell tennünk, hogy az adott értékpapírhoz kézzel rendelhessünk hozzá olyan ticker referenciát, amely a yahoo finance API számára értelmezhető.

**Összevont, portfólió szintű nézet hiánya**
Jelenleg csak alszámlákra lebontva képes az alkalmazás kimutatásokat végezni, eredményeket ábrázolni. Ez egy hasznos feature, tartsuk meg, viszont legyen egy olyan nézet is, ahol az összes számla összevont eredménye, pozíciói egyként láthatók.

**VUAA (S&P500) CAGR helyett csak hozamkülönbség jelenik meg**
Ugyan az abszolút hozamkülönbség a portfóliónk és a fiktív S&P500 stratégia közt nem feltétlen haszontalan kimutatás, de eredetileg egy VUAA CAGR metrikát szerettünk volna a ábrázolni a dashboard fő eredménylistáján. Ezt javítani kell.

![Dashboard, számlakivonat feltöltés után](image/portfolitracker_1.png){width=1080}
***Ábra:** A dashboard, a számlakivonatok feltöltése után. A jobb alsó nagy metrika nem az, amit szerettünk volna látni, CAGR érték kellene, hogy szerepeljen helyette.*

**Lezárt pozíciók megjelenése a portfólió kimutatásban**
Az összesített pozíció kimutatás úgy készül, hogy a tranzakciók összegződnek. Emiatt azon értékpapírokra is megmarad a bejegyzé, 0 darabbal, amelyeket megvásároltunk, majd később mind eladtunk. Nincs szükség arra, hogy ezeket a tételeket is lássuk, hiszen aktuálisan már nem birtoklunk belőlük egyet sem, így a split esemény kezeléséhez hasonlóan, a nyitott pozíciókból származtatott kimutatás megoldaná ezt a bugot.

**Töredék devizák visszamaradása a portfólió kimutatásban**
Numerikus számítási hibák miatt előfordul, hogy a kimutatás elhanyagolható tételt mutat egy, általunk a valóságban már nem birtokolt devizából (bizonyos szint alatt a bróker automatikusan átváltja az alap devizára, így lehetetlen, hogy kis mértékű töredék devizánk legyen).
Amennyiben ilyen előfordul, állítsunk be egy határértéket (pl. 0.5) amely alatti mennyiségű deviza nullának számít és nem jelenik meg a kimutatásban.

### *Kiegészítő promptok, bugok megoldására, finomításra*

A fentebb részletett problémák megoldására két lépésben kértem korrekciót az AI eszköztől. Az eremény mindkétszer a frissített, technikailag és végül funkcionálisan is jól működő kód lett. A promptok szövege a következő volt:

```
### Supplementary Requirements & Refinements

**Robust Position Calculation (Corporate Actions & Open Positions):**
Stock splits and corporate action events automatically adjust unit prices and position quantities. To prevent discrepancies between the Interactive Brokers Activity Statements and the internal workbook database, **do not rely on the 'Corporate Actions' section or raw transaction sums** to calculate net holdings.
Instead, treat the **'Open Positions' section of the Activity Statement** as the primary source of truth for total share counts.
If multiple Activity Statements are uploaded for the same account, parse and apply the 'Open Positions' section from the **chronologically latest statement**.

**Consolidated Multi-Account & Portfolio Views:**
Retain the existing feature that allows inspecting sub-accounts individually.
Add an **Aggregated / Consolidated Portfolio View** mode that merges all sub-accounts into a single unified portfolio (combining positions, performance metrics, and transaction histories).
Ensure that the resulting merged portfolio spreadsheet can be exported (e.g., CSV / Excel).

**Dashboard Layout Update (VUAA Metrics):**
Replace the primary dashboard field displaying *"Stock minus VUAA (USD)"* with the **VUAA CAGR (%) (in USD)** metric as originally requested.
If space permits, relocate the *"Stock minus VUAA (USD)"* metric to a secondary section (e.g., a small corner widget or secondary overview card).
```

```
Please implement the following functional refinements and filtering options to the existing application:

**Closed Position Filtering (Zero Shares):**
Add a user-configurable setting (via an optional checkbox/toggle in the dashboard settings) that allows hiding positions with a current quantity of zero (fully closed positions).
When enabled, these zero-share positions must be excluded from:
The main dashboard's Position charts and visualization sections.
All aggregated current position summary sections and tables.
Exportable spreadsheet outputs (Excel files).

**Dust Currency Filtering (< 0.5 Balance):**
Similarly, when this setting/checkbox is enabled, automatically filter out and hide any currency cash balances where the absolute amount is less than 0.5 (dust/residual amounts).
This exclusion must apply to the dashboard views, currency summaries, and exportable spreadsheets alike.
```

## Értékelés

A program legutolsó iterációjára azt mondhatom, hogy mindenre képes, amire specifikáltam, a fellelt bugok elhárultak, miközben az eredeti célok sértetlenül maradtak.

![Javított dashboard](image/portfolitracker_5.png){width=1080}
***Ábra:** Javított dashboard nézet. A jobb alsó metrika már a kívánt CAGR. Ráadásul már választhatünk összesített kimutatást is.*

![Javított dashboard](image/portfolitracker_7.png){width=1080}
***Ábra:** Javított mentés és export. Ezúttal már az összesített portfólió formájában is exportálhatunk táblázatot.*

![Javított dashboard](image/portfolitracker_6_1.png){width=1080}
![Javított dashboard](image/portfolitracker_6_2.png){width=1080}
***Ábra:** A split eseményt már robusztusan kezeli a rendszer. Az látszik, hogy nem törődünk a felismeréssel, tranzakció szinten, de pozíció szintjén már a megfelelő mennyiség kerül a végső kimutatásba.*


### *Az eredmény sikerének összetevői*

Anélkül, hogy valódi bizonyítható érvénnyel beszélhetnék a siker kulcs mozzanatairól, listáznám azokat a szempontokat, amelyek, megítélésem szerint szerepet játszottak a viszonylag gond nélküli fejlesztésben:

* Részletes, matematikailag kifejezésekkel támogatott kezdő prompt. Az eredeti cél egy exportálható táblázat lett volna, annak minden lényeges cella szekciója részletesen specifikálva lett, ezen kívül a technikai elvárások már elsőre meghatározásra kerültek.
* Csatolt példák user inputra. Az első iteráció sikerét segítette az átadott két példa dokumentum, amelyeket később az alkalmazás felhasználői bemenetként várhat. Ugyan ezek formátuma nyilvános egyébként is, de valószínűleg biztosabb az eredmény, ha konkrét példákkal tudunk szolgálni a saját problémánk mentén.
* Promptok AI általi előzetes formázása. A nyers prompt kifejezéseinek pontosításán, főleg az elnagyolt, nyers matematika specifikációk pontosításán és egységesítésén sokat segített a prompt előfeldolgozasa.
* Futtatási teljesítmény. Az AI modellt Max effort módon futtattam próba gyanánt, de valószínűleg ennél egy-két szinttel csökkentetteb módban is megfelelő eredményt kaptam volna, egyéb tapasztalataim alapján. A hosszú igénybevétel ellenére, alapos belső validáció és tesztek mentén valósult meg a kódgenerálás, panaszom nem lehet ebből a szempontból.
* Iteratív finomítás. A szükséges kiegészítések, finomítások nem egyszerre lettek átadva. Ez elsősorban azért történt, mert a folyamatos felhasználói tesztelés során nem egyszerre buktak ki a hiányosságok, viszont így, hogy iteratív módon történtek a kiegészítések, könnyebb volt tesztelni, és valószínűleg a konzisztens kód kiegészítés is könnyebb az AI modell számára.