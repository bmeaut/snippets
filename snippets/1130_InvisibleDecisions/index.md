---
layout: default
codename: InvisibleDecisions
title: Láthatatlan döntések MI alapú fejlesztés során: a kód csak a mit, nem a miért
tags: snippets mieset
authors: Somogyi Norbert
---

# Láthatatlan döntések MI alapú fejlesztés során: a kód csak a mit, nem a miért

Az Anthropic az elmúlt fél évben olyan hihetetlen sebességnövekedést ért el a bemergelt változtatások számát illetően, hogy az eddig kis túlzással vetélytárs nélküli Git mellett egy saját fejlesztésű verziókezelő rendszerre is szükségük lett.

Ez persze nem feltétlenül jelenti azt, hogy a növekedés a lefejlesztett funkciók, illetve a hibajavítások számával is arányos lenne, és végképp nem azt, hogy minden más szoftvercégnél is ugyanez a minta figyelhető meg. Azt azonban nehéz tagadni, hogy a fejlesztés tempója soha nem látott mértékben nő. Ez a növekedés azért valósulhat meg, mert a kódot egyre kevésbé közvetlenül az ember írja, a fejlesztő szerepe pedig fokozatosan a feladatok meghatározása, az eredmények ellenőrzése és a különböző munkafolyamatok koordinálása felé tolódik el.

Az agentic kódolással létrehozott rengeteg feature azonban nem csupán több kódot és gyorsabb fejlesztést jelent. A fejlesztés során meghozott döntések száma is növekszik – akár tudunk róluk, akár nem. Egy-egy feladat végrehajtása közben a modell számos olyan kérdésben is állást foglal, amelyeket mi esetleg fel sem tettünk. Ezek a döntések a végeredmény részévé válnak, és később ugyanúgy hatással lehetnek a rendszer működésére, mint azok, amelyeket tudatosan, fejlesztőként hoztunk meg.

# A láthatatlan döntések

Legyen-e logging vagy sem? Fail-open vagy fail-closed legyen egy service? Írjunk teszteket edge case-ekre is, vagy elég csak a leggyakoribb esetekre? Milyen legyen a hibakezelés, milyen alapértelmezett értékeket használjunk, és hogyan viselkedjen a rendszer olyan helyzetekben, amelyekre a specifikáció egyáltalán nem tér ki?

Az ilyen döntéseket nem lehet *nem meghozni*. Agentic kódolásnál a fejlesztő vagy expliciten dönt az egyik opció mellett, vagy a modellre bízza a döntést, de a kész produktumban az egyik opció mindenképpen meg fog jelenni. Akkor is választás történik tehát, ha a fejlesztő egyáltalán nem foglalkozott az adott kérdéssel. A fejlesztő által észre sem vett, a modell által viszont meghozott döntéseket nevezhetjük *láthatatlan döntéseknek*.

Fontos, hogy a láthatatlan döntés nem feltétlenül rossz döntés. Sőt, bizonyos esetekben teljesen rendben van, ha a fejlesztő nem gondol egy ilyen kérdésre. Egyrészt vannak olyan döntések, amelyek teljesen irrelevánsak vagy előre nem láthatóak. Például sötét- vagy világoskék legyen-e egy gomb, vagy melyik melléknevet válasszuk az MVP török nyelvű lokalizációjában. Ezeknél a kérdéseknél a döntésnek jellemzően nincs akkora jelentősége, hogy érdemes legyen külön időt fordítani rá.

Másrészt vannak olyan helyzetek, főleg amikor egy döntés kívül esik az ember szakterületén, amelyekben a modell egyszerűen jobb döntést fog hozni. Ilyenkor megint csak nem érdemes azzal tölteni az időt, hogy görcsösen ragaszkodunk a gyeplőhöz. Rá lehet bízni a döntést a modellre, akár külön kérésként is. A fejlesztőnek nem kell minden apró részletet személyesen meghatároznia ahhoz, hogy felelősen irányítsa a fejlesztést.

A gondok akkor kezdődnek, ha később nem tudjuk, mi alapján, illetve ki által lett meghozva egy döntés. Egy adott megoldás lehet tudatos mérlegelés eredménye, de lehet az is, hogy a modell egyszerűen az első elfogadható alternatívát választotta. A végeredményből sokszor nem lehet megkülönböztetni a kettőt.

Minél nagyobbak az alábbi számok:

- döntés óta eltelt idő;
- döntés óta lefejlesztett funkciók száma és mérete;
- csapat mérete;

annál nagyobb az esélye, hogy egy csapattag – akár a későbbi önmagunk – nem fogja tudni, egy döntés miért született, illetve tudatos volt-e.

Az idő múlásával ugyanis nemcsak a döntés közvetlen körülményei felejtődnek el. A kódbázis is folyamatosan változik, újabb rétegek épülnek a korábbi megoldásokra, és egyre nehezebb elkülöníteni, hogy egy adott viselkedés az eredeti döntésből következik-e, vagy egy későbbi módosítás eredménye. Nagyobb csapatban ehhez még az is hozzáadódik, hogy az újonnan érkező fejlesztők nem feltétlenül voltak jelen az eredeti döntés megszületésekor.

De vajon miért érdekel minket egy döntés oka, ha egyszer már meg lett hozva? Ha a rendszer működik, és a változtatás bekerült a kódbázisba, nem elegendő egyszerűen elfogadni a végeredményt?

# Döntéskontextus

Ha bemegy valaki egy kaszinóba, majd felteszi a teljes vagyonát a piros 12-esre, a legtöbben azt mondanánk rá, hogy rossz döntést hoz. Hiszen annak az esélye, hogy nyerjen, csupán 1 a 37-hez, minden más esetben pedig földönfutóvá válik.

Hibás volt-e a véleményünk, ha véletlenül pont a 12-es szám jön ki, majdnem megnegyvenszerezve ezzel emberünk pénzét?

**Nem.**

Egy döntés helyességét az adott pillanatban rendelkezésre álló kontextus, illetve annak megismerésére fordított energia alapján lehet eldönteni. A (csalásmentes) rulettkeréknél nincsenek előre megismerhető körülmények, amelyek alapján érdemben meg lehetne becsülni, melyik szám fog kijönni. A döntés tehát nem lesz utólag jobb attól, ha mégis szerencséje lett valakinek. A kedvező eredmény nem változtat azon, hogy a döntés meghozatalakor milyen információk álltak rendelkezésre, és mekkora kockázatot vállalt az illető.

Ugyanez fordítva is igaz: egy rossz eredmény önmagában még nem bizonyítja, hogy a döntés hibás volt. Egy jól átgondolt, a rendelkezésre álló információk alapján racionális döntésnek is lehet kedvezőtlen kimenetele. Ha kizárólag az eredményt vizsgáljuk, könnyen összekeverhetjük a döntés minőségét a szerencsével.

Ez a különbség a szoftverfejlesztésben is fontos. Egy technikai döntés helyességét nem lehet kizárólag abból megállapítani, hogy a megvalósítás végül működik-e, vagy hogy később milyen problémák merülnek fel. Azt is tudnunk kell, hogy a döntés meghozatalakor milyen követelmények, korlátozások és technikai lehetőségek álltak rendelkezésre. Egy adott megoldás lehetett a legjobb választás az akkori körülmények között, még akkor is, ha a körülmények később megváltoztak.

Ezért tehát nem lehet eldönteni egy döntésről utólag, hogy jó volt-e, hacsak nem ismerjük a kontextust, amelyben született. A kód önmagában legfeljebb a döntés eredményét mutatja meg, az ahhoz vezető mérlegelést nem feltétlenül.

De miért is kell ezt valaha is eldöntenünk? Nem elég a bizalom, hogy aki az adott döntést meghozta, a legjobb szakmai tudása szerint járt el az adott pillanatban?

# Miért fontos tudni egy döntés okát?

Teljesen racionális feltételezés, hogy egy, a csapatunkban született döntés az adott pillanatban, az akkor rendelkezésre álló információk alapján a lehető legjobb volt. Csakhogy a körülmények változnak, és ami jó megoldás volt két hónapja, az lehet, hogy ma már csak hátráltat minket, rosszabb esetben egyenesen káros.

Egy rendszer fejlesztése során folyamatosan változnak a követelmények, bővülnek a funkciók, és új technikai korlátok is megjelenhetnek. Egy korábban megfelelőnek tartott architekturális megoldás például egy új integráció miatt szűk keresztmetszetté válhat. Egy egyszerűsítésnek szánt kompromisszum később megnehezítheti egy új funkció bevezetését. Az is előfordulhat, hogy egy korábban szükséges workaroundra már nincs szükség, mert az alapjául szolgáló probléma időközben megszűnt.

Az eredeti okok ismerete nélkül nem lehet eldönteni, hogy a kódrészlet, amely első ránézésre ügyetlennek tűnik, tényleg egy rossz megoldás-e, vagy inkább egy elegáns huszárvágással old meg egy olyan problémát, amely fel sem merült bennünk. Ugyanígy az sem egyértelmű, hogy egy bonyolultabbnak tűnő megoldás szükségtelen túltervezés-e, vagy egy korábbi, fontos követelmény miatt alakult ki.

Az eredeti döntési kontextus ismerete nélkül könnyen előfordulhat, hogy egy későbbi fejlesztő egy olyan megoldást távolít el vagy egyszerűsít le, amelynek az eredeti indoka már nem látható a kódban. A módosítás akár helyesnek is tűnhet, miközben egy olyan feltételt sért meg, amelyről az illető nem tudott.

Tegyük fel, hogy adott egy projekt, amelyben az alkalmazás központi része egy háttérkép generálása. A user kiválaszt egy képet néhány előre megadott közül, majd egy idézetet tesz rá. Amikor a projektnek a kezdetén tartunk, tudatos és megfontolt döntés lehet a képgenerálást szerveroldalra rakni a két mobilplatform kliensoldala helyett, és ez egy ideig jól is működhet.

Felmerülhett azonban, hogy a felhasználónak saját képet is fel kellene tudnia tölteni. Ez technikailag egyszerű feature, viszont a szerveroldali renderelés miatt muszáj az alkalmazásnak ezt a képet is elküldenie a backendnek. Ez GDPR- és bizalmi aggályokat is felvethet: miért kell feltölteni egy ismeretlen szerverre a privát képet, ha mindezt meg lehetne csinálni lokálisan is?

Látszólag ki lehetne szervezni kliensoldalra is a renderelést, és ezzel megoldódna a privát képek feltöltésének problémája. De vajon nem törünk el ezzel valamit, ami alapján eredetileg meghoztuk ezt a döntést, most viszont csak nem jut eszünkbe? Lehetett valamilyen olyan technikai vagy működésbeli szempont, amely akkor fontos volt, de azóta már teljesen megfeledkeztünk róla? Esetleg egy olyan kompromisszumot vállaltunk tudatosan, amelynek a következményei csak egy későbbi funkció bevezetésekor jelentkeznek?

Ezt szinte lehetetlen kiolvasni pusztán a kódból. A kód megmutatja, hogyan történik a képgenerálás, hol fut le a logika, és milyen adatokat használ fel. Azt viszont nem feltétlenül árulja el, hogy milyen alternatívákat vizsgáltunk meg, miért vetettük el őket, és milyen szempontok alapján választottuk a szerveroldali megoldást.

A kód csak a *mit*, nem a *miért*.

# Hogy kerüljük el mindezt?

Ahhoz, hogy ne essünk a korábbi döntésünk által ásott virtuális gödörbe, tudnunk kell a kontextust, amelyben az megszületett. Így ha később ezek a feltételek megváltoznak, magabiztosan bírálhatunk felül egy döntést. Nem kell találgatnunk, hogy az eredeti megoldás milyen problémát kezelt, és azt sem kell feltételeznünk, hogy egy korábbi döntés minden körülmények között érvényes marad.

A nagyobb volumenű, például architekturális kérdéseknél sokszor készítünk valamilyen dokumentumot. Egy ADR (Architecture Decision Record) vagy egy részletesebb műszaki leírás például rögzítheti a döntés hátterét, a figyelembe vett alternatívákat és a választás indokait. Ezek a dokumentumok kifejezetten hasznosak, hiszen később is visszakereshetővé teszik a fontosabb döntéseket.

A láthatatlan döntéseknél viszont ez definíció szerint nem lehetséges, hiszen azt sem tudjuk, hogy ezek megtörténtek. Ha nem vettük észre, hogy a modell egyáltalán döntött valamiről, akkor természetesen nem fogunk külön dokumentumot sem készíteni róla. Persze megkérhetnénk az LLM-et, hogy minden egyes döntést dokumentáljon automatikusan, például egy Markdown-fájlban. Ez azonban több problémát is felvet. Egyrészt lassú, és rengeteg tokent igényelhet, hiszen a modellnek minden egyes döntést fel kellene ismernie, majd meg kellene fogalmaznia annak hátterét. Másrészt szubjektív, hogy mi számít döntésnek. Hol húzzuk meg a határt egy egyszerű implementációs részlet és egy később fontos architekturális következményekkel járó választás között?

Ráadásul a keletkező dokumentáció könnyen hatalmasra nőhet. Egy fejlesztési folyamat során rengeteg apró döntés születik, amelyek egyenként talán érdekesek, de együttesen már végeláthatatlan mennyiségű naplót eredményeznek. Jóérzésű ember nem fogja ezeket rendszeresen visszaolvasni, így hiába dokumentáltunk mindent, a dokumentáció gyakorlati értéke kérdésessé válik.

Egy másik probléma, hogy az utólag generált összefoglaló szükségszerűen szűkíti az eredeti kontextust. A modellnek el kell döntenie, mely információk fontosak, és melyek hagyhatók el. Csakhogy éppen az a nehézség, hogy sokszor csak később derül ki, melyik apró részlet volt lényeges. Ami a dokumentálás pillanatában jelentéktelennek tűnik, az egy új követelmény megjelenésekor akár a teljes döntés megértéséhez szükséges információvá válhat.

Ebben a kérdésben egy olyan eszköz segíthet, ami összekapcsolja a láthatatlan döntést azzal az LLM-beszélgetéssel, amelyben az megszületett. Nem feltétlenül kell minden döntést külön azonosítanunk vagy összefoglalnunk, ha később egyszerűen vissza tudunk térni az eredeti beszélgetéshez, és meg tudjuk vizsgálni a teljes kontextust.

De hogyan köthetjük össze a kódot a kontextussal?

## Az Entire

Léteznek ilyen eszközök, erre a célra használható eszköz pl. az [Entire](https://github.com/entireio/cli).

Az Entire egy nyílt forráskódú CLI-eszköz, amely curllel vagy Homebrewen keresztül, egyetlen paranccsal telepíthető, és a legtöbb népszerű agentic kódolási környezetet, úgynevezett harness-t támogatja. Ilyen például a Claude, a Codex, a Pi vagy az OpenCode.

A működésének lényege, hogy a fejlesztés során zajló LLM-beszélgetéseket összekapcsolja az azok eredményeként létrejövő kódváltoztatásokkal. Így a későbbiekben nem kell emlékeznünk arra, hogy egy adott módosítás milyen beszélgetés során született, és külön dokumentációt sem kell készítenünk minden egyes döntésről.

A működése röviden:

- A harness, például a Claude Code vagy a Codex, rögzíti egy lokális JSONL-fájlba a beszélgetést.
- Az Entire a harness hookjai alapján követi a beszélgetést, és összeköti a fájlok változásaival.
- Amikor commitolunk, az Entire egy Git-hook (nem összekeverendő az előbb említett hookokkal) segítségével a commit message végére írja a releváns conversation ID-t.

A folyamat előnye, hogy teljesen automatikus, illetve nincs extra tokenigénye. Nem kell minden egyes beszélgetés végén külön megkérnünk az LLM-et, hogy foglalja össze a döntéseket, és arra sem kell figyelnünk, hogy a megfelelő dokumentációs fájlba kerüljenek az információk. A beszélgetés és a kódváltoztatás összekapcsolása a fejlesztési folyamat részeként történik.

Hátránya, hogy némi többletidővel jár maga a rögzítés. Egy felhasználó mérései alapján ez nagyjából [1 másodpercet](https://entire.com/gh/entireio/cli/session/494613eb-2fb9-404c-b7b6-587999007d63) jelent üzenetváltásonként. Ez természetesen a beszélgetések hosszától és a környezettől is függhet, de az esetek többségében ez elfogadható kompromisszumnak tűnik.

Ha pedig vissza akarunk keresni egy commithoz tartozó beszélgetést, csak annak azonosítójára van szükségünk a Git commit message-ből (vagy akár a commit hash-jére), és meghívhatjuk vele a következő parancsot:

```bash
entire checkpoint explain {id}
```

A parancs segítségével visszakereshető a commit mögött álló beszélgetés, így nem csupán azt láthatjuk, hogy milyen kódváltoztatás történt, hanem azt is, milyen feladatból indultunk ki, milyen alternatívákat vizsgáltunk meg, és milyen érvek vezettek a végső megoldáshoz.

Ez különösen akkor hasznos, ha egy későbbi fejlesztés során megkérdőjelezünk egy korábbi megoldást. Ahelyett, hogy a kódból próbálnánk kitalálni, miért született az adott döntés, vissza tudunk térni az eredeti beszélgetéshez. Ott akár olyan részletek is előkerülhetnek, amelyek a végleges implementációból már egyáltalán nem látszanak.

Az Entire természetesen nem oldja meg automatikusan a döntések értékelésének problémáját. Attól, hogy rendelkezésünkre áll az eredeti beszélgetés, még nekünk kell eldöntenünk, hogy az akkori körülmények között helyes volt-e a választás, illetve hogy a megváltozott körülmények között továbbra is megfelelő-e. A lényeg az, hogy ehhez már nem kell emlékezetből vagy a kódból rekonstruálnunk a múltat.

## Összefoglalva

- A gyors iterációval járó agentic fejlesztés közben sokkal több döntés születik, mint amit általában tudatosítunk magunkban – ezek az úgynevezett *láthatatlan döntések*.
- A láthatatlan döntések nem feltétlenül aktív szellemi munka eredményei. Sokszor egyszerűen azért születnek meg, mert a modellnek egy adott kérdésben mindenképpen választania kell, akkor is, ha mi erre külön nem gondoltunk.
- Bár az előző pont megállapításai önmagukban nem feltétlenül károsak, amint újra előkerül egy korábbi döntés, jellemzően nemcsak a végszóra lenne szükség, hanem a körülményekre is. A láthatatlan döntéseknél éppen ezek hiányoznak, ezért kezdenek problémák felmerülni.
- Historikus kontextus nélkül nem lehet meghatározni egy döntésről, hogy helyes volt-e, sőt azt is nagyon nehéz megállapítani, hogy a megváltozott körülmények között még mindig ez-e a jó döntés.
- A döntések újraértékelésekor felmerülő problémát a legkönnyebben az LLM-beszélgetés és a kód összekapcsolásával kerülhetjük el. Erről azonban előre kell gondoskodnunk, mert utólag már nem feltétlenül tudjuk rekonstruálni az eredeti beszélgetést.
- Nem feltétlenül szükséges minden döntést külön dokumentálni. Sok esetben elegendő, ha a döntés megszületésének teljes kontextusát meg tudjuk őrizni és később vissza tudjuk keresni.
- A döntési kontextus megőrzése nemcsak az MI által hozott döntések esetén hasznos. Ugyanez a probléma a hagyományos fejlesztésben is jelen van, az agentic eszközök elterjedésével azonban a döntések száma és a tudatosan nem követett részletek mennyisége is jelentősen megnőhet.

Az agentic fejlesztés során tehát nem elegendő arra figyelni, hogy a generált kód mit csinál. Legalább ilyen fontos lehet az is, hogy később meg tudjuk érteni, miért éppen úgy készült el. A kód megőrzi a döntés eredményét, de a döntéshez vezető gondolatmenetet nem feltétlenül. Ha ezt a kontextust is meg akarjuk őrizni, arról már a fejlesztés pillanatában gondoskodnunk kell.