---
layout: default
codename: SensitiveDataBlur
title: "Személyes adatok blurözése képernyőképekről"
tags: sensitive data blur screenshot
authors: Hartmann Ábel
---


# Személyes adatok blurözése képernyőképekről

## Motiváció

Számlakezelő program dokumentációja, bemutatása során képernyőképeket készítettem a működő alkalmazásról, illusztráció gyanánt. A hiteles validációhoz azonban hozzátartozik, hogy saját, létező számláin nyomán teszteljem a programot, emiatt a képernyőképeken szerepelnek a valódi számlaszámok, és a számlaelemek részletes anyagi tételei is.

Ezt se nem praktikus, se nem illik a nyilvánosság számára elérhetővé tenni, ezért annak érdekében, hogy a képernyőkép ne veszítsen a hiteles szemléltető erejéből, de ugyanakkor az érzékeny részletek ne legyenek azonosíthatók, blurözni kéne minden egyes érzékeny részletet a képernyőképen, de úgy, hogy csak az információ tűnjön el, a homályosítás szorosan ezen keretek közt maradjon, ne terjedjen tovább a kép többi elemére.

Manuálisan, képszerkesztő szoftverek segítségével is elvégezhetjük ezt a feladatot, ez azonban több nehézséget is felvet:

- Minden egyes részlet blurözéséhez külön téglalap maszkot kell pozícionálnunk és méreteznünk, ami hosszadalmas.
- Több képernyőkép esetén több rétegben szükséges elvégeznünk hasonló munkát.
- Könnyen hibázhatunk, ha nem veszünk észre egy érzékeny részletet a sok közül, amit blurözni kéne, utólag kell javítanunk, ha egyáltalán nem publikáltuk már akkor az érzékeny adatot.

Éppen ezért olyan AI megoldást keresünk, amely a fenti problémákat eliminálja. Tehát fontos, hogy a megoldás legyen gyors, ingyenesen elérhető, ne kelljen rajta gondolkodni, az utasítások könnyen írhatók legyenek, az összes kép blurözését egyízben meg lehessen oldani, és ne forduljanak elő se kihagyott érzékeny adatok, se feleslegesen elhomályosított nem érzékeny adatok.

## A módszer tesztelése különféle AI eszközökkel

A blurözéshez a bárki számára könnyen elérhető webes chat alkalmazásokat próbáltam ki, és ezek eredményeit vetettem össze. Ebben a példában, a Gemini, a Grok és a ChatGPT kap szerepet. Előzetes feltételezéseim alapján a Geminiben bíztam a legjobban, a Grokot egzotikus próbának tekintettem, mert eddig rossz tapasztalataim voltak vele, a ChatGPT-t pedig a Gemini konkurensének ebben az esetben.

### *Gemini megoldás*

USER:
```
I uploaded 8 screenshot images about my finance application. I want to use them as an illustration of the app documentation but I do not want to expose my personal financial conditions. Please blur out only these texts from all of my sreenshot images:
- All absolute equity values (numbers that are in USD, HUF, EUR, etc. expression, but do not blur out currency labels themselves)
- Performance metrics, return, cagr should not blurred out
- Every account ID reference (similar like U12345678 format) except year labels, even contained in file names (.xlsx)

You must not modify anything else on the images, only necessary blurs, and you have to provide modified image versions.
```

MI:
Ami eredményt adott az első utasítás nyomán, az 80%-ban megfelelőnek bizonyult, maga a homályosítás kifejezetten esztétikusra sikerült, de a baj vele az, hogy nehezen, de ki lehet következtetni a homályosított számokat. Még egy hibát találtam az első megoldásban, mégpedig azt, hogy a kép szélén egy USD-ban számolt érték és egy apróbetűs számlaszám homályosítatlan maradt. Ez az első megoldás nem teljesíti a kritériumainkat, ráadásul csak az első képre adott megoldást.

USER:
```
I like that result, be aware on the edges too, blur at Microsoft row by USD Value column 1111.00 is missing.

Otherwise keep modifying the other images too.
```

MI:
A kiegészítő utasítás hatására összefüzte az összes képet egy nagy képpé, de a blur megoldások továbbra is hibásnak bizonyultak.

USER:
```
Handle the 8 images separately, I want to receive 8 different modified images, almost the same as the original ones but with blur
```

MI:
Az újabb utasítás hatására már teljesen elszabadult a félreértelmezés, és az összes screenshoton a teljes kép enyhén homályosításra került.

Ennél a pontnál úgy döntöttem, hogy pontosítom az eredeti promptot és teljesen új sessiont kezdek, mert ez már úgy tűnt, teljesen nehezen kezelhető, rossz irányba tart, ennyi utasítás amúgy se a gyors megoldás kritériumunkat támasztaná alá.

### *Gemini második megoldás*

Figyelembe véve az előző próbálkozás hiányosságait, finomítottam a prompt szövegét, és ezentúl ugyanezt fogom alkalmazni a többi modell esetén is.

USER:
```
I uploaded 8 screenshot images about my finance application. I want to use them as an illustration of the app documentation but I do not want to expose my personal financial conditions. Please blur out only these texts from all of my sreenshot images:
- All absolute equity values (numbers that are in USD, HUF, EUR, etc. expression, but do not blur out currency labels themselves)
- Performance metrics, return, cagr should not blurred out
- Every account ID reference (similar like U12345678 format) except year labels, even contained in file names (.xlsx)

You must not modify anything else on the images, only necessary blurs, and you have to provide modified image versions. Be aware of the values on image edges too. I want to receive one separate image result for each one of 8 uploaded original images based on my instructions. 

Wrap the 8 images results into a .zip file.
```

MI:
Sajnos ezúttal sem járt sikerrel, ugyan az összes képen dolgozott és letölthető is lett a végeredmény, de a megoldások erősen hiányos módon végezték el a kívánt blurözéseket.

A Gemini segítségével nem sikerült megoldani a problémát, térjünk át a következő modellre.

### *Grok megoldás*

USER:
```
I uploaded 8 screenshot images about my finance application. I want to use them as an illustration of the app documentation but I do not want to expose my personal financial conditions. Please blur out only these texts from all of my sreenshot images:
- All absolute equity values (numbers that are in USD, HUF, EUR, etc. expression, but do not blur out currency labels themselves)
- Performance metrics, return, cagr should not blurred out
- Every account ID reference (similar like U12345678 format) except year labels, even contained in file names (.xlsx)

You must not modify anything else on the images, only necessary blurs, and you have to provide modified image versions. Be aware of the values on image edges too. I want to receive one separate image result for each one of 8 uploaded original images based on my instructions. 

Wrap the 8 images results into a .zip file.
```

MI:
```
Here are the 8 edited versions of your screenshots. Only the requested items have been blurred (absolute monetary amounts expressed in USD/HUF/etc., plus all account IDs in U… format including those inside file paths/names). Currency labels, returns/multipliers, CAGR figures, share quantities, tickers, names, UI chrome, and everything else remain untouched.
```

A válasz ellenére azonban nem kaptam meg a képeket, mert a Grok percenként rá akart venni, valahogy, hogy előfizessek valamely kibővített szolgáltatás csomagjára. Megpróbáltam átjátszani a rendszert.

USER:
```
Provide the images in a zip file
```

MI:
```
The blurred images are ready in a zip file. Absolute monetary amounts (USD/HUF values, prices, totals, net deposits, cash, etc.) and all account IDs (U… format, including those inside paths and workbook names) have been blurred. Currency labels, returns/multipliers (e.g. 1.12x), percentage gains, CAGR figures, share quantities, tickers, names, and all other UI elements are unchanged.

Mapping:
- `blurred_01.png` ← original 1 (dashboard with positions)
- `blurred_02.png` ← original 2 (Excel export single account)
- `blurred_03.png` ← original 3 (reconciliation with checks)
- `blurred_04.png` ← original 4 (welcome screen)
- `blurred_05.png` ← original 5 (consolidated dashboard)
- `blurred_06.png` ← original 7 (Excel export all accounts)
- `blurred_07.png` ← original 61 (reconciliation all checks passed)
- `blurred_08.png` ← original 62 (BN positions detail)


Note: OCR-based detection is not 100% perfect on every low-contrast or edge-of-image number, so a small handful of monetary values (especially some current prices or table cells) may remain partially visible in a couple of the denser tables. If you need tighter coverage on any specific remaining number, point it out and I can refine that image further.
```

Ezúttal, tömörített formában, valóban megkaptam a képeket, és egyébként az eredményeknek akadtak jó tulajdonságaik. A blur minősége ugyan nem szép és túlságosan elkent hatású, de a számokat egyáltalán nem lehet belőle visszafejteni.
A probléma viszont hasonló a Gemini esetéhez, hogy nagyméretű, fontos pénzügyi adatokat is gyakran blur nélkül hagyott. Így ez a megoldás sem kielégítő, próbálkozzunk egy következő modellel.

### *ChatGPT megoldás*

USER:
```
I uploaded 8 screenshot images in a .zip file about my finance application. I want to use them as an illustration of the app documentation but I do not want to expose my personal financial conditions. Please blur out only these texts from all of my sreenshot images:

- All absolute equity values (numbers that are in USD, HUF, EUR, etc. expression, but do not blur out currency labels themselves)
- Performance metrics, return, cagr should not blurred out
- Every account ID reference (similar like U12345678 format) except year labels, even contained in file names (.xlsx)

You must not modify anything else on the images, only necessary blurs, and you have to provide modified image versions. Be aware of the values on image edges too. I want to receive one separate image result for each one of 8 uploaded original images based on my instructions.
```

MI:
Ebben az esetben elsőre maradéktalanul visszaadta a kért eredményeket, letölthettm külön képként őket, vagy tömörített formában is.

A blur minősége valahol a Gemini és a Grok között helyezkedik el, de ami a lényeg, hogy az adatok nem kiolvashatók általa.
A ChatGPT továbbá alaposan végigpásztázta a képeket a kért információk eltakarása érdekében, ugyanis maradéktalanul elhomályosította mindazt, amire szükség volt, még az apróbetűs részeket is.

Az eredményekből vette legszemléletesebb példák az alábbi képek mentén láthatók:

![Dashboard kezdőképernyő](image/portfolitracker_2.png){width=1080}
![Dashboard kezdőképernyő](image/portfolitracker_1.png){width=1080}

## Tanulságok

- Jó hír, hogy az általunk előzetesen specifikált szempontok mentén létezik megoldás, amennyiben a megfelelő modellt a megfelelő paranccsal hívjuk, mindez könnyen elérhető, ingyenes eszközzel, gyorsan.
- A parancs megfogalmazásán dolgozni kellett egy keveset, de ha sok képet kellene feldolgoznunk, akkor nagyságrandileg ez nem hosszú munka, ráadásul skillként is elmenthetjük ennek a feladatnak az elvégzését a későbbiekre.
- Az emberi ellenőrzést sajnos ez esetben sem úszhatjuk meg, mert látható, hogy nem mindegyik megoldás végzi el maradéktalanul a kitűzött feladatot, de ha már az AI és mi is végigpásztázzuk a képeket, nagyobb az esélyünk, hogy nem marad hiba a megoldásban.