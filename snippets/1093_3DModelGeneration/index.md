---
layout: default
codename: 3DModelGeneration
title: Elektronikai alkatrészek 3D modelljeinek létrehozása MI segítségével
tags: snippets mieset
authors: Kiss Ágoston
---

# Elektronikai alkatrészek 3D modelljeinek létrehozása MI segítségével

## A feladat leírása

Nyomtatott áramkörök tervezésekor hasznos, ha az alkatrészekhez nemcsak kapcsolási rajzi szimbólum és footprint, hanem 3D modell is rendelkezésre áll. Így a panel 3D nézetben is megjeleníthető, és könnyebb ellenőrizni az alkatrészek helyigényét, magasságát, valamint a csatlakozók elhelyezkedését.Sok alkatrészhez elérhető ilyen modell, azonban nem mindig pontosak, és összetettebb alkatrészeknél nem jellemző, hogy elérhető. Emiatt szerettem volna egy olyan AI skillt, amely egy elektronikai alkatrészről minél pontosabb STEP formátumú modellt tud készíteni, műszaki rajzok és/vagy fotók alapján.

Bár pusztán a méretezéshez elég egy olyan modell, amely a befoglaló méreteket mutatja, szerettem volna egy minél pontosabb és valósághűbb modellt is esetleges 3D előnézet renderelésekhez. Ebben az esetben fontos volt, hogy az alkatrészek formája, színe, lábai, valamint a PCB feliratai és vezetősávjai is stimmeljenek. Ennek hátránya, hogy a sok apró részlet miatt nagy méretű lesz a végső fájl, ezért nem annyira előnyös egy szimpla PCB tervhez hozzáadni.

A feladathoz a **ChatGPT Astra** modelljét használtam. Az MI CadQuery-alapú Python-kódot is készített: a program geometriai műveletekkel építi fel a modellt, amely CQ-editorban megjeleníthető, és STEP-be exportálható. Így nem csak egy kész 3D fájlt kaptam, hanem egy módosítható forrást is. Az egyes változatokat megnyitottam, összehasonlítottam a fotókkal, és szövegesen, illetve képernyőképekkel jeleztem, mi nem megfelelő.

A skill generálása előtt 3 alkatrésszel próbálkoztam, amelyek sorrendben egyre összetettebbek voltak.

| Modellezett alkatrész | Megadott kiindulási adatok | Fő nehézség |
| --- | --- | --- |
| A7C5KN127M1VAAS035 kondenzátor | Adatlap és pontos típuskód | A konkrét méretváltozat azonosítása, külső megjelenés |
| PTN78020W tápegységmodul | Műszaki rajz és több nézetből készült fotók | Kétoldalas beültetés, induktivitás, tokozások, feliratok |
| ZED-F9R GNSS-modul | Fotók és PCB layout | Eltérő panelváltozatok, csatlakozók, padek, viák és szitaréteg |

## Tanulságok

- A műszaki rajz, a fotó és a footprint különböző információt ad. A rajz méretez, a footprint a padekhez és furatokhoz ad biztos támpontot, a fotó pedig a formákat, anyagokat és feliratokat mutatja meg.
- A „legyen valósághű” kérés önmagában kevés volt. A tokozások, a lábak, a tekercs nyitott oldala vagy egy elfordított kondenzátor hibáját külön is jeleznem kellett.
- Egy már létező, megfelelő könyvtári tokmodell sokszor jobb kiindulás, mint az alkatrész téglatestekből való közelítése. Ettől még ellenőrizni kell a méretet, az orientációt és a padekhez való illeszkedést.
- Egy javítás akár ronthat is a modellen. Az SMA csatlakozó kerekítése először rossz irányba ment; végül az adatlap szerinti szerkezet újraépítése adott jobb eredményt.
- Érdemes több gyártó AI modelljével is tenni egy próbát, sokszor már az első verziókból látszik, melyikkel érdemes tovább haladni.

## A munkafolyamat tanulságos részletei

### Első, egyszerű modell

Az első alkatrész egy furatszerelt elektrolit kondenzátor volt. Ennél adatlapot és pontos típuskódot adtam meg, és a színek, valamint a külső mintázat követését is kértem. Itt külön rákérdeztem, hogy a méretváltozatot helyesen értelmezte-e az MI, mivel ekkor derült ki számomra is, hogy az alkatrészhez tartozó, letölthető modell nem pontosan ehhez a típuskódhoz tartozik, magasabb.

Prompt:

```prompt
Szeretnék egy 3D modellt egy alkatrészről, ami egy furatszerelt elektrolit kondenzátor. Csatolom az adatlapját, van benne méretezés és fotó is az alkatrészről. Ne csak a méretek stimmeljenek, hanem a színek, mintázat is. az alkatrész pontos kódja: A7C5KN127M1VAAS035
```

```prompt
figyelembe vetted, hogy a típus számában "KN" szerepel, tehát a henger 9mm magas, és 8mm átmérőjű?
```

Ez jó példa arra, hogy egy egyszerűnek tűnő testnél is lehet lényeges a dokumentáció értelmezése. A henger megrajzolása nem nehéz feladat; a megfelelő átmérő és magasság kiválasztása viszont már a konkrét alkatrész azonosítását igényli.

Az eredeti alkatrész és a modellek (bal oldalon az AI generált, jobb oldalon a letölthető):

<p align="center">
    <img src="Kepek/Kondenzator.jfif" width="45%">
    <img src="Kepek/Kondenzator_modellek.png" width="45%">
</p>

Az MI generált step modellt, és egy CadQuery-ben renderelhető python leírást is, amely lényegesen kisebb méretű fájl, így a köztes változatokból elég azt eltárolni.

### Összetettebb modell, PTN78020

A következő alkatrész nem is hagyományos alkatrész, hanem egy összeállított tápegységmodul, ami gyakorlatilag egy kis NYÁK lemez, rajta alkatrészekkel. A nehézség a modellalkotásnál az, hogy csak a panel méretei vannak megadva, a ráforrasztott alkatrészek mérete és elhelyezkedése nincs, azt csak fotókból lehet becsülni.

<p align="center">
    <img src="Kepek/ptn78020_eredeti_top.jfif" width="45%">
    <img src="Kepek/ptn78020_eredeti_bottom.jpg" width="45%">
</p>

A feladatot először röviden fogalmaztam meg, a tápegységmodul rajzával és fotóival együtt:

Prompt:

```prompt
Szeretnék egy 3D step modellt a PTN78020W alkatrészről. Csatoltam a műszaki rajzát, és néhány képet róla
```

Az MI magától kétféle modellt is készített. Egy részletes, mindent tartalmazót, illetve egy egyszerűsítettet, kisebb fájlmérettel, hogy egy PCB tervhez hozzáadva könnyebben hordozható legyen a projekt.

A tápegységmodul első változatainál a PCB-re helyezett alkatrészek túl egyszerűek voltak. További képeket adtam meg, és pontosítottam, hogy az alkatrészek ne csak téglatestekként jelenjenek meg, hanem a tokozásuk és a panel mintázata is felismerhető legyen.

#### v01 – A fájl elkészült, a képernyő mégis üres maradt

MI:

```MI
[...]
Mindkét STEP-fájlt sikeresen visszaolvastam és ellenőriztem. A körvonal és a lábkiosztás a rajzot követi; az elektronikai alkatrészek részletei fotóalapú közelítések.
```

A rajz alapján a 37,97 × 22,10 mm-es panel és a hét kivezetés helye már ellenőrizhető volt. Én viszont először magát a modellt szerettem volna látni. Megnyitottam a Python-fájlt a CQ-editorban, megnyomtam a Render gombot, és nem jelent meg semmi.

#### v02 – A Render gomb működésre bírása

Prompt:

```prompt
Ha a CADQuery-ben rányomok a renderre, nem történik semmi
```

MI:

```MI
Javítottam: a forrásból hiányzott a CQ-editor megjelenítési hívása (`show_object`), ezért a Render nem mutatta a modellt.
```

A program elő tudta állítani a testeket és ki tudta írni a STEP-et, de a szerkesztőnek külön át kellett adni a megjelenítendő objektumot. Ezt követően már meg tudtam forgatni a panelt. Rögtön látszott, hogy az alkatrészek nagy része csak a helyét elfoglaló egyszerű hasáb.

<p align="center">
    <img src="Kepek/ptn78020_modell_v2_top.png" width="45%">
    <img src="Kepek/ptn78020_modell_v2_bottom.png" width="45%">
</p>

#### v03 – Az első részletesebb beültetés

Újabb fotókat adtam át, amiken további szögekből látszott az alkatrész.

Prompt:

```prompt
Vannak még plusz képek a modulról, szeretnék egy még részletesebb modellt, ahol a PCB-n lévő alkatrészek nem csak téglalapok, hanem hasonlítanak a valóságra, valamint a PCB feliratai, mintázatai is látszanak
```

MI:

```MI
Frissítettem a helyi modellt: lekerekített tokok, külön lábak, fém kondenzátorvégek, tekercscímke, alkatrészfeliratok, forrszemek és közelítő PCB-vezetősávok kerültek bele. A részletes STEP 216 testet tartalmaz, a visszaolvasásos ellenőrzés sikeres.
```

A 216 test már sokkal részletesebb összeállítást jelentett. Felül azonban néhány test egymásba csúszott, az alsó oldalon pedig hiányoztak alkatrészek. Az IC-k lábait most már meg lehetett számolni, és éppen ebből látszott, hogy kevés van belőlük.

<p align="center">
    <img src="Kepek/ptn78020_modell_v3_top.png" width="45%">
    <img src="Kepek/ptn78020_modell_v3_bottom.png" width="45%">
</p>

#### v04 – Ütközések és lábszámok

Prompt:

```prompt
Néhány test összecsúszott a modul tetején, és az alján sincs meg minden, ami a fotón. A PCB-n lévő chipek lábai sem elegendőek még
```

MI:

```MI
Javítottam az elhelyezést és bővítettem a modellt:

- Megszüntettem a különálló alkatrésztokok átfedéseit.
- Az alsó oldalra 9 chip és 17 passzív alkatrész került.
- A központi chip 32, az SO-8 tokok 8 külön hajlított lábat kaptak.

A STEP visszaolvasása és a tokok ütközésvizsgálata sikeres. A részletek továbbra is fotóalapú becslések.
```

<p align="center">
    <img src="Kepek/ptn78020_modell_v4_top.png" width="45%">
    <img src="Kepek/ptn78020_modell_v4_bottom.png" width="45%">
</p>

Az ütközésvizsgálat erre a hibára hasznos volt. Arra viszont nem adott választ, hogy egy egyébként jól elhelyezett tok hasonlít-e a fényképen szereplőre. Ezért a következő kéréshez már a modellről készített képernyőképet és a valódi panel azonos nézetét is odatettem.

#### v05 – Két tok, egy tekercs és egy elfordított kondenzátor

Az összehasonlításhoz balra a korai modell, jobbra a valódi modul került.

Prompt:

```prompt
Az első kép az általad generált modell, a második a valós alkatrész fotója. A PCB-n lévő alkatrészek kialakításai még mindig nem stimmelnek. Főleg abal felső két alkatrész, de a tekercs se pont úgy néz kis, és a jobb alsó kondenzátor is 90 fokkal el van forgatva. Legyen pontos megfelelője a modell a valós alkatrésznek
```

MI:

```MI
Javítottam a jelzett eltéréseket: új tokformát és érintkezőket kapott a bal felső két alkatrész, átalakítottam a tekercset és a kis fojtótekercs fedelét, a jobb alsó kondenzátort pedig 90°-kal elforgattam.
```

<p align="center">
    <img src="Kepek/ptn78020_modell_v5_top.png" width="45%">
    <img src="Kepek/ptn78020_modell_v5_bottom.png" width="45%">
</p>

A kondenzátor elforgatását felülről rögtön ellenőrizni tudtam. Az induktivitásnál viszont csak a modell megforgatásakor tűnt fel, hogy a felső résznek nincs alátámasztása, és a rézhuzal máshogy fut, mint a valóságban.

#### v06 – Mi tartja az induktivitás fedelét?

Prompt:

```prompt
Az induktivitás teteje így lebeg, és a benne lévő vörös réztekercs se így van, hanem a függőleges tengely köré föltekerve
```

MI:

```MI
Javítottam: a rézvezeték most **folytonos spirálként a függőleges tengely köré tekeredik**, a felső ferritrész pedig a középső maghoz kapcsolódik, így nem lebeg. A geometria és a STEP visszaolvasása sikeresen ellenőrizve.
```

A tekercselés iránya ezzel már rendben volt. Az alkatrész mégis másképp nézett ki. A meneteket a modell eleje felől lehetett látni, a fényképen pedig oldalról. Az előző promptomban a tekercs tengelyét írtam le, a körülötte lévő ferritmag nyílásának irányát nem.

#### v07 – Tekercs orientációja

Egy ferdén készült fényképet is mellékeltem, amelyen a mag oldalfala és a tekercs egyszerre látszik.

Prompt:

```prompt
A rézetkercs oké, de az egész induktivitás alakja még mindig nem jó. Oldalról nyitott, nem szemből, ahogy a csatolt fotón is látszik
```

MI:

```MI
Javítottam: az induktivitás most **elöl és hátul zárt, bal és jobb oldalon nyitott**, így a réztekercs oldalról látható. A ferritfalak csatlakoznak a fedélhez; az ellenőrzés sikeres.
```

Ezzel a felső oldalon már külön lehetett látni a tekercselés és a mag alakjának javítását. Amikor átfordítottam a modellt, az alján továbbra is szembetűnő volt az eltérés.

![V7 top](Kepek/ptn78020_modell_v7_top.png)

#### v08 – Az alsó oldal beültetése

A korai modell és az alkatrész alulnézetét egymás mellé téve a középső IC környezetében érdemes megnézni a kis tokokat.

Prompt:

```prompt
A PCB alja sem stimmel, ugyanúgy a ráültetett alkatrészek tokozása, orientációja
```

MI:

```MI
Javítottam az alsó oldali tokok arányait, elfordulását és lábkiosztását, valamint a függőleges passzív alkatrészek végérintkezőit. Az új STEP visszaolvasása és a tokok ütközésvizsgálata sikeres.
```

![V8 bottom](Kepek/ptn78020_modell_v8_bottom.png)

#### v09 – Furatpozíciók

Prompt:

```prompt
A furatok teljesen összevissza vannak, nem jó helyen
```

MI:

```MI
Javítottam a kis átvezetőfuratok elhelyezését: **28 furatot a fotó saroklábaihoz igazítva pozicionáltam**, helyes alulnézeti tükrözéssel. Ezek most tényleges PCB-kivágások. A furatátmérők továbbra is becsültek; a STEP ellenőrzése sikeres.
```

A négy sarokban lévő láb középpontja a rajzon és a fényképen is azonosítható volt. Ezek segítségével a fényképen mért távolságokat át lehetett számítani milliméterre. Az alulnézetnél az X irányt tükrözni kellett. A furatok helye így sokkal jobban követte a képet, az átmérőjükhöz azonban továbbra sem állt rendelkezésre méretezett rajz. A hozzájuk futó vezetősávok még a korábbi közelítést mutatták.

#### v10 – Vezetősávok

Prompt:

```prompt
A PCB route-ok, vezetékek is stimmeljenek a fotók alapján mind alul, mind felül
```

MI:

```MI
Frissítettem a fotókon látható vezetősávmintázatot **mindkét oldalon**: alul a keskeny sávokat, felül a rézfelületek kontúrjait és a tesztpontokat. A STEP visszaolvasása sikeres.
```

Az alsó oldalon 42 útvonal, felül 14 kontúr került a modellbe. A felső kontúrok között rézfelületek határai is vannak. A takarásban lévő szakaszokról a kép alapján nem lehetett megmondani, merre folytatódnak. Amikor a sávok mentén újra végignéztem a beültetést, feltűnt néhány hiányzó és tévesen azonosított passzív alkatrész.

<p align="center">
    <img src="Kepek/ptn78020_modell_v10_top.png" width="45%">
    <img src="Kepek/ptn78020_modell_v10_bottom.png" width="45%">
</p>

#### v11 - Maradék hiányok

Prompt:

```prompt
Még mindig hiányzik néhány alkatrész, és van olyan, hogy kondenzátor van ellenállás helyett
```

MI:

```MI
Javítottam az alsó oldalt: **négy hiányzó passzív alkatrészt pótoltam**, és külön kialakítást kaptak az ellenállások: lapos, fekete felső réteg, világos alap és fém végérintkezők. A „180” felirat is szerepel a modellen.
```

Az alsó oldalon végül 11 kondenzátor- és 10 ellenállásforma szerepelt. A „180” feliratot a képről másoltuk át. Ettől még nem ellenőriztük az alkatrész tényleges ellenállását. A jelöletlen apró tokok besorolása is fényképen alapuló becslés maradt.

Az eredeti alkatrész és a végső modell:

<p align="center">
    <img src="Kepek/ptn78020_eredeti_top.jfif" width="45%">
    <img src="Kepek/ptn78020_eredeti_bottom.jpg" width="45%">
</p>

<p align="center">
    <img src="Kepek/ptn78020_modell_v11_top.png" width="45%">
    <img src="Kepek/ptn78020_modell_v11_bottom.png" width="45%">
</p>

Lehetett volna még pontosítani az alkatrészek elhelyezkedését, a tokozásokat, vagy a mintázatokat, de ezt már elfogadható kinézetnek ítéltem meg, és többminden sokadik próbálkozásra sem javult meg, ezeknek nem adtam több esélyt.

### ZED F9R GNSS modul

A következő alkatrész hasonlóan egy NYÁK lemezre ültetett alkatrészekből állt, viszont itt a fotók mellett egy PCB terv is rendelkezésre állt, bár 3D modellek nélkül.

<p align="center">
    <img src="Kepek/ZEDF9R_eredeti_top.png" width="45%">
    <img src="Kepek/ZEDF9R_eredeti_bottom.png" width="45%">
</p>

Prompt:

```prompt
Egy másik alkatrészhez is szeretnék step modellt, viszont itt nincs rendes műszaki rajz, csak fotók és egy footprint.
```

Az első próbálkozásnál szintén nem fordult a python kód, de aztán ezt hamar kijavította.

#### A vezetősávok belógtak a furatokba

Prompt:

```prompt
Így már jó a python kód. Viszont a modellben a trace-ek belelógnak a furatokba, ez így nem szép
```

A panelen a furatokat már kivágta a program, a föléjük rajzolt vezetősávok azonban külön testek voltak. A panel kifúrásával tehát nem tűnt el automatikusan a fölötte lévő sávdarab. A javítás 20 szakaszt érintett. A sávokból a furatok környezetét is kivágta az MI, 0,02 mm ráhagyással, a furatméret változtatása nélkül. Ekkor még a nyomvonalak szögletes csatlakozásait nem javítottuk.

<p align="center">
    <img src="Kepek/ZEDF9R_modell_v1_top.png" width="45%">
    <img src="Kepek/ZEDF9R_modell_v1_bottom.png" width="45%">
</p>

#### Helyes alkatrész tokozások

Prompt:

```prompt
Ez megoldódott, viszont az integrált áramkörök lábai nem jó alakúak és nem is csatlakoznak a testükkel. Használj valós IC tokozás modelleket
```

MI:

```MI
Javítottam: nyolc alkatrészhez valódi KiCad-könyvtári tokmodellt használtam. A lábak csatlakoznak a tokhoz, és a megfelelő forrszemekhez illeszkednek. Mindkét STEP ellenőrzése sikeres.
```

Például az U1 helyére SOIC-8 került, az U5 SOT-23-5 tokot kapott. Az U3 és az U4 esetében a footprint neve SIP6 volt, a padekhez viszont egy 1 × 1,45 mm-es USON-6 modell illeszkedett. Itt a tokválasztás a lábkiosztáson alapult. A forrásba ágyazott tokokat el kellett forgatni és a padekhez kellett igazítani. Az ellenőrzés mind a nyolc alkatrésznél talált érintkezőt minden pad fölött. A kis fehér címkéken eközben továbbra is hiányoztak betűk.

![ZED F9R Claude v2 modell](Kepek/zedf9r_modell_v2_top.png)

#### További pontosítások

Prompt:

```prompt
A bal felső és jobb felső részen lévő fekete csatlakozó ház nem jó helyen van, közelebb kéne lennie a board széléhez. Az USB C csatlakozó hátulja pedig nyitott, ami nem valószerű. A szitarétegen az X Y Z koordinátarendszer rajza hiányzik mindkét oldalon
```

MI:

```MI
A két fekete ház már a KiCad-kontúron áll, a panel szélétől 0,48 mm-re. Az ellenőrzés szerint az USB-C hátul zárt, elöl nyitott, és mindkét oldal koordinátarajzának elemei bekerültek.
```

A két fekete csatlakozónál a forrszemek helye jó volt. A ház közepét tette az MI a forrszemek vonalára, így csak a házat kellett 2,475 mm-rel kifelé tolni, a padeket a helyükön hagyva. Az USB-C-nél a nyílás kivágása végigért a teljes házon. Ezt hátfallal és belső szigetelővel javította.

A koordinátarendszer vonalai külön panelrajzok voltak. A footprintgrafikák beolvasása ezeket kihagyta. A panelrajzokból további 9 felső és 10 alsó elem került a modellbe. A panel megfordításakor viszont kiderült, hogy az alsó oldalról forrszemek is hiányoznak.

Prompt:

```prompt
A bottom oldalon még hiányoznak az SMA antenna csatlakozó és az USB-C csatlakozó pad-jei, és az USB alatt még a SHLD felirat a megfelelő pad-ekkel. a GPS Dead reckoning ZED-F9R is rosszul és rossz helyen szerepel
```

MI:

```MI
A forrszemeknél az volt a hiba, hogy a modell a teljes alkatrész oldalát használta az egyes padek rétege helyett.
```

Az SMA két alsó földpadje ugyanott van, mint a két felső, csak a panel másik oldalán. Felülnézetben ezért a tévedés alig feltűnő. Az új változat minden egyes padnél külön vizsgálta a réteget, így az USB-C négy árnyékolófülének alsó forrszeme is megjelent.

<p align="center">
    <img src="Kepek/ZEDF9R_modell_v3_top.png" width="45%">
    <img src="Kepek/ZEDF9R_modell_v3_bottom.png" width="45%">
</p>

#### 283 via és egy félreértett kérés

Prompt:

```prompt
Hiányoznak még a viák és a PCB route-ok se túl szépek, nem részletesek. Az SMA antennacsatlakozó töve pedig kerek legyen, ne szögletes
```

MI:

```MI
A viák és az új sávkontúrok elkészültek. A furatok körül legalább 0,0208 mm hézag marad, így a vezetősávok nem lógnak beléjük. Az SMA töve már hengeres; most az exportált modell érvényességét és a megjelenést ellenőrzöm.
```

A tápegységmodul 28 becsült furatával szemben itt a 283 via koordinátáit ki lehetett olvasni a paneltervből. A program a 496 külső rétegi szakaszból, köztük két ívből, 130 összefüggő sávkontúrt készített. A lekerekített végek és az összevont felületek eltüntették a szakaszok közötti illesztési élek nagy részét. A belső rétegek és a rézkitöltési zónák nem szerepelnek a modellen.

Az utolsó kérésemet is teljesítette az MI, az SMA töve valóban kerek lett. Csakhogy a hengert ráhúzta a panelre, éppen oda, ahol a valóságban az előző lépésben pótolt forrszemekhez csatlakozó lábaknak kellett volna lenniük.

![ZED F9R Claude v4 modell](Kepek/zedf9r_modell_v4_top.png)

#### Az SMA csatlakozó újraépítése adatlap alapján

Prompt:

```prompt
Az SMA csatlakozó nagyon rossz lett, nézz utána, hogy kell kinéznie egy ilyennek
```

MI:

```MI
Az előző javításom hibás volt: a hengeres részt ráhúztam a panelre, miközben egy ilyen csatlakozónál a test a panel szélén kívül van, és külön forrasztólábak nyúlnak a PCB-re.
```

Az MI három, a gépen elérhető könyvtári SMA-modellt is összehasonlított. A fotón látható kör alakú vállhoz végül a SparkFun csatlakozójának méretezett rajzát használta fel. A rajzon a váll átmérője 7,93 mm, a teljes hossz 11,4 mm. Ebből 3,9 mm-t a panelre nyúló lábak tesznek ki. Ez rögtön megmagyarázta, miért volt hibás a korábbi henger.

A körváll a panel széléhez került. Az egyik oldalon megjelent a spirálmenet, a fehér szigetelő és a hüvely, a másikon a négy földelőfül és a középső jelvezető. Az ütközésvizsgálat szerint a csatlakozó egyik része sem metszette a panelt.

Az eredeti alkatrész és a végső modell:

<p align="center">
    <img src="Kepek/ZEDF9R_eredeti_top.png" width="45%">
    <img src="Kepek/ZEDF9R_eredeti_bottom.png" width="45%">
</p>

<p align="center">
    <img src="Kepek/ZEDF9R_modell_v5_top.png" width="45%">
    <img src="Kepek/ZEDF9R_modell_v5_bottom.png" width="45%">
</p>

### Claude kipróbálása a feladatra

Ilyen sok próbálkozásos modellalkotások után kíváncsi voltam, hogy a **Claude Opus** modellje mire képes a ChatGPT-hez képest. Meglepődve tapasztaltam, hogy sokkal kevesebb iterációval (Claude kb. 4, GPT kb. 8) egy közel tökéletes modellt generált a GNSS modulhoz.

<p align="center">
    <img src="Kepek/ZEDF9R_modell_claude_final_top.png" width="45%">
    <img src="Kepek/ZEDF9R_modell_claude_final_bottom.png" width="45%">
</p>

A PTN78020 alkatrész esetében első próbálkozásra ez a modell született:

<p align="center">
    <img src="Kepek/ptn78020_modell_claude_top.png" width="45%">
    <img src="Kepek/ptn78020_modell_claude_bottom.png" width="45%">
</p>

Tanulság: érdemes egy feladatnál egy próbát tenni több AI típussal is, mert lehet, hogy lesznek számottevő különbségek.

## A tapasztalatok összegyűjtése egy skillbe

A modellezés végén azt kértem, hogy a munkafolyamatból készüljön később újra felhasználható AI skill is.

Prompt:

```prompt
Tudnál egy AI skill-t csinálni ebből a 3D modell generálásból? Bemenet azok fotók és műszaki rajzok és/vagy footprintek. Kimenet a Python kód, és ha a felhasználó kéri, STEP export részletes vagy egyszerűsített változatban
```

MI:

```MI
Elkészült és telepítettem az **`electronics-cad-model`** skillt.
[...]
```

Az elkészült `electronics-cad-model` skill a helyi személyes skillmappába került. A bemenetek értelmezésétől a geometria elkészítésén át az ellenőrzésig ad útmutatást az MI-nek. Külön kitér például a valódi tokozások használatára, az alsó és felső padek kezelésére, a feliratok kivágásainak megőrzésére, valamint arra, hogy a fotóalapú becsléseket meg kell különböztetni a méretezett adatoktól. A skill alapértelmezett kimenete a helyi Python-forrás. Részletes vagy egyszerűsített STEP-et csak külön kérésre kell készítenie.

Új feladatnál elegendő a skill nevére hivatkozni, és megadni az új alkatrész adatait. Ez nem újonnan betanított modell, hanem egy újra használható utasításgyűjtemény: segít megőrizni a munkafolyamat tapasztalatait, de a következő alkatrésznél is szükség lesz a források és az elkészült geometria ellenőrzésére.

Egy egyszerűb induktivitással (amire épp akkor szükségem volt), ki is próbáltam a skillt:

Prompt:

```prompt
$electronics-cad-model 
SRP1265WA-330M
```

MI:

```MI
Elkészült a Bourns SRP1265WA-330M parametrikus CadQuery-modellje. CQ-editorban a fájl megnyitása után a Render paranccsal jeleníthető meg.
[...]
A modell a gyártói rajz névleges méreteit követi. A teljes szélesség a kapcsokkal 13,6 mm, a mélység 12,6 mm, a testmagasság 6,2 mm. A kapcsok oldalt 9,2 mm szélesek, alul 5,0 mm széles forrasztási felületben végződnek. A sarokrádiuszok, a kapcsok lemezvastagsága és a színek közelítések. bourns.com

CadQuery 2.8.0-ban ellenőriztem a geometria érvényességét és mindkét kapocs felfekvését a NYÁK Z = 0 síkján. A felső 330 jelölés 0,01 mm-rel emelkedik a test fölé.
```

Eredmény:

![Skill ind](Kepek/sill_tekercs_modell.png)