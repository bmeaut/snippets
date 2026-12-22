---
layout: default
codename: VibeCodingToAgenticDevelopment
title: A vibe-kódolástól a saját agentic fejlesztési rendszerig
tags: snippets mieset
authors: Somogyi Norbert
---

# A vibe-kódolástól a saját agentic alapú fejlesztési rendszerig

A projekt során egy komplex csoportköltségvetés-nyilvántartó rendszert fejlesztettem. Az alkalmazás termékkészletet kezel, lehetővé teszi a vásárlások rögzítését, és a csoportokhoz rendelt digitális egyenlegeket is menedzseli. A backend FastAPI és Python alapokon készült, a frontend pedig React és TypeScript technológiákat használ.

A fejlesztés során végig használtam mesterséges intelligenciát, de a munkamódszerem sokat változott. Kezdetben egyszerűen leírtam, mit szeretnék, és hagytam, hogy az agent közvetlenül módosítsa a kódot. Később áttértem a tervezésre épülő munkafolyamatra, végül pedig kialakítottam egy saját agentic rendszert, amely külön agentekre bontja a kutatást, a tervezést és az implementációt.

Ebben az esettanulmányban ezt az utat szeretném bemutatni: hogyan jutottam el a sokszor újragenerálást igénylő vibe-kódolástól egy olyan folyamathoz, amelyben először a teljes feladatot és a meglévő kódbázist próbáljuk megérteni, majd egy ellenőrizhető terv alapján, több agent együttműködésével készül el a megvalósítás.

---

## Tanulságok

- A közvetlen vibe-kódolás egyszerű, jól körülhatárolt feladatoknál működhet, de egy összetettebb kódbázisban hamar előjönnek a korlátai. Az agent gyakran csak a feladat egy részét látja át, ezért a módosítások nem illeszkednek megfelelően a teljes architektúrába.
- A sok újragenerálás nem feltétlenül oldja meg a problémát. Ha az agent nem érti a meglévő rendszer felépítését, akkor ugyanazokat a hibás feltételezéseket ismételheti meg.
- A planning mód jelentős előrelépés volt, mert az implementáció előtt feltérképezte a kódot és tervet készített. A terv minősége azonban továbbra is attól függött, hogy mennyire alaposan történt meg a kutatás.
- A jó implementációs tervnek nemcsak a kívánt változtatásokat kell felsorolnia, hanem a jelenlegi architektúrát, az érintett fájlokat, a követelményeket és a teszteseteket is dokumentálnia kell.
- Érdemes különválasztani a kutatást, a tervezést, a terv dokumentálását és a kódolást. Így mindegyik lépésnek egyértelmű feladata van, és a következő agent az előző munkájára támaszkodhat.
- A tervet fejlesztőként át kell nézni és jóvá kell hagyni, mielőtt az implementáció elkezdődik. Ez lehetőséget ad arra, hogy a hibás feltételezéseket még a kód elkészülte előtt javítsam.
- A tesztesetek már a tervezés részeként készülnek el, így nem utólag kell kitalálni, hogyan ellenőrizzük a működést.
- A párhuzamosítás akkor hasznos, ha a feladat jól szétválasztható, és az egyes agentek által módosított fájlok között kevés az ütközés.
- A CodeGraph segít feltérképezni a fájlok és függvények közötti kapcsolatokat, a grilling skillek pedig abban, hogy az agent megkérdőjelezze a feltételezéseit, és ne fogadja el automatikusan az elsőként felmerülő megoldást.

---

## Használt eszközök

| Eszköz | Mire használtam |
|--------|-----------------|
| Claude Code | A fejlesztési feladatok végrehajtására és az agentek koordinálására |
| MAX agentic rendszer | Saját `/plan` és `/build` munkafolyamatok, valamint az agentek együttműködésének szervezése |
| Python és FastAPI coding skillek | A backend kódolási konvencióinak és bevált megoldásainak megadására |
| React és TypeScript coding skillek | A frontend implementációs szabályainak és mintáinak megadására |
| CodeGraph | A kódbázis, a fájlok és a függvények közötti függőségek feltérképezésére |
| Matt Pocock grilling skilljei | A feltételezések megkérdőjelezésére és a tervek pontosítására |

A projekt backendje FastAPI és Python, a frontendje React és TypeScript alapú. A folyamat kialakítása közben letöltöttem a használt nyelvekhez és keretrendszerekhez tartozó coding skilleket, majd ezeket a saját agentic rendszerem részeként használtam.

---

## Vibe-kódolás: közvetlen implementáció tervezés nélkül

A fejlesztés elején még nem használtam külön munkafolyamatot vagy keretrendszert az agentek irányítására. Egyszerűen leírtam a feladatot, és azt kértem, hogy az agent valósítsa meg. Ha az eredmény nem volt megfelelő, újabb promptokkal próbáltam javítani.

Ez a módszer elsőre gyorsnak tűnt, de a gyakorlatban sokszor több iterációra volt szükség. Egy-egy feladatnál gyakran legalább 4–5 alkalommal kellett újrageneráltatnom vagy javíttatnom a megoldást, és nem ritkán kézzel is bele kellett nyúlnom a kódba.

A probléma főként abból adódott, hogy az agent nem látta át megfelelően a teljes projektet. Egy lokális módosítást el tudott készíteni, de nem mindig vette figyelembe, hogy az hogyan illeszkedik a többi modulhoz, milyen rétegek felelősek az adott működésért, vagy milyen meglévő konvenciókat kellene követnie.

A promptnaplóban több olyan kérés is szerepel, amely jól mutatja, hogy idővel egyre inkább a kód szerkezetének és a rétegek felelősségének tisztázására kellett koncentrálnom. Például a projektet moduláris monolit felépítésre szerettem volna átalakítani:

```text
Refactor the project to a modular monolith layout with
domain/interfaces.py, domain/schemas.py, repositories/,
services/, dependencies.py, and api/ in each module.
```

Egy másik visszatérő probléma a repository és service rétegek összekeverése volt. Ezt külön is meg kellett fogalmaznom:

```text
a repository should not reach out to a service, only database objects.
so pleace refactor the authorazitation service and repository, and if not
needed then remove files/objects to keep the clean decoupled service and
repository layer architecture.
```

Ezek a példák jól mutatják, hogy nem elég azt megadni, milyen funkciót szeretnék. Azt is pontosan le kell írni, milyen architekturális szabályok szerint kell működnie a megoldásnak. Ha ezek a szabályok csak az implementáció közben, utólag derülnek ki, az agent könnyen olyan kódot készít, amelyet később jelentősen át kell alakítani.

A közvetlen vibe-kódolás tehát hasznos lehet kisebb, önálló feladatoknál, de egy összetettebb rendszer fejlesztésénél könnyen sok javítási körhöz vezet. A legnagyobb gond nem feltétlenül az, hogy az agent nem tud kódot írni, hanem az, hogy nem rendelkezik elegendő kontextussal ahhoz, hogy a teljes rendszer szempontjából jó döntéseket hozzon.

---

## Planning mód használata

A következő lépés az volt, hogy az implementáció helyett először tervezést kértem az agenttől. A planning mód először feltérképezte a projekt releváns részeit, majd ezek alapján készített egy implementációs tervet. A kód csak a terv elkészülte után módosult.

Ez már érezhető javulást hozott. Az agentnek lehetősége volt megvizsgálni a meglévő megoldásokat, így az új funkciókat jobban hozzá tudta igazítani a projekt felépítéséhez. Kevesebb iterációra volt szükség, és a módosítások is következetesebbek lettek.

A módszernek azonban továbbra is voltak korlátai. A terv gyakran nem volt elég részletes, vagy az agent nem vizsgálta meg a kódbázis minden fontos részét. Emiatt előfordult, hogy az implementáció során derült ki: egy feltételezés hibás volt, egy függőség kimaradt, vagy egy meglévő megoldást kellett volna követni.

A planning mód tehát javított a folyamaton, de önmagában nem garantálta, hogy az agent valóban megérti a feladatot és a kódbázist. Arra jutottam, hogy a tervezést is több, jól elkülönített lépésre kell bontani, és a tervnek sokkal pontosabban kell dokumentálnia a kutatás eredményét.

---

## Saját agentic rendszer fejlesztése

A következő lépésben letöltöttem a projekthez használt nyelvekhez és keretrendszerekhez tartozó coding skilleket: Pythont, FastAPI-t, Reactet és TypeScriptet. Ezek a skillek leírják az adott technológiához kapcsolódó konvenciókat és ajánlott megoldásokat, amelyeket az implementáló agenteknek követniük kell.

Ezek után kialakítottam a saját MAX agentic rendszeremet. A cél az volt, hogy a fejlesztési folyamat ne egyetlen agent egyetlen hosszú munkamenete legyen, hanem különböző feladatokra specializált agentek együttműködése.

A rendszer két fő munkafolyamat köré épül:

- `/plan`: a feladat kutatása és részletes implementációs terv készítése.
- `/build`: a jóváhagyott terv alapján történő implementáció.

### A tervezési folyamat

A `/plan` skill egy orchestrator agentet indít el, amely koordinálja a tervezés lépéseit. Az orchestrator először research subagenteket kér fel a releváns kódrészek feltérképezésére. Ezek az agentek megvizsgálják a jelenlegi architektúrát, a kapcsolódó modulokat, a függőségeket és a már meglévő megoldásokat.

A kutatás eredményei alapján egy planner agent készíti el a megoldás tervét. A plannernek így nem pusztán a felhasználó által leírt feladatból kell kiindulnia, hanem a kódbázis tényleges állapotát is figyelembe veheti.

Végül egy prompt-writer agent dokumentálja a tervet egy vagy több Markdown fájlban. A dokumentáció többek között a következőket tartalmazza:

- a jelenlegi kódállapot és architektúra összefoglalását;
- a lépésenkénti implementációs tervet;
- az érintett fájlok és a szükséges változtatások felsorolását;
- a funkcionális és technikai követelményeket;
- a követelményekhez tartozó teszteseteket;
- a feladatok párhuzamos végrehajtásának lehetőségét, illetve az agentek közötti felosztást.

A terv nem kerül be a Git által követett projektfájlok közé: a témához tartozó, külön erre a célra fenntartott mappába kerül. Így a tervezési dokumentáció nem keveredik a projekt forráskódjával, ugyanakkor az implementáló agentek számára elérhető marad.

A folyamat fontos része, hogy a tervet nem fogadom el automatikusan. Fejlesztőként átnézem, és csak akkor indulhat el az implementáció, ha jóváhagytam. Ha valamelyik rész nem megfelelő, kérhetem a terv módosítását vagy akár egy nagyobb refaktorálását is. Ez különösen hasznos, mert a hibás megközelítést még azelőtt lehet korrigálni, hogy az agentek kódot írnának.

Egy konkrét példa erre az AuthSCH bejelentkezés AD-csoportok alapján történő korlátozása. A tervnek nemcsak azt kellett rögzítenie, hogy a bejelentkezés csak bizonyos csoporttagság esetén engedélyezett, hanem a beállítások kezelését, az adatbázis módosítását, az autentikációs folyamatot és a tesztelést is végig kellett gondolnia.

A terv például rögzítette, hogy az üresen hagyott csoportlista nem korlátozza a bejelentkezést, míg a nem megfelelő csoporttagság esetén a rendszer elutasítja azt. A tesztelési terv külön kitért arra is, hogy mi történjen hiányzó vagy hibás csoportadat esetén, illetve arra, hogy a Google-alapú bejelentkezést ne érintse a változtatás.

Ez a példa jól szemlélteti, hogy egy látszólag egyszerű követelmény mögött több modul és számos szélső eset is lehet. A részletes terv ezeket még a megvalósítás előtt láthatóvá teszi. Fontos, hogy ez itt a tervezési folyamat példája: a dokumentációban szereplő terv önmagában nem jelenti azt, hogy a funkció implementációja is elkészült.

### Az implementációs folyamat

Miután jóváhagytam a tervet, a `/build` skill indítja el az implementációs agenteket. Ezek az agentek beolvassák a megfelelő coding skilleket, majd a jóváhagyott terv alapján dolgoznak.

A feladatok felosztását a tervezési szakaszban határozzuk meg. Ha a módosítások jól elkülöníthetők, több implementáló agent párhuzamosan is dolgozhat. Például az egyik agent a backend implementációért, a másik a tesztekért felelhet, feltéve, hogy a fájlok és a feladatok között nincs olyan függőség, amely folyamatos összehangolást igényelne.

Az implementáló agentek nem kizárólag a felhasználó eredeti kérését kapják meg, hanem a részletes tervet is. Ez azért fontos, mert a terv tartalmazza a kutatás eredményeit, a meglévő architektúrára vonatkozó információkat, a módosítandó fájlokat és az elvárt teszteket is.

A tapasztalatom szerint ez jelentősen csökkentette a szükséges javítási körök számát. Az implementációk sokkal gyakrabban illeszkedtek elsőre a meglévő kódbázishoz, és a tesztek is a feladat részeként készültek el, nem csak utólag kellett külön kérnem őket.

A tesztelés a folyamat szerves része. A tervben szereplő tesztesetek alapján az agenteknek ellenőrizniük kell a normál működést, a hibás bemeneteket és a fontosabb szélső eseteket is. A projektben például a backend ellenőrzéséhez Ruff és pytest parancsok is szerepelnek a munkafolyamatban:

```text
uv run ruff check app/ tests/
uv run pytest
```

Így az implementáció nem tekinthető befejezettnek pusztán attól, hogy a kód elkészült: a hozzá tartozó ellenőrzéseknek is sikeresen le kell futniuk.

---

## Kiegészítő eszközök és technikák

### CodeGraph

A CodeGraph a kódbázis feltérképezésében segít. Megmutatja a fájlok és függvények közötti kapcsolatokat, így könnyebb megérteni, hogy egy adott módosítás milyen más részekre lehet hatással.

Ez különösen nagyobb projekteknél hasznos, ahol egy funkció több modulon keresztül valósul meg. Egy egyszerű fájlkeresés megmutathatja, hol szerepel egy adott függvény vagy osztály, de a függőségek feltérképezése segít megérteni azt is, hogy az adott elem hogyan kapcsolódik a rendszer többi részéhez.

### Grilling skillek

Matt Pocock grilling skilljeit azért használtam, hogy az agentek ne fogadják el automatikusan az elsőként felmerülő megoldást. A módszer lényege, hogy az agent kérdésekkel és ellenőrzésekkel próbálja feltárni a bizonytalan pontokat, megkérdőjelezze a feltételezéseket, és pontosítsa a követelményeket.

Ez a tervezésnél különösen fontos. Ha egy követelmény nem egyértelmű, vagy többféleképpen értelmezhető, jobb ezt még a terv elkészítése előtt tisztázni, mint az implementáció során szembesülni a félreértéssel.

---

## Miért jobb ez a megközelítés a vibe-kódolásnál?

A saját agentic rendszer legnagyobb előnye számomra nem önmagában az, hogy több agent dolgozik egyszerre, hanem az, hogy a fejlesztési folyamat különálló, ellenőrizhető lépésekre bomlik.

A közvetlen vibe-kódolásnál a felhasználói kérésből szinte azonnal kód lesz. Ha az agent félreérti a feladatot, vagy nem ismeri a kódbázis valamely fontos részét, akkor ez a hiba már az implementációban jelenik meg. A javítás ilyenkor újabb promptokat, újragenerálást és sokszor kézi módosításokat igényel.

Az új folyamatban először a kutatás történik meg. A research agentek feltérképezik a releváns kódrészeket, majd a planner ezek alapján készíti el a tervet. A tervet külön dokumentáljuk, én pedig még az implementáció előtt ellenőrizhetem. Ez lehetőséget ad arra, hogy a hibás feltételezések és a hiányzó követelmények időben kiderüljenek.

A másik fontos különbség a tesztelés. A tesztesetek már a tervezési szakaszban megjelennek, ezért az implementáció során nemcsak a működő kód elkészítése a cél, hanem az is, hogy a követelmények ellenőrizhetők legyenek.

A párhuzamos végrehajtás szintén hasznos, de csak akkor, ha a feladat megfelelően felbontható. A több agent önmagában nem jelent jobb eredményt: ha ugyanazokat a fájlokat módosítják, vagy nem tisztázottak a köztük lévő függőségek, akkor az összehangolás akár több munkát is jelenthet. Ezért a párhuzamosításról már a tervben dönteni kell.

Végül a folyamatban megmarad az emberi kontroll. Az agentek kutatnak, javaslatot tesznek és implementálnak, de a tervet én hagyom jóvá, és a fejlesztési döntésekért továbbra is én felelek. Az MI így nem egyszerűen kódgeneráló eszköz, hanem egy olyan fejlesztési folyamat része, amelyben a különböző feladatokat specializált agentek végzik.

---

## Összefoglalás

A fejlesztés során a közvetlen vibe-kódolástól fokozatosan jutottam el egy saját agentic fejlesztési rendszerig. A kezdeti módszerrel gyorsan lehetett haladni, de egy összetettebb projektben gyakran sok újragenerálásra és kézi javításra volt szükség. A planning mód már javított ezen, de a kutatás és a tervezés nem volt mindig elég alapos.

A saját MAX rendszerben ezért különválasztottam a kutatást, a tervezést, a dokumentálást és az implementációt. A `/plan` folyamat részletes, ellenőrizhető tervet készít, amelyet fejlesztőként jóváhagyok, a `/build` pedig ez alapján indítja el a kódolást végző agenteket. A coding skillek, a CodeGraph és a grilling technikák tovább javítják a folyamat minőségét.

A legfontosabb tanulságom az, hogy egy komplex alkalmazás fejlesztésénél nem feltétlenül az a leghatékonyabb, ha minél gyorsabban kódot generáltatunk. Sokkal többet számít, hogy az agentek megfelelően megértsék a feladatot és a meglévő rendszert, a megvalósítás előtt készüljön egy átgondolt terv, és az eredmény ellenőrizhető legyen. A jó agentic munkafolyamat nem veszi ki a fejlesztő kezéből az irányítást, hanem segít abban, hogy a fejlesztő a fontos döntésekre és az ellenőrzésre koncentrálhasson.
