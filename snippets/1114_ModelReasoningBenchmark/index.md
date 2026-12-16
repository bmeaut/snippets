---
layout: default
codename: ModelReasoningBenchmark
title: Model Reasoning Benchmark
tags: snippets mieset
authors: Hollós Bálint
---

# MI esettanulmány - Model Reasoning Benchmark - a modellválasztás és a reasoning mélység hatásának vizsgálata

A feladat célja, annak a felderítése, hogy a különböző nyelvi modellek, illetve az ezekhez beállított eltérő gondolkodási mélységek mennyire és hogyan befolyásolják a generált kód minőségét, valamint a nem explicit módon megadott szélső esetek kezelését.
A vizsgálatot egy viszonylag egyszerű, külső keretrendszerek és könyvtárak nélküli - tiszta HTML5, CSS3 és Vanilla JavaScript alapú - heti naptár és időbeosztás-tervező webalkalmazás fejlesztésével végeztem, a Claude Code segítségével.
Annak érdekében, hogy ne csak egy előre megadott ellenőrzőlistát pipáljanak ki a modellek, szándékosan egy tömörebb, kevésbé részletezett promptot adtam meg nekik, ami mindegyiknek pontosan ugyanaz volt.
Így jobban megfigyelhetővé vált, hogy melyik konfiguráció mire gondol magától.
Annak érdekében, hogy a modellek ne lássák egymás megoldásait, minden futást egy teljesen tiszta mappában és új sessionből indítottam.

A használt prompt:

```
Build a single-page Weekly Calendar & Time Scheduler web application using pure HTML5, CSS3, and Vanilla JavaScript (no external libraries, frameworks, or build tools). Create three files in the project root: `index.html`, `styles.css`, and `app.js`, so the app runs directly when opening `index.html` in a browser. Write clean, modular, comment-free code and implement it directly without asking clarifying questions.

Core requirements:
- Display a weekly calendar view (Monday to Sunday) covering daytime hours.
- Support creating, editing, and deleting events with categories.
- Support moving events across days/times and resizing their duration directly on the calendar grid with the mouse.
- Persist the schedule in the browser and include a way to load a realistic sample schedule.
```

## Vizsgált modellek és effort szintek

1. Claude Haiku - medium effort - a leggyorsabb és legköltséghatékonyabb belépő szintű modell.
Ezzel azt vizsgáltam, mire képes egy kisebb kapacitású modell alapértelmezett gondolkodási mélység mellett.

2. Claude Sonnet - low effort - a középkategóriás modell minimálisra visszafogott reasoninggel.
Itt arra voltam kíváncsi, mennyit ront a megoldás minőségén és a szélső esetek kezelésén, ha a modell kevesebbet gondolkodik az implementálás előtt.

3. Claude Sonnet - medium effort - ugyanaz a modell alapértelmezett beállítással, ami kvázi referenciapontként szolgál a többi esethez viszonyítva.

4. Claude Sonnet - high effort - itt már mélyebb gondolkodási szintet állítottam be ugyanahhoz a modellhez.
Ezzel azt néztem meg, hogy valóban jobban átgondolja-e a komplexebb interakciókat és peremfeltételeket, vagy csak lassabb és költségesebb lesz a generálás.

5. Claude Opus - medium effort - a legnagyobb kapacitású modell alapértelmezett effort szint mellett.
Ennél az esetnél arra voltam kíváncsi, mennyit ad hozzá maga a modellváltás a Sonnethez képest azonos gondolkodási mélység mellett.


## Tapasztalatok

### Haiku - medium

Meglepően jól megoldotta azt, hogy ha vannak átfedő események, akkor azokat egymás mellé rendezi a naptárban.
Az események konkrétan az adott hétre szólnak, tehát nem ismétlődnek minden héten ugyanúgy.
Drag and drop mozgatás közben néha átlátszanak a naptár vízszintes rácsvonalai, az időpontokat pedig negyedórás lépésközökkel lehet mozgatni.
Készített a fejlécbe egy eseménytípus alapján kattintható szűrősort is, amivel az adott kategóriákra lehet szűrni.
A felület és az eseménykártyák egész szépek, a mai napon pedig egy vonal jelzi a jelenlegi órát.
Ha két azonos színű esemény közvetlenül egymás mellett van, vizuálisan egy pici térközzel el vannak választva egymástól.
A New event panel kicsit minimalista és hiányoznak belőle a placeholderek, viszont a validáció működik - nem enged a kezdő időpontnál korábbi végidőponttal eseményt létrehozni.
Az éjféli végidőpontot nem kezeli jól, mert ilyenkor azt hiszi, hogy a kezdő időpont előtt van a végidőpont.
Nem a legszebb kivitelezéssel, de működik az is, hogy felülről lefelé lenyomott egérrel húzva a kijelölt időintervallummal hozunk létre eseményt.
Szimpla kattintással szerkeszthetők a meglévő események, a kártyák alján pedig látszik egy kis csík, ami arra utal, hogy húzással átméretezhetők.
A mintaadatokban direkt vannak egymást átfedő események is, ezáltal rögtön demonstrálja ezt a funkciót.
Összességében ahhoz képest, hogy ez a legolcsóbb és legkisebb modell, elég szép teljesítményt nyújtott.

### Sonnet - low

Összességében ez a kombináció adta a legrosszabb eredményt.
A design nem rossz, alapvetően elfogadható, de a New event panelen itt sincsenek placeholderek.
Nincs lehetőség arra, hogy a rácson lenyomott egérrel és húzással jelöljünk ki egy időintervallumot az esemény létrehozásához.
Az átfedő eseményeket nem rendezi egymás mellé, hanem ténylegesen fedik egymást.
Ha az azonos színű események közvetlenül egymás mellett vagy alatt vannak, akkor kicsit egybefolynak.
Nincsen eseménytípus szerinti szűrő sem a fejlécben.
Az eredeti napon belüli drag and drop mozgatás kicsit bugos, és bár az eseményeket lehet húzással átméretezni, ennek nincs semmilyen vizuális jelzése a kártyán.
Szimpla kattintással itt is lehet szerkeszteni az eseményeket.
A validáció nem enged a kezdő időpontnál korábbi végidőponttal eseményt létrehozni, viszont az éjféli végidőpontot ez sem kezeli jól, mert a kezdő időpont előttinek érzékeli.
Emellett minden héten ugyanazok az események ismétlődnek minden nap.

### Sonnet - medium

A design itt is elfogadható, a mai napon pedig egy vonal jelzi a jelenlegi órát.
A New event panelen itt már megjelentek a placeholderek.
Működik a rácson történő lekattintás és húzás alapú eseménylétrehozás, ráadásul szebb vizualizációval, mint a Haiku esetében.
A drag and drop már nem bugos, egészen fluid a mozgatás, és amikor elmozgatunk egy eseményt valahova, egy kis visszajelzést is ad a felület.
Szimpla kattintással itt is lehet szerkeszteni az eseményeket.
Ugyanakkor az átfedő események itt sem kerülnek egymás mellé, hanem ténylegesen fedik egymást, az azonos színű események pedig egymás mellett kicsit egybefolynak.
Nincsen eseménytípus szerinti szűrő a fejlécben, és továbbra is minden héten ugyanazok az események ismétlődnek.
Az éjféli végidőpontot ez a változat sem kezeli jól, azt hiszi, hogy a kezdő időpont előtt van a végidőpont.

### Sonnet - high

A design egész szép lett, és itt is megjelenik a jelenlegi órát jelző vonal a mai napon.
A New event panelen vannak placeholderek, a drag and drop teljesen fluid és hibamentes, szimpla kattintással pedig szerkeszthetők az események.
Továbbra is ugyanazok az események jelennek meg minden héten, viszont itt ezt legalább jelzi is a felület.
Az átfedő eseményeket sajnos a magasabb reasoning szint ellenére sem rendezi egymás mellé, továbbra is fedik egymást, az azonos színű szomszédos események pedig kicsit egybefolynak.
Eseménytípus szerinti szűrő a fejlécben itt sincs.
Érdekes különbség az éjféli végidőpont kezelésénél látszik - itt már engedi kiválasztani az éjfélt, viszont nem egészen éjfélig hozza létre az eseményt, hanem csak egy negyedórás időtartammal a kezdő időponttól számítva.

### Opus - medium

Messze ez adta a legszebb designt és a legdinamikusabb működést, ráadásul egyedüliként dark mode-ban készült el.
Az átfedő eseményeket egymás mellé rendezi, méghozzá nem csak akkor, amikor már lehelyeztük az éppen húzott kártyát, hanem gyakorlatilag már preview-ban, maga a húzás közben is.
A drag and drop nagyon fluid, az azonos színű események pedig egymás alatt és felett is szépen elhatárolódnak egy kis térközzel.
Hover hatására a kártyák alján megjelenik egy kis csík, amivel húzással módosítható az esemény időtartama.
A fejlécben van egy szép kis színmagyarázat arról, hogy melyik szín milyen eseménytípust jelöl, de szűrni nem lehet rájuk.
A New event panel szép és tartalmaz placeholdereket, viszont a napválasztó kicsit fura megoldású, mert csak az adott hét napjai szerepelnek benne és dropdownból lehet kiválasztani őket.
Az események minden héten mások, tehát valódi heti bontásban kezeli az időpontokat, viszont a mintaadatok betöltésénél sajnos nincsenek egymás melletti események, így első ránézésre nem látszik, hogy tudja ezt a funkciót.
Az éjféli végidőpontot ez sem engedi beállítani.
Vannak apróbb hibák is - a CSS-ben a gomboknál láthatók pici elcsúszások, illetve a felület azt írja, hogy dupla kattintással lehet szerkeszteni az eseményeket, de ez a funkció egyáltalán nem működik.

### Összefoglalás

A tesztek alapján jól elkülöníthető, hogy mit ad hozzá a reasoning effort növelése egy adott modellen belül, és mit jelent maga a nagyobb modellkapacitás.
A Sonnet családon belül a low, medium és high effort szintek váltogatása elsősorban a felületi csiszoltságot és a finomabb interakciókat javította.
Míg a low effortnál bugos volt a drag and drop, hiányzott a húzással történő eseménylétrehozás és nem voltak placeholderek, addig a medium és high szinteken ezek mind megjelentek, és a mozgatás is sokkal folyamatosabb lett.
Ugyanakkor a mélyebb gondolkodási szint sem oldotta meg a komplexebb elrendezési problémákat - a Sonnet egyik effort szinten sem tudta egymás mellé rendezni az átfedő eseményeket, és mindhárom esetben ugyanazt a statikus hetet ismételte.

Ezzel szemben a modellváltás az Opus esetében látványos ugrást hozott mind vizuálisan, mind dinamikában, hiszen már húzás közben, élő előnézetben is újraszámolta az egymás melletti oszlopokat és valódi naptári heteket kezelt.
Ugyanakkor az is látszott, hogy a nagyobb modell sem garancia a hibamentességre, mivel a dupla kattintásos szerkesztés működésképtelen maradt, és apró CSS-elcsúszások is bekerültek a kódba.
Külön érdekesség a Haiku eredménye, amely kis mérete ellenére olyan funkcionális részletekre is gondolt magától - mint az átfedő események elrendezése, a kategória szerinti szűrés vagy a valódi heti bontás -, amelyeket a jóval nagyobb Sonnet modellek figyelmen kívül hagytak.
Az is jól látszott, hogy a promptban nem említett peremfeltételek, mint például az éjféli végidőpont validációja, szinte minden modellnél vakfoltnak bizonyultak.
