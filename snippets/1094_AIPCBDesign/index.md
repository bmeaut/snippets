---
layout: default
codename: AIPCBDesign
title: Hardvertervezés Altium Designerben MI segítségével
tags: snippets mieset
authors: Kiss Ágoston
---

# Hardvertervezés Altium Designerben MI segítségével

## A feladat leírása

Azt már korábban is próbálgattam, hogy mennyire képes kapcsolásokat elemezni, vagy javasolni valamilyen formában a mesterséges intelligencia, de most arra voltam kíváncsi, hogy az egész hardvertervezési folyamatot rábízva, célirányosan a CAD szoftver formátumában milyen eredményt tud elérni. Három különböző feladatot adtam neki ugyanabban a beszélgetésben. Először csak a kívánt működést leírtam egy egyszerű, LED villogtató áramkörhöz, a második esetben már egy kész kapcsolási rajzhoz kértem tőle PCB tervet (amit korábban már én is elkészítettem, ezzel szerettem olna összehasonlítani), végül csak egy videó alapján egy közismert "useless box" elkészítését kértem tőle, mechanikával, burkolattal együtt.

A munkához a ChatGPT Work környezetében futó **Sol** modelljét használtam. Az MI a meglévő fájlokból tudott kiindulni, saját fájlokat tudott előállítani, és az Altiumban is meg tudta nézni az eredményt. Én közben ugyanúgy megnyitottam és átnéztem a terveket, és visszajeleztem, ahol javítást szerettem volna.

## Tanulságok

- **A kapcsolási rajz érthetősége.** Elsőre jellemzően minden kapcsoási rajzban csak net label-öket használt, nem szemmel is követhető vezetékezést, így kevésbé volt átlátható még egy egyszerűbb kapcsolás is.
- **A PCB tervek csúnyasága.** Ha nem kértem meg külön, az MI nem foglalkozott az általános huzalozási elvekkel a PCB route-olás során, a terv eleinte tele volt hegyesszögű, csúnya bekötésekkel, elágazásokkal, keresztmetszetváltásokkal, indokolatlanul hosszú vezetékekkel.
- **A képernyőkép konkrétabb visszajelzés, mint az, hogy „szebb huzalozást kérek”.** Több iteráció után egyszerűbb volt screenshot-okat átadni az MI-nek, hogy pontosan hol szeretnék javítást a huzalozásban, mint csak körülírni azt.
- **Ha nem tiltjuk meg, keresgél a gépünkön.** Ha külön nem jelezzük, a desktop alkalmazás MI-je szabadon elkezd keresni a számítógépen olyan fájlokat, amik segítségére lehetnek a feladat megoldásában.
- **A tervek használhatósága.** Ha nem szükséges a profi kinézet és az optimális huzalozás, nem kritikus áramkörről van szó, akár csak hobbi célra, akkor az MI emberi beavatkozás nélkül is egy működő, gyártható tervet képes előállítani.

## A munkafolyamat tanulságos részletei

### Első áramkör - nyolc LED felvillantása egymás után

Prompt:

```prompt
Hozz létre egy új projektet, és csinálj egy schematic dokumentumot, amiben egy olyan kapcsolás van, ami 8 LED-et felvillant egymás után. A tápfeszültség egy 3V-os gombelem, és egy nyomógombbal elindítható és megállítható a szekvencia.
```

Ennyiből a működés nagy vonalakban érthető volt, a megvalósítás módja viszont még nyitott maradt, első verzióként az MI egy mikrokontrolleres megoldást vázolt fel, teljesen érthető módon. Azonban én egy egyszerűbb működést szerettem volna, így utána írtam meg, hogy ezt a feladatot kifejezetten logikai áramkörökkel szeretném megoldani.

Prompt:

```prompt
Nem mikrovezérlővel szeretném, nem akarok programozni. Pusztán logikai áramkörök együttműködésével szeretném megoldani. A LED-ek 500 ms-ig égjenek (egyszerre csak egy)
```

Az időzítéshez 32,768 kHz-es oszcillátort és 16 384-es osztást használt. Az osztó kimenetén 2 Hz adódik, így névlegesen fél másodpercenként lép a számláló. A számláló három alsó bitjét egy 3→8 dekóder kapja meg, amely a nyolc LED közül az aktuálisat választja ki. A nyomógomb jelét pergésmentesítő fokozat dolgozza fel, majd egy visszacsatolt D-tároló vált az indított és a leállított állapot között. Az elkészült változat leállításkor elsötétíti a LED-eket, a következő indításkor pedig D1-től kezdi újra a sorozatot.

Az „egyszerre csak egy” követelménynek az átkapcsolás pillanatában is jelentősége van. A terv ezért rövid időre letiltja a dekódert a LED-váltások alatt. A sorrendet az MI ideális logikai modellben két teljes körön át, valamint leállítás és újraindítás esetén is ellenőrizte. A tényleges fényerőt és az elem terhelését a logikai modellből nem lehetett megállapítani.

![LED chaser schematic v1](Kepek/LEDchaser_v1_sch.png)

#### A rajz olvashatósága és a mentési pont

Nagyon sok ponton net label jelezte a kapcsolatot, ezért a rajz olvasása közben folyton a címke másik előfordulását kerestem.

Prompt:

```prompt
Alakítsd át jobban átláthatóvá, hogy legyenek vezetékekkel összekötve az összetartozó áramkörök, ne csak mindenhol net label szerepeljen. Így ránézésre kevéssé látszik, mi mivel van összekötve. Ha szükséges, szervezd szét több SchDoc fájlba
```

A fő jelút balról jobbra követhető az oszcillátortól az osztón és a számlálón át a dekóderig és a LED-ekig. A gomb, a pergésmentesítő és a tároló visszacsatolása egy blokkba került. Az indítási jeleket vezetékekkel lehet követni, a tápellátást pedig közös tápszimbólumok jelölik. Ehhez elég volt egyetlen SchDoc (bár elég nagyméretű lett).

Egy kisebb vizuális hiba mér maradt:

Prompt:

```prompt
A GND szimbólumok fejjel lefelé vannak
```

Ez a rajz átrendezése után maradt vissza. A javítás a GND-szimbólumok tájolását érintette. A hálózat neve és a hozzá tartozó bekötések változatlanok maradtak. Ezt a fajta megjelenítési hibát a netlista összehasonlítása önmagában nem jelzi.

![LED chaser schematic v2](Kepek/LEDchaser_v2_sch.png)

#### Mit jelent a „szép” huzalozás?

A futófényhez kétoldalas nyákot kértem kézzel forrasztható alkatrészekkel. A LED-eknek és a nyomógombnak a felső oldalra kellett kerülniük, a LED-eket szándékosan elszórva szerettem volna elhelyezni.

Az első nyák átnézésekor a vezetékek között sok felesleges törést és nehezen követhető padbekötést találtam, ezekből néhányat screenshot-okként is megmutattam neki.

<p align="center">
    <img src="Kepek/LEDchaser_pcb_hiba1.png" width="22%">
    <img src="Kepek/LEDchaser_pcb_hiba2.png" width="22%">
    <img src="Kepek/LEDchaser_pcb_hiba3.png" width="22%">
    <img src="Kepek/LEDchaser_pcb_hiba4.png" width="22%">
</p>

Prompt:

```prompt
A PCB-n nem tartottad be az alapvető huzalozási elveket, pl.
-Két pad között a lehető legrövidebb vezeték legyen (sok helyen cikkcakkosat húztál, ami növeli a hosszt)
-45 fokos szögben törjenek a vezetékek, esetleg 90. A pad-ekre vagy a sarkukban, vagy az oldalukon merőlegesen csatlakozzanak a vezetékek, lehetőleg az alkatrésztől kifelé mutatva
-A GND netek ne vezetékkel legyenek összekötve, hanem polygon kiöntéssel
```

Többnyire kijavította ezeket a hibákat. A GND-padok a rézkiöntéshez csatlakoznak, a két oldal GND-rézfelületeit galvanizált viák kötik össze. A LED-ek furatszerelt, 5 mm-es típusok, a passzív alkatrészekhez pedig jellemzően kézzel is forrasztható 1206-os tokozás került a tervbe. A későbbi projektcsomagban szereplő Altium DRC-jelentés nulla hibát és nulla figyelmeztetést mutatott.

<p align="center">
    <img src="Kepek/LEDchaser_pcb.png" width="45%">
    <img src="Kepek/LEDchaser_pcb_3D.png" width="45%">
</p>

#### Alkatrészlista, 3D nézet és elemcsere

Az elkészült PCB 3D nézetben csak egy üres NYÁK lemez volt, szerettem volna az alkatrészeket is rajta látni, illetve kértem egy BOM listát is, amikben valós , megvásárolható alkatrészek szerepelnek.

Prompt:

```prompt
A nyákhoz válassz alkatrészeket, generálj BOM listát, és legyenek az alkatrészeknek 3D modelljei is, ami megjelenik az Altium Designer-ben a 3D nézetkor
```

A BOM-ban 42 beültetendő alkatrész szerepelt 22 tételben, a CR2032 cella külön sorral. A CSV-ben szerepelt a gyártó, a gyártói cikkszám, a darabszám és a tokozás. A PCB-be 42 pozícióhoz került beágyazott STEP-modell. Például a LED-ekhez és több SMD alkatrészhez könyvtári tokozásmodell került, az oszcillátorhoz egyszerűsített, adatlap alapján készült modell.

Utána nem látszott a 3D nézetben a zöld forrasztásgátló maszk, erre is javítást kértem. A 3D-ben látható alkatrésztestek és a nyák felülete két külön ellenőrzési pont. A modellek az alkatrészek alakját és elhelyezkedését mutatják, a panel megjelenéséhez a maszk és a nézet beállításait külön is ellenőrizni kell.

Ezután, hogy telejs legyen a projekt, kértem tőle egy 3D nyomtatható burkolatot is a PCB-hez.

Prompt:

```prompt
Tervezz egy 3D nyomtatható házat a nyáknak, amibe belecsavarozható. Csak a LEDek és a nyomógomb látsszon ki, valamint valahogy legyen levehető fedlapja az elemcsere miatt
```

A feladat így már a panel és a ház közötti illeszkedésről is szólt. A LED-ek helye kijelölte a látható nyílásokat, a gombnak benyomható helyen kellett lennie, az elemhez pedig a panel kiszerelése nélkül kellett hozzáférést hagyni. A mechanikai terv külön csomagba került.

A kész "szerkezet" látványterve:

![LED chaser complete](Kepek/LEDchaser_complete_3D.png)

### Második feladat: kész kapcsolási rajzból nyák

A következő feladatnál egy olyan áramkört választottam, amit én már korábban teljes egészében elkészítettem. Két nagyobb teljesítményű tápegységnek kellett elférnie egy kisebb alapterületen, így a megfelelő méretű vezetősávok, és az alkatrészek elhelyezése nem volt mindegy. A tervben csak egy üres, adott méretű PCB lemezt hagytam, a kapcsolási rajz és az alkatrészekhez tartozó footprintek megvoltak. Kértem, hogy az MI csak a megadott projektmappát és az abban lévő kapcsolási rajzot használja, a NYÁK méretét és a szabályokat pedig hagyja meg. (Egy korábbi próbálkozás során megtalálta a gépemen a hasonló nevű kész projektet, ezért kellett ez a kikötés.) A lehető legtöbb alkatrészt a felső oldalra szerettem volna tenni, az áram útja mentén megfelelő vezetőszélességgel.

Prompt:

```prompt
A Schematic teljesen kész, alkatrészek footprinttel együtt adottak, a PCBDoc verziót kellene megcsinálnod, a szintén a projektben lévő fájlban. A NYÁK méretét és a szabályokat ne változtasd meg. A lehető legtöbb alkatrész a top oldalra kerüljön, és figyelj oda az áram útja mentén a vezető szélességekre. Tartsd be az alapvető huzalozási javaslatokat, használhatsz polygon kitöltéseket is. Csak ezt a mappát nézd, nem kereshetsz a számítógépen hasonló projekteket. Csak az ebben a projektben lévő SchDoc alapján dolgozz.
```

Az MI a meglévő SchDoc-ból olvasta ki az alkatrészeket és a hálózatok bekötéseit, a helyi PCB-könyvtárból pedig a footprintöket. A feladat közben kiderült, hogy az Altium saját fájlformátumának épségét ugyanolyan fontos ellenőrizni, mint a panel geometriáját.

Prompt:

```prompt
a fájl megnyitásakor katasztrofális hibára hivatkozik az Altium
```

Az első változatot az Altium elutasította. Egy későbbi változatot az eredeti bináris PcbDoc-ból kiindulva készített az MI. A meglévő dokumentumban többek között a panel és a szabályok adatai megmaradtak, az elhelyezés és a huzalozás objektumait az MI ebben a fájlstruktúrában írta át. Ezt követően már meg tudtam nyitni a PCB-t, és ekkor tudtam a tényleges tartalmat átnézni.

#### GND-kiöntés, feliratok és viák

Prompt:

```prompt
most már meg tudom nyitni, viszont a GND polygon hiányzik, és a designator-ök is. a DRC is sok hibát eredményezd. Javítsd
```

![Power board PCB v1](Kepek/Powerboard_v1.png)

Prompt:

```prompt
A GND polygon a top rétegen is legyen, ne vezetékekkel legyen bekötve a GND, így nagyon csúnya néhány helyen. A minimum annular ring is 0.175mm, több via is megsérti ezt a szabályt
```

A felső és az alsó oldalon GND-poligon készült, a pozíciójelölések pedig visszakerültek a nyákra. A viák ellenőrzésénél a gyűrűszélességet a rézátmérő és a furatátmérő különbségének feleként számolta. Például a javított tervben gyakori 0,66 mm-es via 0,30 mm-es furattal 0,18 mm-es névleges gyűrűt ad. A két később összehasonlított tervben a geometriai ellenőrzés már nem talált 0,175 mm alatti viát. Ez az ellenőrzés a viaszerkezet méretéről szólt, és külön kezeltem attól, hogy a nyomvonalakat szemre mennyire tartottam rendezettnek.

![Power board PCB v2](Kepek/Powerboard_v2.png)

#### A VIN és a padbekötések javítása

Prompt:

```prompt
Sok helyen maradt még hegyesszögű bekötés. Két vezeték találkozásánál a ne legyen 90 fokosnál hegyesebb szög. Vastagabb vezeték se legyen összekötve vékonyabbal csak simán közvetlenül. A VIN vonalon is sok a felesleges, párhuzamos vezetékezés. A 19V-os táp IC-hez (U1) nagyon vékony vezetéken megy a bemenő feszültség, az biztos nem bír el több ampert
```

A VIN-hez készült olyan változat, amelyben a több helyen külön futó sávok feladatát összefüggő rézfelületek veszik át. Az MI a hegyesszögű leágazásokon és a padokra futó szakaszokon is igazított. A később összevetett MI-verzióban a VIN-hálózatot az ellenőrzés már felületekként mutatta ki a felső és az alsó rétegen. Ettől még külön kérdés maradt az áramszűkület helye. Egy széles felülethez is tartozhat keskeny átmenet az IC padjánál vagy a rétegváltásnál, ezért ezt az áram útja mentén kell végignézni.

Több csomópontot képernyőképen is megmutattam. Az egyiknél a VIN-pad mellett túl sok apró törés volt, máshol a padhoz oldalról, ferdén érkezett a vezeték. Az „ehhez hasonlókat is javítsd” így konkrét mintát adott azokra az esetekre, amelyeket a teljes nyákon kerestem.

![Power board PCB v3](Kepek/Powerboard_v3.png)

#### A P2 helye és a két nyák összehasonlítása

A P2 csatlakozóhoz menő vezetősáv indokolatlanul hosszú volt és keresztülment más alkatrészek alatt. Erre rá is kérdeztem.

Prompt:

```prompt
A P2 csatlakozó miért került a jobb szélre? Ha az F2 mellett lenne bal oldalon, nem kéne ilyen hosszan és kanyarogva bekötni
```

Az MI áthelyezte P2-t F2 közelébe, és a kettő közötti útvonalat újrahuzalozta. Ez már elhelyezési kérdés volt. Ha az összetartozó alkatrészek messze kerülnek egymástól, a vezeték rövidítése az útvonal egy-egy szakaszán csak kis javulást hoz. Itt a csatlakozó mozgatása az egész bekötés geometriáját megváltoztatta.

<p align="center">
    <img src="Kepek/Powerboard_v5.png" width="45%">
    <img src="Kepek/Powerboard_v5_3D.png" width="45%">
</p>

#### Összehasonlítás a saját layouttal

Ehhez a kapcsoláshoz korábban én már készítettem egy saját elrendezést, ezt odaadtam összehasonlításra:

<p align="center">
    <img src="Kepek/Powerboard_sajat.png" width="45%">
    <img src="Kepek/Powerboard_sajat_3D.png" width="45%">
</p>

Prompt:

```prompt
Én is elkészítettem a PCB layout-ot ehhez a kapcsoláshoz. Elemezd és hasonlítsd össze a te verzióddal.
```

```prompt
Melyik a jobb szerinted?
```

MI:

```MI
A te layoutod a jobb alap. A nagyáramú kimeneti ágakat felső rétegű polygonokkal oldottad meg, így a 24 V-os kimeneti háló elkerüli az én verziómban lévő rétegváltásokat. A Q1 bemeneti kondenzátorai is kedvezőbben helyezkednek el, és az U2 hőpadja közvetlen via-kapcsolatot kapott az alsó GND-réteghez.
[...]
Az én verzióm két részletben erősebb. Az U1 VIN-ágának szélesebb a fő betápútja, és a kapcsolócsomópontok rézfelülete kisebb. Ezekből merítenék a te terv finomításához. Elsőként az U1.2 előtti 1 mm-es szakaszt szélesíteném, utána a kapcsolócsomópontok méretét vizsgálnám felül.
```

| A fájlokból kiolvasott adat | Saját nyák | MI által tervezett nyák |
| --- | ---: | ---: |
| Vezetékszakaszok száma | 169 | 239 |
| Vezetékszakaszok összhossza | 290,43 mm | 455,31 mm |
| Viák száma | 163 | 79 |
| Ebből GND-viák | 152 | 36 |

A táblázatban az adott fájlok vezetékszakaszai szerepelnek. A rézfelületekben megtett áramút hossza ebben az összegben nem jelenik meg. A saját tervemben több hálózaton is felületeket használtam, és a nagyobb viaszám főleg a GND-felületek összekötéséből adódott. A számokból így az látszott, hogy hol és miben tér el a két megoldás. A teljesítményhurkok méretét, a szűkületeket és a kapcsolócsomópontok környezetét külön kellett megítélni.

### Useless Box – elektronika és mechanika egy csomagban

Az utolsó feladatnál bemenetként csupán egy videón mutattam meg a kívánt működést. Egy közismertebb eszköz, ún. "Useless Box" elkészítését kértem hardverrel és mechanikával együtt. A kapcsoló átbillentése után egy kar kijön a dobozból, visszabillenti a kapcsolót, majd visszahúzódik. Az MI Arduino Nano Classic és SG90 mikroszervó köré tervezte a vezérlést. A nyákra került a tápelosztás és a kapcsoló, illetve a szervó csatlakozója. A Nano külső 5 V-os ágát külön jumperrel lehet leválasztani USB-s programozáskor. A ház és a mozgó alkatrészek nyomtatásra készültek, a szereléshez csavarok is használhatók.

Prompt:

```prompt
Szeretnék egy useless box-ot. (https://www.youtube.com/watch?v=aqAUmgE3WyM) Tervezd meg az elektronikát, mechanikát, házat (3D nyomtatottan amit lehet, lehetnek csavarok is)
```

Az MI öt nyomtatott alkatrészre bontotta a mechanikát. Külön készült a ház, a fedél, a kapcsolópanel, a szervótartó és a kar. A szervótartó és a kapcsoló befogása enged némi elmozdítást, így összeszereléskor lehet igazítani a kar és a kapcsoló egymáshoz viszonyított helyzetén. A kar a szervó gyári karjára csavarozható. A fedél forgását a két oldalon elhelyezett tengelycsavarok vezetik.

A firmware beolvassa a kapcsoló állását, kezeli a pergést, és lépésekben mozgatja a szervót. Amint a kapcsoló OFF állásba kerül, a kar visszahúzódik. Ha a billentés sikertelen, egyszer visszaáll és megvárja, amíg kézzel OFF állásba kapcsolják a dobozt. Külön kalibrációs mód készült az elrejtett és a billentéshez szükséges végpont beállítására. Így a nyomtatott kar tényleges helyzetéhez lehet igazítani a szervóimpulzust.

### A hordozópaneltől a teljes Altium-projektig

NYÁK-ot külön nem kértem, mert a csevegés korábbi szakaszából reméltem, hogy kitalálja, hogy azt is szeretnék, de nem így történt.

Prompt:

```prompt
NYÁK-ot is szeretnék, Altium Designer formátumban
```

Egy keskeny, kétoldalas hordozópanel készült az Arduino Nano alá. A panel a nyomtatott házban a szélein támaszkodik, ezért a körvonalnak a ház befogadó helyéhez kellett illeszkednie. A Nano a két hüvelysorból kivehető, az USB-csatlakozó helyét a panelen felirat jelzi. A szervót közvetlenül a külső 5 V-os ág táplálja, a Nano ugyanerről az ágról a levehető jumperen keresztül kap tápot.

Prompt:

```prompt
Teljes Altium projektet szeretnék, schematic, pcb, BOM stb.
```

A művelet ~24 percig tartott.

MI:

```MI
Elkészült a **Useless Box teljes Altium Designer projektje**. Kibontás után a `UselessBox_Carrier.PrjPcb` fájlt nyisd meg.

[...]

- Szerkeszthető kapcsolási rajz, huzalozott **75,5 × 18,2 mm-es, kétoldalas PCB** és helyi footprintkönyvtár
- Natív ActiveBOM, valamint külön CSV alkatrészlista a nyákhoz és a szereléshez
- Gerber X2 és Excellon fúrófájlok, netlista és Altium DRC-jelentés
- Arduino firmware, öt nyomtatható STL, valamint FreeCAD- és STEP-összeállítás
```

A kapcsolási rajzon a tápellátás, a Nano, valamint a kapcsoló és a szervó külön blokkot kapott. A tervezőprogramban szerkeszthető alkatrészlistán kívül jól jött a szerelési CSV is, mert például a kábelbe kerülő biztosíték, a szervó és a jumperkupak nem jelenik meg külön beültetési pozícióként a nyákon. A projekthez helyi könyvtár is készült a hét footprinttel.

<p align="center">
    <img src="Kepek/UselessBox_sch.png" width="45%">
    <img src="Kepek/UselessBox_pcb.png" width="45%">
</p>

A Useless Boxnál az MI ténylegesen megnyitotta az Altiumban a kapcsolási rajzot és a panelt, majd natív bináris formátumban is elmentette őket. Az első Altium DRC 58 szabálysértést jelzett. Ezek közül 37-et a szélességi szabály okozott, amely minimumként és maximumként is 10 milt engedett. Így még a szándékosan szélesebb, 1,10 mm-es szervótáp-vezeték is hibának számított. Ennél az új projektnél az MI a szabályt a tervezett szélességtartományhoz igazította. Ez eltért a Jackal feladat feltételétől, ahol a már megadott szabályokat meg kellett őrizni.

A többi hiba a feliratozást érintette. A DRC külön mutatta azokat a helyeket, ahol a szitázás túl közel került egy padhoz tartozó maszknyíláshoz, és azokat, ahol a pozíciójelölés egy másik szitázott elemhez ért túl közel. Az MI a jelöléseket elmozdította, majd újra lefuttatta az ellenőrzést. Az egyik újrafuttatáskor már csak a J2 felirata maradt fenn, ezért azon még igazított.

MI:

```MI
Az **Altium DRC 0 szabálysértést és 0 figyelmeztetést** adott. Az exportált kapcsolási rajz netlistájának mind a hat hálózata és 22 bekötött padja egyezik a PCB-vel. Fizikai prototípuson még nem próbáltam ki a szerkezetet, így a szervó végpontjait az összeszerelt dobozon kell beállítani.
```

Kértem egy rövid animációt is a tervezett működésről:

Egy egyszerűbb mechanikai megoldást választott csuklók nélkül, de a feladatot teljesíti ez is.

[![Video index](Video/UselessBox_animacio_cover.png)](Video/UselessBox_animacio.mp4)
