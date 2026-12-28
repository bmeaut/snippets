---
layout: default
codename: DiafilmPPT
title: Diafilmek átalakítása PowerPoint-prezentációvá MI segítségével
tags: snippets mieset
authors: Kiss Ágoston
---

# Diafilmek átalakítása PowerPoint-prezentációvá MI segítségével

## A feladat leírása

Régi, de már digitalizált diafilmekből szerettem volna olyan PowerPoint-prezentációkat készíteni, amelyeket projektorral hasonlóan lehet levetíteni, mintha diavetítővel néznénk. Sok diafilm elérhető online videóként, de ott vagy valaki felolvassa, vagy fix időzítésekkel jönnek egymás után a diák, én pedig szerettem volna a hagyományos diavetítőzős élményt megtartani. Vannak, amik szintén online elérhetőek görgethető képekként, de ehhez is egyrészt internet kapcsolat szükséges (a diák csak külön képekként tölthetőek le), másrészt egérrel görgetve mindig pozícionálni kell, hogy az adott dia alja és teteje is benne legyen a képben. Elsősorban ezért szerettem volna ezeket PowerPoint prezentációként létrehozni, hogy a diák közötti váltáshoz csak egy gombnyomás kelljen. Másrészt sok régi digitalizált filmnek rossz a képminősége, a szöveg is ennek megfelelően néha nehezen olvasható, illetve nem módosítható. A ppt-s  formátumban a képről le van vágva a szöveg, a kép kitölti a diát, a szöveg pedig szerkeszthető szövegdobozban alatta szerepel. Ehhez készítettem egy néhány diából álló mintát, de kézzel egy 30-45 kockás filmet végigcsinálni bár lehetséges, nagyon időigényes lenne: minden képet külön le kell tölteni, körbevágni, és a szöveget begépelni. Ezért hívtam segítségül a mesterséges intelligenciát, ami nagyságrendekkel gyorsabban meg tudta valósítani ezeket. A jó eredményeken felbuzdulva kipróbáltam azt is, hogy bemenetként videókat vagy befotózott könyveket adtam neki, hogy alakítsa ugyanolyan diafilm formátumra. Az elkészült diafilmekhez készíttettem még egy gyűjtemény alkalmazást, ahol a meglévő diafilmek indexképére kattintva el is indul a vetítésük.

**Az elkészült diafilmeket sehol nem teszem közzé, csakis saját felhasználásra készültek.**

A feladatot a **Claude** asztali alkalmazásban, a **Claude Opus** modellel oldottam meg. Az MI itt hozzáfért a helyi mappához, parancsokat tudott futtatni, és a gépemen lévő PowerPointot is tudta vezérelni.

## Tanulságok

- Egy mintafájl többet ér a hosszú leírásnál. A formátumot pár szóban írtam le, a többit az általam elkezdett prezentációból állapította meg az MI.
- A jól meghatározott, ismétlődő feladatokban nagyon gyors. Az első, ~30 diás prezentáció a kéréstől számítva nagyjából 5 perc alatt készült el.
- A képek kreatív kiegészítése sokkal nehezebben ment. Ebben a munkamenetben az MI nem képgeneráló modellel dolgozott, hanem programkóddal módosította a képeket, így a hiányzó rajzrészeket geometriai alakzatokból kellett felépítenie. Egyetlen film javítása hat további kérésbe került, és így sem lett tökéletes.
- Az MI ellenőrzését is ellenőrizni kell. A mérhető dolgokat (diák száma, lelógó szöveg, áttűnés) megbízhatóan vizsgálta, de azt, hogy egy kép jól néz-e ki, máshogy ítéli meg, mint egy ember.
- Az MI-t érdemes megoldási lehetőségekről is kérdezni, nem csak végrehajtatni vele valamit. A galéria technológiáját is ő javasolta.
- Ha egy munkafolyamat már bevált, az MI-vel skillként is elmenthetjük, így legközelebb nem kell elölről elmagyarázni. (Bár jól körül kell határolni, mit szeretnénk és mit nem a skill-be belefoglalni.)

## A munkafolyamat tanulságos részletei

### Kezdő prompt

Az első kiválasztott diafilmben nem volt különösebb kihívás, jó minőségűek voltak a képek, a szöveg mindenhol a kép alatt jól elválaszthatóan, és olvashatóan.

Prompt:

```prompt
Ebből a diafilmből: https://onlinediafilm.hu/090/090.html Szeretnék egy powerpoint verziót. Már el is kezdtem, ebben a mappában van egy diafilm_sablon.pptx fájl. Szeretném az összes diát ebben a formátumban (képről szöveg levág, a diához illeszt, és a szöveg pedig alulra szövegdobozba megy)
```

MI:

```MI
Elkészült a PowerPoint: Dia_Dani_kalandja_a_gepemberrel.pptx. A weboldal mind a 30 kockája benne van.
[...]
- A vágás helyét a program képenként automatikusan kereste meg. A te két diádon pontosan ugyanott vágott, ahol te.
- Egy képnél (6. kocka) a sötét háttér miatt rossz helyet talált, ezt kézzel javítottam.
- A szövegeket a képekről olvastam le. A sorvégi elválasztásokat összevontam, például „ma-gyarázta” helyett „magyarázta” lett.
[...]
Egy hiba maradt: az Aharoni betűtípusból hiányzik az „ő” és az „ű”. Ezek a betűk más betűtípussal jelennek meg, ami több dián (például a 8. és a 29. dián) szembeötlik.
[...]
```

A gépen nem volt sem Python, sem Node.js, ezért az MI PowerShell-szkriptekkel, közvetlenül a .pptx fájl belső XML-állományaiból építette fel a prezentációt, majd a PowerPointtal megnyitva ellenőrizte. Ezzel nekem nem kellett foglalkoznom. Az is hasznos volt, hogy az eredetileg általam választott betűtípus hibáját magától jelezte.

Az eredeti, és a ppt-ben szereplő egyik dia:

<p align="center">
    <img src="Kepek/diadani_eredeti.jpg" width="45%">
    <img src="Kepek/diadani_ppt.png" width="45%">
</p>

### Diavetítő hatású áttűnés

Prompt:

```prompt
Adj hozzá olyan áttűnést a diák között, ami úgy néz ki, mintha tényleg diavetítővel tekernénk át egyik diáról a másikra
```

Nem adtam meg, melyik PowerPoint-effektust használja, csak a kívánt hatást. Az MI az alulról felfelé tolást (Push) választotta, 0,8 másodperces idővel. Ez illett az elképzeléshez, csak lassabb változatot szerettem volna, ezért a következő filmnél már 1,75 másodpercet kértem. Ettől kezdve a további filmeknél is ezt használta, anélkül, hogy újra meg kellett volna adnom.

### Képjavítás a retró jelleg megtartásával

A következő filmnél a szöveg továbbra sem jelentett gondot, viszont a képek minősége elég rossz volt.

Prompt:

```prompt
Itt a következő diafilm: https://onlinediafilm.hu/301/301.html. Itt a képminőségen is kellene javítani. Az élességen, kontrasztosságon, színeken is jó lenne, meg amin még szükségesnek látod. De azért maradjon meg a retro jelleg
```

Az első eredmény szebb lett az eredetinél, de a színek sok helyen elütöttek egymástól, és az élek sem látszottak jól. Ezt visszajeleztem, és az MI megtalálta az okát is:

MI:

```MI
[...]
- Elütő színek: az előző javítás a kontrasztot a piros, zöld és kék csatornán külön-külön emelte. Ez eltolta az árnyalatokat: egyes színek sárgásabbak, mások lilásabbak lettek, ezért ütöttek el egymástól.
[...]
- Kontraszt: most csak a fényerőt módosítja, így a színek árnyalata nem változik.
[...]
```

Az egyik dia még így is rossz minőségű maradt, viszont a filmben szerepelt egy hozzá nagyon hasonló, jobb kép. Itt is az vált be, hogy mintát adtam:

Prompt:

```prompt
Az 5. dia még elég rossz minőségű. Használd a 27. diát mintának, ott szinte ugyanaz a kép, de jobb a minőség, ahhoz hasonló legyen
```

Az eredmény (így sem tökéletes de elfogadható):

<p align="center">
    <img src="Kepek/boribonmacko_eredeti.jpg" width="45%">
    <img src="Kepek/boribonmacko_ppt.png" width="45%">
</p>

### A képbe írt szöveg eltüntetése

A legtöbb munkát A következő film adta. Itt a szöveg nem a kép alatt, hanem a képen különböző pozíciókban, fekete dobozokban szerepelt, és a sorok egy része le is volt vágva.

Prompt:

```prompt
Legyen ez a következő film: https://onlinediafilm.hu/140/140.html. Itt sok helyen a képen szövegdobozban van a szöveg, azt kellene a háttér alapján valahogy kiszedni, és ugyanúgy alulra szövegdobozba másolni. Ráadásul sok helyen kicsit le van vágva a szövegből, nehezen olvasható
```

A levágott szövegeket az MI a betűk látható részéből, a rímekből és a szövegösszefüggésből meglepően helyesen egészítette ki, és felsorolta, mely diákat érdemes átnéznem. A szövegdobozok helyén viszont elmosódott, egyszínű foltok maradtak, én pedig azt szerettem volna, hogy ne látszon, hogy onnan hiányzik valami a képről. Ezután több körben próbáltuk javítani:

| Visszajelzésem lényege | Mit csinált az MI? | Mi maradt hibás? |
| --- | --- | --- |
| Ne csak egy téglalappal takarja le | A környező háttér mintáiból rakta össze a kitöltést | A folt sok helyen simább maradt a környezeténél |
| Javítsa a még látható foltokat | A környezet szemcséjét is átmásolta | Az eltakart rajzrészek továbbra is hiányoztak |
| Ne elmosás, hanem a rajz folytatása legyen | Megrajzolta az autó elejét, a kerekeket, a tájat | A rajzolt részek el voltak csúszva |
| El van csúszva a kiegészítés | Pixelenként lemérte a körvonalakat, a kerekekre ellipszist illesztett | Néhány dián látszott a téglalap, vagy pontatlan volt a rajz |
| Diánként felsorolt hibák (két körben) | Egyesével javította a 3., 6., 7., 11., 17. és 18. diát | Kisebb eltérések maradtak |

A fordulópontot ez a két prompt jelentette:

```prompt
nem elmosásokat szeretnék, hanem a háttér grafikájának kiterjesztését. Például a 6. és 16. dián az autónak az eleje és a kerék egy része hiányzik. a 41. dián is a táj hiányzik. Az összeset nézd át ilyen szempontból
```

```prompt
még mindig nem jó, ahol az autó elejét és kerekét kell kiegészíteni, ott el van csúszva a kiegészítés
```

Az utóbbira az MI a saját hibáját is megnevezte:

MI:

```MI
[...]
Mi volt a hiba: az előző körben szemmérték alapján rajzoltam, és a doboz széle körüli sávot is felülfestettem. Ezért a kerekek és a lökhárítók néhány pixellel arrébb folytatódtak, mint ahol a látható részük véget ért.
[...]
```

A 6. dia főbb állapotai:

![A csodaautó 6. diájának állapotai](Kepek/csodaauto_6.jpg)

A végeredményen a rendszámtábla, a lökhárító és a kerék is folytatódik. Közelről nézve azonban látszik, hol volt a doboz: a kerék alsó része más árnyalatú, és a doboz felső széle mentén egy vékony vonal is megmaradt. Egy ilyen feladatra egy képek célzott kiegészítésére (inpainting) való generatív modell valószínűleg alkalmasabb lett volna, ezt viszont itt nem próbáltam ki.

### Könyvfotók és szkennelt oldalak

Az online képekként elérhető verziókból való kiindulásnál több nehézséget nem tapasztaltam. A következő bemenet ötletem egy könyv befotózása volt. Első körben nagyon egyszerű változatban, mert a választott könyvben a kép és a hozzá tartozó szöveg külön oldalon volt.

Prompt:

```prompt
A "..." mappában vannak a következő filmhez a képek. A borító külön van, a többi képen jobb oldalról kell kivágni a képet, bal oldalról pedig a szöveget a diafilmhez. A sorrend a fájlnevek elején lévő szám alapján
```

Az MI minden fotón megkereste az illusztráció sarkait, perspektívakorrekcióval kiegyenesítette, a bal oldali szöveget pedig begépelte. A képek méretaránya más volt, mint a hagyományos diafilmnél, de így is elfért a szöveggel együtt a ppt-ben. Ez elsőre jól sikerült, nem kellett utólag javítást kérnem.

<p align="center">
    <img src="Kepek/boribonkutya_eredeti.jpg" width="45%">
    <img src="Kepek/boribonkutya_ppt.png" width="45%">
</p>

A következő könyvben, amit befotóztam, a szövegek már a képeken voltak elhelyezve, fedve azok egyes részeit. Kíváncsi voltam a korábbi problémás képkiegészítés után ezzel mit kezd. Az eredmény meglepően jól sikerült. Valószínűleg tanult az előző esetekből, és most a kiindulási kép is jobb minőségű volt. Az is segített, hogy a szöveg áttetsző háttérrel szerepelt, a lehető legkevesebbet takarva a képből.

<p align="center">
    <img src="Kepek/vilko_eredeti.jpg" width="45%">
    <img src="Kepek/vilko_ppt.png" width="45%">
</p>

### Diafilm videóból

A következő ötletem az volt, hogy Youtube videó alapján tud-e diafilm formátumot generálni. Kezdésnek egy hangoskönyv szerű videót választottam, ahol az eredeti könyv statikus illusztrációi váltják egymást, viszont folyamatosan átúszva a képen. A szöveg csak a hangsávból, illetve a hozzá generált feliratból elérhető.

Prompt:

```prompt
Videóból tudsz diafilmet csinálni? A nehézség, hogy folyamatosan úszik a kép belenagyítva az eredeti statikus illusztrációkon, ebből kellene összerakni az egész képeket. A szöveget pedig a hangsávból kell felismerni. https://www.youtube.com/watch?v=xuRHNJR08lY
```

Az MI először leírta, hogyan csinálná, milyen programok kellenének hozzá, és engedélyt kért a letöltésükre (yt-dlp, ffmpeg). A szöveghez végül nem kellett beszédfelismerés, mert a videóhoz volt automatikus magyar felirat. Ezt a letöltőprogram nem tudta lekérni, ezért az MI a beépített böngészőjében nyitotta meg a videót, és onnan olvasta ki. A gépi felirat hibáit is felismerte és javította (pl. „Elmulldozott” helyett „ámuldozott”, „Bizonykadta” helyett „bizonygatta”), a kétes helyeket pedig felsorolta.

A képekhez kiszámolta, hogyan mozog és nagyít a kamera két egymást követő kocka között, így a jelenetváltásokat is megtalálta, és egy-egy jelenet kockáiból állította össze a teljes illusztrációt. Két dia viszont elmosódott lett:

Prompt:

```prompt
a 9. és 12. dia elmosódott, ezt javítsd
```

MI:

```MI
[...]
Mi volt a hiba: a videókockák élesek voltak, a hiba az összerakásban volt. Az összerakó minden képrészt több egymást követő kocka átlagából állított elő. A kamera mozgása miatt ezek a kockák pár tized pixellel elcsúsztak egymáshoz képest, így az átlag elmosódott.
[...]
```

A javított változatban minden képrész egyetlen kockából származik:

![Teljes kép összerakása videókockákból](Kepek/dani_osszerakas.jpg)

Később találtam olyan diafilmeket videó formában, amelyek illusztrációi jobb minőségűek voltak, ezért néhánynál kértem a meglévő képek cseréjét a videó alapján. Ez már nem okozott semmi gondot az MI-nek.

Egy példa:

<p align="center">
    <img src="Kepek/mazsola_eredeti.jpg" width="45%">
    <img src="Kepek/mazsola_jobbkep.png" width="45%">
</p>

Az utolsó videós kihívás az volt, hogy olyan mesefilmből készítsen az MI diafilm formátumot, ami nem statikus képeket tartalmaz, hanem végig animált. Plusz nehézséget okozott még, hogy nem volt felirat, ezért beszédfelismerő szoftvert is kellett használnia. Nem mondtam semmit arról, hogy miről szól, mindent neki kellett kitalálnia.

Prompt:

```prompt
Egy újabb diafilmet szeretnék youtube videóból (https://www.youtube.com/watch?v=jJsRPqrVhiY) viszont itt nem statikus képek váltják egymást, hanem végig animáció van. Próbálj meg megfelelő képkockákat találni a szövegekhez, megfelelő pillanatban kivágni, hogy ne legyenek elmosódva. Nincs felirat sem, beszédfelismerővel kell dolgoznod. A mese 0:30 másodpercnél kezdődik.
```

MI:

```MI
[...]
Szöveg: A Whisper helyben írta le a beszédet. Átfedő, rövid szakaszokban futtattam, mert egyben futtatva a zenés résznél elakadt. A helyesírást, a párbeszédeket és a neveket javítottam (a neveket a stáblista alapján).

Képek: Minden mondat időszakából három éles, kevés mozgású képkockát vágtam ki, és ezekből választottam szemre. Nem maradt átúszásos vagy elmosódott kép. A képeken nem javítottam, a viharos jelenetek az eredetiben is sötétek. A 21. dián (futás) az előtér nádja az eredetiben is életlen.

Szöveg nélküli diák: A nyitó- és a záródián kívül 11 ilyen van (20–23., 43–45., 48–51.). Itt a filmben sincs beszéd, csak cselekmény: futás, felszállás, zuhanás. Szöveget nem találtam ki hozzájuk; ha nem kellenek, törölhetők.
[...]
```

Egy 7 perces videó feldolgozása kb. 30 percig futott. Az eredmény meglepően jól sikerült, bár kellett még néhány módosító prompt az első verzió után. Először nagyon sok részre aprózta az egészet, több, mint 60 dia lett, és a legtöbbnél rövid szöveg, vagy egyáltalán nem volt szöveg, ahogyan a válaszban is kiemelte. Emiatt is volt nehéz dolga ezzel a videóval, hiszen egy animált mesében sokszor csak a képen látszik a történés, nincs narráció.

Kérésre lefelezte a diaszámot, és megkértem arra is, hogy a szöveg nélküli diákhoz írjon ő a képeken látható történésről a többi szöveg stílusa alapján. Négy darabhoz volt erre szükség, és ezek is jól sikerültek.

Prompt:

```prompt
van pár dia, ahol nincs szöveg. Ha a videóban nincs ott hang, a történést vagy a képet leíró szöveget találj ki a mese stílusát megtartva, és írd oda
```

Példa:

![Vilkó dia önálló szöveggel](Kepek/viharsarkany_AIszoveg.png)

Ezután már csak az hiányzott, hogy -akár egy könyvben- a párbeszédekhez oda legyen írva, hogy ki mondta az adott szöveget, hiszen a videóban mindenki a saját hangján beszélt, nem volt külön narrálva.

Prompt:

```prompt
Amikor valamelyik szereplő beszél, egészítsd ki a szövegben úgy, mintha egy könyvben szerepelne. A mondat végén legyen ott, hogy ki mondta/kérdezte/kiáltotta stb.
```

MI:

```MI
[...]
Kész: az A_viharsarkany.pptx párbeszédei most úgy olvashatók, mint egy könyvben. A kimondott szavakon nem változtattam, csak azt tettem hozzá, hogy ki és hogyan mondta. Egy dián belül minden új beszélő új sorban kezd. Az érintett diák a 14–20. és a 26–30.; a feliratok mindenhol elférnek, legfeljebb háromsorosak.
[...]
```

Ezt is egész kreatívan megoldotta az MI, választékos kifejezéseket használt (pl. dicsekedett, nevetett, győzködte stb.) Azt is helyesen felismerte, amikor a szereplő csak gondolta az adott mondatot, a szájmozgás hiánya alapján.

Példák:

<p align="center">
    <img src="Kepek/viharsarkany_narracio1.png" width="45%">
    <img src="Kepek/viharsarkany_narracio2.png" width="45%">
</p>

### Galéria alkalmazás

Amikor már több prezentáció volt a mappában, szerettem volna hozzájuk egy kezelőfelületet. Itt először csak tanácsot kértem:

Prompt:

```prompt
Szeretnék egy felületet, ahol egy mozaikos elrendezésben látható az összes prezentáció indexképe, és rákattintva megnyílik az adott ppt. Milyen technológiával lenne a legcélszerűbb? Később, ha új diafilmek kerülnek a mappába, automatikusan rá kéne kerülnie a felületre
```

MI:

```MI
A kis PowerShell-alkalmazást javaslok (WPF ablak), amit egy asztali parancsikonnal indítasz. Sem telepítést, sem szervert nem igényel, és mindig naprakész.
[...]
- Statikus HTML-oldal: szépen néz ki, de böngészőből egy helyi .pptx-et nem lehet közvetlenül PowerPointban megnyitni, általában letöltésként kezeli.
[...]
```

A PowerShell alkalmazást választottam. Az MI megírta a szkriptet, parancsikont is létrehozott hozzá, valamint egy külön .txt fájlban eltárolta a ppt-khez tartozó diafilm címeket, amik megjelennek az indexképek alatt. Ha itt nincs megadva külön cím, akkor a fájlnév jelenik meg. Az ezután általa generált új ppt-khez kérdés nélkül frissítette ezt a címlistát is.

Később megkérdeztem, hogy meg tud-e nyílni egy prezentáció egyből diavetítésben. Két megoldást is mutatott (.ppsx formátum, illetve a PowerPoint `/S` indítási kapcsolója), és az utóbbit építette be a galériába: bal kattintásra vetítés indul, jobb kattintásra pedig szerkesztésre is meg lehet nyitni a fájlt.

![Galéria](Kepek/galeria.png)

### Skill létrehozása

Mivel ekkorra már sokféle bemenetre volt bevált eljárás, szerettem volna ezt máskor is használni anélkül, hogy le kelljen írnom, mit szeretnék kimenetként.

Prompt:

```prompt
Hozz létre egy AI skillt erre a diafilm létrehozásra, amely a korábbiakhoz hasonló bemenetek alapján a ppt kimeneteket megcsinálja. Lehessen megadni, hogy kér-e a felhasználó képminőség javítást
```

A skill egy mappa, amelyben egy leírófájl (`SKILL.md`), a használt szkriptek, a sablon és a részletesebb útmutatók vannak. A leírásba az MI a beszélgetésben kiderült igényeimet is belefoglalta, például a betűtípust, az áttűnés idejét, a szöveg begépelésének szabályait, és azt, hogy a szövegdobozt nem elég letakarni. A szkripteket korábbi filmeken próbálta ki, és közben két hibát javított is bennük.

Bár kértem, hogy a skill mindig kérdezzen rá, hogy kérek-e képjavítást, ezt néha nem tette meg. Ha többször használtam a skillt, és mindig kértem, volt, hogy egy következő használatnál nem kérdezett rá, hanem automatikusan alkalmazta.

A későbbiekben, ha újfajta feladatot adtam a diafilmek kapcsán és nem a skillt használtam, mindig megkérdezte, hogy frissítse-e a skillt is. Ezzel a legtöbb esetben éltem is.
