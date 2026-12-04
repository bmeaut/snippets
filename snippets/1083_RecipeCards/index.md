---
layout: default
codename: RecipeCards
title: "Recept kártyák készítése"
tags: recipe cards image
authors: Hartmann Ábel
---


# Recept kártyák készítése

Az elkészült recept kártyákon látható receptek valódiak, általam kipróbált, legalább évente főzött mexikói ételek és kiegészítők, érdemes őket kipróbálni:
[mexikoi_receptkartyak_allo.zip](resource/mexikoi_receptkartyak_allo.zip)
[mexikoi_receptkartyak_fekvo.zip](resource/mexikoi_receptkartyak_fekvo.zip)

## Motiváció

Az általam kipróbált, feljegyzett és már bizonyított étel receptjeim két hleyen fellelhetők, egyrészt papírfecnire felírva egy füzetben, másrészt a telefonomon, jegyzetként.
Ezen megoldások sem keresés tekintetében, sem egyszerű hozzáférhetőség tekintetében nem kielégítőek, ráadásul akár könnyedén el is veszthetem őket.
Emiatt szeretném őket egy egységes kinézetű, jól strukturált receptkártyák formájában tárolni, amelyeket tetszés szerint ki is nyomtathatok, ha kell.

A terv az, hogy valamely egyszerű AI eszköz segítségével tervezzünk egy receptkártya arculatot, csupán a recept szöveges leírását megadva, mint bemenet, majd ha a kísérlet sikeres, készítsünk rá skillt, hogy a későbbiekben is bővíthessük újabb receptekkel az állományt.

## Recept kártyák fejlesztése

A nyomtathatóság szempontjából mérlegelnünk kell, mekkora recept kártya lenne praktikus. A jó kompromisszum számomra, ha A6 méretűek a kártyák, amely ugyan nagyobb egy post-itre írt jegyzetnél, de biztosan olvasható marad, ezzel együtt pedig nem túl nagy, hogy ne férne el a konyhaasztal szélén.

Ezen kívül érdemes megfogalmaznunk néhány szempontot, amely mentén a tervezésnek történnie kell a jó eredmény elérésének érdekében.

- A jegyzeteim szövege már kellően tömör, ezeken ne essen változás.
- A mértékegységek legyenek egységesítve, ha a jegyzetekben rosszul szerepelnének (főleg mindenféle imperial mértékegység).
- Legyen könnyen olvasható, ergonomikus a kártya, legyen ellátva illusztrációval, de a szövegen legyen a hangsúly.
- Az étel típus kategóriájához, karakteréhez illő stílusú legyen a kártya.
- Legyen a kártyákhoz hátoldal.

### *Előkészületek*

A specifikációk önmagában nem elegendőek, össze kell szedni a recept jegyzeteket is, amelyekből a kártyákat szeretnénk elkészíteni. A fejlesztés céljából a mexikói étel recept jegyzeteimet választottam. Az összegyűjtött jegyzeteket egységes formában egy .txt fájlba gyűjtöttem, egymás után, ezt a szöveges fájlt fogjuk csatolni a prompt mellé, mint bemeneti információ.
Nézzübk egy recept példát a .txt tartalmából:
```
### 5. Salsa verde
* **Hozzávalók:**
  - 150-200 g tomatillo
  - 1 db jalapeno
  - 1 gerezd fokhagyma
  - ½ közepes vöröshagyma
  - 10 g korianderzöld
  - ½ lime leve
  - só
* **Elkészítés:**
  - Főzd a tomatillót és a jalapenót forró vízben 12-15 percig (opcionálisan a hagymát és fokhagymát is főzheed).
  - Turmixold össze a korianderzölddel együtt botmixerrel vagy turmixgéppel homognre.
  - Ha túl sűrű, adj hozzá a megmaradt főzővíből.
  - Ízlés szerint sózd és limeozd.
```

Természetesen a specifikációk alapján el kell készíteni a megfelelő utasítást is. Gyors megoldásként elsőként a ChatGPT-t vettem igénybe, aztán a Google NotebookLM-mel próbálkoztam, végül, a Claude AI segítségével találtam a végső megoldásra.

### *Prompt*

```
Szerepkör:
Receptkártyákat tervező grafikus vagy, aki jól ért az illusztrációk készítéséhez is. A feladatod, hogy a megadott szöveges csatolmányban lévő 'Mexikói Receptek' receptjeit receptkártyákként alkosd újra, hogy azok könnyebben használhatók legyenek a főzés során.
Szabályok és Irányelvek:

* Tömörség: Tartsd meg a pontos utasításokat, amik a recept leírásoknál vannak, ne bűvítsd ki azokat önkényesen
* Mértékegységek: Ha maradt nem SI mértékegység a receptjegyzeten (pl. oz, cup, pound), konvertáld át SI megfelelőjére. Az SI mértékegységek mellett használhatók az evőkanál (ek. / tbs), a teáskanál (tk. / tsp), valamint a darabszám szerinti mennyiségek.
* Elrendezés és olvashatóság: A receptkártyák legyenek könnyen olvashatók és ergonomikusak. A „Hozzávalók” szekciót és a „Leírás” részt szigorúan meg kell különböztetni egymástól, de azok ne essenek szét.
* Illusztrációk: Mindegyik receptkártyán szerepeljen illusztrációként egy kép a hozzá tartozó elkészült ételről.
* Vizuális stílus: Minden receptkártya háttere tartalmazza a mexikói nemzeti színeket, de legyen ergonomikus: a háttér jól különüljön el az illusztrációtól és a szövegtől (akár csökkentett alpha / átlátszósági értékkel keverve). A szöveg betűtípusa legyen jól olvasható, semlegesebb típusú, amely szépen illeszkedik a kártya illusztrációihoz.
* Formátum és méret: A kártyák méretét és felbontását úgy alakítsd ki, hogy azok biztosan alkalmasak legyenek A6 méretű lapra való kinyomtatásra. A kártyák tájolása legyen egységes (vagy mind álló, vagy mind fekvő – te döntöd el, melyik a praktikusabb).
* Hátoldal: Opcionálisan tervezz hátoldalt is a kártyák számára.
```


### *ChatGPT megoldás*

Kétféle megoldást kaptam, először egy előnézeti verziót, amely képként menthető receptkártya készelet. Ezzel az a probléma, hogy túl nagyok a képek, emiatt kevés hely marad a leírásnak és a leírás önkényesen még tömörebb lett, mint a sajátom, ami így információvesztéssel jár, ráadásul a képek, a design igencsak AI slop érzetűek, személy szerint nem tetszik.

![Dashboard kezdőképernyő](image/gpt_1.png){width=720}

A másik verzió a nyomtatható méret, itt a feliratok az eredetiek maradtak, az elrendezés viszont nem használja ki jól az üres helyeket, emiatt élőben feleslegesen kicsik maradtak a betűk, ráadásul ugyanazok a kevésbé szép képek lettek használva.

![Dashboard kezdőképernyő](image/gpt_2.png){width=320}

Első megoldás gyanánt, recept archiválásra nem rossz, de rendes recept kártyaként nem használnám a konyhában.

### *Gemini Notebook (NotebookLM) megoldás*

Ebben az esetben a recepteket összegyűjtő .txt a feltöltött dokumentum, amin az AI alkalmazásnak dolgoznia kell, de az utasítás szövege ugyanaz.

Ezúttal nyomtatható weboldal modulokként kaptam meg a receptkártyákat, fekvő formátumban. Nagyon tetszik a design, nagyon tetszenek az apró kiegészítő featureök, amelyek jelzik az étel csípősségét. Az egyetlen gond a megoldással az, hogy az elkészítési útmutató részek teljes eléréséhez a weboldal modulon görgetni kell, és a nyomtatási nézetben is csak az aktuálisan görgetet állapot jelenik meg, így hiába kiváló a receptek archiválására, valódi recept kártyának nem megfelelő.

![Dashboard kezdőképernyő](image/notebook_1.png){width=480}

Éppen ezért megpróbáltam további utasításokkal finomítani a megoldást.

USER:
```
Alakítsd úgy az elrendezést, hogy jobban hasznosuljon a kártyák szabad mezeje, ne legyen olyan, hogy a recept leírás esetén görgetni kelljen, mert így nem nyomtatható ki a teljes instrukció egy kártyán. 
A kártyákat úgy prezentáld a számomra, hogy könnyedén ki tudjam őket nyomtatni. Az illusztrációs rajzok lehetnek nagyobbak a kártyákon, ha elférnek.
```

Ennek hatására kaptam egy második, álló formátumú megoldást.

![Dashboard kezdőképernyő](image/notebook_2.png){width=480}

Ezzel a javított megoldással már egészen elégedettek lehetünk, ugyan hátlap tervet nem kaptunk, de nyomtatható, a kinézet letisztult és ergonomikus.
Egyedüli kritikám, hogy a design itt sem maximálja a betűméret lehetőségeit, A6-os mérteben, attól tartok, túl aprók lennének a leírások.
Egyelőre próbálkozzunk még más eszközzel is.

### *Claude megoldás*

#### Első iteráció

Próbáljuk ki a Claude Artifacts Design eszközét a feladat megoldásához.
Az előzőekhez hasonlóan feltöltöttem a receptkártyákat tartalmazó .txt-t és ugyanazt a utasítást hívtam.

Ennek hatására egy szép letisztult designt kaptam, fekvő és álló formátumban is, a szöveg nem változott, és eléggé ki van használva a hely, hogy a betűméret a legnagyobb legyen. Ráadásul hátlap tervet is kaptunk a kártyákhoz. Ráadásul a Claude Artifact eszköz mentén kézzel is szerkeszthetjük utólag az elkészült terveket. Az eredménnyel elégedettek lehetünk.

![Dashboard kezdőképernyő](image/claude_2.png){height=320}![Dashboard kezdőképernyő](image/claude_4.png){height=320}

![Dashboard kezdőképernyő](image/claude_1.png){height=480}![Dashboard kezdőképernyő](image/claude_3.png){height=480}

#### Skill készítés

Mivel számomra eddig ez a megoldás nyújtotta a leghasználhatóbb eredményt, ebből szeretnék skillt készíteni. Ehhez a Claude /skill-creator eszközét használhatjuk.

USER:
```
/skill-creator  készíts új skillt abból, hogyan készítetted a legutóbbi álló, illetve fekvő formátumú recept kártyákat. 
Külön skill legyen az álló receptkártya, illetve külön skill a fekvő formátumú receptkártyak készítése. 
A skill tartsa meg ezt a formátumot amit a hálaphoz, előlaphoz alkalmaztál, később bővíthetők legyenek a receptkártyáim új példányokkal, illetve ha más nemzet receptjeit akarnám kártyává tenni, a stílust ugyanúgy tartsd meg, csak a mexikóhoz köthető színek és elemek cserélődjenek ki.
```

A skill elkészült, a Claude mutatott validáció gyanánt néhány teszt recept kártyát, magyaros ételekről, így úgy döntöttem, ezek alapján megbízhatunk a skill tudásában.

![Dashboard kezdőképernyő](image/claude_7.png){width=640}
![Dashboard kezdőképernyő](image/claude_8.png){width=480}

Eredményül két külön skillt kaptunk, egyet az álló, egyet a fekvő tájolású kártyákhoz.

#### Receptkártyák bővítése új recepttel

A létrehozott skillek igazán akkor állják ki a próbát, ha a meglévő receptjeinket könnyedén bővíteni tudjuk.
Ehhez egy escabeche receptet csatoltam az előzőekhez hasonló, de külön .txt-ben és a következő utasítást adtam.

USER:
```
/receptkartya-a6-allo /receptkartya-a6-fekvo
bővítsd a mexikói receptkártyáimat, készíts álló és fekvő verziót a csatolt escabeche.txt recept jegyzetből.
```

Ez az alig két soros prompt elegendő volt ahhoz, hogy a következő eredményeket kapjam egy olyan receptre, ami rengeteg összetevőt és utasítást tartalmaz ahhoz, hogy egyetlen oldalra könnyedén ráférjen.

![Dashboard kezdőképernyő](image/claude_5.png){width=720}
![Dashboard kezdőképernyő](image/claude_6.png){width=640}

Az eredeti megoldások, amelyekből a skill is készült, mind egyoldalas receptek voltak, ennek ellenére kifogástalan designt kaptunk egy olyan recept kártyaként való megvalósítására is, amely leírása nem férne rá egy oldalra.
Megmaradt az ergonómia és a kellő nagyságú betűméret, és se az illusztráció, se a háttér, se a színek nem viszik el a fókuszt a leírásokról.
Az új escabeche recept stílusa tökéletesen illeszkedik a korábbi mexikói receptek sorába.

## Tanulságok

- A cél az volt ugyan, hogy automatizáljuk a recept kártyák készítését, főleg a kézzel való szerkesztést, de azt meg kell jegyezni, hogy a recepteket nekünk kell összegyűjtenünk, nekünk kell kipróbálnunk, nekünk kell a leírások szövegét úgy megfogalmaznunk tömören, hogy abból később felidézhessük az elkészíteési folyamatot. Az útóbbi azért is nem automatizálható AI segítséggel, mert az AI nem ismeri a saját intuícióinkat, így hiába nyújtana tényleg egy optimális tömör megoldást a szövegre, vannak olyan apró részletek, szókapcsolatok a receptben, ami nem tűnik elsőre fontosnak, mégsem szabadna kihagyni.
- Maga a grafikus tervezés mindhárom esetben sokkal jobb és gyorsabb volt, mint amelyet magam kézzel valaha el tudnék készíteni. Az, hogy melyik tetszett jobban, ízlés kérdése. Ezen túl persze a fontos technikai kritériumokat, mint üres helyek kihasználtsága vagy a betűméret, ellenőriznünk kell.
- Miután született egy jó megoldás, és skill is készült belőle, megállapíthatjuk, hogy ezentúl bármilyen recept jegyzetünk van, majdhogynem vakon megbízhatunk a skill teljesítményében, a tesztek alapján, amire igazán szükségünk van, azon szempontok mentén nem fog hibázni.
- Eddig nem volt róla szó, de ne menjünk el végül amellett sem, hogy a kész ételről nem közöltünk a nevén kívül semmilyen információt, és hogy milyen összetevőjében hangsúlyos, az AI mégis kiválóan visszaadta a képi illusztráció által az étel főbb jellemzőit a saját grafikáin.