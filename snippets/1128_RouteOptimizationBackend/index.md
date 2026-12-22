---
layout: default
codename: RouteOptimizationBackend
title: Generatív MI használata egy bevásárlóútvonal-tervező backend fejlesztése során
tags: snippets mieset
authors: Somogyi Norbert
---

# Generatív MI használata egy bevásárlóútvonal-tervező backend fejlesztése során

A projekt során a feladat egy olyan bevásárlást támogató alkalmazás backendjének fejlesztése volt, amely a bevásárlás több lépését igyekszik egyszerűbbé tenni. A rendszer képes bevásárlólisták kezelésére, képekből listatételek kinyerésére, áruházi alaprajzok feldolgozására, valamint a bevásárlólistán szereplő termékekhez tartozó részlegek alapján útvonal tervezésére. A backend feladata tehát nem merül ki az adatok tárolásában: különböző külső szolgáltatásokat integrál, képfeldolgozási folyamatokat támogat, és számításigényes algoritmusokat is futtat.

A fejlesztés során rendszeresen használtam a ChatGPT-t generatív MI-eszközként. Elsősorban műszaki problémák megoldásához, lehetséges megközelítések feltérképezéséhez, kódvázak és tesztek előállításához vettem igénybe. A használat módja feladattól függött: egy algoritmus kiválasztásánál inkább az összehasonlítás és a magyarázat volt fontos, míg egy már létező osztályhoz illeszkedő mapping vagy szolgáltatás megírásánál konkrét kódmintákat kértem.

A ChatGPT-t nem önálló fejlesztői ügynökként, hanem olyan fejlesztési partnerként használtam, amelynek javaslatait minden esetben nekem kellett értelmeznem, ellenőriznem és a projektbe illesztenem. Szándékosan nem használtam olyan megoldást, amely közvetlenül módosította volna a projektfájlokat. Ez lassabbá tehette az egyes lépéseket, ugyanakkor biztosította, hogy a bekerülő kód működését és szerepét megértsem, és a technológiai döntések továbbra is nálam maradjanak.

## Tanulságok

- **A ChatGPT leginkább fejlesztési partnerként volt hasznos.** Algoritmusok áttekintésére, integrációs problémák felderítésére, kódvázak és tesztek előállítására, valamint alternatív megoldások keresésére használtam. Különösen akkor segített, amikor egy feladat több lehetséges technikai megközelítést kínált, és ezek előnyeit, hátrányait kellett mérlegelnem.
- **A konkrét projektkörnyezetet megadó promptok jobb kiindulópontot adtak.** Meglévő Kotlin-osztályok, SQL-sémák, entitáskapcsolatok és hibajelenségek bemutatásával a válaszokat könnyebb volt a kódbázishoz igazítani. Az általános kérdések helyett így olyan javaslatokat kaptam, amelyekből közvetlenebbül lehetett tovább dolgozni.
- **A generált kódot nem vettem át ellenőrzés nélkül.** Szándékosan nem használtam olyan eszközt, amely közvetlenül módosította volna a projektfájlokat; a javaslatokat előbb áttekintettem és értelmeztem. Így el tudtam kerülni, hogy olyan kód kerüljön be a projektbe, amelynek a működését nem értem, vagy amely nincs összhangban a korábban meghozott architekturális döntésekkel.
- **Az MI-válaszok ellenőrzése elengedhetetlen maradt.** A pontatlan vagy hiányos javaslatok időnként többletmunkát okoztak. A működést tesztekkel, futási mérésekkel, a külső szolgáltatások dokumentációjával és a képfeldolgozás köztes eredményeivel kellett igazolnom.
- **A vizuális eredmények gyors ellenőrzése különösen hasznos volt.** Az útvonaltervezésnél ugyanazon bemenetre, azonos térképen lehetett egymás mellett értékelni az egzakt és a közelítő algoritmus eredményét. Ez a számszerű távolságadatok mellett a tényleges útvonalak összehasonlítását is lehetővé tette.
- **Az MI a kevésbé ismert technológiák megismerését is felgyorsította.** Az OpenCV használatakor például nem minden képfeldolgozási lépés volt ismerős számomra. A ChatGPT magyarázatai és javaslatai segítettek elindulni, de a megfelelő paramétereket és a ténylegesen működő megoldást kísérletezéssel kellett megtalálnom.

### Az alkalmazás működése: útvonaltervezés

A vásárló útvonala a bejáratból indul, érinti a bevásárlólistához tartozó részlegek melletti pontokat, majd a kasszánál ér véget. A feladat a nyitott, rögzített kezdő- és végpontú utazóügynök-probléma (TSP) egy változataként írható le: a bejárat és a kassza helye adott, a köztes célpontokat pedig olyan sorrendben kell felkeresni, hogy a teljes útvonal hossza minimális legyen.

A fejlesztés során két eltérő megközelítést hasonlítottam össze. A Held–Karp algoritmus egzakt megoldást ad, vagyis megtalálja a legrövidebb útvonalat, ugyanakkor a futási ideje az érintendő pontok számának növekedésével gyorsan emelkedik. A Nearest Neighbor ezzel szemben mohó, közelítő módszer: minden lépésben a pillanatnyilag legközelebbi, még fel nem keresett pontot választja. Gyorsan ad eredményt, de nem garantálja az optimális útvonalat. A végleges megoldásban a közelítő algoritmust 2-opt optimalizálással egészítettem ki.

**Held–Karp – optimális útvonal (251 m):**

![A Held–Karp algoritmus által számított útvonal](image/held-karp-optimalis-utvonal.png)

**Nearest Neighbor – közelítő útvonal (281 m):**

![A közelítő algoritmus által számított útvonal](image/nearest-neighbor-kozelito-utvonal.png)

A bemutatott példában a közelítő útvonal 30 méterrel, vagyis körülbelül 12%-kal hosszabb az optimálisnál. Ez jól szemlélteti az egzakt és a közelítő megoldás közötti kompromisszumot: a gyorsabb algoritmus ebben az esetben valamivel hosszabb útvonalat eredményezett, de lényegesen kisebb számítási igénnyel.

A teljesítménymérések alapján a rendszer 20 érintendő pontig a Held–Karp algoritmust használja, nagyobb elemszámnál pedig a Nearest Neighbor megoldásra vált. A diplomaterv mérései szerint 22 pontnál a Held–Karp futása 9171 ms, 24 pontnál 44602 ms volt, míg a közelítő algoritmus ugyanezekben az esetekben 1, illetve 4 ms alatt futott. Ezek fejlesztői környezetben, a dolgozatban leírt tesztkonfigurációval kapott eredmények. A váltási határ meghatározásánál ezért nem kizárólag az útvonal minősége számított: azt is figyelembe kellett venni, hogy a tervezés a felhasználó számára elfogadható időn belül elkészüljön.

## A munkafolyamat tanulságos részletei

### 1. Algoritmusok feltárása és implementálása

Az útvonaltervezés a nyitott, rögzített kezdő- és végpontú TSP egy változata: a bejárat és a kassza adott, a köztes célpontokat pedig minimális összköltségű sorrendben kell felkeresni. A ChatGPT-t a lehetséges TSP-megoldások összegyűjtésére, összehasonlítására és Kotlin-implementációs minták készítésére használtam. Ugyanígy segítséget nyújtott abban, hogy szakirodalmat gyűjtsek annak alátámasztására, hogy a probléma visszavezethető a klasszikus TSP-re.

A végleges megoldás a Held–Karp és a Nearest Neighbor közötti váltásra épül; utóbbit 2-opt algoritmusú optimalizálással egészítettem ki. A két módszer közötti választásnál egyszerre kellett figyelembe venni az eredmény minőségét és a futási időt. Kis elemszámnál az egzakt megoldás még vállalható idő alatt kiszámítható, nagyobb feladat esetén viszont a számítási költség gyors növekedése miatt célszerűbb a közelítő módszer alkalmazása.

Jellemző prompt:

> Gyűjts nekem össze minél több módot, hogyan lehet megoldani a TSP problémát!  
> Magyarázd el, hogyan működnek! Figyelj arra, hogy mindegyikhez rendelj forrást is!

A kapott áttekintés segített a megoldási lehetőségek feltérképezésében, de az algoritmusok tulajdonságait és a felhasználható szakirodalmi hivatkozásokat külön ellenőriztem. Az MI abban is segített, hogy a különböző algoritmusokat ne csak hatékonyságuk és a feladat céljához való illeszkedésük alapján értékeljem, hanem azt is mérlegeljem, mennyire megvalósítható az implementációjuk a projekt keretei között.

Jellemzően több prompton keresztül gyűjtöttem össze a szóba jöhető algoritmusokat. Ezután minden releváns lehetőség esetében további kérdéseket tettem fel, hogy részletesebben megismerjem az adott módszer működését, korlátait és implementációs szempontjait. A párbeszédes folyamat hasznosabbnak bizonyult, mint egyetlen általános kérdés: az első válasz alapján pontosítani tudtam, hogy mely tulajdonságokra vagy összehasonlításokra van még szükségem.

Az algoritmus kiválasztása után az implementáció során is használtam a ChatGPT-t. A Kotlin-kódvázak előállítása mellett az egyes megoldások működésének áttekintésében és a felmerülő problémák értelmezésében is segített. A végső döntést azonban a saját mérések és a konkrét alkalmazási környezet alapján hoztam meg, nem pusztán az MI általános ajánlására támaszkodtam.

### 2. OCR-integráció és képfeldolgozás

A bevásárlólisták képfeldolgozásához kapcsolódó fejlesztés során a ChatGPT-t elsősorban a Google Document AI integrációjának megvalósításához használtam. Segítséget kértem a szolgáltatás működésének megértéséhez, a Kotlin backendből történő meghívás kialakításához, valamint a felmerülő integrációs problémák megoldásához. A feladat során nemcsak a szolgáltatás meghívását kellett megoldani, hanem azt is, hogy az eredmény illeszkedjen a backend meglévő adatmodelljéhez és feldolgozási folyamatához.

Volt, hogy csak többedik próbálkozásra sikerült elérnem a kívánt szolgáltatást. Ilyenkor általában összevetettem a generált kódot a hivatalos dokumentációval. Ez különösen fontosnak bizonyult: ha az MI által javasolt integráció nem működött, rendelkezésemre állt egy hiteles forrás, amely alapján ellenőrizhettem a szükséges beállításokat és a szolgáltatás elvárt használatát. A kapott javaslatok alapján több lehetséges megközelítést is megvizsgáltam, majd a projekt felépítéséhez illeszkedő megoldást alakítottam ki.

A bolti alaprajzok feldolgozása ettől eltérő feladat. Itt az OpenCV detektálja a részlegeket jelölő téglalapokat, a Google Cloud Vision API pedig a feliratokat és azok képen belüli pozícióját ismeri fel. A ChatGPT-t az OpenCV-feldolgozási lépések kidolgozásához és olyan problémák vizsgálatához használtam, mint az egymás melletti téglalapok külön objektumként történő felismerése. A tényleges képfeldolgozást és OCR-t a Python/FastAPI szolgáltatás, az OpenCV és a Vision API végzi; a ChatGPT ezek fejlesztését támogatta, nem maga végezte a képek feldolgozását.

Mivel az OpenCV-t illetően kevés előzetes tudással rendelkeztem, nagy segítséget jelentett, hogy az MI javaslatokat adott a képfeldolgozás javítására. Egy-egy paraméter vagy művelet módosításának hatását is elmagyarázta, így könnyebben tudtam megérteni, hogy milyen irányban érdemes kísérletezni. A javaslatokat azonban nem lehetett automatikusan elfogadni: az egyes változtatásokat a tényleges képeken kellett kipróbálnom, mert előfordult, hogy egy módosítás nem hozott javulást, vagy éppen rontott az eredményen.

Jellemző prompt:

> A téglalapdetektálás során hogyan változtassam a műveletek kernelméretét és paramétereit, hogy az egymás melletti részlegek határvonalai ne olvadjanak össze, és külön objektumként legyenek felismerhetők?

A fenti esetben különböző megoldásokat javasolt, amelyek kipróbálva vagy javítottak az eredményen, vagy nem volt hatásuk, esetleg rontottak a helyzeten. Jellemzően egy ilyen indítókérdésből párbeszéd alakult ki: leírtam, milyen problémával szembesülök, majd a kapott javaslatok közül kiválasztottam azokat, amelyeket érdemesnek tartottam kipróbálni. A tesztelés eredményét visszajeleztem, és ennek alapján újabb javaslatokat kértem.

A tapasztalat azt mutatta, hogy egy új kiegészítő technológia használata önmagában nem feltétlenül jelent akadályt akkor sem, ha korábban kevés tapasztalatom volt vele. A MI gyors bevezetést tud adni abba, hogyan érdemes nekilátni egy feladatnak, és el tudja magyarázni az egyes műveletek szerepét. Ez azonban nem helyettesíti a gyakorlati ellenőrzést és a technológia mélyebb megértését: a megfelelő paramétereket továbbra is a konkrét bemeneteken végzett próbák alapján kellett meghatároznom.

### 3. Backend-kód, architektúra és tesztelés

A ChatGPT-t meglévő komponensekhez illeszkedő kódminták előállítására is használtam. Jó példa erre, hogy adatbázis-mapping osztályokat néhány példaosztály megírása után a megadott minta alapján le tudtam generáltatni. Hasznos segítségnek bizonyult a generatív MI a külső szolgáltatásokat hívó komponensek implementálásában, a dependency injection konfigurációs lépéseiben és a tesztek elkészítése során.

Ezeknél a feladatoknál különösen sokat számított, hogy a projekt már kialakított szerkezettel és következetesen használt mintákkal rendelkezett. Ha megadtam egy meglévő osztályt, a hozzá tartozó adatbázis-sémát vagy az érintett entitások kapcsolatát, a ChatGPT ezek alapján tudott újabb, hasonló felépítésű kódot javasolni. Így nem kellett minden ismétlődő szerkezetet kézzel megírnom, és több időt tudtam fordítani az architektúra és az üzleti logika kialakítására.

A lényegi előrelépés az volt, hogy nagyobb figyelmet tudtam szentelni az architektúra megtervezésére, és miután meghoztam az ezzel kapcsolatos döntéseket, gyorsan elő tudtam állítani a hozzájuk kapcsolódó osztályokat. Az MI tehát elsősorban a már meghatározott irány következetes megvalósításában segített, nem pedig az architekturális döntések felelősségét vette át.

A promptokban gyakran megadtam a már létező osztályokat, az SQL-sémát vagy a kapcsolódó entitásokat. Ez lehetővé tette, hogy a javaslat ne általános példakód legyen, hanem a projekt meglévő felépítéséhez igazodó kiindulópont.

Jellemző prompt:

> Adott a DepartmentMapping osztályom, kérlek generáld le ehhez hasonlóan  
> a WallBlock mapping osztályt, figyelembe véve, hogy ezzel az SQL paranccsal  
> lett létrehozva és ilyen kapcsolatban áll más entitásokkal.

A generált kódot külön ellenőriztem, majd a projektben futtatott tesztekkel vizsgáltam. A projektben használt JUnit- és MockK-tesztek a szolgáltatások, az algoritmusok, a validáció és az adatbázis-műveletek ellenőrzését szolgálták. A tesztek előállításánál az MI javaslatai kiindulópontot adtak, de a tesztesetek helyességét és relevanciáját is ellenőrizni kellett: egy szintaktikailag megfelelő teszt önmagában még nem garantálja, hogy a rendszer lényeges működési eseteit vizsgálja.

Ha csak aszerint értékelném a helyzetet, hogy milyen gyorsan állt elő az MI a helyes megoldással, akkor ez a szcenárió emelkedne ki. Legtöbbször elsőre helyes kódot generált. Ezt annak tudnám be, hogy ezekben a helyzetekben vártam el tőle a legkisebb kreativitást: egy már létező osztály vagy minta alapján kellett egy hasonló szerkezetet előállítania, nem pedig egy összetett, többféleképpen megoldható problémára kellett önálló koncepciót kidolgoznia.

### 4. Korlátok és emberi ellenőrzés

A modell időnként pontatlan vagy a projekt részleteihez nem illeszkedő válaszokat adott, amelyek többletmunkát okoztak. Ez különösen a kódintegrációnál, a külső szolgáltatások használatánál és az algoritmusok elméleti tulajdonságainál tette szükségessé az ellenőrzést. Egy javaslat első ránézésre meggyőzőnek tűnhetett, de a projektbe illesztve kiderülhetett, hogy hiányzik belőle egy szükséges részlet, vagy nem veszi figyelembe a már meglévő megoldásokat.

Az MI-t ezért sem engedtem közvetlenül a projektfájlok módosítására. A kézi átvétel lehetőséget adott arra, hogy minden változtatást átnézzek, és csak azt építsem be, amit megfelelőnek tartottam. Többször megesett az is, hogy a ChatGPT figyelmen kívül hagyta a korábban kialakított architekturális megoldásokat, és a javaslataival más irányba indult el. Ilyenkor emlékeztetnem kellett arra, hogy milyen döntéseket hoztam korábban, illetve újra meg kellett adnom azokat a projektkörnyezethez tartozó részleteket, amelyek a helyes válaszhoz szükségesek voltak.

A tapasztalataim alapján a válaszok minősége nagyban függött attól, hogy mennyi releváns kontextust adtam meg. Ha csak a problémát írtam le, gyakran általános megoldásokat kaptam. Ha viszont bemásoltam a kapcsolódó osztályokat, az adatbázis-sémát vagy a konkrét hibaüzenetet, a javaslatok sokkal jobban illeszkedtek a feladathoz. Ez ugyanakkor azt is jelentette, hogy a hatékony használathoz nekem kellett tudnom, mely információk lényegesek, és hogyan lehet a problémát úgy megfogalmazni, hogy a modell használható választ adjon.

A működő rendszer megtervezése, a technológiai döntések meghozatala, a kód integrálása és az eredmények validálása az én feladatom maradt. A ChatGPT elsősorban az ötletelést, a repetitív feladatokat és az elakadások feloldását gyorsította; a mérnöki felelősséget nem vette át. A leghasznosabbnak akkor bizonyult, amikor egy konkrét részfeladatban adott gyors kiindulópontot, miközben a megoldás helyességéről továbbra is tesztekkel, mérésekkel és a hivatalos dokumentáció alapján tudtam dönteni.
