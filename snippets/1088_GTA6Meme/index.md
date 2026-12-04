---
layout: default
codename: GTA6Meme
title: "GTA VI Meme készítése"
tags: gta6 meme image
authors: Hartmann Ábel
---


# GTA VI meme készítése

## Motiváció

A GTA 6 konzol játék már a fejlesztése idején önmaga paródiájáva tette magát a megjelenésének folyamatos késleltetésével.
Először a késéssel és az örökkévaló várakozással kapcsolatos memek jelentek meg, majd később, amikor már közel volt a megjelenés, és megjelentek a trailerek, az előző GTA játék megjelenéssel való összehasonlítások kezdtek dominálni, kihangsúlyozva, hogy mennyi idő eltelt és milyen sok változás vagy épp milyen kevés változás történt a két időpont közt.

Erre a vonatra felülve szeretnénk saját memet készíteni, mégpedig a tanszéki robotikai eszközeinkban való bővülést felhasználva.
Tegyük fel, hogy nincs semmilyen előismeretünk képszerkesztő szoftverekkel, nem is szeretnénk telepíteni egyet sem, hanem megpróbáljuk megoldani a feladatot kizárólag AI eszköz segítségével.
Annyit feltételezhetünk, hogy a képi utómunkában rendelkezünk ismeretekkel, az alapvető fogalmakkal tisztában vagyunk.

## GTA VI meme fejlesztése

A gyakori GTA V vs. GTA VI összehasonlító memet szeretnénk megvalósítani, amikor bal oldalon egymás alatt helyezkedik el a GTA5 és GTA6 logo, mellettük, a jobb oldalon párhuzamba állítva pedig a saját fotóink. A fotók tartalma kétféle robot lesz, egyik, ami régóta megvan és egy nagyon egyszerű működésű differenciális hajtású robot készletből összeépíthető, a másik pedig egy nagy mobil robot platform egy rászerelt kollaboratív robotkarral, kamerával, 32 sugaras LIDAR szenzorral, sokkal komolyabb megjelenéssel, mint a kis robot készlet.

### *Előkészületek*

Ahhoz, hogy az összehasonlítás jól sikerültjön, olyan helyszínt kerestem, ahol semleges a környezet, és mindkét robotot lefotózhatom ugyanott. Ehhez az egyik labor szobát választottam, és el is készítettem a két képest, hasonló szögből, hasonló háttérrel. Ezek fognak szolgálni bemenetként, az utasítás mellett.

![Dashboard kezdőképernyő](image/gta_0.jpg){width=640}![Dashboard kezdőképernyő](image/gta_1.jpg){width=640}

A képeket önmagukban előszerkesztettem egy kis mértékben, de ez csak arra jó, hogy a kinézetük kiegyenlített legyen a későbbi szerkesztésekhez.

A meme elkészítéséhez ezúttal egyszerűen a Google Gemini webes alkalmazását választottam.

### *A képszerkesztés folyamata*

Az egyedüli csatolmány a két általam készített fotó, amelyek mellett a következő utasítással éltem.

USER:
```
Create the common GTA5 vs GTA6 comparison meme using the attached images. 
Image 1 is a new robot we have with a robotic arm attached to its back, and image 2 is an old small robot.
You can edit any images together, generate extension images for meme, you can crop, size my own images too, but do not modify my uploaded images in terms of actual content, use them as they are, real photos.
For a single meme, at least one of the uploaded images must be used.
```

MI:
![Dashboard kezdőképernyő](image/gta_2.webp){width=640}

A kapott eredmény egyáltalán nem szörnyű, de nem az, amit elképzeltem. Maga a szöveg túl didaktikus és túl sokat takar a fotókból.

A következő kiegészítésekkel éltem:

USER:
```
Refine meme creation avoiding any texts on the images
```

MI:
![Dashboard kezdőképernyő](image/gta_3.webp){width=640}

Ezúttal a kép láthatósága javult, de úgy tűnik alulspecifikáltam a feladatot, a Gemini magától nem jött rá, hogy nem a szöveges memet szeretném látni.
Ennek ellenére egyébként javította a képek láthatóságát, ha ez a formátum lett volna a cél, az eredmény nem is rossz, a szöveges kiegészítés miatt nem is lenne muszáj tovább szerkeszteni a fotókat.

Továbbra is ragaszkodtam az eredeti tervhez, ezért megpróbáltam pontosítani a specifikációt.

USER:
```
Think of 4 sections of the image:
- top left: GTA5 logo or cover
- top right: small robot by the release of GTA5
- bottom left: GTA6 logo or cover
- bottom right: big robot today
```

MI:
![Dashboard kezdőképernyő](image/gta_4.webp){width=640}

Ezúttal koncepció, az elrendezés megfelel, viszont a generált, GTA5 és GTA6 játékokat szimbolizáló referenciák egyáltalán nem megfelelőek. Egyrészt nem szép a különböző margó, másrészt a GTA6 rész kimondottan hallucináció.
Biztos ami biztos, próbáljuk elhagyni a borítókat és csak a logo szerepeljen!

USER:
```
instead of covers only use logos
```

MI:
![Dashboard kezdőképernyő](image/gta_5.jpg){width=640}

Ezzel a lépéssel a z elrendezés és a tartalom megfelelő. Egyetlen javítandó dolog maradt hátra, mégpedig az, hogy az élénk színű, kontrasztos logokhoz passzoljon a fotók expozíciója is, ne tűnjenek azok túl sötétnek.
Ezt a következő utasítással igyekeztem elérni.

USER:
```
Keep the last edit but adjust the exposure of the real photos only to fit better to logos on the left side
```

MI:
![Dashboard kezdőképernyő](image/gta_6.jpg){width=640}

Ez az utasítás láthatóan nem vezetett eredményre, valószínűleg a Gemini átlagot vont a logok teljes ábrájának fényességéből, ami a fekete mezőket is tartalmazta, ez alapján nem a fényes részekhez igazodtak a fotók, és még sötétebbekké váltak, mint voltak.
Tovább kellett próbálkoznom, nagyjából ugyanazt az utasítást adtam, mint legutóbb, egy apró kiegészítéssel.

USER:
```
Keep the last edit but adjust the exposure of the real photos only to fit better to light parts of the logos on the left side 
```

MI:
![Dashboard kezdőképernyő](image/gta_7.jpg){width=640}

Ezúttal a fényesség már sokkal jobban passzol a logokhoz, talán túl erős is a kontraszt, de meg kell vizsgálni, hogyan mutatna jól telefonon. Ez a verzió már egy jó választás, ha publikálni szeretnénk, de a biztonság kedvéért készíttettem egy olyan verziót, amin ehhez képest egy kicsit visszább lett véve az expo.

USER:
```
keep the last design but decrease the exposure by quarter stop only for the real photo parts
```

MI:
![Dashboard kezdőképernyő](image/gta_8.jpg){width=640}

Ezzel most már sikerült elérni esztétikailag is azt a minőséget, amelyet eredetileg szerettem volna megvalósítani. Publikálásra a legutolsó kettő eredmény egyike érdemes.


## Tanulságok

- Az ilyen jellegű szerkesztéshez láthatóan nem elég csak nagyjából leírni az igényeinket, a Gemini nem érzett rá magától, hogy pontosan mit szeretnénk alkotni.
- A szükséges specifikációkhoz hozzátartozik az elrendezés és a felhasznált elemek pontos definiálása is.
- A fotók előzetes bizonyosan terhet vett le az AI általi szerkesztés folyamatáról, ugyanis enélkül nemcsak az expozíciós értékeket, de a kontúrosítást, kontrasztot, stb. is nekünk kellett volna utasítanunk.
- Észrevehető, hogy a jó utasításokhoz elengedhetetlen a képszerkesztési lehetőségek szakszerű ismerete, így kérdéses, hogy mennyire gyorsítja meg a folyamatot valójában az efféle módszer. Az összeillesztés, logo generálás részét mindenesetre biztosan gyorsítja.