---
layout: default
codename: GridFrontAIDevelopment
title: MI alkalmazása egy Android-stratégiai játék fejlesztése során – a GridFront tapasztalatai
tags: snippets mieset
authors: Somogyi Norbert
---

# MI alkalmazása egy Android-stratégiai játék fejlesztése során – a GridFront tapasztalatai

A GridFront egy körökre osztott Android-stratégiai játék, amelynek fejlesztése során a kliensoldali és a szerveroldali működés kialakításához is igénybe vettem MI-alapú segítséget. Az alkalmazás Kotlin nyelven, Jetpack Compose felhasználói felülettel készült, a szerveroldali funkcionalitást pedig Spring Boot alapú backend és PostgreSQL adatbázis biztosítja. A játék kampányt, helyi és online többjátékos módot, szabad játékot, két nehézségi fokozatú gépi ellenfelet, valamint pályaszerkesztőt és tartalomboltot tartalmaz.

A fejlesztés során az MI-t többféle feladatra használtam. A munka korábbi szakaszában elsősorban a játékmenet, a gépi ellenfél és a szerver alapjainak megvalósítására koncentráltam. Később az online többjátékos mód, a felhasználói fiókok, a pályaszerkesztő, a tesztelés és a dokumentáció került előtérbe. Az esettanulmány olyan helyzeteket mutat be, amelyekben az MI által készített javaslatokat a projekt tényleges működésével kellett összevetni, vagy az eredeti kéréseket a kapott válaszok alapján pontosítani kellett.

A tapasztalataim szerint az MI különösen a hibakeresés felgyorsításában és a lehetséges megoldások feltárásában volt hasznos. Ugyanakkor az indokolatlanul jelzett problémák ellenőrzése esetenként több időt vett igénybe, mint amennyit az MI használatával meg tudtam takarítani. A hatékony használathoz ezért nemcsak a megfelelő kérdés megfogalmazása, hanem a válaszok kritikus ellenőrzése is elengedhetetlen.

## Tanulságok

- Meglévő alkalmazás bővítésekor érdemes az érintett adatmodelleket, osztályokat és a már kialakított működési szabályokat is megadni az MI-nek. A kapott fejlesztési javaslatok nagy része irreleváns lehet, ha az MI nem ismeri a pontos kontextust.
- Az MI-alapú kódellenőrzés olyan problémákra is rámutathat, amelyek normál használat során nem feltétlenül jelentkeznek azonnal, például a főszál blokkolására vagy a hálózati kapcsolat ritkább állapotaira.
- A hibakeresés során a futtatási napló, a tényleges adatbázisséma és a teszteredmények megbízhatóbb alapot adnak, mint pusztán a hiba szöveges leírása.
- Az MI által javasolt teszteket és javításokat ténylegesen le kell fordítani és futtatni. Egy sikertelen teszt oka lehet a tesztkörnyezet vagy egy megmaradt sablonfájl is, nem csak a vizsgált üzleti logika.
- Tervezési döntések előtt az MI hasznos a lehetséges megoldások, illetve azok előnyeinek és hátrányainak összegyűjtésében. A végső döntést azonban a fejlesztőnek kell meghoznia, mivel ő ismeri a projekt pontos célját és a szempontok fontosságát.
- Egységtesztek generálásakor érdemes egy már meglévő, megfelelően működő tesztfájlt is példaként megadni. Ez segíti a projektben alkalmazott tesztelési stílus és konvenciók követését.
- Dokumentáció készítésénél külön meg kell adni, hogy az MI új szöveget írjon, vagy a meglévő szöveghez csak célzott módosításokat javasoljon. Az MI a segédanyagok és források felkutatásában is hasznos, de a javasolt hivatkozások nem mindig érhetők el, és tartalmukat is ellenőrizni kell.
- Kód és szöveg értékelésekor az MI olykor indokolatlanul igazodik a kérdező feltételezéseihez, és megfelelő megoldásokban is hibát keres. Az ilyen jelzések ellenőrzése esetenként több időt emésztett fel, mint amennyit a hibakeresés során az MI segítségével megtakarítottam. Érdemes kifejezetten megengedni, hogy változtatás nélkül is helyesnek ítélje a vizsgált megoldást.
- Az ágensalapú és a chatalapú segítség közötti választásnál a válaszidőt és a felhasználási keretet is figyelembe kell venni. Jól körülhatárolt feladatnál, amelyhez az érintett fájlok könnyen megadhatók, a chat is elegendő lehet.

## Használt MI-eszközök

| Eszköz | Felhasználás |
|---|---|
| ChatGPT | Tervezési alternatívák összehasonlítása, segédanyagok és források gyűjtése, felületi komponensek első változatának és egységteszteknek a generálása, hibakeresés, technológiák megértése és a projekt dokumentációjának átnézése. |
| Codex | A meglévő forráskód ellenőrzése és lehetséges hibák azonosítása. |

## A munkafolyamat tanulságos részletei

### 1. Tervezési alternatívák megismerése

A projekt során több olyan tervezési döntést kellett meghoznom, amelyhez egynél több megfelelő technológia vagy architekturális megoldás is rendelkezésre állt. Az MI-t hasznosnak találtam a lehetőségek összegyűjtésében, valamint az egyes alternatívák előnyeinek és hátrányainak felsorolásában. Ilyen kérdés volt például a kliensarchitektúra kiválasztása, illetve a szerveroldali keretrendszerek és kommunikációs megoldások összehasonlítása.

A kapott összehasonlítások olyan szempontokra is felhívták a figyelmemet, amelyeket korábban nem vettem figyelembe. A projekt pontos célját, az egyes követelmények fontosságát és a saját fejlesztési tapasztalataimat azonban csak én ismertem teljes mértékben, ezért a végső döntést minden esetben én hoztam meg. Az MI szerepe ebben a folyamatban elsősorban az volt, hogy a döntés előtt szélesebb körű ismeretekkel rendelkezzek a lehetőségekről.

### 2. A gépi ellenfél fejlesztése – konkrét játékhelyzetek megadása

A fejlesztés korábbi szakaszában kétféle gépi ellenfél készült. A könnyű fokozat szabályalapú döntéshozatalt alkalmaz, a nehéz fokozat pedig minimax keresést alfa-béta nyeséssel. A nehéz fokozat az egységek állapotát, elhelyezkedését és a célpontoktól való távolságát is figyelembe veszi.

A fejlesztés során jelentkezett egy olyan viselkedés, amikor az egyik egység egy hídra lépett, majd ott maradt, miközben egy másik egység a már elfoglalt híd felé próbált haladni. Az egyik prompt tartalma a következő volt:

> A nehéz fokozatú gépi ellenfél egyik egysége elfoglalja a hidat, majd nem mozdul tovább, a következő egység pedig ugyanarra az elfoglalt mezőre próbál lépni. Mit javasolsz arra, hogy az egység ne hagyja foglaltan a hidat, a többi egység pedig vegye figyelembe ezt a foglaltsági állapotot?

A ChatGPT két eltérő megközelítést is javasolt a probléma kiküszöbölésére. A lehetőségek mérlegelése után kiválaszthattam a projekt céljainak és a meglévő működésnek megfelelő megoldást, az implementáció részleteit azonban magam végeztem el.

Ennek a tanulsága az volt, hogy az MI akkor tud igazán hasznos javaslatot adni, ha a problémát konkrét játékhelyzetként írom le. Ahelyett, hogy általánosságban kértem volna a gépi ellenfél mozgásának javítását, megadtam az egymást követő lépéseket és a nem kívánt viselkedést. Így a válasz is célzottabb lehetett, és könnyebben össze tudtam vetni a javasolt megoldásokat a játék szabályaival.

### 3. Meglévő alkalmazás bővítése – a pályaszerkesztő és a validáció

A fejlesztés későbbi szakaszában a játékosok által készíthető pályák támogatása került előtérbe. Ekkor már rendelkezésre állt a harcmezőt leíró `Board`, a `Tile` adatmodell, a tereptípusokat és azok változatait leíró enumok, illetve a mozgási szabályokat tartalmazó `MovementRules` komponens.

A validáció átvizsgálásához ezeket a forráskódokat is megadtam a ChatGPT-nek. A pályaszerkesztővel kapcsolatos egyeztetések során többek között az alábbi megkötéseket adtam meg:

- A szerkesztő is a meglévő `BoardView` és `TileView` komponenseket használja.
- A megjelenés illeszkedjen a már meglévő játékfelülethez.
- Érvényes pálya elkészítése után egy felugró ablakkal ajánlja fel a publikálást.

A `MapValidator` kiegészítéséhez az MI kódjavaslatot adott. Az általam készített validációból például hiányzott a pálya 9 × 9-es méretének ellenőrzése. Az MI javaslata előtt ezért egy kliensoldali korlátozásokat megkerülő módosítással olyan pályát is fel lehetett volna tölteni a tartalomboltba, amely a pálya határain kívüli mezőket tartalmazott.

Ez az eset arra is rávilágított, hogy a kliensoldali ellenőrzés önmagában nem tekinthető megbízható védelmi vonalnak. A szerveroldali validációnak is ellenőriznie kell azokat a szabályokat, amelyek betartása a rendszer helyes működéséhez szükséges. Az MI által jelzett hiányosságot ezért nem pusztán felületi problémaként, hanem a teljes adatkezelési folyamat szempontjából kellett értékelni.

### 4. Felhasználói felületek generálása – chat vagy ágens

A felhasználói felület több képernyőjének első változatát MI segítségével készítettem el. Ehhez a már meglévő forrásfájlokat és az újrahasználható grafikus komponenseket adtam meg példaként, hogy a generált felület illeszkedjen az alkalmazás szerkezetéhez és megjelenéséhez. Az eredmény kiindulási alapként szolgált, amelyet a további fejlesztés során a konkrét igényekhez igazíthattam.

Bár az ágensalapú megközelítés előnye, hogy a projekt fájljai között önállóan is tud tájékozódni, az ilyen feladatoknál mégis a ChatGPT chatfelületét részesítettem előnyben. Tapasztalataim szerint az ágens gyakran lassabban adott választ, és jelentősen igénybe vette a rendelkezésre álló kreditkeretet. Mivel az új képernyő elkészítéséhez szükséges fájlokat és komponenseket magam is könnyen ki tudtam választani, a chat használata számomra gyorsabb és a felhasználási keret szempontjából kedvezőbb megoldásnak bizonyult.

A forráskód egészét érintő kódellenőrzésnél viszont a Codex ágensalapú működése hasznosnak bizonyult. Ilyenkor nem egyetlen, előre kiválasztott fájl vizsgálata volt a cél, hanem az összefüggések feltárása és olyan problémák azonosítása, amelyekhez több forrásfájlt is át kellett tekinteni. A két megközelítés tehát nem feltétlenül egymás alternatívája: a feladat mérete és a szükséges kontextus alapján érdemes kiválasztani a megfelelő eszközt.

### 5. MI-alapú kódellenőrzés – a főszál blokkolása

A novemberi kódellenőrzés során a Codex a gépi ellenfél számításának végrehajtási kontextusával kapcsolatban magas prioritású (P1) problémát jelzett. A visszajelzésről a ChatGPT-vel folytattam egyeztetést:

```text
[P1] Az AI számítása blokkolhatja a felületet… A keresést Dispatchers.Default kontextusban érdemes végezni.
```

A ChatGPT válaszának releváns részlete:

```text
A Codex által jelzett P1 probléma valóban fennáll… withContext(Dispatchers.Default)…
```

A probléma abból adódott, hogy egy coroutine elindítása önmagában nem jelenti azt, hogy egy számításigényes feladat a főszáltól elkülönítve fut. A minimax keresés több lehetséges játékállapotot vizsgál meg, így a keresési mélység és az elérhető műveletek száma befolyásolja a számítás idejét. Ha ez a főszálon történik, a felület reagálóképessége romolhat.

A javasolt megoldás lényege a keresés `Dispatchers.Default` kontextusban történő futtatása volt. Az aktuális megvalósításban a lokális gépi ellenfél számítása már ezen a dispatcheren történik, és az eredmény alkalmazása előtt a játék aktuális állapotát is ellenőrizni kell.

A két eszköz eltérő szerepet töltött be: a Codex a problémát jelezte, a ChatGPT pedig annak értelmezésében és a javítás megvitatásában segített. Az ilyen visszajelzések időt takaríthatnak meg a hibák felderítése során, mivel a vizsgálatot rögtön a kód egy adott részére lehet összpontosítani. A jelzett problémák tényleges fennállását azonban minden esetben ellenőrizni kell.

### 6. Tesztelés – a mintafájl és a futtatási eredmények visszacsatolása

A kliensoldali egységtesztekhez Kotest és MockK került alkalmazásra, emellett Compose UI-tesztek is készültek. Az egységtesztek generálásánál különösen hasznosnak bizonyult, amikor a tesztelendő komponens forráskódja mellett egy már meglévő tesztfájlt is megadtam példaként. Az MI így jól tudott igazodni a korábban kialakított tesztelési struktúrához, a használt könyvtárakhoz és a tesztesetek megírásának módjához. Nem kellett minden új teszt esetében ismételten leírnom ezeket a konvenciókat.

Az egyeztetések során a fordítási vagy futtatási hibák is bemenetként szolgáltak. A folyamat alapján a tesztek előállítása és a tesztek helyességének ellenőrzése két külön feladat. Egy generált tesztnek a projektben használt típusokhoz, függőségekhez és tesztkörnyezethez kell igazodnia. Célszerű a modellnek nemcsak a hibajelzést, hanem a tesztelendő osztály és a teszt aktuális kódját is megadni. A jelentett hibát mindig a tényleges futtatás eredménye alapján kell értékelni.

Egy sikertelen teszt önmagában nem bizonyítja, hogy a vizsgált üzleti logika hibás. Előfordulhat, hogy a tesztkörnyezet nincs megfelelően beállítva, hiányzik egy függőség, vagy egy korábbról megmaradt sablonfájl okozza a problémát. Ezért a teszt eredményét és a hibaüzenetet mindig a teljes futtatási környezet ismeretében érdemes értelmezni.

### 7. Dokumentáció átnézése – a prompt hatókörének szűkítése és forráskeresés

A projekt dokumentációjának írásakor a meglévő fejezetek szerkezeti ellenőrzéséhez is kértem MI-alapú segítséget. Fontos volt, hogy a modell ne írja át automatikusan a már elkészült szövegeket, hanem a megadott szempontok szerint értékelje azokat.

Egy ilyen kérés például a következő volt:

```text
Megírtam a tervezési fázisról szóló bekezdést, azonban külön kellett bontani technológiákra és magára a fejlesztésre. Kérlek, ne módosíts a megírt szövegeken, csak azt jelezd, ha szerinted túlzottan technikai dokumentáció jellegű lett így a technológiák fejezete.
```

A ChatGPT a megadott részeket átvizsgálta, és külön jelölte, melyek igényelhetnek módosítást. A visszajelzések alapján végül az implementáció egyes alfejezeteiből bekezdéseket szerveztem át a tervezési részhez. A következő kérésben már az új szerkezetről kértem visszajelzést, külön kiemelve, hogy mely korábbi javaslatokat vetettem el szándékosan:

```text
A 6.1.2-ből az első három bekezdést szándékosan nem vettem ki. Most milyen lett szerinted, azok a helyek, ahonnan kivettünk szöveget, nem lettek túl tömörek ezáltal?
```

A válasz például jelezte, hogy egy bekezdés teljes eltávolítása miatt az utána szereplő „Ezt jól demonstrálja...” kezdetű mondat elveszítette a visszautalás alapját. Ez a szerkesztési hiba első olvasásra nem tűnt fel, ezért hasznos volt, hogy az MI a szöveg egészének összefüggéseit is vizsgálta. A kapott visszajelzést átolvasva végül megfelelőnek ítéltem meg az átrendezést.

A dokumentáció elkészítése során az MI a segédanyagok, szakirodalmi források és technológiai dokumentációk összegyűjtésében is hasznosnak bizonyult. Segített azonosítani, hogy az egyes technológiák és algoritmusok bemutatásához milyen forrásokat érdemes keresni, valamint a megfelelő hivatkozási helyek kiválasztásában is. Az irodalomjegyzék összeállításánál ugyanakkor külön problémát jelentett, hogy nem minden javasolt forrás volt megnyitható. Például a javasolt Retrofit- és OkHttp-dokumentációs oldalak nem voltak elérhetők számomra. Más forrásokat kellett keresnem, amelyeket az MI átvizsgált annak ellenőrzésére, hogy valóban alátámasztják-e a hivatkozott állítást, illetve a megfelelő könyvtárverzióhoz tartoznak-e.


## Nehézségek és korlátok

A bemutatott esetek során az MI által adott válaszok gyakorlati értéke attól függött, hogy mennyire pontosan ismerték a projekt aktuális kontextusát. A több fejlesztési szakaszon keresztül bővülő alkalmazásban korábbi és aktuális megoldások egyaránt előfordultak, például a felhasználóazonosítás és az adatbázisséma esetében. Egy korábban helyes kódjavaslat egy későbbi fejlesztési állapotban már nem feltétlenül alkalmazható. Emiatt a chatalapú MI használata egy hosszabb fejlesztés során kényelmetlenné válhat, hiszen az aktuális forráskódot szükség esetén újra meg kell adni. Ezzel szemben az ágens használata a nagyobb válaszidő és kreditfelhasználás miatt nem minden esetben indokolt.

További problémának találtam az MI túlzott egyetértésre való hajlamát. Amikor egy megoldásról azt kérdeztem, hogy helyes-e, előfordult, hogy az MI olyan részleteket is problémaként jelölt meg, amelyeket saját ellenőrzésem alapján nem tartottam hibásnak. A válasz ilyenkor inkább a kérdésből feltételezett javítási igényhez igazodott, mintsem a megoldás objektív értékeléséhez. Ez felesleges módosításokhoz vezethetne, ha minden javaslatot automatikusan elfogadnék.

A probléma nemcsak a hibás javaslatokban, hanem az ellenőrzésükre fordított időben is megmutatkozott. Míg egy tényleges hiba esetében az MI gyorsan segített behatárolni annak lehetséges okát, az indokolatlanul hibásnak minősített megoldásoknál külön meg kellett vizsgálnom, hogy a jelzett probléma valóban fennáll-e. Ez sokszor több időt vett igénybe, mint amennyit a hibakeresés során az MI segítségével megtakarítottam. Így a gyors válaszadás önmagában nem feltétlenül eredményezett hatékonyabb munkavégzést.

Az ilyen ellenőrzéseknél célszerű lehet például a következő módon pontosítani a kérést:

> Vizsgáld meg, hogy ez a komponens minden esetben az elvárt módon működik-e, mert azt feltételezem, hogy bizonyos esetekben blokkolhatja a főszálat. Ha helyes, ezt is jelezd, ne javasolj változtatást azért, mert ellenőrzést kértem.


A kontextus átadásának módja szintén fontos szempont. Ha túl kevés információt adok meg, az MI könnyen a projektben nem használt megoldást vagy olyan feltételezést választ, amely nem illeszkedik a meglévő architektúrához. Ha viszont túl sok, a feladat szempontjából irreleváns fájlt és információt adok át, a lényeges részletek nehezebben emelkednek ki. A megfelelő kontextus ezért nem egyszerűen a lehető legtöbb információ átadását jelenti, hanem az adott feladat szempontjából releváns modellek, komponensek, szabályok és futtatási eredmények kiválasztását.

## Összefoglalás

A GridFront fejlesztésében az MI alkalmazásának egyik leghasznosabb formája a meglévő kódhoz kötött, több lépésből álló egyeztetés volt. A feladat meghatározása után az MI javaslatot adott, a megvalósítás és a futtatás során pedig új információk alapján lehetett pontosítani a következő kérést. A tervezési alternatívák és források összegyűjtése a tájékozódást segítette, a meglévő fájlokon alapuló felület- és tesztgenerálás pedig a megvalósítás során bizonyult hasznosnak. A Codex elsősorban a kód átvizsgálásánál és a nehezebben észrevehető problémák azonosításánál nyújtott segítséget, míg a jól körülhatárolt kódgenerálási és tervezési feladatoknál a ChatGPT chatfelületét a válaszidő és a felhasználási keret miatt előnyösebbnek találtam.

A fejlesztés egyik legfontosabb tanulsága számomra az volt, hogy az MI használatával elérhető időmegtakarítás nem ítélhető meg pusztán a válaszadás gyorsasága alapján. A hibakeresés során jelentős segítséget nyújtott a lehetséges okok feltárásában, ugyanakkor a túlzott egyetértési hajlamából eredő, indokolatlan hibajelzések ellenőrzésére sokszor több időt fordítottam, mint amennyit a hibakereséssel megtakarítottam. Az MI használatának hatékonyságát ezért a válaszok előállításához és ellenőrzéséhez szükséges teljes idő figyelembevételével érdemes értékelni. A tervezési döntések meghozatala, a források ellenőrzése és a generált kód helyességének vizsgálata továbbra is a fejlesztő feladata marad.

A projekt fejlesztése során szerzett tapasztalataim alapján az MI-t nem önálló fejlesztőként, hanem a fejlesztési folyamatot támogató eszközként érdemes kezelni. Ki kell tapasztalni, mely területeken képes a legnagyobb produktivitást nyújtani, és milyen feladatoknál indokolt inkább a chatalapú vagy az ágensalapú megközelítés. A bemutatott példák alapján az ágensalapú fejlesztés legnagyobb értéke a nagyobb kódbázis önálló feltérképezésében, az összefüggések vizsgálatában és a felülvizsgálat támogatásában rejlik. A jól körülhatárolt, néhány fájlt érintő feladatoknál viszont a chat gyorsabb és gazdaságosabb alternatíva lehet. Mindkét esetben alapvető, hogy a fejlesztő ellenőrizze a kapott eredményeket, és a projekt céljainak megfelelően döntsön azok elfogadásáról vagy elvetéséről.
