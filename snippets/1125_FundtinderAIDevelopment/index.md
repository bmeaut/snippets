---
layout: default
codename: FundtinderAIDevelopment
title: Befektetőket és projektötletgazdákat összekötő alkalmazásfejlesztés támogatása AI-al
tags: snippets mieset
authors: Somogyi Norbert
---

## A feladat

- A Projekt neve: FundTinder
- Projekt célja: Befektetők és projektötletgazdák összekapcsolása egy közös platformon.
- A megoldandó problémák: Egyedi UI elemek generálása, a projekt mappastruktúrájának rendezése átláthatósági szempontból, manuális tesztelés, új kód meglévő kódolási konvenciókhoz való igazítása, Firebase konfiguráció és felfedezése.
- Célközönség: Befektetők, illetve befektetőket kereső startup személyek.
- Az alkalmazás fő koncepciója: Swipe-alapú projektböngészés és kölcsönös érdeklődésen alapuló matching rendszer.

---

## Használt modellek és technológiák

| Terület | Eszköz / Technológia | Felhasználás |
|---------|----------------------|--------------|
| Fejlesztői környezet | WebStorm | Az alkalmazás fejlesztése és a forráskód szerkesztése. |
| AI-alapú kódolási asszisztens | GitHub Copilot (Claude Opus 4.8, Claude Sonnet 5.5, később GPT-6 Astra) | UI-elemek generálása, projektstruktúra rendezése, refaktorálás és tesztelés támogatása. |
| AI-alapú technikai konzultáció | ChatGPT | Firebase-konfiguráció, szolgáltatások megismerése és hibakeresés. |
| Android | Android Studio Emulator | Az alkalmazás futtatása és tesztelése Android környezetben. |
| Verziókezelés | Git / GitHub | A forráskód verziókezelése és a változtatások nyomon követése. |
| Backend és adatkezelés | Firebase Authentication, Cloud Firestore, Firebase Storage | Felhasználói hitelesítés, adatok és képek tárolása. |
| Alkalmazásfejlesztés | React Native, Expo, TypeScript | Többplatformos mobilalkalmazás fejlesztése. |

---

## 1. Egyedi UI elemek generálása – Kártyapakli megjelenítés

### Az indító prompt

Azt szerettem volna elérni, hogy a Home Page első projektkártyája mögött több, kissé eltolva elhelyezett kártya is látszódjon, így egy valódi kártyapakli hatását keltse, és jelezze, hogy további projektek is vannak.

```text
Implement a card deck appearance behind the first project card
on the Home Page. Make the cards slightly offset to create a realistic stacked card effect.
```

### A munkafolyamat

A GPT-6 Astra első változata jól sikerült: két háttérkártyát jelenített meg a fő kártya mögött. Ezután kértem, hogy kettő helyett három legyen látható. A módosítás után viszont a kártyák vonalai és eltolásai már nem követték ugyanazt az irányt. Többször is pontosítanom kellett, hogy a háromkártyás változat ugyanazt a logikát kövesse, mint az eredeti kétkártyás megoldás.

### Mit talált?

Az első megoldás megfelelő volt, de a további módosítás során az AI nem tartotta meg teljesen az eredeti vizuális koncepciót.

### A jó részek

- Gyorsan létrehozott egy egyedi UI-elemet.
- A meglévő komponens továbbfejlesztésére is alkalmas volt.
- A vizuális eredmény visszajelzések alapján pontosítható volt.

### Nehézségek és korlátok

A módosítások során nem mindig sikerült megőrizni a már megfelelő elrendezést. Ezért pontosan meg kellett határoznom, hogy mely elemek változhatnak, és melyek maradjanak változatlanok.

---

## 2. Projekt mappastruktúrájának átalakítása

### Az indító prompt

Ahogy nőtt a projekt, egyre nehezebb lett átlátni a fájlokat, ezért a Claude Sonnet 5.5-öt arra kértem, hogy rendezze át őket feature-alapú alkönyvtárakba.

```text
Organize the project files into feature-based subdirectories.
Use kebab-case naming for each feature directory.
Keep related components and their test files together.
```

### A munkafolyamat

A célom az volt, hogy az összetartozó komponensek és tesztfájlok egy helyre kerüljenek. Azt is megadtam, hogy az alkönyvtárak neve az adott funkciót tükrözze, és kebab-case formátumot használjon. A Claude Sonnet 5.5 ezt rendben végrehajtotta, az importokat is frissítette.

### Mit talált?

A projekt átláthatóbb, feature-alapú struktúrát kapott. A komponensek és a hozzájuk tartozó tesztfájlok közös könyvtárakba kerültek.

### A jó részek

- Megértette a fájlok közötti kapcsolatokat.
- A repóban lévő összes feature-re megcsinálta, nemcsak 1-re vagy 2-re.
- Következetesen alkalmazta a kért elnevezési konvenciót.
- A kapcsolódó tesztfájlokat is megfelelően rendezte.

### Nehézségek és korlátok

Ebben az esetben nem volt.

---

## 3. Kódrefaktorálás és Clean Code

### Az indító prompt

A kód átláthatóbbá tétele miatt a Claude Opus 4.8-at kértem meg a stílusok átszervezésére. Azt szerettem volna, hogy a CSS ne közvetlenül a HTML-ben legyen, hanem külön osztályokba kerüljön.

```text
Refactor the existing code following Clean Code principles.
Do not embed CSS styling directly into the HTML markup.
Move the styling into separate CSS classes with meaningful names.
Follow the existing project conventions.
```

### A munkafolyamat

Fontos volt, hogy a kód átalakítása közben a meglévő működés ne változzon, és az új megoldás illeszkedjen a projektben már használt konvenciókhoz. A Claude Opus 4.8 ezt a feladatot megfelelően elvégezte.

### Mit talált?

A stílusdefiníciók elkülönültek a HTML-struktúrától, így a kód átláthatóbbá és könnyebben módosíthatóvá vált.

### A jó részek

- Megfelelően értelmezte a refaktorálási célt.
- Figyelembe vette a meglévő kódolási konvenciókat.
- A kód szerkezetét javította anélkül, hogy új megoldást kellett volna létrehoznia.

### Nehézségek és korlátok

Ebben az esetben nem volt.

---

## 4. Manuális tesztelés és hibakeresés

### Az indító prompt

A fejlesztés során előfordult, hogy az alkalmazás webes környezetben közvetlenül bejelentkezés után összeomlott. Ennek felderítéséhez a Copilot segítségét kértem.

```text
Investigate why the application crashes immediately after
a successful login in the web environment.
```

### A munkafolyamat

Webes környezetben a Copilot a Chrome DevTools MCP szervereken keresztül tudta vizsgálni az alkalmazást. Megnézte a konzolüzeneteket és a futás közben jelentkező hibákat.

Android emulátoron is megpróbáltam ugyanezt a problémát kivizsgálni, de ott már kevésbé volt hatékony. Elsősorban console logok alapján próbált következtetni, és nem sikerült olyan részletes hibakeresést végeznie, mint böngészőben.

### Mit talált?

A webes hibakeresés hatékonyabbnak bizonyult, míg Androidon a rendelkezésre álló információk nem voltak elegendőek a probléma hasonlóan részletes feltárásához.

### A jó részek

- A böngészős környezetben közvetlenül vizsgálta a futó alkalmazást.
- A Chrome DevTools MCP használata részletesebb hibakeresést tett lehetővé.
- Nem kizárólag a forráskód elemzésére támaszkodott.

### Nehézségek és korlátok

A webes és Androidos környezetben eltérő hibakeresési lehetőségek álltak rendelkezésre. Androidon a console logok önmagukban nem biztosítottak elegendő információt, ezért ott nem sikerült ugyanolyan eredményt elérni.

---

## 5. Reszponzív felület kialakítása

### A felmerült kérdés

Az alkalmazás esetében arra is figyelnem kellett, hogy a felület ne csak mobilon, hanem desktopos környezetben is megfelelően jelenjen meg. Ehhez azt kellett átgondolni, hogyan lehet a kétféle megjelenést kezelni úgy, hogy közben az alkalmazás használata mindkét méretben kényelmes maradjon.

### A megoldás

A reszponzív működés kialakításánál az AI a `useWindowDimensions` használatát javasolta és egy külön desktopos elrendezés kialakítása merült fel megoldásként. Így a felület az aktuális képernyőmérethez igazítható, és nem kell minden esetben ugyanazt az elrendezést használni mobilon és desktopon.

---

## 6. Firebase konfiguráció és technikai konzultáció ChatGPT segítségével

### Az indító prompt

A Firebase integrálásakor több kérdésem is volt a konfigurációval, a szükséges csomagokkal és az egyes szolgáltatások használatával kapcsolatban. Ezekhez a ChatGPT-től kértem segítséget.

```text
How can I configure Firebase in my React Native Expo application?

Explain the required configuration steps, package installation,
initialization and authentication setup.
```

### A munkafolyamat

A ChatGPT-t főleg lépésenkénti útmutatáshoz és technikai kérdések tisztázásához használtam. A Firebase beállításánál viszont nem minden javaslata működött elsőre.

A konzultáció során több konkrét kérdés is felmerült:

| Téma | Felmerült kérdés | Alkalmazott megoldás |
|------|------------------|---------------------|
| Firebase integráció | Hogyan használhatom a korábbi Firebase projektemet a React Native alkalmazásban? | A Firebase JavaScript SDK alkalmazása Expo Managed Workflow mellett. |
| Hitelesítés | Hogyan építsem fel a bejelentkezést és a regisztrációt? | Firebase Authentication, AuthContext és auth-alapú navigáció. |

Ezek mellett a felület reszponzív kialakításánál is kértem segítséget: hogyan kezeljem külön a desktopos és mobilos megjelenést, illetve hogyan használjam ehhez a `useWindowDimensions` hookot.

A Firebase beállításánál nem minden javaslat működött elsőre. Előfordult, hogy egyes lépések kimaradtak az útmutatásból, vagy olyan csomagverziókat ajánlott, amelyek egymással nem voltak kompatibilisek. Végül több alkalommal a Firebase hivatalos, lépésenkénti dokumentációja segített abban, hogy helyesen állítsam be a szolgáltatásokat.

### Mit talált?

A ChatGPT hasznos kiindulópontot adott a Firebase szolgáltatások megismeréséhez, de a javasolt konfigurációkat nem lehetett minden esetben ellenőrzés nélkül alkalmazni.

### A jó részek

- Segített megérteni a Firebase szolgáltatásainak működését.
- Gyors választ adott a konfigurációval kapcsolatos kérdésekre.
- Támogatást nyújtott a hibák értelmezésében és a lehetséges megoldások keresésében.

### Nehézségek és korlátok

- Nem mindig a legfrissebb vagy a projekthez leginkább illeszkedő információkat adta.
- Néha fontos konfigurációs lépések kimaradtak.
- Előfordultak egymással nem kompatibilis csomagverziókra vonatkozó javaslatok.
- A hivatalos Firebase dokumentációt több alkalommal külön is ellenőriznem kellett.

---
## Összefoglalás

A projekt során használt modellek között érezhető különbségeket tapasztaltam. A Claude Opus 4.8-cal kapcsolatban nemcsak az itt bemutatott feladatok, hanem a korábbi tapasztalataim alapján is azt mondanám, hogy összességében jobb, mint a Claude Sonnet 5.5. A Sonnetnek ugyanakkor van egy előnye, ami az, hogy általában kevesebb magyarázattal és indoklással végzi el a kért feladatot.

A GPT-6 Astra a GPT-5 minihez képest rengeteget fejlődött. A legtöbb promptomat helyesen hajtotta végre akkor is, ha a megfogalmazásom egy kicsit kétértelmű volt. Ebben a projektben összességében hatékonyabbnak éreztem, mint a Claude modelleket. Többnyire jól értelmezte a kontextust, és a kéréseimet is annak megfelelően hajtotta végre. A Claude esetében ezzel szemben többször előfordult, hogy külön pontosítanom kellett, mert elsőre nem a megfelelő módon hajtotta végre a feladatot, vagy nem a megfelelő kontextust vette figyelembe.

A ChatGPT Go csomagjában elérhető modellel kapcsolatban vegyesebb tapasztalataim voltak. A korábbi, körülbelül egy évvel ezelőtti változathoz képest sokkal gyengébbnek éreztem. Ennél a modellnél különösen fontos volt, hogy nagyon pontosan fogalmazzam meg a promptokat, és gyakran többször is pontosítanom kellett a kéréseimet, néha akár kettőnél több alkalommal is.

Összességében azt tapasztaltam, hogy az AI-modellek között nemcsak a kódolási képességekben, hanem a kontextus értelmezésében és az utasítások követésében is jelentős különbségek vannak. Számomra ebben a projektben a GPT-6 Astra bizonyult a leghatékonyabbnak a mindennapi fejlesztési feladatok során, míg a Claude Opus 4.8 szintén nagyon jó eredményeket adott, különösen a refaktorálásnál. A Claude Sonnet 5.5 gyors és tömör végrehajtása bizonyos feladatoknál előnyös volt. A ChatGPT-t pedig főként technikai segítségként használtam, de a válaszait – különösen a Firebase-konfiguráció esetében – érdemes volt a hivatalos dokumentációval is összevetnem.
