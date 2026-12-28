---
layout: default
codename: AIRobonAUTCompetitor
title: RobonAUT versenyautó hardveres és szoftveres feladatainak megoldása AI által
tags: snippets mieset
authors: Kiss Ágoston
---

# RobonAUT versenyautó hardveres és szoftveres feladatainak megoldása AI által

## A feladat leírása

Arra voltam kíváncsi, meddig jut el az MI, ha ugyanazt a kiindulási csomagot kapja meg, mint a BME AUT RobonAUT versenyzői. Az első részben az aktuális szabályok alapján kértem tőle egy hardver és rendszertervet, amelyre rákerül a Nucleo fejlesztőkártya, és amely összeköti az autó érzékelőit, a kormányzás szervóját és a motorvezérlőt. A feladat része volt az is, hogy mit érdemes még beszerezni, és az egyes részegységek hol férnének el az autón. Szerkeszthető Altium-projektet szerettem volna, hogy magát a kapcsolást és a huzalozást is át tudjam nézni.

A második részben egy már kész, működő autó hardverére kértem, hogy írjon teljesen önálló programot, amely a gyorsasági pályát teljesíti minél rövidebb köridővel.

A hardveres részt a **ChatGPT Astra** modelljével oldottam meg. A Workben ugyanazokat a kiindulási anyagokat adtam át, amit a versenyzők is megkapnak: a 2027-es szabályzatot, a hardveres, szoftveres, szabályozástechnikai és gépi látási segédanyagokat, az Altium-ismertetőt, valamint a tanszéki vonalszenzor és motorvezérlő kapcsolási rajzát adtam át. A legfontosabb bemenet az Altium-mintaprojekt volt. Abban már szerepelt a kamera és a vonalszenzor bekötése, így az MI-nek egy meglévő tervbe kellett beillesztenie a saját megoldásait.

## Tanulságok

- A „legyen rajta a NYÁK-on” többféle tervet eredményezhet. Az ADC első megoldásában a hordozón egy tüskesor volt, a tényleges átalakító külön modulra került volna. Csak az ezt tisztázó prompt után jelent meg az IC saját forrasztási felülete a panelen.
- A kapcsolási rajzot nagyrészt net label-ekkel oldaotta meg és nem tényleges, vizuálisan is egyértelmű összeköttetésekkel. A tápegység mellé rajzolt kondenzátor és a hozzá ténylegesen odahúzott vezeték többet mondott számomra, mint két távoli, egyformán elnevezett hálózat.
- Az MI szereti "megúszni" a munkát, a legtöbb szükséges hardverelemhez (pl. tápegységekek, szenzorok) csak csatlakozókat tervezett a nyákra, külön meg kellett kérni mindenre, hogy rakja rá magára a lemezre.

## A tervezés menete és a fontosabb promptok

### Mit választ az MI, ha versenyzőként kell döntenie?

Prompt:

```prompt
Tervezz egy NYÁK-ot, amin a Nucleo, csatlakozók és egyéb szerinted fontos perifériák helyezkednek el. Tervezd meg emellett, mit vennél még pluszban az autóhoz, illetve mit hogy helyeznél el az autón.
[...]
```

A prompt végén külön kikötöttem, hogy az MI Altium Designerben dolgozzon, és az előre bekötött kamerához és vonalszenzorhoz ne nyúljon. A többi periféria megválasztását szándékosan nyitva hagytam. Azt szerettem volna látni, milyen autót állítana össze ezekből egy versenyző.

Az MI körülbelül 25 percig dolgozott a tervek elkészítésén.

Az első terv egy 130 × 128 mm-es, kétrétegű hordozópanel volt. Az MI első és hátsó vonalszenzort javasolt. A két sor méréséből a jármű vonalhoz viszonyított szögére is lehet következtetni, tolatáskor pedig a hátsó sor kerül előre a haladási irány szerint. A kamerát az autó elejére, a motorvezérlőt a motor közelébe, az IMU-t merev rögzítéssel a tömegközéppont közelébe tervezte. Két Sharp távolságérzékelőt is választott. Már ebben a fázisban elkészült a panel mellett a darabjegyzék, a bekötési táblázat, a beszerzési javaslat és egy mechanikai sablon.

### A projekt neve

Az MI magától az Atlas27 projektnevet válaszotta, érdekelt, hogy miért.

Prompt:

```prompt
Honnan jött az Atlas27 elnevezés?
```

```prompt
De miért pont Atlas?”
```

MI:

```MI
Az Atlas27 nevet én találtam ki a projekt munkanevének.
- Atlas – a központi vezérlőpanel az autó összes elektronikai alrendszerét összefogja.
- 27 – a 2027-es RobonAUT versenyre utal.
Az elnevezésnek nincs köze a tanszéki segédanyagokhoz vagy a verseny szabályzatához.
[...]
A görög mitológiából ismert Atlaszra asszociáltam, aki a vállán tartja az égboltot. Ehhez hasonlóan a központi NYÁK hordozza és összefogja az autó elektronikáját.
De nem volt mögötte mélyebb megfontolás, egyszerűen jól hangzó projektnevet kerestem.
```

### A GND összekötések anomáliája

Annak ellenére, hogy mostmár rézkiöntést is használt a GND pontok összekötésére, még mindig maradtak vezetékeke is közöttük.

Például:

![GND összeköttetések](Kepek/pcb_GND_polygon_plus_route.png)
Prompt:

```prompt
Miért kötötted össze vezetékkel is a GND pontokat, ha van polygon is?
```

Ez a kérdés már a fizikai NYÁK-tervre vonatkozott. A GND-poligon a kitöltés után összekötheti az azonos hálózathoz tartozó forrasztási felületeket. Egy külön megrajzolt földvezetéknek ott van szerepe, ahol meghatározott áramutat akarunk kialakítani, vagy ahol a kitöltés önmagában nem éri el a pontot. A panel átnézésekor ezért a ténylegesen kitöltött rezet és a bekötetlen pontokat is látni kell. Az R2 mentett Altium DRC-jegyzőkönyve nulla szabálysértést mutatott. Ebből az egyes földvezetékek eltávolítása vagy a visszáramút minősége önmagában nem állapítható meg.

### A fedélzeti tápok egyetlen 3S akkumulátorról (R3 verzió)

Észrevettem, hogy ugyan a szükséges tápfeszültségeket jelölte a tervben, tápegységek sehol nem szerepeltek, csak csatlakozók, ahová külső tápokat lehetne kötni.

![Schematic v1](Kepek/atlas_sch_v1.png)

Prompt:

```prompt
Minden szükséges tápfeszültséget a NYÁKon szeretnék előállítani. Egy 3 cellás LiPo akkumulátor adja a motoron kívül mindennek a tápot. A szervónak a lehető legnagyobb feszültséget szeretném, hogy a leggyorsabb legyen.
```

A következő verzióban a 3S segédakkumulátor a J12 pontra csatlakozik, a hajtómotornak külön akkumulátora van. A tápellátás emiatt a panel elhelyezését is érintette. Helyet kellett adni a konvertereknek, a pufferkondenzátoroknak és a szervó nagyobb áramú csatlakozásának.

![Schematic v2](Kepek/atlas_sch_v2.png)

| Fogyasztó | Az R3-ban választott megoldás |
| --- | --- |
| Kormányszervó | Külön PTN78020WAH konverter a panelen, 7,72 V névleges beállítással. |
| Nucleo és a róla táplált perifériák | Második PTN78020WAH a Nucleo VIN bemenetére, 7,41 V névleges kimenettel. A Nucleo saját szabályozói állítják elő a kártya további tápfeszültségeit. |
| Enkóder és a két Sharp érzékelő | Külön 5 V-os ág egy TSR 1-2450 konverterről. |

A „lehető legnagyobb” szervófeszültséget az MI két szerelési változatra fordította le. Az alapváltozatban az R20 értéke 6,65 kΩ. Az R3 leírása 6,04 kΩ mellett körülbelül 7,98 V-ot is számol. A gyors irányváltáskor fellépő feszültségcsúcsot a szervó csatlakozóján kellene megmérni, mielőtt a magasabb beállítást választjuk. A beszélgetésben számított értékek és mérési javaslat szerepeltek, tényleges szervósebesség-mérés nem történt.

### A kapcsolási rajz olvashatósága (R4)

A következő verzióban a kapcsolási rajz olvashatóságán próbáltam javítani. Az Mi előszeretettel csak net label-ekkel köti össze a pontokat, és nem rendes vezetékkel. Emellett mindent ugyanarra a lapra zsúfol.

Prompt:

```prompt
Ne minden ugyanazon a schematicon legyen. Szedd szét funkciók szerint, legyen egyértelmű, hogy mi mihez tartozik.”  
Ahol lehet, ne net label-ekkel kösd össze a net-eket, hanem rendesen, vezetékkel. Pl. a decoupling kondenzátorokat, vagy a fel-lehúzó ellenállásokat.
```

Az első változatban a Nucleo rajzlapjának jobb oldalára kerültek az új áramkörök. Egy hálózat nevére rá lehetett keresni, de egy tápegység bekötésének ellenőrzéséhez több, egymástól távol elhelyezett alkatrészt kellett összepárosítani. Külön kifogásoltam a tápegységek általános sárga dobozait is. A lábak szerepének a rajzon kellett látszania.

Az R4 verzióban a főlapról már a feladat szerint lehetett továbblépni. A `Power.SchDoc` az akkumulátort és a három konvertert, a `Controls.SchDoc` a szervót és a kezelőszerveket, a `Drive.SchDoc` a hajtást és az enkódert, a `Measurement.SchDoc` az érzékelőket és a mérést fogta össze. A helyi passzív alkatrészek vezetékes bekötést kaptak. Így például a konverter mellett lehet végigkövetni, melyik ellenállás állítja be a kimeneti feszültséget. A funkcionális lapbontás a későbbi ADC-cserét is könnyebben áttekinthetővé tette.

![Schematic v3](Kepek/atlas_sch_v3.png)

### Az IMU fizikai csatlakozása (R5)

Bár az átadott dokumentumokban szerepelt, hogy biztosítunk a versenyzőknek egy olyan IMU szenzort, ami a nucleora rádugható, nem kell külön hely számára a nyákon, ezt figyelmen kívül hagyta.

Prompt:

```prompt
[...]
Az IMU nem a nucleo Arduino csatlakozójára rádugható verzió? akkor miért kell bármi is a nyákra hozzá?”
```

A rajz formai problémájának itt fizikai következménye is volt. A terv külön J9 csatlakozót adott az IMU-nak. Az X-NUCLEO-IKS02A1 érzékelőkártya viszont közvetlenül a Nucleo Arduino csatlakozósoraira illeszthető, ahonnan tápot és I²C-jeleket is kap. Az R5-ben a külön IMU-csatlakozó kikerült. A mechanikai terv számára az maradt lényeges, hogy a Nucleo fölött elférjen az egymásra dugott két kártya.

A szimbólumok megjelenésén is változtatott az MI. A következő visszajelzésem mutatta meg, hogy a többi, hasonlóan rajzolt elem közül valójában az ADC-t értettem félre. Az R5-ben a J8 továbbra is egy külön megvásárolandó ADC-modul csatlakozója volt.

Ezután már csak kisebb formai módosítások következtek.

A végleges Hardverterv a [mellékelt PDF-ben](Atlas27_R6.PDF) megtekinthető.

Egy egyszerű autóba építési rajzot is készített:

![Autó beépítési terv](Kepek/auto_rendszerterv.png)

KÉrtem tőle egy 3D modellt is az autóról a hardverelemek elhelyezésével:

![Autó 3D terv](Kepek/auto_elrendezes_3D.png)

---
---

## Meglévő autóhoz, gyorsasági futamot teljesítő programkód írása

A szoftveres részt a **Claude Opus** modelljével oldottam meg, nem szerettem volna, hogy összekeveredjen, és a korábban általa tervezett hardverhez kezdje igazítan ia szoftvert. Adott volt egy RobonAUT-os modellautó, amely masfajta, régebbi hardverrel rendelkezett: egy főpanel (STM32F446RE), egy 32 szenzoros infravörös vonalszenzor a saját feldolgozó paneljével (STM32F030), egy motorvezérlő és egy enkóder. Olyan firmware-t szerettem volna rá, amellyel az autó egy padlóra ragasztott fekete csíkot követ, majd a tesztpályán önállóan, minél gyorsabban körbemegy.

A pálya teljesítésének a minimum szintideje 50 sec, viszont maximális pontot csak az kap, aki 30 sec alá tudja vinni a köridőt. Az elején nem tudva, mire számítsak, az 50 másodperc teljesítését tűztem ki célul, azonban hamar kiderült, hogy felülmúlja az MI a várakozásaimat, így a végére a lehető leggyorsabb köridő elérése lett a motivációm.

A végeredmény az lett, hogy **az összes idei induló RobonAUT csapatnál jobb köridőt teljesített** az autó.

A nehézséget az adta, hogy itt nem elég, ha a kód lefordul. A működés függ a panelek bekötésétől, a szenzorok jelszintjeitől, a kormányszervó késésétől és a gumik tapadásától is, ezeket pedig az MI nem látja. Ezért a munka második felében naplózást is kértem: az autó egy Raspberry Pi-n keresztül minden futásról részletes adatsort ment, és az MI ez alapján hangolta tovább a szabályozást.

Az MI hozzáfért a helyi projektmappához, le tudta fordítani a projekteket a gépemen lévő STM32CubeIDE-vel, és szkripteket futtatott a naplók elemzéséhez. A programot én töltöttem fel az autóra, és én próbáltam ki a pályán.

Az elkészült rendszer részei:

| Rész | Feladata |
| --- | --- |
| Vonalszenzor firmware | A 32 szenzor beolvasása, a küszöbök kalibrálása, a vonal helyének kiszámítása |
| Főpanel firmware | Kormányzás, sebességszabályozás, a pálya jelzéseinek felismerése, tanulás, biztonsági leállás |
| Naplózó a Raspberry Pi-n | Másodpercenként 200 minta mentése futásonként külön CSV fájlba |
| Élő pályanézet | Böngészőben mutatja, hol tart az autó a pályán, és milyen állapotban van |

A végső eredmények három, egymás utáni firmware-változat naplójából:

| Változat | Legnagyobb sebesség (egyenesben) | Legjobb köridő |
| --- | ---: | ---: |
| Giroszkóp nélküli szabályozás | 3,2 m/s | 29,2 s |
| Giroszkóp a kormányzásban, felső sebességkorlát nélkül | 5,8 m/s | 24,4 s |
| Kanyaronként tanult kormánytérkép | 6,1 m/s | 22,1 s |

Az utolsó változat a harmadik körben elvesztette a vonalat. Az okot megtaláltuk és kijavítottuk, de a javított változat az autón még nem futott. Erről a munkafolyamat végén írok.

## Tanulságok

- Az MI a kapcsolási rajzok PDF-jeiből is tud dolgozni. Nemcsak a lábkiosztást olvasta ki belőlük, hanem tervezési hibákat is talált: felcserélt hálózatneveket és egy be nem kötött lábat.
- A fordulópontot a naplózás jelentette. Amíg csak szavakkal írtam le, mit látok, az MI becsülni tudott. A naplóból viszont kimérte a kormány késését, az alulkormányzottságot és a fékezés hatását, és ezekből számolt.
- A saját megfigyeléseim ettől még kellettek. A „hullámzik az egyenesben” vagy a „túlságosan lefékez” megmutatta, mit keressen az adatokban.
- Egy korábbi naplón végzett ellenőrzés csak azt mutatja meg, ami abban a naplóban előfordult. Amikor az autó a javítások miatt másképp ment, új helyzetek jöttek elő.
- A „lefordul” nem jelenti azt, hogy helyesen működik. Az MI minden változatnál jelezte, hogy az autón még nem tudta kipróbálni. Ezt érdemes komolyan venni, és minden lépés után tesztelni.
- A hardverhibát az MI kódból nem tudja kijavítani, de a keresést le tudja szűkíteni.
- Az MI saját szimulációt is futtatva néhány másodperces hibával meg tudta becsülni, mire lesz képes az adott verziójú firmware.
- Új megoldás új hibalehetőséget is hoz. A legutolsó, legösszetettebb funkció a kanyarokban sokat javított a vonalkövetésen, de egy rosszul megválasztott tűrése miatt állt meg végül az autó.
- Az MI legtöbbször felismeri, hogy mely paraméterek információi hiányoznak, vagy nem mérhetőek szoftveresen. Ezért nagyon sok, a felhasználó által beállítható paramétert készített elő. Pl. melyik irány az előre/hátra, jobbra/balra.

## A munkafolyamat tanulságos részletei

A munka elején még azt is el kellett érni, hogy egyáltalán működjön értelmezhetően a vonalérzékelés, valamint a főpanelen se fusson azonnal Hard Fault-ba a kód. Ezek után nagyrészt az ismétlődött, hogy mentem köröket az autóval, figyeltem a viselkedését, valamint mentettem a telemetriai adatokat. Ezután leírtam a tapasztaataimat, ötleteimet az MI-nek, illetve átadtam a naplófájlt, majd ezek alapján próbált javítani a firmware-en.

### Kezdő prompt

A mappában ott voltak az összes panel kapcsolási rajzai PDF-ben. Kiindulási kódot nem adtam meg.

```prompt
Van egy RobonAUT-os autóm, szeretnék vele vonalat követni. A megadott Firmware mappában megtalálod az autón lévő fő elektronika, a használandó vonalszenzor, az azt feldolgozó elektronika, a motorvezérlő és az enkóder modul terveit is. Írj egy C vagy C++ projektet a fő mikrokontrollerre (STM32F446RE), illetve a vonalszenzort feldolgozó kontrollerre (STM32F030C8T6). A cél, hogy az autónak lehessen beállítani a sebességét, amivel megy, (lehessen megállítani is) és a kormányszervót úgy vezérelje, hogy egy padlóra ragasztott fekete szigszalag csíkot követni tudjon, az mindig az autó alatt legyen. A vonalszenzor megfelelő helyre fel van szerelve az autó aljára, ha egy szenzor alatt nincs vonal, max 500-600mV feszültséget mér, ha van vonal, akkor bőven 1V felettit. Ezek a küszöbértékek is legyenek állíthatóak. A Raspberry PI-vel, az SLTB004A rádiós modullal és a LEDszalagot vezérlő secondary MCU-val most nem kell törődnöd, azok minta nem léteznének. Ha valami nem egyértelmű, hogy melyik mikrokontroller lábon kell implementálni, kérdezz. Az elkészült projektet az STM32 CubeIDE programban szeretném használni, fordítani, debuggolni stb.
```

Nagyjából 25 perc alatt elkészült a két projekt, és mindkettő hiba nélkül lefordult. Az MI a rajzokban talált eltéréseket is felsorolta (bár nem kértem, de végülis hasznos visszajelzések):

MI:

```MI
[...]
- Szervó: a főpanel 74HC244 bufferén fel vannak cserélve a hálózatnevek. A kormányszervó P6 csatlakozójára a PC8 (TIM8_CH3) jut, nem a „SteerServoPWM” nevű PB6. A kód ezért mindkét kimenetre a kormányjelet adja.
[...]
```

Ha csak a hálózatnevek alapján írtam volna meg a kódot, valószínűleg sokáig kerestem volna, miért nem mozdul a kormány.

### Biztonság: csak húzott triggerrel mehet

Mielőtt az autó elindult volna, szerettem volna egy biztos megállítási módot. Ehhez átadtam egy korábbi projektem távirányítót kezelő fájljait.

Prompt:

```prompt
Úgy szeretném, hogy a főkártyán a P5 csatlakozón bekötött rádiós távirányító vevője adjon engedélyező vagy tiltó jelet az autó mozgásához. Csatoltam az ezt kezelő fájlokat, abból kiindulhatsz. A cél az lenne, hogy amíg a triggert húzom a távirányítón, csak addig mozogjon az autó, ha nem húzom, ne hajtsa a motort
```

Az MI nem másolta át a régi kódot, hanem átnézte, és másképp oldotta meg az impulzusok mérését, hogy a két csatorna ne zavarja egymást. Magától hozzátette azt is, hogy jelvesztéskor álljon meg az autó, és hogy hiba után el kelljen engedni, majd újra meghúzni a triggert.

### HardFault: szoftverhibának látszó hardverhiba

Az első feltöltés után a program azonnal lefagyott.

Prompt:

```prompt
A "memcpy((void *)&g_param, &p, sizeof(p));" sornál HardFault-ba jut
```

MI:

```MI
A HardFault-ot nem a `memcpy` okozza, hanem a hardver és az órajel együtt. A javítás lefordul, de az autón még nem próbáltam ki.
[...]
- A főpanel kapcsolási rajzán az STM32F446RE 30. lába (VCAP_1) nincs bekötve. Ide kellene egy 4,7 µF-os kondenzátor GND felé, mert ez a belső magfeszültség-szabályzó kimenete.
- A kódom 180 MHz-re kapcsolta az órajelet, overdrive módban. Ez a legnagyobb terhelés a szabályzón, és kondenzátor nélkül a mag összeomlik.
[...]
```

64 MHz-en a program már tovább jutott, de egy másik helyen megint elakadt. Az MI ekkor beépített egy hibarögzítőt, és azt javasolta, hogy próbáljuk ki a legkisebb terhelést jelentő 16 MHz-et. Ezzel megszűntek a hibák, és a firmware azóta is ezen az órajelen fut. Ez egyben azt is jól mutatja, hogy a rajz átnézése önmagában kevés volt: a rajzról hiányzó kondenzátort az MI csak a hiba után vette észre, amikor már célzottan kereste az okot.

### A vonalszenzor: küszöb és megvilágítás

A fix küszöbértékek helyett azt kértem, hogy az autó bekapcsoláskor mérje meg a padlót.

Prompt:

```prompt
mostmár fut a kód, nincs hardfault. Bekapcsoláskor szeretném, ha magától megmérné a vonal küszöbértékét, ehhez induláskor a legsötétebb rész fölé helyezem az autót, ami még nem minősül vonalnak. A vonalszenzor feldolgozó kódját egészítsd ki azzal, hogy induláskor pár másodpercig vegyen mintát, és abból számolja ki a küszöbértéket.
```

A kalibráció szenzoronként külön küszöböt számol. A vonalat ennek ellenére nehezen lehetett megkülönböztetni, ezért rákérdeztem, hogyan világítanak az infra LED-ek. Kiderült, hogy alapból mind a 32 egyszerre, és az egymásba átvilágítás miatt nem különbözött eléggé a fekete csík a környezettől. Van felváltva világító mód is, ahol minden negyedik világít csak egyszerre, de ez is túl közelinek bizonyult.

Prompt:

```prompt
Ne is legyen olyan mód, hogy egyszerre világítanak, így a vonalról is túl sok fény verődik vissza, nem lehet értelmesen megkülönböztetni. Még szerintem a minden negyedik világítása is túl közel van egymáshoz.
```

Az új változatban egyszerre csak minden nyolcadik LED világít, és mindig csak a megvilágított LED-ek alatti szenzorokat olvassa ki a program. A mérések száma így másodpercenként 1000-ről kb. 650-re csökkent, de ez a vonalkövetéshez bőven elég. A vonalérzékelés megfelelőnek bizonyult. Itt a megoldás ötlete tőlem jött, az MI a következményeit számolta végig.

Egy apróság maradt: a trigger meghúzására az autó tolatva indult el, mert a motor fordított polaritással van bekötve. Ezt egyetlen paraméter átírása megoldotta, és az autó követte a vonalat.

### A pálya jelzései és az önállóan tanult sebesség

Ezután az éles pályán való teszt következett. Az autó, bár lassan (~60 sec), de körbement vonalvesztés nélkül. Miután megfelelően követte a vonalat, rátértem a köridő csökkentésére. Átadtam a tesztpálya rajzát, ismertettem, hogy tripla vonalak jelölik a gyors és lassú szakaszok kezdetét, és kértem, hogy ezen a pályán érje el a legjobb köridőt.

Prompt:

```prompt
A mellékelt pályán szeretném, ha körbemenne a robot. A rajzon piros jelzi a leragasztott csíkot. egy négyzetrács 30 cm oldalhosszú a valóságban. A körüljárási irány az óramutató járásával ellentétes. A tripla csíkoknál a szaggatott a gyors, egyenes szakasz, a folytonos hosszú verzió pedig a kanyar közeledtét jelzi. Szeretnék egy olyan programot, ami ezek alapján automatikusan állítja a sebességet, és minél gyorsabban körbemegy kicsúszás nélkül
```

Az MI a rajzról leolvasta a kanyarok sugarát, az egyenesek és a jelzések hosszát, és ezek alapján négy állapotra bontotta a kört: rajt, gyorsítás, fékezés, kanyar. A „minél gyorsabban, kicsúszás nélkül” kérésre pedig egy frappáns, tanuló algoritmust épített be:

MI:

```MI
[...]
- Kanyarok: minden kanyar után megnézi, mennyire ment ki a vonal a sín közepéről, és állt-e a szervó végállásban.
  - Nyugodt kanyar után a következő kanyart 0,05 m/s-mal gyorsabban veszi.
  - Ha a vonal 50 mm-nél messzebb került, vagy a kormány végállásban volt, 0,1 m/s-mal lassít.
  - Ha a kanyarban elvész a vonal, az autó megáll, és a kanyarsebesség 0,2 m/s-mal csökken.
[...]
```

Így nem nekem kellett körről körre emelni a sebességet. Az 50 mm-es határ viszont csak becslés volt, és később gondot is okozott.

### Vezeték nélküli kapcsolat

A pályán kényelmetlen lett volna kábellel programozni és adatot gyűjteni. Az autón lévő Raspberry Pi-ből ezért saját Wi-Fi hálózatot kértem, hogy router nélkül, bárhol lehessen csatlakozni hozzá. Az MI első megoldása többet tudott a kelleténél, feltöltő szkripteket is írt, pedig az a rész nálam már működött. Ezt egy mondattal vissza kellett fognom:

Prompt:

```prompt
csak arra van szükségem, hogy a raspberry hotspot legyen, és tudjak rá csatlakozni, az openocd része az kész van
```

Azt is elfelejtettem megírni, hogy a Pi-n Ubuntu fut, ezért a szkriptet át kellett írni. Ha az ilyen részleteket az elején megadjuk, egy-két kört megspórolhatunk.

### Naplózás: innentől adatok alapján

A szabályozó hangolásához nem akartam vaktában próbálgatni a paramétereket, ezért az MI-től kértem tanácsot.

Prompt:

```prompt
A vonalkövető szabályozót hogyan tudnám hatékonyan hangolni a segítségeddel? Valami logolás lehetne a raspberry PI-n keresztül, amit ha átadok neked, az alapján tudod
```

A főpanel azóta másodpercenként 200-szor elküldi a vonal helyét, a kormány állását, a mért és a kívánt sebességet, a megtett utat, a felismert jelzéseket és a hibakódokat. A Raspberry Pi-n futó `robolog.py` futásonként külön CSV fájlba menti ezeket. A futás elején az összes paramétert is elmenti egy szöveges fájlba, így utólag is látszik, milyen beállításokkal készült a mérés. Ez később többször hasznos volt: az MI egyszer ebből vette észre, hogy a naplót még a régi firmware készítette.

Az első napló után ezt írtam:

```prompt
egy körnek a logját bemásoltam a Firmware/logs mappába, nézd meg. Szerintem még mindig kicsit túlságosan lelassít kanyar előtt, illetve eléggé hullámzik az egyenesben
```

MI:

```MI
[...]
1. A kanyar előtti túlzott lassítást a tanulás okozta.
- A hurokban 0,9 m/s-mal az autó egyenletesen kanyarodott: a vonal kb. 66 mm-re volt a sín közepétől (az adott szakaszon ±6 mm szórással), a szervó kb. 260 µs-ot tért ki, végállásban nem volt.
- Ez a P-szabályozó természetes eltérése ekkora kanyarban (`kp = 4` mellett 260 µs / 4 ≈ 65 mm), nem csúszás.
- A tanulás viszont minden 50 mm feletti eltérést rossz kanyarnak vett, ezért körről körre csökkentette a kanyarsebességet: 1,2 → 1,1 → 0,9 m/s.
[...]
```

Vagyis a tanulás pont az ellenkezőjét csinálta annak, amit szerettem volna. Ezt a pályán csak annyinak láttam, hogy az autó túlságosan lelassít.

Az első naplókból a minták nagy része hiányzott, a másodikból például 94%. Az okot az MI többször máshol kereste, mire kiderült, hogy egy korábbról a Pi-n maradt program ugyanazt a soros portot olvasta. Miután ezt leállítottam, minden minta megérkezett. Később egy másik alkalommal úgy tűnt, hogy a naplók egyáltalán nem mentődnek el. Ekkor megengedtem az MI-nek, hogy SSH-n belépjen a Pi-re, és a rendszernaplóból pár perc alatt megtalálta az okot: `sudo`-val indítottam a naplózót, ezért a fájlok a `/root` mappába kerültek.

### Élő pályanézet

Szerettem volna menet közben is látni, mit gondol magáról az autó.

Prompt:

```prompt
Szeretném grafikusan is követni a gépemen, hol jár az autó, vagyis hol hiszi magát. A korábban mellékelt pályarajzra hogyan lehetne rárajzolni az aktuális pozíciót, állapotot?
```

A naplózó ezután egy kis weboldalt is kiszolgál a Pi-ről, így a laptopra semmit nem kellett telepíteni. Az autó a megtett útból számolja, hol tart, és minden felismert jelzésnél a rajz szerinti helyére igazítja magát. A nyom színe a sebességet mutatja.

![Az élő pályanézet](Kepek/telemetria_html.png)

Az oldal eleinte akadozott és fél pályával le volt maradva. Az MI erre kiíratta a fejlécbe, másodpercenként hány minta érkezik az autótól, és hány frissítés jut el a böngészőig. Az első javítások után ebből már látszott, hogy nem a megjelenítés a hibás, hanem az adat nem érkezik meg az autótól. A hiba oka ugyanaz volt, mint a logolásnál, bent maradt egy futó program, ami szintén használta az UART csatornát.

### Giroszkóp a kormányzásban

A következő ötletnél először csak véleményt kértem.

Prompt:

```prompt
ha csatlakoztatnék egy 6 tengelyes IMU-t az autóhoz, mennyit segítene a vonalkövetésben?
```

MI:

```MI
Egy 6 tengelyes IMU (gyroszkóp és gyorsulásmérő) érdemben segítene, de nem a vonal megtalálásában: az továbbra is a szenzorsor dolga. A legtöbbet a gyroszkóp hozza, a gyorsulásmérő kevesebbet. Becslésem szerint a kormányzás simábbá válik, és a kanyarsebesség nagyjából 10–30%-kal nőhet. A pontos nyereség csak méréssel derül ki.
[...]
```

Megírtam, milyen modulom van (STEVAL-MKI182V1), az MI pedig megtalálta a kapcsolási rajzon a hozzá való foglalatot. A kiolvasás elsőre nem működött. A kódban nem volt hiba, ezért az MI kibővítette a diagnosztikát, és táblázatban leírta, melyik lábon mekkora feszültséget kellene mérnem. A hibát így már meg tudtam keresni:

Prompt:

```prompt
Megvan, forrasztási hiba volt, a CS és az SCK össze volt kötve
```

Ezután készült az első hiánytalan napló, 155 másodpercnyi futásról. Ebből az MI felállította az autó modelljét. A legfontosabb megállapítása az volt, hogy a kormány kb. 120 ms késéssel hat, ez okozza a hullámzást, és emiatt nem lehetett eddig gyorsabban menni az egyenesen.

MI:

```MI
[...]
- A kanyarsebességet nem a tapadás fogta vissza (az oldalgyorsulás csak 0,2 g volt). A hurokban a vonal végig 63–70 mm-re maradt a középtől, mert a kormányzás csak a vonal eltérésével arányos. Emiatt állt meg a kanyarsebesség-tanulás kb. 1,45 m/s-nál.
[...]
```

A giroszkóp alapján a kormány azóta a kanyar ívéhez szükséges alapkitérést előre megkapja, és a szabályozónak csak a maradék hibát kell korrigálnia. Kérésemre az egyenesek felső sebességkorlátja is megszűnt: az autó addig gyorsít körről körre, amíg nyugodt marad.

Megkérdeztem, milyen köridőt jósol. A 29,2 s után 22–23 s-ot mondott, a mérésen 24,4 s lett.

### Az utolsó másodpercek: kanyaronként tanult kormányzás

```prompt
Mentem az új verzióval is köröket. A logs mappában van az új log (115503). Ha lehet, még szeretnék javítani a köridőn, maximalizáljuk ki, hogy még éppen a vonalon maradjon az autó.
```

A naplóból látszott, hogy az egyenesekkel már nincs gond, a kör 45%-a viszont kanyar, és ott 1,3–1,5 m/s-on ragadt a sebesség. A vonal nem a hurkok közepén szaladt ki, hanem ott, ahol a kanyar iránya megfordul. A kormány késése miatt itt már nem elég reagálni, előre kell tudni, mi következik.

Az MI ezért egy tanuló kormánytérképet épített be. Az autó az első körben a hosszuk alapján megszámozza a kanyarokat, és 2,5 cm-enként megjegyzi, mennyit kellett utólag korrigálnia. A következő körben ezt a korrekciót már előre kiadja, 0,12 másodperccel korábban. Emellett minden kanyarnak saját sebessége lett.

Egy kicsit fel akartam gyorsítani a tanulási folyamatot:

Prompt:

```prompt
kezdjük magasabb sebességekről, 2-3 kör alatt érje el a maximumot
```

Ennél a kérésnél az MI nem mindent emelt meg. Az egyenesek 3 helyett 5 m/s-ról indultak, és nagyobb lett a tanulás lépése, a kanyarok kezdősebességét viszont 1,5 m/s-on hagyta, és ezt a naplóval indokolta: ennél a sebességnél a hurkokban térkép nélkül már a szenzorsor szélére került a vonal.

A következő napló szerint a térkép működik, bár a hurkok sebessége az első két körben még nem nőtt. A nagy hurokban azonos sebességnél a legnagyobb eltérés 101 mm-ről 46 mm-re csökkent, egyetlen tanulókör után:

![A vonal eltérése a nagy hurokban a térkép megtanulása előtt és után](Kepek/log_kiertekeles.png)

### Miért veszett el mégis a vonal?

A legutolsó futás a harmadik körben vonalvesztéssel ért véget. A biztonsági leállás működött, az autó megállt. Ezt a naplót az MI akkor vette észre, amikor ehhez az esettanulmányhoz gyűjtötte az adatokat a mappából, és magától jelezte, hogy a saját kódjában talált hibát:

MI:

```MI
[...]
- Vonalvesztés a 3. körben: ez az én hibám. A kis hurok mért hossza körről körre rövidült (5,71 → 5,47 → 5,26 m), és túllépte az általam beállított 35 cm-es tűrést. Az autó ezért eldobta a pozícióját, és a nagy hurokba már térkép nélkül ment be.
[...]
```

A hiba előzetesen nem derült ki, pedig az MI a kanyarfelismerést egy korábbi napló adataival visszajátszva ellenőrizte. Ott a kanyarok hossza még jól ismétlődött, mert az autó minden körben szinte ugyanúgy ment.

A folytatáshoz ennyi elég volt:

```prompt
Javítsd
```

A legegyszerűbb a tűrés tágítása lett volna. Az MI viszont először azt nézte meg a nyers adatokban, hogyan rövidülhet egy hurok, ha a pálya nem változott:

MI:

```MI
[...]
Mi volt a valódi ok: a kis hurok nem rövidült, csak a végét mérte máskor a program.
- Az 1. körben az autó kb. 72 mm-rel oldalt jött ki a hurokból. A szaggatott jelzés első darabjai kilógtak a szenzorsor alól, ezért a program később vette észre a kanyar végét.
- A 3. körben a megtanult térképpel már középen jött ki, így az első darabokat is látta, és a mért hossz 45 cm-rel rövidebb lett.
[...]
```

Vagyis a program éppen azért tévedt el, mert az autó már jobban követte a vonalat. A keresés közben egy második hiba is előkerült: a pozíció elvesztése után a könnyebb kanyar még emelhette a közös kanyarsebességet, így az autó térkép nélkül ráadásul gyorsabban ment be a nagy hurokba.

| Helyzet | Eredeti működés | Javított működés |
| --- | --- | --- |
| Megengedett eltérés a kanyar hosszában | 0,35 m | 0,60 m (a két hurok több mint 1 m-rel különbözik) |
| Egyetlen, egyik kanyarra sem illő mérés | Eldobja a pozícióját | Megtartja a pozícióját, de ebből a kanyarból nem tanul |
| Pozícióvesztés | Törli az adott kanyar térképét | A korábban tanult térkép megmarad |
| Sebesség ismeretlen pozíciónál | Tovább emelkedhet | A leglassabb ismert kanyarsebesség, emelés nélkül |

A PC-n nem volt általa elérhető, a C kód futtatásához való fordító, ezért az MI a felismerés logikáját Pythonban írta le, és azt játszotta vissza mindhárom naplón. A régi logika ugyanott tévedt el, ahol az autó a pályán, az új egyszer sem. Szándékosan elrontott méréssorokkal is kipróbálta: a hibás méréseknél megtartotta a pozícióját, a ténylegesen kihagyott kanyarokat viszont észrevette. A javított firmware hiba nélkül lefordul, de az autón még nem futott, a következő köröknél derül ki, mennyit hoz.

### Kipróbálás és eredmény

Minden változatot az igazi autóval, a tesztpályán próbáltam ki. Az első verziótól, amely csak lefordult, eljutottunk egy olyan autóig, amely önállóan végigmegy a pályán, felismeri a jelzéseket, és magától gyorsul, amíg biztonságosnak ítéli. A köridő a naplózott változatok között 29,2 s-ról 23,3 s-ra csökkent. A legutolsó javításokkal pedig (naplózás nélkül) 22 másodperc körüli időt is mértem, bár itt már csak a szerencsén múlt, hogy nem vesztette el a vonalat.

A jövőben még plusz trükkökkel, hardveres változtatásokkal lehet még faragni a köridőn, de már ez is egy meglepően jó eredmény lett.

Az egyik naplózott menet részlete:
[![Video cover](Kepek/video_cover.png)](Video/RobonAUT_run_split_screen.mp4)
