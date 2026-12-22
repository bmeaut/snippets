---
layout: default
codename: JourneyUAgenticAndroidDev
title: Android és Wear OS alkalmazás fejlesztése, refaktorálása és hibakeresése MI-agentekkel
tags: snippets mieset
authors: Somogyi Norbert
---

# Android és Wear OS alkalmazás fejlesztése, refaktorálása és hibakeresése MI-agentekkel

A **JourneyU** egy Kotlin nyelven, Jetpack Compose és Material 3 alapokon fejlesztett Android és Wear OS nevezetesség-felfedező alkalmazás, amely a telefon kamerájával (Google Cloud Vision API), ARCore Geospatial API-val (+ SceneView), Google Maps Compose-zal, Google Places API-val, Gemini API-val és Firebase (Auth, Firestore, Storage, Hosting) háttérrel működik. A projekt fejlesztése során — az architektúra-átvilágítástól és a lépésenkénti refaktorálástól kezdve az ARCore hibakeresésen át egészen a UI-rendszer egységesítéséig és az MI sétaútvonal-tervezőig — **Google Antigravity (Gemini)**-t és **Kiro Agentet** használtam.

Az esettanulmány azt mutatja be, hogyan működött a több agentre osztott munkafolyamat egy valós, többmodulos (`app` + `wear`) mobilalkalmazásban, milyen buktatók jöttek elő build-, szenzor- és UI-szinten, és milyen mérnöki szabályokkal maradt kézben tartható a kódbázis.

## Tanulságok

- **Előbb strukturált kódreview, aztán atomi refaktorálás:** A `CODE_REVIEW.md` elkészítése után egyenként, külön buildelt és ellenőrzött commitokban (`collectAsStateWithLifecycle`, Type-Safe Navigation, `LocationTracker`, Dagger Hilt) hajtottam végre az átalakításokat. Ez sokkal biztonságosabb volt, mint egyetlen nagy „refaktoráld át az appot” kérés.
- **A függőségi és SDK-ütközéseket csak a tényleges build és futtatás buktatja le:** A `collectAsStateWithLifecycle` bevezetése és a `compileSdk = 36` mellett `androidx.lifecycle` verzióprobléma lépett fel, amit explicit `2.8.7`-es verziórögzítéssel kellett megoldani.
- **Komplex szenzor- és AR-hibáknál az iteratív, tünetalapú munka működik:** A Kiro Agent négy egymásra épülő commitban tudta rendbe tenni az ARCore Explore képernyőt: először az alapvető pozicionálást és per-frame terhelést, majd a beltéri beragadást, végül az épülethez igazított rooftop horgonyzást és a közeli helyek felfedezését.
- **Külön git branch minden agent-feladathoz:** A UI-átalakítások és nagyobb hibajavítások izolált brancheken futottak , így a félkész kísérletek nem rontották el a `master`-t.
- **UI-átalakítás közben is figyelni kell a háttér-bekötésre és az edge-to-edge margókra:** Egy külön ágon a Kiro Agent előbb a korábbi Settings UI elmaradt bekötését és perzisztenciáját javította, majd erre építve alakította át a képernyőt a Home kártyarendszerére. Később egy edge-to-edge `top padding` hibát is javítani kellett 2 fájlban.
- **Több agent kombinálása szerepkör szerint:** Tervezéshez, kódbázis-elemzéshez és architektúra-átalakításhoz a Google Antigravity (Gemini) vált be jobban, míg önálló, többlépcsős bugfix- és UI-egységesítő branchekre a Kiro Agent volt hatékonyabb.

## A feladat és a kiindulási állapot

A JourneyU egy gyorsan bővülő prototípusból nőtt ki kétmodulos projektté. A funkciók bővülésével több tipikus technikai adósság gyűlt össze:

- **Architektúra:** hiányzó dependency injection, közvetlenül Composable függvényekben futtatott helymeghatározási és Places API hívások, valamint szöveges string-alapú navigációs útvonalak.
- **ARCore és teljesítmény:** az AR Explore fülön pontatlan irány- és magasságkezelés, beltéren vagy gyenge GPS mellett beragadó állapot, valamint képkockánkénti felesleges munka a Scanner módban.
- **UI-egységesség:** az egymás után fejlesztett képernyők stílusa széttartott, miközben új funkciókat (*Ask the Guide*, Wear OS iránytű, MI sétaútvonal-tervező) is be kellett építeni.

A cél az volt, hogy ezeket ne manuálisan, hanem MI-agentek segítségével, mégis átlátható és felülvizsgálható lépésekben oldjam meg.

## A munkafolyamat tanulságos részletei

### 1. MI kódreview (`CODE_REVIEW.md`) és lépésenkénti refaktorálás (Google Antigravity / Gemini)

Ahelyett, hogy egyből kódmódosítást kértem volna, első lépésként egy teljes kódbázis-átvilágítást készíttettem a `CODE_REVIEW.md` fájlba (illusztratív prompt és rövidített kivonat a létrejött elemzésből):

Prompt:
```
Elemezd át a teljes JourneyU kódbázist (app + wear modul), és készíts egy strukturált kódreview-t
a CODE_REVIEW.md fájlba: architektúra, Jetpack Compose teljesítmény, biztonság, Wear OS és
kódminőség bontásban. Még ne módosíts forráskódot, csak javasolj priorizált refaktor-lépéseket.
```

MI:
```
# JourneyU Codebase Review: Issues, Optimizations & Refactors
[...]
## 1. Architecture & Design Flaws
- Lack of Dependency Injection (DI): FirebaseFirestore/Auth és ApiClient szétszórt példányosítása -> Hilt bevezetése.
- Network & Business Logic in the UI Layer: HomeScreen.kt LaunchedEffect-ben futó searchNearbyPlaces hívások -> StateFlow.
[...]
## 2. Jetpack Compose & Performance Optimizations
- collectAsState() cseréje collectAsStateWithLifecycle()-ra (MainActivity, HomeScreen, SettingsScreen).
- Hardcoded string route-ok kiváltása Type-Safe Navigation-re (kotlinx.serialization).
- LocationServices.getFusedLocationProviderClient kiemelése a Composable-ökből (LocationTracker).
[...]
```

Ezután tételenként kértem az átalakításokat (illusztratív sablonprompt):

Prompt:
```
Olvasd át a #CODE_REVIEW.md dokumentumban felsorolt pontokat, és ne refaktorálj mindent egyszerre.
Haladjunk tételenként: először csak az 1. kiválasztott pontot (pl. StateFlow gyűjtés életciklus-tudatosra
cserélése / Type-Safe Navigation / LocationTracker kiemelése) valósítsd meg, és minden lépés után
ellenőrizzük a buildet.
```

A tényleges végrehajtás jól követhető, atomi lépésekben történt:

1. **Életciklus-tudatos flow-gyűjtés:** A `collectAsState()` cseréje `collectAsStateWithLifecycle()`-ra 9 Kotlin forrásfájlban (összesen 11 módosított fájl a Gradle-függőségekkel együtt) a telefonos és a Wear OS modulban.
2. **Azonnal lebukó verzióütközés:** A `compileSdk = 36` és a frissített lifecycle-használat mellett build/futtatási hiba jelentkezett, ezért az `androidx.lifecycle` verzióját explicit `2.8.7`-re kellett rögzíteni.
3. **Type-Safe Navigation:** A kézi string-alapú útvonalak kiváltása Kotlinx Serialization alapú típusbiztos navigációra.
4. **Helymeghatározás kiemelése:** A `LocationServices.getFusedLocationProviderClient` hívások kiszervezése a `LocationTracker.kt` osztályba. Érdekesség, hogy néhány képernyő mechanikus átírásához egy rövid Python regex-szkript (`refactor.py`) is készült — ez gyorsította a több fájlos cserét, viszont törékeny mintaillesztésre épül, és takarítás nélkül bent maradt a repó gyökerében.
5. **Dagger Hilt DI:** `JourneyUApplication.kt` és `di/AppModule.kt` bevezetése, a ViewModelek és szolgáltatások injektálása.

### 2. ARCore Geospatial hibakeresés és teljesítmény-optimalizálás (Kiro Agent)

Az AR képernyő egyszerre keverte az ARCore/SceneView horgonyokat, a folyamatos kamera-elemzést és a Compose rekompozíciót. A problémát nem egyetlen prompttal, hanem 4 egymásra épülő, jól körülhatárolt körben sikerült megoldani:

1. **Alapvető AR és Scanner hibák, képkocka-terhelés csökkentése:**
   - A saját iránytű/heading matek helyett valódi ARCore Earth anchorök használata, így a telefon elfordításakor már nem csúsztak rossz irányba a kártyák.
   - Magasság-drift esetén újrahorgonyzás, a sikertelen anchorök képkockánkénti újrapróbálásának leállítása.
   - A `key()` használata és a per-frame állapot izolálása, hogy ne rekomponálódjon feleslegesen a teljes felület.
   - Scanner módban: throttle ellenőrzés még a kamera képkocka lekérése előtt, azonnali lezárás (`close()`), stride-helyes NV21 konverzió, a geospatial követésről való leválasztás, és az in-flight hálózati kérések törlése elutasításkor vagy módváltáskor.
2. **Beltéri / VPS nélküli beragadás megszüntetése:**
   - Az Explore mód korábban 30 méter alatti horizontális pontosságra várt, ami beltéren vagy VPS-lefedettség nélkül sosem teljesült, így örökre az *„Acquiring position”* képernyőn ragadt. Az agent a felesleges gate helyett amint az Earth tracking aktív, elkészíti a pillanatfelvételt, és csak egy kis HUD-jelzést mutat gyenge pontosságnál.
3. **Kártyák elhelyezése ténylegesen az épület felett:**
   - A kamerás szkennelés a felhasználó fotózási GPS-pozícióját mentette el, nem az épületét, így az AR-kártyák akár több száz méterrel arrébb, szemmagasságban lebegtek.
   - Új `LandmarkLocationViewModel` készült, amely Places Text Search + 500 méteres sanity check segítségével megkeresi az épület valódi koordinátáját, elmenti Firestore-ba, és ARCore **rooftop anchorrel** 3 méterrel a tető fölé rögzíti a kártyát (késői callbackek elleni per-request tokennel).
4. **Felfedező mód átalakítása:**
   - A saját előzmények mutatása helyett 800 m-es sugárban lekéri a közeli nevezetességeket (Places Nearby), és egy az egyhez párosítja őket a felhasználó korábbi felfedezéseivel).

Az ilyen összetett hibakeresésnél bevált megközelítés és az arra kapott agent-válasz összefoglalása (illusztratív sablonprompt):

Prompt:
```
AR Explore és Scanner módban az alábbi konkrét tünetek jelentkeznek: [tünetlista pl. elforduláskor
elcsúszó kártyák, beltéren beragadó pozíciókeresés, eldobott scan kártya visszaugrása].
Elemezd a per-frame munkát és az aszinkron életciklust, és csak a biztosan reprodukálható
gyökérokokat javítsd, külön kezelve az ARCore Earth/Rooftop horgonyokat és a Scanner lifecycle-t.
```

MI:
```
[...]
1. Explore: saját heading matek helyett ARCore Earth / rooftop anchor (3 m-rel a tető felett);
   a <30 m-es pontossági gate eltávolítva, beltéren csak HUD-jelzés marad.
2. Koordináta-eltérés: Places Text Search + 500 m sanity check a valódi épületpozícióhoz
   (placeLat/placeLng mentése Firestore-ba, per-request token késői callbackek ellen).
3. Scanner: throttle ellenőrzés képkocka-lekérés előtt, azonnali Image.close(), stride-helyes
   NV21 konverzió, és in-flight hálózati kérések törlése módváltáskor / elutasításkor.
[...]
```

### 3. UI design-rendszer egységesítése és „Ask the Guide” funkció (Kiro Agent + Google Antigravity)

A felület egységesítését tudatosan képernyőnként külön branchekre bontottam. A cél az volt, hogy a Kezdőlap kártyarendszerét minden aloldal és alsó lap átvegye.

Ezzel párhuzamosan épült be a Gemini-alapú **Ask the Guide** chat funkció is, ahol a felhasználó gyors kérdésekkel kérdezhet rá a felismert nevezetesség történetére — itt is kellett utólagos javítás a beragadó betöltőre és a gyors kérdések címkéire.

A legfontosabb tanulság ezen a területen a Settings képernyő rendbetétele volt: a Kiro Agent előbb a korábbi felület elmaradt háttér-bekötését, perzisztenciáját és engedélykezelését javította, majd közvetlenül erre építve alakította át a Home kártyarendszerére. Külön figyelmet igényelt a `compileSdk = 36` és az edge-to-edge megjelenítés összehangolása is.

## Ami jól működött

- **Gyors architektúra-audit és ütemterv:** A `CODE_REVIEW.md` pontosan azonosította a valós szűk keresztmetszeteket (DI hiánya, UI-rétegben futó hálózati és GPS-hívások, `collectAsState`, string route-ok), amelyekből közvetlenül végrehajtható refaktor-lépések lettek.
- **Mély ARCore- és Compose-hibakeresés:** A Kiro Agent nem csak felszíni tüneti kezelést adott, hanem megtalálta a stride-hibás NV21 konverziót, a Compose per-frame rekompozíciós gócokat, a `<30 m`-es beltéri blokkolást és a fotózási vs. épület-koordináta közti eltérést is.
- **Izolált branch-alapú UI-egységesítés:** A több képernyőn átívelő design-átalakítás külön brancheken könnyen áttekinthető és visszavonható maradt.
- **Boilerplate-csökkentés és tesztelhető rétegzés:** A Dagger Hilt bekötése, a Kotlinx Serialization navigáció és a Wear OS komponensek átírása töredékidő alatt elkészült a manuális megoldáshoz képest, a tiszta logika leválasztása pedig közvetlenül megnyitotta az utat a unit tesztek előtt.

## Nehézségek és korlátok

- **Build- és futási hibák csak fordításkor derülnek ki:** Az `androidx.lifecycle` és `compileSdk = 36` összeakadását az agent előre nem látta, csak a tényleges fordítás és futtatás mutatta meg.
- **A UI-átalakítás elszakadhat a háttér-bekötéstől:** Látványos Compose-képernyő generálásakor az agent hajlamos vizuálisan „szép” kapcsolókat és állapotokat tenni a felületre úgy, hogy közben egyes háttér-beállítások bekötése hiányos marad vagy eltörik.
- **Fizikai eszközös AR- és szenzortesztelés nem helyettesíthető:** Az emulátor és a statikus kódellenőrzés nem tudja teljes értékűen validálni a kültéri VPS-pontosságot, a rooftop horgonyok magasságát és a Wear OS haptikus/iránytű-viselkedést.
- **Átmeneti segédfájlok és modularizáció karbantartása:** Ha nincs explicit fájlhatár vagy takarítási lépés előírva, az agent könnyen bent hagyhat egyszer használatos segédszkripteket, illetve túl nagyra növeszthet meglévő képernyőfájlokat.

## Összefoglalás

A JourneyU fejlesztése során az MI-agentek nem egyetlen „mindent megoldó” asszisztensként működtek jól, hanem szerepkörre bontva: a **Google Antigravity (Gemini)** a kódbázis-elemzésben és a lépésenkénti architektúra-refaktorálásban volt erős, a **Kiro Agent** pedig külön brancheken futtatva az összetett ARCore/teljesítmény hibakeresésben és a UI-rendszer egységesítésében bizonyult nagyon hatékonynak.

A legfontosabb feltétel mindvégig a mérnöki kontroll maradt: minden nagyobb átalakítás külön branchen és kis, buildelhető lépésekben történt, a UI- és beállítás-módosításoknál külön ellenőriztem a tényleges bekötést, az AR és Wear OS funkcióknál pedig a valós eszközön való visszamérés döntött.