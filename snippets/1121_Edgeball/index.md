---
layout: default
codename: EdgeballMultiplatform
title: Egy multiplatform alkalmazás fejlesztése MI-vel: Geminitől a Claude Code-ig
tags: snippets mieset
authors: Somogyi Norbert
---

# Egy multiplatform alkalmazás fejlesztése MI-vel: Geminitől a Claude Code-ig

Az Edgeball egy asztalitenisz-alkalmazás, amelyben térképen lehet asztalokat keresni, játékostársat találni és csevegni, emellett jelvényrendszert is tartalmaz. Androidon, iOS-en és weben fut, közös backenddel. A fejlesztés során háromféle módon használtam MI-t, és a három lépcső jól mutatja, mennyit számít, hogy a modell mennyire látja át a projektet, illetve mennyire önállóan dolgozhat benne:

1. kódrészletek másolása a **Google Gemini** csevegőfelületére és vissza;
2. ágensalapú fejlesztés a **Google Antigravity** fejlesztőkörnyezetben;
3. **Claude Code** használata, Apple- és Material-dizájn skillekkel kiegészítve.

Mindhárom időszakban sokat dolgoztam a chatképernyőn, ezért az esettanulmány ezen a példán keresztül hasonlítja össze a három megközelítést.

---

## Tanulságok

- A copy-paste munkamenet kis, jól körülhatárolt feladatokra elegendő, de egy nagy projektben a modell nem látja az összefüggéseket, az eredmény összefésülésének terhe pedig rám marad.
- Copy-paste módban a modell a képernyőképből és a bemásolt kódrészletből következtet. Gyakran olyan kódot ad, amely nem fordul le, a hibaüzenet visszamásolása pedig újabb kört jelent.
- Az ágensalapú eszköz már önállóan szerkeszti a fájlokat és futtatja a fordítást, de egy nagy, egyetlen fájlba zsúfolt nézetnél könnyen elronthatja a szerkezetet. Érdemes előbb kisebb fájlokra bontani a kódot.
- A legtöbbet a projektleírás és a dizájn információk hozták: ezekkel a modell nem általános, „MI-ízű” felületet készít, hanem a platform saját irányelveit követi.
- A felületi finomhangolás kis lépésekben működik a legjobban. Az agent pontosan azt valósítja meg, amit kérek, akkor is, ha utólag kiderül, hogy nem az tetszik. Ezért egy-egy változtatás után érdemes kipróbálni az eredményt, és csak utána továbblépni.
- Az agent önellenőrzése (fordítás, tesztek, szimulátor) sokat segít, de a vizuális eredményt és az élő, más felhasználókat érintő funkciókat továbbra is nekem kellett valódi eszközön kipróbálnom.

---

## A feladat

A projekt Kotlin Multiplatform alapú, ami a modell számára is összetett környezet:

| Réteg | Technológia |
|-------|-------------|
| Közös kód | Kotlin Multiplatform: adatmodellek, ViewModel-ek, hálózat |
| Android | Compose Multiplatform, Material 3 |
| iOS | SwiftUI: a képernyők natív SwiftUI-val (Liquid Glass) készülnek |
| Web | React, Vite, TypeScript, Tailwind |
| Backend | Ktor, PostgreSQL, WebSocket-alapú chat |

Egy funkció módosítása gyakran több réteget érint egyszerre, ezért kulcskérdés, hogy az MI mennyit lát a teljes kódbázisból.

---

## A munkafolyamat

### 1. Copy-paste a Gemini felé

Az első időszakban a kódot kézzel másoltam be a Gemini csevegőablakába, leírtam a hibát vagy a kívánt funkciót, majd a választ visszamásoltam a projektbe.

Ez kisebb feladatoknál – például egy függvény, egy fordítási hiba vagy egy elrendezés módosításánál – jól működött. A gondok a nagyobb módosításoknál jelentkeztek:

- a modell csak azt látta, amit bemásoltam, így gyakran nem létező függvényekre vagy eltérő szerkezetű adatmodellekre hivatkozott;
- a több száz soros képernyőfájloknál a válasz csak egy részletet tartalmazott, amelyet nekem kellett a megfelelő helyre illesztenem;
- minden új beszélgetésben újra el kellett magyaráznom a projekt felépítését.

#### Példa: húzással válaszolás a hangüzeneteken

Ekkor a chatképernyő még mindkét platformon Compose Multiplatformban készült. A hangüzenet buborékján a lejátszás csúszkája „elnyelte” a vízszintes húzást, így azon nem működött a húzással válaszolás. A kódot és egy képernyőképet bemásolva ezt kértem:

```text
i want to swipe to reply on the slider too, if the audio is not playing.
Also reaction highlight looks a bit weird
```

Gemini (rövidítve):

```text
Looking at your screenshot, I see exactly what's happening. [...] the `Slider` is
"stealing" the swipe gesture even when you aren't using it.

Slider(
    [...]
    // THE FIX: Set enabled to false if not playing.
    enabled = isActive && isAudioPlaying,
    [...]
```

A magyarázat jó volt, a javaslat is helyes irányba mutatott, de a kód egy olyan változót használt (`isAudioPlaying`), amely az adott függvényben nem létezett. Ezt csak a fordításnál vettem észre, így a következő üzenetem egyszerűen a hibaüzenet volt:

```text
Unresolved reference 'isAudioPlaying'.
```

Gemini (rövidítve):

```text
That error is happening because `isAudioPlaying` is available inside your `ChatBubble`
function, but it wasn't added to the parameter list of the helper function
`VoiceMessageContent`. To fix this, we just need to pass that boolean one level deeper.
[...]
```

Ezután működött a megoldás, és jöhetett a következő kérés: válaszoláskor automatikusan nyíljon meg a billentyűzet. Erre a válasz egy `LaunchedEffect` és egy `FocusRequester` használata volt, valamint egy 100 ms-os késleltetés, mert az MI szerint „sometimes the keyboard controller tries to show before the focus requester has fully grabbed the field”.

A példa jól mutatja ennek a módszernek a korlátait. A modell a képernyőképből és a bemásolt részletből következtetett, nem látta, hogy melyik változó melyik függvényben érhető el, és nem tudta lefordítani a kódot. Minden hibánál én voltam a futár a fordító és a modell között, a módosított részleteket pedig kézzel kellett a megfelelő helyre beillesztenem.

### 2. Agentek a Google Antigravityben

A következő lépés az Antigravity használata volt, ahol az agent már a teljes projektkönyvtárban dolgozik: önállóan olvassa és írja a fájlokat, futtatja a fordítást, a végén pedig összefoglalót készít. Egy jellemző feladat az iOS-es „új helyszín hozzáadása” folyamat újratervezése volt. Az agent egy háromlépéses, üveghatású felugró ablakot készített animált átmenettel, majd `xcodebuild` segítségével lefordította a projektet a szimulátorra, és egy összefoglaló dokumentumban leírta a változtatásokat.

A chathez kapcsolódó nagyobb funkciókat már egyetlen kéréssel is el lehetett indítani. Egy példa, amely a térképet, a chatet és a szervert is érintette:

```text
i have a pretty big new feature idea that i want to implement first on ios then
android then web. It will be needed to modify the server and add some new endpoints
to the app. this is the idea: from the map screen when there is a selected club, i
want a new button preferably at the top of the screen, where it says share the map
inside on actual chat, and then it would be sent to that exact chat. [...] also in
the chat, with the plus icon on ios, and a new icon on android, add the option to
share a table inside the chat [...] lets create a plan and execute these changes on
mobile first
```

Az Antigravity ilyenkor először implementációs tervet készít, amelyet jóvá kell hagyni, és csak utána kezd el dolgozni:

```text
I have created a detailed implementation plan for the Map & Chat Location/Table
sharing feature across iOS, Android, and Server. Please review the implementation
plan. When you're ready to proceed, click Proceed in the plan banner [...]
```

A jóváhagyás után az agent iOS-en és Androidon is elkészítette a funkciót: a térképen egy „Share in Chat” gombot és egy csevegésválasztó lapot, a chatben pedig egy asztalválasztót a közeli helyszínekből, valamint a megosztott helyszínt kártyaként megjelenítő üzenettípust. A szerveren a csevegéslista előnézetét és a pushértesítéseket is úgy alakította át, hogy a megosztott helyszín ne nyers JSON-ként, hanem „📍 Shared Location” szövegként jelenjen meg. A végén egy összefoglaló dokumentumot (walkthrough) is készített a módosított fájlok listájával.

A terv–jóváhagyás–végrehajtás menet sokat segített abban, hogy egy több platformot érintő funkciónál előre lássam, mi fog változni. Néha viszont az agent túl is teljesített: a Sign in with Apple bekötésekor, amelyet csak az iOS-alkalmazásba kértem, a Compose-hoz is létrehozott egy `expect/actual` gombkomponenst Androidra, webre és asztali JVM-re, ahol erre nem volt szükség.

A gyengeség itt is a nagy fájloknál jött elő. A térképképernyő egyetlen, közel 40 KB-os SwiftUI-fájl volt, amelyet az agent sokszor nem közvetlenül, hanem saját Python-szkriptekkel (`refactor_map.py`, `update_map.py`) szerkesztett. Ezek időnként elrontották a kapcsos zárójelek egyensúlyát, így további segédszkripteket kellett írnia a hiba felkutatására (`debug_braces.py`), és a projektben sok biztonsági mentés maradt utána. A felületek működtek, de vizuálisan gyakran általánosnak hatottak, és nem igazán követték a platform stílusát.

### 3. Claude Code Apple- és Material-skillekkel

A legjobb eredményt a Claude Code adta. Két dolog hozta a különbséget:

- **Projektleírás.** A `CLAUDE.md` fájlban rögzítettem, hogy melyik modul mit csinál, hogyan épül fel az iOS-alkalmazás, honnan érkeznek a fordítások, és melyik paranccsal lehet fordítani és tesztelni. Így nem kellett minden munkamenetben újra elmagyaráznom a projektet, az agent pedig tudta, hogy egy iOS-módosításhoz a SwiftUI-nézetet, egy közös logikát érintő változtatáshoz pedig a Kotlin ViewModelt kell módosítania.
- **Dizájnskeillek.** Az iOS-oldalon az `apple-design` és az `apple-design-hig` skillekkel (Apple Human Interface Guidelines), valamint animációs skillekkel dolgoztam, Androidon pedig a `material-3` skillel. Ezek a modell számára előírják a platform elvárásait: a tipográfiát, a térközöket, az animációs görbéket, az akadálymentességet és a natív komponensek használatát.

A skilleket egy-egy paranccsal lehetett telepíteni, utána a Claude Code automatikusan használta őket, ha a feladat témájába vágtak:

```text
npx skills add emilkowalski/skills
npx skills add pbakaus/impeccable
claude plugin marketplace add hamen/material-3-skill
claude plugin install material-3@material-3-skill
```

Egy skillt a promptban név szerint is meg lehet hívni. Például a webes profilkártya töltőképernyőjénél:

```text
[...] on the web improve the profile skeleton loading screen, make it similar to what
we have on mobile, so the skeleton should be the actual size of the card and things on
it /emil-design-eng
```

A projektleírás miatt több platformot érintő kéréseket is meg lehetett fogalmazni egyetlen mondatban, az agent pedig tudta, hol kell az egyes részeket módosítani:

```text
when an image is opened there should be an option to download the photo and to copy
the photo itself to the clipboard. i want this function in the table details images
and for the chat images as well on all 3 platforms. for ios use the native files
instead of the compose files.
```

A skillekkel készült felületek már az első körben sokkal inkább illeszkedtek az adott platformhoz: iOS-en Liquid Glass anyagok és rugós animációk, Androidon Material 3 komponensek és témák jelentek meg.

---

## A chatképernyő csiszolása Claude Code-dal

Ugyanazt a chatképernyőt, amelyen a Gemini-időszakban részletenként dolgoztam, a Claude Code-dal már egészében kezeltem. Az első kérés egy teljes felülvizsgálat volt:

```text
review the whole iosapp in this repo, it has native swift ui code for every screen,
and check if it is aligned with apple design principles, animations, and polish the
whole app if anything is missing, it has 4 main tabs (we can ignore the ai coach tab)
and focus on chat screen as well, with animations and ui changes if needed.
```

Az agent a dizájnskeillek alapján konkrét, indokolt listát adott. A chatben például az Apple Üzenetek alkalmazásához hasonlóan csoportosította az egymás utáni üzeneteket (egy feladótól érkező üzenetek között 2 pont távolságot hagyott, öt perc szünet után pedig új csoportot kezdett). A teljes alkalmazásban 329 olyan rögzített betűméretet talált, amelyek nem követték a rendszer szövegméret-beállítását, valamint egy kézzel rajzolt Apple Pay-logót a fizetési képernyőn. Ezeket kijavította, majd lefordította az alkalmazást, és szimulátorban, alapértelmezett és megnövelt szövegmérettel is ellenőrizte.

Fontos részlet, hogy üzenetet nem küldött, és reakciót sem adott hozzá, mert ezek a műveletek az éles backendre írtak volna. Ezt a válaszában külön jelezte is:

```text
The app builds and runs in the iPhone 17 simulator. I checked the chat and Messages
screens there, but I didn't swipe cards, send messages or add reactions, because those
would write to your live backend. Nothing is committed.
```

### Iteráció kis lépésekben

Ezután apró, vizuális kérésekkel finomítottam a buborékokat:

```text
remove the timestamp from the chat bubbles, and have them on the right side of the
screen but they should only appear when i slide the screen in from the right. also,
can we add the emojis inside the bubble in the bottom right corner? keep the same
animations for emojis as well, and the read icon check should be only on my last
sent bubble
```

Az agent mindent megvalósított: az időbélyegek iMessage-szerűen, oldalra húzással jelentek meg, a reakciók pedig bekerültek a buborékba. Kipróbálva viszont kiderült, hogy a rövid üzeneteknél a reakció a szöveggel egy sorba került, ami nem tetszett, így részben visszavontam a módosítást:

```text
lets revert back the reaction and seen status to bottom right, now everything is in
line. and only change the emoji badge background so it is clear liquid glass and not
the background color. also make sure reaction popup sheet is only the smaller state
and not the taller one
```

Erre egy célzott módosítás érkezett: a reakciójelvény háttere átlátszó Liquid Glass lett (`.glassEffect(.clear, in: Capsule())`), a reakciólap pedig egyetlen, a képernyő 35%-át elfoglaló méretben nyílt meg. A következő körben a jelvény a buborékon kívülre, arra ráhelyezve került, a saját buborékokon pedig a jobbról húzás a válaszolást indította az időbélyeg megjelenítése helyett.

Ez a menet jól mutatja a különbséget a Gemini-időszakhoz képest: itt nem nekem kellett kódrészleteket illesztgetnem és fordítási hibákat visszamásolnom, csak azt kellett eldöntenem, hogy tetszik-e az eredmény. Az is kiderült viszont, hogy az agent nem kérdőjelezi meg a dizájnötleteimet. Ha valamit rosszul kérek, azt is megcsinálja, így a végső döntés a kipróbálás után az enyém.

### Több rétegen átívelő hibakeresés

A chat lassúságának vizsgálatánál az számított, hogy az agent egyszerre látta az iOS-, a közös Kotlin- és a szerverkódot:

```text
now lets figure out how the messaging works, use the iosapp, composeapp and server
folders as well. a lot of times it loads really slow [...] i would like to fast
things up so every message, reaction and theme change should be almost instant but
under 1-2 seconds for sure
```

Kiderült, hogy a hiba nagyrészt nem a kliensben volt: a szerver egy felhasználóhoz csevegésenként csak egy WebSocket-kapcsolatot tartott nyilván, egy egyszerű, azonnal elutasított kérés pedig 89,7 másodpercig tartott, mert az adatbázis-hívások blokkolták a szálakat. A javítás és az újratelepítés után ugyanez a kérés körülbelül 0,6 másodperc alatt lefutott, egy csevegés megnyitása pedig a korábbi 10 másodperc helyett körülbelül 1,3 másodpercre gyorsult. Copy-paste módszerrel ezt a hibát valószínűleg meg sem találtam volna, mert a kliens kódját másoltam volna be, miközben a hiba a szerveren volt.

---

## Összefoglalás

A három lépcső között nem a modellek „okossága” volt a fő különbség, hanem az, hogy mennyi kontextust kaptak, és mennyire önállóan dolgozhattak. A copy-paste módszernél én voltam az összekötő kapocs a kód, a fordító és a modell között. Az Antigravity agentje ezt a feladatot átvette, de a nagy fájlok kezelésében és a vizuális minőségben még gyengének bizonyult. A Claude Code a projektleírással és a dizájnskeillekkel már olyan kódot és felületet adott, amelyet kevés javítással át tudtam venni, és képes volt a hibákat a platformok és a szerver határán át is követni.

A tapasztalatom szerint egy többplatformos alkalmazásnál az a felállás működik a legjobban, amelyben az agent ismeri a projekt szerkezetét és a platformok dizájnszabályait, én pedig a végeredményt valódi eszközön ellenőrzöm, és eldöntöm, mi kerülhet be.
