---
layout: default
codename: CodeIsOnlyTheWhatNotTheWhy
title: A kód csak a mit, nem a miért
tags: snippets mieset
authors: Raisz Olivér
---

# A kód csak a _mit_, nem a _miért_

Az Anthropic az elmúlt fél évben olyan hihetetlen sebességnövekedést ért el a bemergelt változtatások számát illetően, hogy az eddig kis túlzással vetélytárs nélküli gitről egy saját feljesztésű verziókezelő rendszerre kellett átállniuk [[1]].

![Naponta mergelt változtatások az Anthropicnál](image/image.png)

Ez persze nem teljesen azt jelenti, hogy ez a növekedés a lefejlesztett funkciók, illetve bugfixek számával is arányos lenne, és végképp nem azt, hogy minden más szoftvercégnél is ugyanez a minta figyelhető meg, de kár tagadni, hogy a fejlesztés tempója soha nem látott mértékben nő. Ez a növekedés azért valósulhat meg, mert a kódot nem ember írja többé, az csak koordinál (a cikk további részében én is ezt feltételezem a fejlesztés menetéről).

Az agentic kódolással létrehozott rengeteg feature pedig azt is jelenti, hogy több döntés is születik – akár tudunk róluk, akár nem.

# A láthatatlan döntések

Legyen-e logging vagy sem? Fail-open vagy fail-closed legyen egy service? Írjunk teszteket edge case-ekre is, vagy elég csak a leggyakoribb esetekre?

Az ilyen döntéseket nem lehet _nem meghozni_. Agentic kódolásnál a fejlesztő vagy explicite dönt az egyik opció mellett, vagy a modellre bízza a döntést, de a kész produktmumban az egyik opció mindenképpen meg fog jelenni. A fejlesztő által észre sem vett, a modell által viszont meghozott döntések _láthatatlan döntések_.

Bizonyos esetekben teljesen rendben van, ha a fejlesztő nem gondol egy ilyen kérdésre. Egyrészt vannak olyan döntések, amik teljesen irrelevánsak vagy előre nem láthatóak (pl. sötét- vagy világoskék legyen a gomb, melyik melléknevet válasszuk az MVP török nyelvű lokalizációjában), másrészt vannak olyan helyzetek, főleg amikor egy döntés kívül esik az ember szakterületén, hogy a modell egyszerűen jobb döntést fog hozni. Ilyenkor megintcsak nem érdemes azzal tölteni az időt, hogy görcsösen ragaszkodunk a gyeplőhöz, rá lehet bízni a döntést a modellre, akár külön kérésként is.

A gondok akkor kezdődnek, ha nem tudjuk, mi alapján, illetve ki által lett meghozva egy döntés.

Minél nagyobbak az alábbi számok...

- döntés óta eltelt idő
- döntés óta lefejlesztett funkciók száma és mérete
- csapat mérete

...annál nagyobb az esélye, hogy egy csapattag – akár a későbbi önmagunk – nem fogja tudni, egy döntés miért született, illetve tudatos volt-e.

De vajon miért érdekel minket egy döntés oka, ha egyszer már meg lett hozva?

# Döntéskontextus

Ha bemegy valaki egy kaszinóba, majd felteszi a teljes vagyonát a piros 12-esre, a legtöbben azt mondanánk rá, rossz döntést hoz, hisz annak az esélye, hogy nyerjen, csupán 1 a 37-hez [[2]], minden más esetben pedig földönfutóvá válik.

Hibás volt-e a véleményünk, ha véletlenül pont a 12-es szám jön ki, majdnem megnegyvenszerezve ezzel emberünk pénzét?

Nem [[3]].

Egy döntés helyességét az adott pillanatban rendelkezésre álló kontextus, illetve annak megismerésére fordított energia alapján lehet eldönteni. A (csalásmentes) rulettkeréknél nincsenek előre megismerhető körülmények, így a döntés nem lesz utólag jobb attól, ha mégis szerencséje lett valakinek.

Ezért tehát nem lehet eldönteni egy döntésről utólag, hogy jó volt-e, hacsak nem ismerjük a kontextust, amiben született.

De miért is kell ezt valaha is eldöntenünk? Nem elég a bizalom, hogy aki az adott döntést meghozta, a legjobb szakmai tudása szerint járt el az adott pillanatban?

# Miért fontos tudni egy döntés okát?

Teljesen racionális feltételezés, hogy egy, a csapatunkban született döntés az adott pillanatban, az akkor rendelkezésre álló információk alapján a lehető legjobb volt. Csakhogy a körülmények változnak, és ami jó megoldás volt két hónapja, az lehet, hogy ma csak hátráltat minket, rosszabb esetben egyenesen káros. Az eredeti okok ismerete nélkül nem lehet eldönteni, hogy a kódrészlet, ami első ránézésre ügyetlennek tűnik, tényleg egy rossz megoldás-e, vagy inkább egy elegáns huszárvágással old meg egy olyan problémát, ami fel sem merült bennünk.

Az egyik friss projektem, egy app központi része egy háttérkép generálása volt. A user kiválaszt egy képet néhány előre megadott közül, majd egy idézetet tesz rá. Tisztán emlékszem, hogy amikor a projektben ezen a részen tartottam, tudatos és megfontolt döntés volt a képgenerálást szerveroldalra rakni a két mobilplatform kliensoldala helyett, és ez egy ideig jól is működött.

Felmerült azonban, hogy a felhasználónak kéne tudnia saját képet is feltöltenie. Ezt technikailag egyszerű feature, viszont a szerveroldali renderelés miatt muszáj az appnak elküldenie ezt a képet is a backendnek. Ez felvet GDPR- és bizalmi aggályokat is – miért kell feltöltenem egy ismeretlen szerverre a privát képemet, ha mindezt meg lehetne csinálni lokálisan is?

Arra kellett rájönnöm, hogy _nem tudom a választ_ [[4]]. Látszólag ki lehetne szervezni kliensoldalra is a renderelést, megoldódna ezzel a privát képek feltöltésének problémája is – de vajon nem török el ezzel valamit, ami alapján eredetileg meghoztam ezt a döntést, most viszont csak nem jut eszembe? Ezt szinte lehetetlen kiolvasni pusztán a kódból. A kód csak a _mit_, nem a _miért_.

Végül úgy döntöttem, felülírom a múltbeli döntésemet, és az adatvédelem jegyében kliensoldalra hozom a képgenerálást. Az idő próbája megmutatja majd, jól tettem-e ezt, vagy beleestem a múltbeli énem által akaratlanul felállított csapdába.

A két feature között nem telt el sok idő, nem került az alkalmazásba túl sok feature, illetve csak én dolgoztam rajta egyedül, de még így is kihívást jelentett felülbírálnom egy döntést, mert nem volt módom visszakeresni az eredeti döntés körülményeit.

# Hogy kerüljük el mindezt?

    WIP legyen vmi log a döntéseinkről, lehetőleg a látható és láthatatlanokról is, ha llm-ekkel dolgozunk. A fontosabb dolgokról jó, ha van explicit dokumentáció, a kevésbé fontosaknál viszont nem reális, hogy ezt megtegyük, pláne nem a munkatempó lelassulása nélkül. Itt jön képbe az Entire.

Ahhoz, hogy ne essünk a korábbi döntésünk által ásott virtuális gödörbe, tudnunk kell a kontextust, amiben az megszületett. Így ha később ezek a feltételek megváltoznak, magabiztosan bírálhatunk felül egy döntést.

A nagyobb volumenű, például architekturális kérdéseknél sokszor készítünk valamilyen dokumentumot, viszont a láthatatlan döntéseknél ez definíció szerint nem lehetséges, hiszen azt sem tudjuk, hogy ezek megtörténtek.

Persze megkérhetnénk az LLM-et, hogy minden egyes döntést dokumentáljon automatikusan, pl. egy Markdown-fájlban, viszont ez lassú, rengeteg tokent igényel, szubjektív, hogy mi számít döntésnek, és jóérzésű ember nem fogja visszaolvasni ezeket a végeláthatatlan logokat.

Ide valami olyan eszköz kell, ami összekapcsolja a láthatatlan döntést azzal az LLM-beszélgetéssel, amiben az megszületett.

De hogy köthetjük össze a kódot a kontextussal?

## Az Entire

Az általam erre használt eszköz az [Entire](https://github.com/entireio/cli). Valószínűleg számos hasonló megoldás létezik, de mivel ez minden igényemet kielégítette, illetve a setupolása, használata is rendkívül egyszerű, nem is keresgéltem tovább.
Az Entire egy open source CLI tool, ami curl-ön vagy homebrewen keresztül egy paranccsal telepíthető, és a legtöbb népszerű harnesst támogatja (pl. Claude, Codex, Pi, OpenCode).

A működése röviden:

- A harness, pl. Claude Code vagy Codex rögzíti egy lokális JSONL-fájlba a beszélgetést.
- Az Entire a harness hookjai alapján követi a beszélgetést, és összeköti a fájlok változásaival.
- Amikor commitolunk, az Entire egy git hook (nem összekeverendő az előbb említett hookokkal) segítségével a commit message végére írja a releváns conversation ID-t.

A folyamat előnye, hogy teljesen automatikus, illetve a folyamatnak nincs extra tokenigénye. Hátránya, hogy némi többletidővel jár maga a rögzítés. Egy user mérései alapján ez nagyjából [1 másodperc](https://entire.com/gh/entireio/cli/session/494613eb-2fb9-404c-b7b6-587999007d63)et jelent üzenetváltásonként.

Ha pedig vissza akarunk keresni egy commithoz tartozó beszélgetést, csak megfogjuk az ID-ját a git commit message-ből (vagy akár a commit hash-jét), és meghívjuk vele a `entire checkpoint explain {id}` parancsot.

## Összefoglalva

- A gyors iterációval járó agentic fejlesztés közben sokkal több döntés születik, mint amit általában tudatosítunk magunkban – ezek az ún. _láthatatlan döntések_.
- A láthatatlan döntések nem aktív szellemi munka eredményei, illetve definíció szerint dokumentálva se lehetnek.
- Bár az előző pont megállapításai önmagukban nem feltétlen károsak, amint újra előkerül egy korábbi döntés, jellemzően nem csak a végszóra lenne szükség, hanem a körülményekre is, amik a láthatatlan döntéseknél hiányoznak, ezért elkezdenek problémák felmerülni.
- Historikus kontextus nélkül nem lehet meghatározni egy döntésről, hogy helyes volt-e, sőt, azt is nagyon nehéz, hogy még mindig ez-e a jó döntés.
- A döntések újraértékelésekor felmerülő problémát a legkönnyebb az LLM-beszélgetés a kódhoz való rendelésével elkerülni, erről azonban előre kell gondoskodnunk.

## Források
- [[1]] Anthropic: Redesigning source control at Anthropic.
- [[2]] Egy európai rulettkeréken. Lásd a rulett esélytáblázatát.
- <a id="megjegyzes-3"></a>[[3]] Feltéve persze, ha nem történt csalás, amit tudott előre emberünk. Ha mégis történt, akkor gazdasági szempontból kiváló döntés volt, etikailag persze legalábbis kérdéses.
- <a id="megjegyzes-4"></a>[[4]] Persze tudok előnyöket a szerveroldali rendereléshez, pl. egységes végeredmény, kliensoldali frissítés nélküli módosítások, de azt nem tudtam, eredetileg mi volt az ok.

[1]: https://www.anthropic.com/research/redesigning-source-control "Redesigning source control at Anthropic"
[2]: https://en.wikipedia.org/wiki/Roulette#Bet_odds_table "Roulette: Bet odds table"
[3]: #megjegyzes-3
[4]: #megjegyzes-4
