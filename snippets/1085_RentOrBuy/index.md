---
layout: default
codename: RentOrBuy
title: Bérlés vagy vásásrlás?
tags: finance realestate rent buy
authors: Hartmann Ábel
---

# Bérlés vagy vásárlás? Melyik éri meg jobban lakás esetén?

## Motiváció

***Bérlés vagy vásárlás?***

Az utóbbi évek magyarországi ingatlanpiaci folyamatai gyakori beszédtémává emelték a lakhatás, lakásvásárlás kérdését.
A problémakör pénzügyi oldala iránti érdeklődés hiába felülreprezentált, tapasztalataim szerint, az esetek többségében a beszédpartnerek csupán saját ostobaságukat prezentálják büszkén a témával kapcsolatban, féligazságokból kiindulva. Hiányzik a felkészültség, az elemzői igényesség, vagy egyszerűen csak az, hogy az illető számológépet ragadjon és elvégezzen néhány egyszerű matematikai műveletet.

Bérlés vagy Vásárlás? Hogyan járok jobban? 
- *"Bérelni hülyeség, ugyanannyi a hiteltörlesztő, mint a havi bérleti díj."* - oké, de hahó, közben hatalmas saját tőke önrészként kerül az ingatlanba a 0. pillanatban.
- *"Az ingatlan egy nagyon jó biztos befektetés is egyben"* - bizony, ha az utóbbi néhány év anomáliáit nézed, de ránéztél már a hosszútávú évesített növekedésre? Karbantartani amúgy ki fogja?
- *"Most nagyon magasak a hitel kamatok, várni kell a vásárlással, amíg csökkennek"* - biztos, hogy olyan magasak? Milyenek az ingatlanárak ehhez képest? Piaci hozamok? Inflációs viszonyok? Nyomogattad mostanában a számológépet?

Ha ismerősek a fenti aranyköpések, akkor itt az ideje, hogy válaszokat kapjunk és adjunk másoknak is, egyszer, s mindenkorra!

## Renting vs Buying összehasonlító alkalmazás szabályai

A cél egy olyan interaktív, grafikus alkalmazás készítése, amellyel könnyen beállíthatunk tetszőleges körülményeket és azonnal megvizsgálhatjuk, hogy a lakás bérlése vagy vásárlása a kifizetődőbb.
A két módszer eredményeit összehasonlíthatjuk idődiagramon, de aki a vizsgálati idő részletesebb eredményeire kíváncsi, táblázatos formában is megtekintheti azokat.

### *Amire összpontosítunk*

- A hiteles összehasonlítás alapja az egyenlő feltételek biztosítása a két módszer közt:

  * Feltételezzük, hogy mind bérlés, mind vásárlás esetén ugyanazon minőségű és értékeltségű ingatlant béreljük vagy tulajdonoljuk, mintha egymás ikrei lennének.
  * A vizsgálat alacsony kockázatú ingatlanokat feltételez, keresett helyen, aktív piaccal, nem pedig mondjuk egy zsákfalu kádárkockáját, amivel közelben épülő gyárakra spekulálunk vagy hasonló.
  * A járulékos költségek, adózás tekintetében magyarországi viszonyokat veszünk figyelembe.
  * A vizsgálat során kizárólag a lakhatást övező díjakat, költségeket, vagyonosodásokat tekintjük, az egyéb pénzügyi eszközeinket nem, így nem a végső eredmények abszolút értéke számít igazán, hanem a két módszer közti érték különbség.

- Mit lehessen beállítani? - paraméterek, konstansok, ráták, kezdőértékek
  * lakásvásárlás önrész
  * lakásvásárlás felvett hitel
  * hitel futamidő - egyúttal ez lesz a vizsgálati idő tartomány
  * hitel kamatláb - éves kamatláb annuitásos hitel esetén, amelyből a hónapokra vetített kamatláb banki szokás szerint kamatláb_havi=kamatláb_éves*365/360/12
  * vagyonszerzési illeték mértéke
  * egyéb piaci befektetés évesített megtérülési rátája - ezt használhatjuk befektetett és befektetést kihagyott készpénzek jövőérték számításaihoz
  * ingatlan áremelkedés évesített rátája
  * bérbeadás éves százalékos hozama az ingatlan árához képest
  * bérleti kaució havi bérleti díj egységekben kifejezve

- Mit tartalmazzon a mérleg vásárlási oldala?
  * Az egyetlen nyereség oldali pozitív tétel, az ingatlan teljes névleges aktuális értéke, amely az éves növekedési ütemmel a kamatos kamat hatása szerint nő. Az vásárlási önrész által lekötött saját tőkét nem tekintjük külön, az a lakás értkével együtt dolgozik.
  * A többi tételt működési költségként tekintjük és kihagyott piaci befektetési lehetőségként fogjuk fel, így a veszteség nemcsak a kiadás névleges értéke, hanem mindegyik tételnél a futamidő egyes idpontjaira vetített jövőérték. Az egyik a vagyonszerzési illeték ami csak a kezdeti időpillanatban fizetendő, a másik pedig a havi törlesztőrészlet ami folyamatosan kumulálódik is.
  * Mellékszámításként az annuitásos hitel maradék tőkerészét is mindig kiszámítjuk, hiszen a bank felé van egy ilyen tartozásunk is.
  * A vásárlás oldali teljes eredmény az ingatlan aktuális értéke, csökkentve a maradék hitel tőkerész értékével és kivonva a költség tételek adott időpillanatra vetített értékeit.

- Mit tartalmazzon a mérleg bérlési oldala?
  * A vásárlásba fektetett önrész megmarad, azt tekintsük úgy, mintha lakás helyett egyéb piaci eszközökbe fektetnénk és azzal a hozammal érvényesül a tőke értékének növekedése, kamatos kamat hatásával. Ez az egyetlen nyereség oldali pozitív tétel.
  * A többi tételt működési költségként tekintjük és kihagyott piaci befektetési lehetőségként fogjuk fel, így a veszteség nemcsak a kiadás névleges értéke, hanem mindegyik tételnél a futamidő egyes idpontjaira vetített jövőérték. Az egyik bérleti kaució ami csak a kezdeti időpillanatban fizetendő és a névleges értéke a miénk marad minden időpillanatban (csak nem kamatozik), a másik pedig a havi bérleti díj amely esetén az összköltség folyamatosan kumulálódik is.
  * A bérlés oldali teljes eredmény az befektett önrész mértékű pénz aktuális értéke, kivonva a költség tételek adott időpillanatra vetített értékeit.

- Hiányzó tényezők a számításokban:
  * Amortizáció - ingatlantulajdon esetén ilyen is van, ideértve a speciális társasházi költségeket is. Ha feltétlen szükségünk van rá, vonjuk le a lakás árfolyam növekedéséből százalékpontosan az éves amortizáció mértékét, és állítsuk be úgy az éves hozamot.
  * Infláció - nehéz becsülni a közvetlen hatásait így alapvetően nem foglalkozunk vele, de ha mégis valahogy figyelembe kéne venni a hatásait, csökkentsük vele százalékpontosan a piaci hozam mértékét és a lakás érték növekedés mértékét, és növeljük vele óvatosan a bérleti díj mértékét (akár a bérbeadási megtérülés mentén)
  * Közmű díjak, közös költségek - minkét módszer esetén ugyanúgy fizetni kell, egymáshoz képesti összevetésben nem számít
  * változó kaució érték új bérleménybe költözéskor - az évek során növekvő bérleti díjak növekvő kauciót is okozhatnak átköltözéskor, de ennek hatása majdhogynem elhanyagolható
  * vagyonszerzési illeték mértéke, ha különbözet - a úgy vásároljuk a lakást, hogy egy másikat eladtunk akkor csak a érték különbözetre kéne illetéket fizetni. Ha ilyen fordul elő, ne törődjünk a százalékos mértékkel, húzzuk akkorára, hogy a megfelelő illeték összeget adja ki és úgy is jó lesz.

### *Amivel nem foglalkozunk*


* Lakásvásárláskor a rendszeres jövedelem mekkora része legyen a hitel törlesztő: Feltételezzük, hogy bármilyen nagy arányt megengedhetünk magunknak és jó adósok vagyunk, elég tartalékunk van, hogy biztosan ki tudjuk fizetni mindig a törlesztőt.
* Érdemes-e készpénzre venni a lakást: ez egy előzetes vizsgálati kérdés, de szinte sosem érdemes készpénzre venni lakást, ha az nem spekulációs célú vagy nem óriásiak a hitel kamatok és nem tudunk várni. Szóval feltételezzük, hogy hitellel együtt vásárlunk, de egyébként 0 hitelösszeget is lehessen beállítani az alkalmazásban.
* Lakásvásárláskor mennyi legyen az önrész és a hitel rész: ennek a megválaszolásához érdemesebb egy erre optimalizált kalkulátort használni inkább. Általánosságban elmondható, hogy ha a hitel kamatláb kisebb, mint az egyéb piaci hozamráta, akkor érdemes hitelt használni, ha pedig a kockázatmentes hozamnál is kisebb, akkor hatványozottan érdemes hitelt felvenni a készpénz ingatlanba való lekötése helyett.
* Törlesztőrészlet aránya a rendszeres jövedelemhez képest: ez befektetési stratégia és portfólió menedzsment kérdése, túlnyúlik az alkalmazás keretein
* A hitel kötvény jellegével: az évesített hozamok beállítása miatt egyenletes hozamokkal dolgozunk, mert a lényeg számunkra a futamidő végén lévő eredmény, a valóságban azonban sokkal nagyobb a volatilitás ehhez képest, a megugró alapkamatok hirtelen befolyásolják a lakások árfolyamát.

## Az alkalmazás elkészítése AI segítségével

Az alkalmazás készítése 2026.11.01. dátummal történt.

### *Prompt előkészítése*

A fenti szempontokat sorba véve egy nyers promptot készítettem elő, majd azt kiegészítettem néhány egyéb technikai utasítással, mint például:
* legyen grafikus UI, a százalékos ráták, arányszámok sliderek segítségével legyenek hangolhatók
* legyen a program python alapú
* könnyen karbatartható és módosítható legyen, tartozzon hozzá VS Code devcontainer fejlesztési lehetőség is
* az egyes időpillanatokra számított részeredmények táblázatos formában is elérhetők legyenek, ne csak grafikonként

A matematikai össszefüggéseket, annuitásos hitel számítási képletet, bonyolultabb egyenleteket igyekeztem matematikai formában átadni, ahol lehetett.
A nyers prompt szöveget ezután átadtam a Google Gemini 3 modelljének felülvizsgálatra és hogy formázza olyanná, hogy azt bármely modell könnyedén megértse később.

A következő eredményt kaptam:

```
Create a clean, interactive GUI application (e.g., using Python with Streamlit, Dash, or PyQt) that models and compares the financial outcomes of Renting vs. Buying a residential property using a monthly balance sheet approach under Hungarian conditions.

### Calculation & Modeling Rules
1. **Horizon & Resolution:**
   - The inspection time equals the full duration of the housing mortgage on the buying side (e.g., 15–30 years).
   - Calculations must be computed on a **monthly frequency** ($t = 0, 1, 2, \dots, N$ months), generating monthly data arrays for all metrics from time zero to maturity.
   - Summarized annual checkpoints (year-by-year partial results) should be presented in the UI, but all underlying calculations must be performed month-by-month.

2. **Hungarian Financial Context & Compounding Conventions:**
   - **Monthly Investment Growth Rate ($r_m$):** Derived from the user-defined annual market investment growth rate ($R_{annual}$):
     $$r_m = (1 + R_{annual})^{1/12} - 1$$
   - **Monthly Mortgage Interest Rate ($m_L$):** Based on Hungarian banking conventions (365/360 day-count convention):
     $$m_L = \frac{R_{mortgage} \times 365}{360 \times 12}$$
     where $R_{mortgage}$ is the user-defined nominal annual mortgage rate.
   - **Fixed Monthly Mortgage Payment ($P$):** Standard annuity loan formula:
     $$P = B \times \frac{m_L \cdot (1 + m_L)^N}{(1 + m_L)^N - 1}$$
     where $B$ is the loan base principal set by the user and $N$ is the total term in months.

3. **Buying Side Metrics (Monthly Arrays):**
   - **Property Value ($V_{real\_estate}(t)$):** Initial Property Value = Down Payment + Loan Principal ($B$). Grows monthly:
     $$V_{real\_estate}(t) = V_{real\_estate}(t-1) \times (1 + r_{property\_monthly})$$
     where $r_{property\_monthly} = (1 + R_{property\_annual})^{1/12} - 1$.
   - **Opportunity Cost of Mortgage Payments ($C_{loan\_inv}(t)$):** Cumulative value of loan payments had they been invested in the market:
     $$C_{loan\_inv}(t) = C_{loan\_inv}(t-1) \times (1 + r_m) + P$$
   - **Remaining Loan Principal ($RLP(t)$):**
     $$RLP(t) = RLP(t-1) - \left[ P - RLP(t-1) \times m_L \right]$$
   - **One-Time Real Estate Tax / Acquisition Fee Opportunity Cost ($TV(t)$):** Paid at $t=0$ ($TV(0) = \text{Initial Property Value} \times TaxRate$), growing at market investment rate $r_m$:
     $$TV(t) = TV(t-1) \times (1 + r_m)$$
   - **Net Buying Equity / Total Worth ($NetWorth_{buying}(t)$):**
     $$NetWorth_{buying}(t) = V_{real\_estate}(t) - C_{loan\_inv}(t) - RLP(t) - TV(t)$$

4. **Renting Side Metrics (Monthly Arrays):**
   - **Invested Down Payment ($Inv_{down\_payment}(t)$):** Initial down payment invested in the market, growing at rate $r_m$:
     $$Inv_{down\_payment}(t) = Inv_{down\_payment}(t-1) \times (1 + r_m)$$
   - **Lost Opportunity Cost of Rental Deposit ($VRD(t)$):** Opportunity loss from tying up a rental deposit instead of investing it in the market.
     $$VRD(0) = \text{Deposit Multiplier} \times \text{Initial Monthly Rent}$$
     $$VRD(t) = VRD(0) \times (1 + r_m)^t - VRD(0)$$
     *(The $-VRD(0)$ term accounts for the principal deposit being returned to the tenant upon exit).*
   - **Cumulative Renting Cost as Missed Investment ($C_{rent}(t)$):** Monthly rent is calculated as a gross yield rate ($A_{annual}$) on current real estate value:
     $$Rent(t) = V_{real\_estate}(t) \times \frac{A_{annual}}{12}$$
     $$C_{rent}(t) = C_{rent}(t-1) \times (1 + r_m) + Rent(t)$$
   - **Net Renting Equity / Total Worth ($NetWorth_{renting}(t)$):**
     $$NetWorth_{renting}(t) = Inv_{down\_payment}(t) - C_{rent}(t) - VRD(t)$$

### Technical & Environment Specifications
- **Interactive Controls:** All percentage rates (investment return, loan interest, property growth, rental yield, acquisition tax rate) must be tunable via interactive UI sliders with realistic bounds (e.g., 0.0 to 1.0 or 0% to 20%). Moving any slider must trigger real-time recalculations and update all plots/tables instantly.
- **Data Visualization:** A dual-curve line chart plotting $NetWorth_{buying}(t)$ vs. $NetWorth_{renting}(t)$ over time ($X$-axis: Time in Months/Years, $Y$-axis: Total Net Worth in HUF).
- **Environment & Maintainability:** 
  - Software must be modular, well-commented, easy to run, and maintainable.
  - Include full **VS Code Devcontainer configuration files** (`.devcontainer/devcontainer.json` and associated `Dockerfile` / `docker-compose.yml`) for an out-of-the-box, fully reproducible development environment.
```

### *Kódgenerálás*

A promptot a ChatGPT webes felületén adtam át (OpenAI GPT-6 modell) és a következő eredményt kaptam.

#### A válasz

```

The application will use the requested monthly 365/360 mortgage convention and monthly effective investment/property growth rates. The default acquisition-duty assumption will be 4%, consistent with the Hungarian NAV's general residential property acquisition-duty rate; special exemptions, discounts and individual tax circumstances are not automatically assumed.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://nav.gov.hu\&sz=32)

NAV+1



The model will also preserve the distinction between the two strategies: the buyer's mortgage payments are treated as foregone market investments, while the renter invests the down payment and bears the opportunity cost of the rental deposit.

The project has been created and packaged.

# Rent vs. Buy — Hungary

9 tests passing

Python · Streamlit · Plotly · Docker · VS Code Dev Containers

[Finance Dashboard UI/UX Design by UIX Ifti hasan on Dribbble](https://images.openai.com/static-rsc-4/rLueDHjluO1hAcYoyGTdzZSxHacpKa6Jo7VaZGC751-yK5UCGdQdoGH3reyTowKMbdWQEnupe3PD_O7uVcbmOORJnjFelmeljVKqUMZQp9iJ5420aId2lRWwjCbZDzyRz8kGQCQufZqeiAIJcEqiLdKQI3HcatNRviC-LLKzcfY?purpose=inline)

[dribbble.com](https://dribbble.com/shots/27770267-Finance-Dashboard-UI-UX-Design?utm_source=chatgpt.com)

Project download

Download complete project ZIP

Includes source code, tests, documentation and environment configuration.

### What's included

| File                              | Purpose                                          |
| --------------------------------- | ------------------------------------------------ |
| `app.py`                          | Interactive Streamlit application                |
| `model.py`                        | Independent monthly financial calculation engine |
| `tests/test_model.py`             | Automated model tests                            |
| `requirements.txt`                | Pinned dependencies                              |
| `Dockerfile`                      | Reproducible Python environment                  |
| `docker-compose.yml`              | Application orchestration                        |
| `.devcontainer/devcontainer.json` | VS Code Dev Container                            |
| `README.md`                       | Installation and model documentation             |

### Implemented functionality

- Interactive sliders for all five financial rates.
- Editable down payment and mortgage principal.
- 15–30 year mortgage duration.
- Monthly calculations from month zero through maturity.
- Hungarian 365/360 mortgage convention.
- Buying versus renting net-worth chart.
- Annual balance-sheet checkpoints.
- Full monthly calculation table.
- CSV exports and scenario JSON export.
- Zero-interest mortgage handling.

### How to run

Option 1 — Docker (recommended)

Extract the ZIP, open the project directory in a terminal and execute:


docker compose up --build


Open [http://localhost:8501](http://localhost:8501?utm_source=chatgpt.com).

Option 2 — VS Code

Open the project directory and select:

`Dev Containers: Reopen in Container`

Option 3 — Local Python


python -m venv .venv
.venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py


### Verification



Passed

&#x20;All 9 automated unit tests, including mortgage amortization, monthly compounding, opportunity-cost calculations, zero-interest loans and annual checkpoint sampling.



Python syntax compilation and ZIP integrity checks also passed.

The calculation engine and project configuration have been verified. The Streamlit web interface itself has not been launched in this execution environment.

Important modeling limitation: Acquisition duty is modeled using the requested flat-rate formula, with a 4% default. Actual Hungarian duty can vary due to statutory thresholds, exemptions and other circumstances.

```

### *Tesztelés*

Az eredményül kapott letölthető alkalmazás futtatva, a következő felhasználói felület jelenik meg:

![Alkalmazás képernyő péla 1.](rentorbuy_1.png)

![Alkalmazás képernyő péla 2.](rentorbuy_2.png)

A grafikonos eredmény nézet mellett lehetőség van táblázatos formában megtekinteni a részeredményeket, akár éves, akár havi felbontással is, amelyet akár le is tölthetünk:

![Alkalmazás képernyő péla táblázat nézet](rentorbuy_3.png)

A képernyőképeken látható példában mai viszonyokra hasonlító értékeltségek, és közepesen konzervatív hozam beállítások szerepelnek.

A beállításokkal játszadozva, a "Melyik a jobb?" kérdésre egyáltalán nem tűnik egyértelműnek a válasz, a modellünk alapján. A piaci hozam és a hitel kamatláb talán a legsúlyosabb tényezők, növekedésük erősen bérlés, míg csökkenésük vásárlás irányába húzza a mérleg nyelvét.
Az ingatlan árának erőteljes növekedése ugyan nagy előnyt jelentene a vásárlás számára, azonban a történelmi átlagok hosszú távon nem igazolják a kockázatmentes hozam feletti nagy prémiumot.

Reális beállítások mellett, az egyszeri lakásvásárló számára elszomorító ábrákat láthatunk, többnyire negatív értéktartományba csúszva. Ez azonban a saját módszertanunk eredménye, hogy a kihagyott lehetőségeket, azaz a piaci kamatozást is veszteségnek tekintjük. A lényegi szempont, amely választ ad az eredeti kérdésre, hogy adott beállítások mellett, melyik módszer végértéke nagyobb.

## Értékelés

### *Teljesíti-e az alkalmazás a specifikációt?*

* A python kód egyszerűen átlátható, a nyers jelöléseimet érthető módon interpretálja, a leírt képleteket, összefüggéseket úgy integrálja, ahogy az utasításban szerepelt.
* A legtöbb számított tétel fejszámolással is becsülhető bizonyos határokon belül, így az alkalmazás táblázatos nézete gyors visszaigazolást ad arról, hogy értelmesnek tűnő értékek adódtak az egyes oszlopokban lévő tételekre.
* A kényelmi funkciók, sliderek, táblázat exportálhatóság, azonnali automatikus újraszámolás mind megvalósultak.
* Eredetileg nem adtam meg részletesen, hogy az egyes hangolható értékek milyen tartományok közt mozogjanak, ezt az AI jól felmérte és úgy alakította, hogy valószerű értékeket lehessen beállítani kényelmesen.

### *Javítási lehetőségek*

* Komplex inflációs tényező figyelembe vétele. Könyen belátható, hogy az infláció az esetek nagy részében vásárlási módszernek kedvez, hiszen a hitel törlesztő reál értékét is roncsolja, nem beszélve a bérleti díjak emelkedéséről. Ugyanakkor rontja az ingatlan valódi értéknövekedését is, tehát a hatás nem egyoldalú. Az infláció tényezőként való megfelelő hozzáadásával tovább növekedhetne a modellünk pontossága.
* Új beállítások lehetőségek a vagyonszerzési illetékhez, hogy egyértelműen lehessen beállítani az adóalapot, arra az esetre gondolva, ha csak különbözet után kell fizetni.

### *A letölthető alkalmazás*

[Rent or Buy alkalmazés (.zip)](rent_vs_buy.zip)