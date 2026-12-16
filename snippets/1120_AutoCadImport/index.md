---
layout: default
codename: AutoCadImport
title: AutoCadAI – fejlesztési esettanulmány integrált VS Code agenttel
tags: snippets mieset
authors: Pigler András
---

# AutoCadAI – fejlesztési esettanulmány integrált VS Code agenttel

Egy AutoCAD DXF-fájlokat betöltő, megjelenítő, majd később azok tartalmáról kérdésekre válaszoló desktop alkalmazást szerettem volna készíteni. A fejlesztés során a VS Code-ba integrált MI-agentet használtam tervezésre, fejlesztésre, hibakeresésre és dokumentálásra. A projekt során Copilot fusiont használtam, ami automatikusan a gpt-5.6-luna agentet használta.

## Tanulságok

- A nagyobb ötletet érdemes először pontosítani, majd kisebb, ellenőrizhető fejlesztési feladatokra bontani.
- A képernyőkép segít az MI-nek megmutatni a renderelési hibát, de egy kisméretű, reprodukálható (DXF) teszt fájl és a hozzá tartozó várt geometria (eredmény) még jobb hibakeresési alapot ad.
- Az olyan visszajelzések, mint „még mindig rossz”, jelzik, hogy a megoldás nem megfelelő, de önmagukban nem határozzák meg a következő javítás alapját és az elvárt működést. Így az ilyenekre épülő javítás is felemás eredményeket adott.
- A VScode agents módjában a checkpoint helyreállításra való, míg a fork alternatív megközelítés kipróbálására, önmagában mindkettő hasznos, de egyik sem helyettesíti a Git-et vagy a külön worktree-t.

## A munkafolyamat tanulságos részletei

A fejlesztési folyamat során 3 szempont alapján kértem értékelést az egyes promptokról az MI-től, az egyes témakörök 1-től 5-ig terjedő pontszámot kapnak:

- **Cél egyértelműsége (Clarity)**: felismerhető-e, hogy mi legyen a kívánt eredmény?
- **Kontextus (Context)**: rendelkezésre áll-e a döntéshez vagy hibakereséshez szükséges háttér?
- **Ellenőrizhetőség (Actionability)**: megadható-e objektív módon, hogy a megoldás működik?

### Projektindítás és a kezdeti felület

Az első meghatározóbb prompt:

```text
Build an application that can read AutoCAD drawings, display DXF files, and eventually answer questions such as the glass area of a building.
```

**MI:** Felajánlott lehetőségeket, a konkrét alkalmazás környezet kiválasztására. **Ratings:** Clarity 4/5, Context 4/5, Actionability 3/5. 

Ebből a promptból az ellenőrizhetőség hiányzott leginkább, vagyis, a működő projektváz jó első mérföldkő, de a „DXF támogatás” nem egyetlen funkció; az entitásokat és azok tesztjeit külön kellene specifikálni. Elsősorban, hogy milyen DXF fileokat szeretnénk betölteni, azokban milyen geometria van, csak vonalak, vagy komplexebb körök is?
A DXF file az AutoCad egy sajátos exportformátuma, ami a konkrét vektor geometriát írja le soronként, pl. line honnan hova. Ezek rendelkezhetnek extra tulajdonsággal mint pl. blocknév (ha részei egy blocknak), groupnév (hasonlóan mint a block). 

### A renderelési hibák és a visszajelzési ciklus és reprodukálható DXF-teszt létrehozása

A fejlesztés során a UI létrejötte könnyen ment, utána az első nagyobb akadály a megjelenítés volt. Megjelenítéshez python ezdxf parser után Win2D vektorgrafikus részét használtam, valahogy így: WinUI 3 / C# -> Python worker -> ezdxf -> normalized JSON -> Win2D.
Viszont az első próbálkozások során elég sok hiba rajzolódott ki, hiányzó alakzatoktól kezdve olyanokig, amik teljesen rossz helyen voltak. Ezekre először az alábbi promptokat adtam, az alábbi eredményekkel:

```text
These triangular lines are still incorrect, also clicking the labels button
doesnt do anything
```
![](image/img2.png)

```text
The triangles are gone but during rendering there are still problems also it
seems that it doesnt render all the objects
```
![](image/img4.png)
Majd:

```text
It looks more accurate, but the UI now started lagging as well there are some
shapes still out of place and repeating
```
![](image/img5.png)

**MI:** A kimeneteken látszik, a rajz jelentősebb része rendben volt, azonban bizonyos annotációkhoz tartozó elemek rajta maradtak. A kezdeti javítások során módosult a geometria kezelése, a block insert feldolgozása és a Win2D rajzolási cachet is elkezdte alkalmazni a jobb futás érdekében. Azonban a megjelenítés még mindig nem volt tökéletes.

**Ratings:** Clarity 3/5 for individual visual reports, Context 4/5 when screenshots were supplied, Actionability 3/5.

**Tanulság:** Ilyen fajta vizuális hibánál érdemes a prompt mellé megadni a tesztfájlt, lépéseket, és az elvárt eredményt. Nagy segítséget jelentett egy kisebb, könnyen kezelhető rajz, ahol minden típusú elem szerepel egyszer és könnyen tesztelhető, ezt az alábbi prompttal kaptam meg:

```text
Can you generate a smaller dxf file which contains all of the shapes that were
listed so that we can test on that
```

**MI:** Egy kisméretű entitásbemutató DXF fájlt legenerált, amiben a dimension értékek ellenőrizhetővé váltak, például 120, 80 és 69,4622 egység. A tesztfájlt azonban többször javítani kellett, mert egyes entitások kezdetben hiányoztak vagy rossz dimenzióértéket adtak. Ezért az agent által létrehozott tesztfájlt is ellenőrizni kell a worker kimenetén nem elegendő pusztán létrehozni.

![](image/img3.png)

### Az annotációkapcsoló hibája - egy jó példa

Az annotációknál már ezt a tesztfájlt használtam kiegészítve extra annotációkkal a jobb tesztelhetőség miatt, ennek a program futtatása során betöltött kimenetét csatoltam az alábbi prompthoz:

```text
This is the current, when pressing show annotations nothing happens
```

**MI:** A checkbox állapotváltozása nem törölte a már létrehozott Win2D geometria-cache-t. A cache ürítése és újraépítése után már működött.

**Ratings:** Clarity 5/5, Context 5/5, Actionability 5/5.

A UI-vezérlő kódjának javítása és a funkció tartalmi ellenőrzése külön feladat. A tesztnek olyan rajzot kell használnia, amelyen a kapcsoló bekapcsolásakor valóban megjelenik valami és azt ellenőrizni is tudjuk, erre volt hasznos az előbb generált teszt DXF.

### Összegzés

Az AutoCadAI fejlesztési folyamatában a leghasznosabb promptok azok voltak, amelyek új, döntést befolyásoló korlátozást adtak meg, konkrét hibajelenséget írtak le, vagy reprodukálható tesztet kértek. A leggyengébbek a rövid, kontextus nélküli „még mindig rossz” jelzések voltak: ezek fontosak a hiba fennállásának jelzésére, de kevés információt adnak a javítás pontos teszteléséhez, így az eredményük is rossz lett.
