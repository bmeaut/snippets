---
layout: default
codename: FluxDevelopmentWithAI
title: Mennyit segít az MI egy komplexebb alkalmazás fejlesztése során? Tervezés és megértés egy Kotlin Multiplatform projektben
tags: snippets mieset
authors: Somogyi Norbert
---

# Mennyit segít az MI egy komplexebb alkalmazás fejlesztése során? Tervezés és megértés egy Kotlin Multiplatform projektben

A projekt során a feladatom egy személyes pénzügyi mobilalkalmazás, a Flux, tervezése és elkészítése volt, amely Kotlin Multiplatform és Compose Multiplatform technológiával készült Android és iOS platformra. A háttérben egy Spring Boot alapú backend szolgálja ki a kéréseket, az adatokat pedig PostgreSQL adatbázis tárolja. Az alkalmazásban a felhasználók rögzíthetik a bevételeiket és kiadásaikat, költségkereteket és megtakarítási célokat állíthatnak be, illetve követhetik a befektetéseiket, akár a Tartós Befektetési Számláikat (TBSZ) is. A tranzakciók a bankszámla összekapcsolásával automatikusan is bekerülhetnek az alkalmazásba, a célok eléréséért pedig kitűzőket kapnak a felhasználók.

A projekt során használtam mesterséges intelligenciát. Az elején a Devin desktop alkalmazást, később pedig a Claude Code-ot. Ebben az esettanulmányban azt szeretném bemutatni, hogy miben és mennyit segített az MI a munka során. Négy területet emelek ki: a technológiák kiválasztását, a funkciók megtervezését a megvalósítás előtt, az új technológiák és a bonyolultabb folyamatok megértését, valamint az irodalomkutatást. Végül a hibakeresésről is írok, amely az MI használata során úgy érzem, háttérbe szorult a saját munkámban.

---

## Tanulságok

- A legjobb eredményeket akkor kaptam, amikor az implementáció előtt először átbeszéltük a lehetőségeket. Ilyenkor az MI összehasonlította a különböző megoldásokat, és tervet készített, a döntést pedig én hoztam meg.
- Az MI ajánlása nagyban függ attól, hogy milyen szempontokat adunk meg neki. A banki összekötésnél elsőre a Plaidet javasolta, mert az a legegyszerűbben használható, és csak a magyar bankok támogatása miatt döntöttem végül az Enable Banking mellett. Ezért érdemes a fontos szempontokat már az első promptban leírni.
- Ha egy új funkcióhoz csak egy alapötletem volt, sokat segített, ha először ötleteket kértem, és ezekből választottam ki azokat, amelyekre valóban szükségem volt. A kihagyott ötleteket érdemes valahol rögzíteni, például egy memóriafájlban, hogy a későbbi beszélgetésekben ne kerüljenek elő újra.
- Egy nagyobb funkciót érdemes fázisokra bontva megvalósítani, és minden fázis után egy külön AI agenttel ellenőriztetni a kódot. A banki összekötésnél ezek az ellenőrzések több komoly hibát is találtak, köztük egy biztonsági rést.
- A külső szolgáltatások korlátait külön ellenőrizni kell. Az MI jól összehasonlította a különböző API-kat, azonban az ingyenes csomagok korlátai csak a kipróbálás során derültek ki.
- Új technológiák megértésében sokat segített, ha egyszerű, akár magyar nyelvű magyarázatot kértem, és azt kértem, hogy a saját alkalmazásomon keresztül magyarázza el az adott témát.
- Az irodalomkutatásban, a fejezet felépítésében és a források keresésében is sokat segített, de minden forrást meg kell nyitni és ellenőrizni, mielőtt hivatkozunk rá.
- Az MI-vel a hibák javítása sokkal gyorsabb lett, azonban a kódot kevésbé mélyen értem, mint amikor magam kerestem meg a hibákat. Utólag inkább azt kérném, hogy mondja meg, hol keressem a hibát, és ne javítsa ki helyettem.

---

## Használt eszközök

| Eszköz | Mire használtam |
|--------|-----------------|
| Devin desktop | A projekt első szakaszában, az alapfunkciók fejlesztése során |
| Claude Code, Opus 5.5 modellel | Technológiaválasztás, tervezés, magyarázatok, irodalomkutatás |
| Sonnet 5.5 subagentek | Az Opus által kiszervezett részfeladatok, például a kód ellenőrzése |
| Claude Code memóriafájlok | A projekttel kapcsolatos döntések és szabályok megőrzése a beszélgetések között |

A projekt elején a Devin desktop alkalmazást használtam, később a Claude Code-ra tértem át. Az esettanulmányban szereplő példák a Claude Code-dal végzett munkából származnak.

A Claude Code-on belül legtöbbször az Opus 5.5 modellel dolgoztam, a részfeladatokat pedig Sonnet 5.5 modellt használó agentekre bíztam. Így a fő beszélgetésben a tervezésre és a részek összehangolására lehetett koncentrálni, a részfeladatok pedig ezzel párhuzamosan készülhettek el.

---

## Technológiaválasztás

Az MI nagyon sokat tud segíteni abban, hogy egy projekthez kiválasszuk a megfelelő technológiát vagy szolgáltatást. Összegyűjti a lehetséges megoldásokat, felsorolja az előnyeiket és hátrányaikat, majd javaslatot tesz arra, hogy melyiket érdemes választani. Én is többször használtam erre, és sok időt spóroltam vele, hiszen nem kellett minden lehetőségnek egyesével utánajárnom. A végső döntést azonban mindig én hoztam meg.

### Banki adatok elérése

Az alkalmazásban az egyik legfontosabb funkció az volt, hogy a felhasználónak ne kelljen minden tranzakciót kézzel rögzítenie, hanem azok automatikusan bekerüljenek a bankszámlájából. Bár valódi bankokkal nem kellett szerződést kötnöm, viszont szükségem volt egy olyan szolgáltatóra, amely tesztkörnyezetet biztosít. Az első promptban kifejezetten kértem, hogy még ne implementáljon semmit, csak beszéljük át a lehetőségeket:

```text
What I would like to work on next is connecting the app to users' bank accounts, so they
wouldn't have to manually record every transaction [...]. I'm looking for a third-party service 
that offers this functionality and provides a sandbox environment to test it [...]. 
First, don't implement anything yet, let's just discuss it. What technologies do you recommend,
is this feasible, compare the available services, walk me through how we could integrate each
one (including the pros, cons, and ease of implementation), and finally, which one would you 
recommend? Use clear and simple language, as if I were new to this.
```

Az MI először elmagyarázta az alapfogalmakat (PSD2, aggregátor, sandbox, consent), majd egy ábrán megmutatta, hogyan működne a folyamat a Fluxban. Ezután táblázatban hasonlította össze a szolgáltatókat:

```text
| Service         | Region                         | Fake bank             | Ease          |
|-----------------|--------------------------------|-----------------------|---------------|
| Plaid           | US/Canada, ~20 EU countries    | "Platypus" test banks | ⭐⭐⭐⭐⭐ Easiest |
| Enable Banking  | EU-focused, covers Hungarian   | Mock bank, you add    | ⭐⭐⭐ Medium   |
|                 | banks (OTP etc.)               | the data yourself     |               |
| Salt Edge       | Global, incl. Hungary          | "Fake Bank"           | ⭐⭐⭐⭐          |
| Tink, TrueLayer | Europe / UK                    | Demo bank             | ⭐⭐⭐⭐          |
| GoCardless      | EU                             | —                     | ❌ Stopped taking
|                 |                                |                       | new sign-ups  |
[...]
I'd lean toward Plaid for you. [...] If your supervisor cares about "realistic for Hungary",
pick Enable Banking instead.
```

Elsőre tehát a Plaidet ajánlotta, mivel ez a legegyszerűbben használható. Amikor utánanéztem, kiderült, hogy a Plaid nem támogatja a magyar bankokat. Az Enable Banking ezzel szemben támogatja a magyar bankokat, a tesztkörnyezetében azonban ezek nem érhetők el, helyettük csak egy Mock ASPSP nevű szimulált bankot találtam. Mivel nem volt világos számomra, hogy ez miben különbözik egy valódi bank tesztkörnyezetétől, erre is rákérdeztem:

```text
So Plaid doesn't support Hungarian banks [...]. However, it offers something called Mock ASPSP, 
and I'm not entirely sure how it differs from using a sandbox account with the credentials of 
an actual bank. What do you think? [...] Would the user be able to connect their bank account 
once and then have their transactions continuously synced automatically?
```

A válaszból kiderült, hogy a Mock ASPSP-be saját, forintos tesztadatokat is feltölthetek, így a bemutatáshoz még alkalmasabb, éles környezetben pedig ugyanez a megoldás működne, csak a bank nevét kellene lecserélni. Emellett a PSD2 korlátaira is felhívta a figyelmemet, például arra, hogy a felhasználó hozzájárulása legfeljebb 180 napig érvényes. Azt is jelezte, hogy a szolgáltató dokumentációjának egyes részei hiányosak, ezért ezeket az adatokat még ellenőrizni kell:

```text
One thing to check: the Quick Start doc I read leaves its JWT, transaction-fetching and
consent sections unwritten ("TBA"). I've filled those parts in from general knowledge of
Enable Banking and PSD2, so confirm the exact maximum consent length and endpoint details
in their API reference before we build.
```

A 180 napos értéket később a tesztkörnyezetben is ellenőriztük, és helyesnek bizonyult.

Ebből azt tapasztaltam, hogy az MI által készített összehasonlítás jó kiindulópont, de az ajánlás attól függ, milyen szempontokat adunk meg neki. Mivel nekem fontos volt, hogy a megoldás magyar bankokkal is működjön, ezt már az első promptban le kellett volna írnom.

### Tőzsdei árfolyamok

A befektetések követéséhez szükséges árfolyamadatokhoz én a Twelve Data API-t javasoltam, és megkérdeztem, van-e ennél jobb megoldás. Az MI megerősítette a választásomat, és meg is indokolta:

```text
API choice: Twelve Data is the right call. Alpha Vantage's free tier is only 25 requests/day,
Finnhub removed free historical candles, Yahoo has no official API. Twelve Data covers
stocks, ETFs and crypto, has symbol search and daily history, and 8 credits/min plus 800/day
is workable.
```

Azt viszont nem jelezte előre, hogy az ingyenes csomag csak az amerikai tőzsdéket és a kriptovalutákat támogatja. Ez akkor derült ki, amikor egy európai ETF-re nem kaptam árfolyamot, erről a Nehézségek részben írok bővebben.

### Valutaárfolyamok

Az alkalmazásban a felhasználó beállíthatja a fő pénznemét, amelyre a más pénznemben rögzített tételek átszámolódnak. Az ehhez szükséges valutaárfolyamokhoz is az MI-től kértem javaslatot. Több ingyenes szolgáltatót is felsorolt, és ezek közül az ExchangeRate-API tűnt a legmegfelelőbbnek a projekthez, mivel egyszerűen használható, és az ingyenes csomagja is bőven elegendő egy ilyen méretű alkalmazáshoz.

---

## Tervezés a megvalósítás előtt

### A banki összekötés megtervezése

Miután az Enable Banking mellett döntöttem, megkértem az MI-t, hogy készítsen egy implementációs tervet. Ehhez azt is leírtam, hogy szerintem mikor kellene szinkronizálni a tranzakciókat:

```text
Let's create an implementation plan. I also don't think it's a problem that Enable
Banking doesn't push notifications when transactions arrive. I think we should sync transactions 
whenever the user opens the app, navigates to the Transactions screen, or pulls to 
refresh on that screen. I believe this should be sufficient.
```

A terv a meglévő kódra épült, és ugyanazokat a megoldásokat követte, amelyeket a projekt többi részében is használtam, például a külső API-k kezelésénél, a titkos kulcsok tárolásánál vagy az MVI architektúránál. Nyolc fázisból állt, az előkészítéstől (regisztráció, kulcs létrehozása, tesztadatok feltöltése) a backend és a mobilalkalmazás egyes részein át egészen a szinkronizálásig. A terv végén az MI külön összegyűjtötte azokat a döntéseket, amelyeket a tervezés során hozott, és megkérdezte, szeretnék-e ezeken változtatni:

```text
Choices I made (tell me if you want any changed)
1. Initial import: the last 90 days.
2. Disconnecting keeps the already imported transactions.
3. Pending transactions are skipped; only booked ones are imported.
4. One bank connection per user for now.
5. Manual vs. imported duplicates: not handled in this version. [...]
6. The bank screen goes in Profile.
```

Ezt nagyon hasznosnak találtam, mert így ezeket a döntéseket még a megvalósítás előtt át tudtam nézni, és szükség esetén módosíthattam.

Az előkészítésben is sokat segített. Lépésről lépésre elmagyarázta, mit kell kitöltenem az Enable Banking regisztrációs felületén, és mit jelentenek az egyes mezők, illetve forintos teszttranzakciókat is írt a szimulált bankhoz. Ezek közé szándékosan egy függőben lévő tranzakciót is tett, amellyel ki lehetett próbálni, hogy a még nem könyvelt tételek valóban nem kerülnek be az alkalmazásba.

Amint egy-egy fázis elkészült, a kódját mindig egy külön AI agenttel ellenőriztettem:

```text
Adversarially review the written code from xy phase with an independent subagent.
```

Az ellenőrzést végző agentek a kódot nem módosíthatták, csak jelezték a talált hibákat, súlyosság szerint sorba rendezve. Ezek közül hármat emelnék ki:

- Az eredeti tervben a bank visszairányítási oldala maga aktiválta volna a kapcsolatot. Az ellenőrzés során kiderült, hogy így valaki elküldhetné a saját linkjét egy másik felhasználónak, akinek a banki adatai így az ő fiókjába kerülnének. A javítás után a nyilvános oldal csak továbbítja a kódot az alkalmazásnak, a kapcsolatot pedig a bejelentkezett felhasználó véglegesíti.
- Androidon az alkalmazás összeomlott, amikor a képernyő újra létrejött, például elforgatáskor, vagy amikor a rendszer bezárta az alkalmazást, miközben a felhasználó a bank oldalán volt. Ez a hiba a banki funkciótól függetlenül is létezett, csak korábban nem vettem észre.
- A tranzakciók automatikus kategorizálásánál a „bolt” szó a Bolt taxiszolgáltatáshoz volt kötve, ezért például a „Telekom bolt” közlekedési kiadásként jelent meg.

A fázisokra bontott terv és a rendszeres ellenőrzés együtt sokkal megbízhatóbb eredményt adott, mintha a teljes funkciót egyben valósítottam volna meg. Mivel az ellenőrzést egy külön agent végezte, olyan hibákat is észrevett, amelyek a fejlesztés során elkerülték a figyelmet.

### Játékos elemek az alkalmazásban

Gyakran előfordult, hogy volt egy alapötletem az alkalmazással kapcsolatban, de még nem tudtam pontosan, hogyan valósítsam meg. Ilyen volt például a kitűzők bevezetése: tudtam, hogy szeretnék ilyet az alkalmazásba, azt azonban még nem, hogy pontosan mire járjanak. Ezért megkértem az MI-t, hogy adjon ötleteket, és leírtam a saját kérdéseimet is. Az ilyen ötletelésre szerintem kifejezetten jól használható.

```text
I would like to introduce gamification into the app. [...] Before implementing anything, I'd 
like you to suggest some ideas for how this could work.

For example, when a user reaches their first savings goal, they could earn a badge. But what 
should happen when they reach their second goal? The same applies to budgets: users can create 
multiple budgets, including weekly ones, so I don't think it makes sense to have a separate 
badge for each budget. Perhaps there could be one badge for creating or completing their first 
budget, followed by milestone badges such as "You've stayed within your budget for X 
weeks/months in a row!"

What do you think? Suggest a system that is engaging and rewarding without becoming repetitive 
or overwhelming.
```

Az MI háromféle kitűzőt javasolt: egyszer megszerezhetőt, több szinten fejlődőt, illetve egymást követő időszakokhoz kötöttet, és segített megalkotni az ezekhez kapcsolódó szabályokat is. A 14 javasolt kitűzőből néhányat kihagytam:

```text
For Budgets, the Close Call badge is not necessary. The same for Transactions and Habits. 
I like everything else.
```

Az elfogadott és a kihagyott kitűzők is bekerültek a projekt memóriafájljába, így a későbbi beszélgetésekben a kihagyott ötleteket már nem javasolta újra.

---

## Új technológiák és bonyolultabb folyamatok megértése

A projekt során több olyan technológiával is dolgoztam, amelyeket korábban nem ismertem, ilyen volt például a nyílt bankolás és a PSD2, az értesítések kezelése iOS-en, vagy a tőzsdei árfolyamokat szolgáltató API-k. Ezeknél az MI-t elsősorban arra használtam, hogy elmagyarázza a működésüket. Sokat segített, ha egyszerű megfogalmazást kértem, akár magyarul.

Gyakran megkérdeztem például, hogy az egyes API-k által visszaadott adatok pontosan mit jelentenek, és hogyan lehet belőlük kiszámolni azokat az értékeket, amelyeket a felhasználó a képernyőn és a diagramokon lát. A befektetéseknél arra kértem, hogy egyszerűen, magyarul magyarázza el, mit jelentenek az egyes számok:

```text
Explain to me what each number means, how are they calculated? 
Which ones should be displayed on a diagram?
Explain these to me like I am new to this, in Hungarian.
```

A magyarázatot egy hétköznapi hasonlattal, táblázatba foglalva kaptam meg:

```text
Képzeld el, hogy vettél matricákat egy boltban, és most megnézed, mennyit érnek.
| Total value | darabszám × mai piaci ár [...] | Ha most eladnád az összes matricádat,
|             |                                | ennyi pénzt kapnál érte.
| Unrealized  | Total value − Cost basis       | "Papíron" nyereség: csak akkor lesz igazi
|             |                                | pénz, ha eladod.
[...]
```

A banki összekötésnél azt is megkérdeztem, hogyan működne a folyamat éles környezetben:

```text
Where do we configure what happens when the user clicks the Connect button? For example, can 
the user choose from the available mock bank accounts? In a real-world scenario, would the 
app redirect the user to the bank's own login page (e.g. OTP), and how would the app know 
which bank's login page to redirect them to, such as OTP or K&H?
```

A válaszból kiderült, hogy a szimulált bank neve jelenleg a konfigurációban van megadva, éles használathoz pedig egy bankválasztó képernyőre lenne szükség, amely az Enable Banking API-jától kéri le az elérhető bankok listáját. 

Azt tapasztaltam, hogy érdemes leírni, mennyire ismerem az adott témát, és azt kérni, hogy a magyarázat a saját projektemhez kapcsolódjon. Sokkal könnyebb volt megérteni egy-egy folyamatot, amikor a saját alkalmazásom adatain keresztül magyarázta el, mint egy általános leírásból.

---

## Hibakeresés az MI-vel

Az MI használata talán ezen a területen változtatta meg leginkább a munkamódszeremet, és nem feltétlenül pozitív irányban. Korábban kifejezetten szerettem a hibakeresést, a debuggolást: megkeresni, hogy hol van a probléma a kódban, végigkövetni annak működését, és ezáltal mélyebben megérteni a megvalósítást. Az MI használatával azonban ez a folyamat szinte teljesen háttérbe szorult. Ha valami nem működött megfelelően, általában egyszerűen leírtam a tapasztalt hibát:
```text
I wanted to add a new asset to an account and got '401 Unathorized' error on the frontend.
```

```text
When I reach my first savings goal and navigate to the Home screen, the achievement dialog 
appears correctly. However, when I navigate to the Profile screen, the achievement icons 
don't update and still appear locked.
```

A javítás mindkét esetben néhány percen belül elkészült, és az MI a hiba okát is elmagyarázta. Az első esetben kiderült, hogy a 401-es hiba valójában egy 400-as hiba volt:

```text
The 401 was a disguised 400. Spring forwards every error response [...] to its internal
/error endpoint. That path wasn't in the permitted list in SecurityConfig, so the forwarded
request was rejected as unauthenticated and the client received a bare 401 with an empty
body. [...] This affected the whole app, not just investments.
```

A második esetben az volt a probléma, hogy a navigáció nem hoz létre minden képernyőhöz saját ViewModelt, ezért a Profil képernyő ViewModelje csak egyszer jött létre, és csak egyszer töltötte be az adatokat.

Ha ezeket a hibákat magam kerestem volna meg, közben sokat tanultam volna a Spring Security hibakezeléséről, illetve a ViewModelek életciklusáról. Így viszont csak elolvastam a magyarázatot, ami sokkal kevésbé marad meg, mint amire magamtól jövök rá. Gyorsabban haladtam, de a kódot kevésbé ismerem mélyen.

Utólag másképp csinálnám. Ahelyett, hogy azonnal javítást kérnék, először azt kérdezném meg, hogy szerinte hol lehet a hiba, és milyen logokat vagy töréspontokat érdemes megnéznem. Az egyszerűbb hibákat igyekeznék magam megtalálni, és csak akkor kérnék segítséget, ha már egy ideje elakadtam. Ha pedig mégis az MI javítja ki a hibát, érdemes utána rákérdezni, hogy mi volt a pontos oka, és legközelebb hol érdemes először keresni.

---

## Nehézségek és korlátok

A külső szolgáltatások korlátai sokszor csak menet közben derültek ki. Amikor egy európai ETF-et (VUAA) próbáltam felvenni, „No price found” üzenetet kaptam. Kiderült, hogy a hibának két oka volt: a futó backend nem kapta meg az API-kulcsot, mivel a Spring nem olvassa be magától a `.env` fájlt, a VUAA pedig az ingyenes csomagban egyáltalán nem érhető el, mert csak európai tőzsdéken forgalmazzák. Ezt az MI az API közvetlen meghívásával végül pontosan kiderítette, a tervezés során azonban nem hívta fel rá a figyelmemet.

Bár a kód minden változtatás után lefordult, és a tesztek is sikeresen lefutottak, néhány hiba csak az alkalmazás futtatásakor jött elő. Ilyen volt egy hiányzó import az iOS alkalmazás belépési pontjában, illetve egy elcsúszott elem a Profil képernyőn. Ezeknél mindig nekem kellett képernyőképet vagy logot küldenem.

Előfordult az is, hogy az MI nem fért hozzá minden szükséges információhoz. Egy 502-es hibánál a backend logja csak az IntelliJ futtatási ablakában jelent meg, így bár a lehetséges okok nagy részét ki tudta zárni, a pontos okot nem látta.

A teljes banki folyamatot az MI nem tudta emulátoron kipróbálni, mivel ehhez a bank oldalán kell jóváhagyni a hozzáférést, így a szimulált bank beállítása és a végső tesztelés az én feladatom volt.

A hosszabb beszélgetések során kétszer is elfogyott a kontextus, ilyenkor a beszélgetés egy összefoglalóval folytatódott, ami miatt részletek veszhettek el. Ezen sokat segítettek a memóriafájlok, amelyekben például a projekt fordításának módja, illetve az egyes funkcióknál hozott döntések szerepeltek.

Végül az MI mindig a bővebb megoldást javasolta: több kitűzőt, több alfejezetet, hosszabb szöveget, így a szűkítést és a terjedelmet nekem kellett megadnom.

---

## Összefoglalás

Tapasztalataim szerint ebben a projektben az MI leginkább a tervezésben és az új ismeretek megértésében tudott segíteni. A legtöbbet akkor segített, amikor a megvalósítás előtt átbeszéltük a lehetőségeket: melyik szolgáltatót válasszam, milyen szabályok szerint működjön egy funkció, és milyen lépésekben valósítsuk meg. Így a döntéseket tudatosan hoztam meg, és az indoklásukat a dolgozat írásakor is fel tudom használni. Emellett az új technológiák megértését is jelentősen felgyorsította.

Ugyanakkor fontos tudni, hogy az ajánlásai a megadott szempontoktól függenek, a külső szolgáltatások korlátait külön ellenőrizni kell, és a forrásokat mindig meg kell nyitni. A legfontosabb tanulságom mégis a hibakereséssel kapcsolatos. Az MI segítségével a hibák gyorsan megoldódnak, a kód megértése azonban nem mélyül el. Ha valóban érteni szeretném a saját kódomat, a hibakeresésben inkább iránymutatásra érdemes használni, és nem arra, hogy kijavítsa helyettem a hibákat.
