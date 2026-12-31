---
layout: default
codename: FullstackKMPDevelopmentAI
title: Fullstack Kotlin Multiplatform alkalmazás fejlesztése és tesztelése többféle MI-eszközzel
tags: snippets mieset
authors: Somogyi Norbert
---

# Fullstack Kotlin Multiplatform alkalmazás fejlesztése és tesztelése többféle MI-eszközzel

A projekt keretében egy teljes értékű, valós idejű többjátékos kvízalkalmazást (**QuizzApp**) fejlesztettem, amely **Kotlin Multiplatform (KMP)** és **Compose Multiplatform** alapokon célozza az Android, asztali (JVM) és webes (JS/WasmJS) platformokat, egy **Ktor** és **PostgreSQL** alapú szerverrel a háttérben. A projekt teljes életciklusa során – a drótváz-tervezéstől és az adatbázis-séma kialakításától a backend- és frontend-implementáción, a nagyszabású refaktorálásokon és az automatizált tesztelésen át egészen a diplomaterv irodalomkutatásáig – többféle mesterséges intelligencia eszközt és nyelvi modellt alkalmaztam párhuzamosan.

Az esettanulmány bemutatja, hogyan egészítette ki egymást a **Figma Make** (UI-prototipizálás), a **webes Gemini chat** (irodalomkutatás, technológiai összehasonlítás, LaTeX-szövegezés), az **IntelliJ IDEA GitHub Copilot Agent mód** (backend-fejlesztés) és az **Android Studio beépített Gemini / Antigravity agent** (KMP frontend, refaktorálás, tesztelés), valamint milyen konkrét buktatók (regressziók, kontextusablak-telítődés, kvótakorlátok, automatikus hivatkozási melléktermékek) jelentkeztek a gyakorlatban.

---

## Tanulságok

A projekt során szerzett legfontosabb tapasztalatok röviden:

- **Többszintű modellstratégia működik a legjobban:** Előbb webes chat a források és dokumentációk összegyűjtésére és összefoglalására, utána erősebb modell az architektúra és a fő váz kialakítására (valamint a nehezbb hibák feloldására), végül gyorsabb modell a mintaalapú, repetitív implementációra. A Gemini 4-es sorozat érezhetően költség- és tokenhatékonyabb volt a megfelelő 3-as modelleknél.
- **Az adatbázis-séma kiváló kiindulópont UI-generáláshoz is:** A `dbdiagram.io`-ban megírt relációs DBML séma közvetlen bemásolása a Figma Make-be sokkal pontosabb, valós adatkapcsolatokat (hierarchikus kategóriák, háromféle kérdéstípus, csoportos jogosultságok) tükröző drótvázakat eredményezett, mint az általános leírások.
- **Mintaalapú („one-shot”) kódgenerálás backenden látványosan csökkenti a hibákat:** Ha egy teljes vertikális szeletet (adatbázis-entitás → mapper → repository → service → Ktor Type-Safe Routing) egyszer kézzel vagy közösen letisztázunk, utána még a gyorsabb modellek is megbízhatóan, egységes architektúrában generálják le a többi entitás vázát.
- **A fájlok röviden tartása az MI teljesítményét is javítja:** A gyorsabb modellek könnyen elvesznek a 600–900 soros fájlokban, és a teljes projekt-scope hiányában hajlamosak kódot duplikálni vagy figyelmen kívül hagyni a meglévő design rendszert. Nagy refaktorálásnál előbb terv (blueprint), és csak azután módosítás – de a funkcionális regressziót mindig ellenőrizni kell. A tiszta Git commit-történet (`git log` / `git show HEAD`) ezen esetekben is rendkívül hasznos.
- **Ne hagyjuk végtelen ciklusban vagy túl hosszú szálon futni az agentet:** Ha egy modell nem talál megoldást, hajlamos ugyanazokat a köröket ismételni, egyetlen túl hosszú szál pedig eléri a tokenlimitet, és a modell elveszíti a fonalat. Ilyenkor új szálat érdemes nyitni vagy erősebb modellre váltani pontos iránymutatással.
- **Az agentet aktívan kell irányítani, ha rossz célplatformot vagy munkafolyamatot választ:** A Playwright E2E tesztek beállításánál például a fejlesztői JS-csomag helyett egyetlen rövid visszakérdezéssel (*„Why not use wasmJS build?”*) sikerült átterelni a gyorsabb, éleshez közelebbi WasmJS buildre.
- **Az automatizált E2E és coverage-vadászat valódi alkalmazáshibákat is felszínre hoz:** A Kover 80%-os áglefedettség és a Playwright WasmJS tesztek írása közben nemcsak teszthibák, hanem valódi Compose- és navigációs hibák is előkerültek (pl. Decompose duplikált konfigurációk a veremben, illetve `key(confirmEnabled)` miatti felesleges gomb-újraépítés a dialógusokban). Tesztírásnál viszont gyakran sorra pontosan meg kell adni a célzott ágat és elvárt kimenetet.
- **Webes chatnél és dokumentáció-írásnál kötelező az utóellenőrzés:** A csatolt fájlokból dolgozó webes Gemini hajlamos belső jelöléseket (pl. `[cite: 64]`) a LaTeX-forrásba keverni, a hivatkozásokat pedig nem mindig teszi ki minden technológiához, ha ezt nem kérjük expliciten.
- **A kvótakorlátok megszakítják az agentic munkát:** Különösen a nagyobb modelleknél (`Gemini 3.1 Pro`) és hosszú tesztelési köröknél gyakran ütköztem rate limitbe vagy napi kvótába, ezért elengedhetetlen volt a gyorsabb (Flash) és erősebb modellek közötti tudatos váltás.

---

## Használt modellek és eszközök

| Eszköz / környezet | Használt modellek / technológiák | Fő felhasználási terület |
|---|---|---|
| **Figma Make** (web) | Beépített UI-generáló MI | Interaktív drótvázak, képernyőtervek és navigációs folyamatok generálása a DBML adatmodell alapján |
| **Webes Gemini chat** | Gemini 3.8 Flash, Gemini 3.1 Pro, Gemini 4 (Hydrogen, Argon, Carbon, Neon) | Irodalomkutatás Google-keresés helyett, technológiák összevetése, 2026-os trendek frissítése, LaTeX és BibTeX összeállítása |
| **IntelliJ IDEA + GitHub Copilot** | Copilot Agent mód | Ktor backend (DDD rétegek, Exposed DAO, WebSocket játéklogika, unit/integrációs tesztek) |
| **Android Studio (Gemini / Antigravity)** | Gemini 3.8 Flash, Gemini 3.1 Pro, Gemini 4 (Hydrogen, Argon, Carbon, Neon) – korábban sima API-tokenes chat, később Antigravity agent mód | Compose Multiplatform UI, adaptív elrendezés, komponens-refaktorálás, Kover 80%-os coverage, Playwright E2E tesztek |

---

## A munkafolyamat tanulságos részletei

### 1. Adatmodell-alapú UI-prototipizálás Figma Make-kel

A felhasználói felület tervezését nem üres vásznon, hanem a már megtervezett relációs adatbázis-sémával (`dbdiagram.io` DBML formátum) indítottam a Figma Make-ben. Az első promptban megadtam a célplatformot, a két fő modult (kvízkészítés és élő többjátékos mód) és a teljes adatmodellt:

```text
I have a data strucre with REST API. I want to create a quizz app for mobile and browser using compose multiplatform. There are 2 main parts of it. A Quizz creation section and a live playing part with other users. Currently I want to focus on the creation part but a good looking main screen would also be great. Here is the data structure:
// --- FELHASZNÁLÓK ÉS CSOPORTOK ---
Table Users { id uuid [pk] email varchar(255) [unique] provider_id varchar(100) display_name varchar(100) }
Table Groups { id uuid [pk] name varchar(100) owner uuid }
...
// --- KÉRDÉSEK TÍPUSAI ---
Table Questions { id uuid [pk] category uuid content text image_url varchar(255) scoring_config uuid created_by uuid owner_group uuid }
Table MultipleChoiceQuestions { id uuid [pk] question uuid min_selection int max_selection int }
Table TextInputQuestions { ... }
Table TrueFalseQuestions { ... }
Table ChoiceOptions { ... }
// --- LOBBY ÉS JÁTÉKMENET ---
Table Lobbies { ... }
Table QuizTemplates { ... }
...
```

Ezután képernyőről képernyőre haladva bővítettem a prototípust. Tanulságos volt, hogy amikor egyetlen kijelölt gombra („Add Category”) kértem új képernyőt, a Figma Make magától jelezte, hogy ehhez a kijelölt elemen túl is módosítania kell a kódot:

```text
Create the Category creation and edit screens.
```

MI (Figma Make):
```text
To create the Category creation and edit screens, I need to make changes beyond just this button. Specifically, I'll need to:
- Add a new screen that appears when you click this button, showing a form to create or edit categories
- Update the category list items below to open the same screen in "edit mode" when clicked
- Add navigation logic to switch between the list view and the form view
This means modifying code outside the button you've selected. Would you like me to proceed with these changes?
```

A további iterációkban a kérdéstípusokat (kiemelve, hogy a `ChoiceOptions` bár külön táblában van, a UI-on magán a feleletválasztós kérdés űrlapján szerkeszthető), a profil- és csoportkezelést (szerepkör-alapú admin jogosultságokkal és hiányzó navigációs sávval), majd a teljes élő lobby-, játék- és eredménysorozatot is generáltattam:

```text
Create the same pages for all the 3 question types and the ScrollingConfig. Make sure to add the Choice option as well for MultipleChoice questions with also the edit option. It is stored in a different table than the question itself, but can only be reached from one question.
```

```text
Create a profile page with user data and user groups. Navigate the user to the group details page where the user is a member. The user can see the group members. If the user is admin also make it possible to edit, add and remove users. Also add a navigation bar because it is missing from every page.
```

```text
Do the lobby creation, lobby join, game and result screens.
```

Az így kapott letisztult, reszponzív drótvázak közvetlen vizuális referenciaként szolgáltak a Compose Multiplatform képernyők megvalósításához és a központi design token rendszer kialakításához:

![Kategóriakezelő képernyő Figma Make terve](image/categories_screen_plan.png "Kategóriakezelő képernyő Figma Make terve")

![Lobby létrehozása képernyő Figma Make terve](image/create_lobby_screen_plan.png "Lobby létrehozása képernyő Figma Make terve")

---

### 2. Backend architektúra és mintaalapú kódgenerálás (IntelliJ + GitHub Copilot)

A Ktor szerver felépítésénél először architekturális döntéseket támogató, összehasonlító promptokkal kezdtem (DDD vs. egyéb Ktor struktúrák, DI-keretrendszerek összevetése, OpenAPI-alapú kliensgenerálás):

```text
Ismertesd ezen architektúrák előnyeit és hátrányait: https://ktor.io/docs/server-application-structure.html#ddd.
Adj a választott DDD architektúrához egy alkalmazás váz felépítési javaslatot.
```

```text
Hasonlítsd össze a népszerű Kotlin DI keretrendszereket.
Készítsd el a Koin keretrendszer vázát, adj példát a használatára.
```

Miután az adatbázis-séma elkészült, a DBML leírásból generáltattam le az Exposed DAO réteget, majd a repetitív CRUD-moduloknál (domain modell, mapper, repository interfész és Exposed implementáció, service, Ktor Type-Safe Routing) a **mintaalapú generálás** vált be a legjobban:

```text
A dbdiagram.io leírás alapján hozd létre Exposed DAO módban az alkalmazás adatbázis vázát.
```

```text
Az alábbi minta alapján készítsd el a vázát a ... adattípushoz az adatbázis entitástól a végpontokig. Készíts domain modelt, mappereket, repository interfaceket és exposed implementációt, serviceket valamint Ktor Type-Safe Routing-ot.
```

Ez a megközelítés különösen az IntelliJ-ben használt GitHub Copilot Agent móddal működött hatékonyan, mert a meglévő fájlok stílusát és csomagstruktúráját követve tudott új, konvenciókövető rétegeket létrehozni.

---

### 3. Adaptív elrendezés és többplatformos navigáció (Android Studio Agent Mode)

A mobilra tervezett felületet ki kellett terjeszteni tabletre, asztali alkalmazásra és teljes képernyős böngészőre is. Az Android Studio agentic módjában egy összefoglaló kéréssel indítottam:

```text
Refactor the layout and the navigation to support the different kind of sized monitors (phones, tablets) as well as webbrowser full screens with native navigation  desktop apps.
```

Itt rögtön két gyakorlati jelenség is megmutatkozott:
1. **Kvótakorlát:** Az első próbálkozásnál a `gemini-3.1-pro` modell ingyenes kvótája azonnal hibát dobott (`Quota exceeded for metric: generate_content_free_tier_requests`), így a kérést újra kellett indítani / másik modellre váltani.
2. **Automatikus „skill” használat és futásidejű hiba javítása:** Miután elindult, az agent felismerte és beolvasta a beépített `adaptive` Compose-útmutatót, majd átalakította a felületet (`AppAdaptiveScaffold`, `WindowSize`: mobil alsó navigációs sáv `< 600dp`, tableten/desktopon/weben felső/oldalsó navigáció). A böngészős WasmJS futtatáskor azonban az alábbi kivétel jelentkezett, amelyet bemásoltam az agentnek:

```text
Uncaught IllegalStateException: Configurations must be unique: [Dashboard, Dashboard].
    at com.arkivanov.decompose.router.children.ChildrenNavigator.switch
```

MI (Agent):
```text
Root Cause:
When clicking a top-level navigation destination that was already active or present in the stack, navigation.replaceCurrent or navigation.pushNew attempted to push duplicate configurations into Decompose's child stack.

Fix Applied:
1. Created navigateToTopLevel(config) checking if (childStack.value.active.configuration == config) return
2. Replaced replaceCurrent / pushNew for top-level tabs with navigation.bringToFront(config)
3. Verified compilation for both :composeApp:compileKotlinWasmJs and :composeApp:compileKotlinJvm.
```

Az agent nemcsak kijavította a navigációs logikát, hanem magától le is fordította mind a WasmJS, mind a JVM célplatformot a visszajelzés előtt.

---

### 4. Nagy képernyők szétbontása, regresszió és kontextusablak-telítődés

A funkciók bővülésével több képernyőfájl 600–970 sorosra hízott, és maradtak bennük bedrótozott színek/stílusok is. Egy nagyszabású tisztító körben kértem a refaktorálást:

```text
Nézd át a kódbázist. A theme elementek (színek, formák), ahol még nem történt meg, az erre fenntartott fileból jöjjenek, ha valami ott duplikátum akkor refaktoráld. Ha valami hiányzik add hozzá.
Ezen felül a hosszú fájlokat bontsd szét kisebb, átláthatóbb részekre. Hozz létre komponenseket tartalmazó fileokat amiket a screenek használnak. Ha lehet akkor a közös elemeket használd fel újra. Erre különösen figyelj.
Ahol lehet a warningokat is szüntesd meg.
```

Amikor az első kör után a legnagyobb képernyők továbbra is hosszúak maradtak, először **tervet (blueprintet)** kértem, és csak annak átnézése után adtam zöld utat a végrehajtásra:

```text
A GameScreen, GroupScreen, ProfileScreen, (kb 600 sorosak) QuestionsScreen (különösen hosszú 900 sor)
továbbra is nagyon hosszúak. Hogyan lehetne jobban szervezni ezeket a fájlokat kisebb komponensekre?
```

MI: létrehozott egy `refactoring_blueprint.artifact.md` dokumentumot, amely pontosan megtervezte a `components/` almappák felosztását. Ezt követően:

```text
Alakítsd át így. Ahol lehet hozz létre egyszerű composable komponenseket is, amit projekt szinten a screenek között is újra lehet használni.
```

**A buktató (funkcionális regresszió és kontextuslimit):**
A szétbontás lefordult és sokkal átláthatóbb lett, de a manuális kipróbáláskor komoly regresszió derült ki az élő és gyakorló játékban:

```text
Ez egy gyakorló játékmód. Innen elveszett a játék irányításának lehetősége.
```

```text
The next round button deosnt work either in private practice or in a real game.
```

```text
Itt nagyobb gondok vannak. Nem frissül a játákos státusza válasz után. Egyik módban se megy a gomb.
```

Az agent több körben próbálta foltozni az új komponenseket, de nem találta el a korábbi működést, ezért expliciten a Git-előzményekhez irányítottam:

```text
Továbbra se jó. Nézd meg mi volt korábban a megoldás erre.
```

Miután bemásoltam a `git show HEAD:...` kimenetét és a WebSocket forgalmi naplót is, a több mint 13 000 sorosra nőtt agent-beszélgetés elérte a modell kontextusablakának határát:

```text
Error:
Model query failed: INVALID_ARGUMENT: The input token count exceeds the maximum number of tokens allowed...
```

**Tanulság:** A refaktorálás és a hibakeresés két külön beszélgetésbe való! Ha egy hosszú szálon több nagy fájlt és git-diffet is beolvas az agent, a kontextus gyorsan megtelik és a beszélgetés használhatatlanná válik.

---

### 5. Automatizált tesztelés: 80% Kover lefedettség és Playwright E2E WasmJS-en

A tesztelési fázisban a cél egyrészt a 80%-os áglefedettség elérése volt Koverrel (beleértve a Compose fordító által generált `$composer.skipping` rekompozíciós ágakat), másrészt teljes körű, többjátékos Playwright E2E tesztek megírása a webes kliens és a futó `@backend` szerver ellen.

```text
If you can, run the coverages tests. If anything is below 80% branch coverage, write more tests.
```

A Playwright integráció előtt előbb tervezést kértem:

```text
What should I do to be able to write the playwright tests?
```

Az MI pontosan feltárta, hogy a Compose Multiplatform Web `<canvas>`-ra renderel, viszont az 1.8+/1.12-es verziók a szemantikai fát egy rejtett `#cmp_a11y_root` akadálymentességi DOM-fába tükrözik, a Google OAuth megkerüléséhez pedig `window.localStorage`-be injektált HMAC-SHA256 JWT token használható.

A megvalósítás közben azonban fontos volt a fejlesztői kontroll: amikor az agent alapértelmezésben nem a WasmJS buildet választotta a böngészős teszthez, egyetlen kérdéssel korrigáltam:

```text
Why not use wasmJS build?
```

Erre az agent azonnal áttért a `:composeApp:wasmJsBrowserDevelopmentExecutableDistribution` csomagra, írt hozzá egy saját statikus kiszolgálót (`e2e/serve.mjs`), majd a `/plan crate more e2e test scenarios` parancs hatására 9 végponttól végpontig tartó forgatókönyvet készített (többek között két elszigetelt böngészőkontextussal futó valós idejű Host + Player WebSocket meccset).

A tesztek futtatásakor a 8-as teszt (profilnév szerkesztése) elbukott. A hibaüzenet bemásolása után az agent egy valódi UI-hibát tárt fel a közös komponensben:
- A dialógus megerősítő gombja a `key(confirmEnabled)` blokkba volt csomagolva, így szövegtörlés és gépelés közben a gomb megsemmisült és újra létrejött a DOM-ban, amitől a kattintás elveszett.
- A `key(confirmEnabled)` eltávolítása és az `aria-disabled` ellenőrzés hozzáadása után mind a **9 E2E teszteset sikeresen lefutott (100% képernyő-lefedettség, 20/20 képernyő ellenőrizve)**.

---

## Modellek és munkamódok összehasonlítása

### Figma Make előnyei és korlátai Compose Multiplatform mellett

- **Előnyök:** Nagyon gyors, könnyűsúlyú környezetben lehet vele kipróbálni a felhasználói felületet és a UX-folyamatokat. A kész interaktív prototípus azonnal megosztható másokkal véleményezésre – még jóval azelőtt, hogy a backend vagy az üzleti logika elkészülne. Mivel nincs mögötte valódi üzleti logika és állapotkezelés, egy-egy elrendezési vagy folyamatbeli módosítás töredék idő alatt kipróbálható.
- **Korlátok:** A generált kimenet nem kompatibilis közvetlenül a Compose Multiplatformmal. Az átültetésnél külön tisztázni kell a pontos megjelenést, a stílusokat és a méretezést, és még így is maradhatnak jelentősebb eltérések abban, hogy egy webes drótváz elemei hogyan valósíthatók meg natív/Material 3 Compose komponensekkel.

### Gyors vs. erősebb modellek és a 3-as vs. 4-es generáció

A munka során egy **többszintű munkafolyamat** alakult ki, amelyben mindegyik modell kategóriának megvolt a maga ideális szerepe:

| Fázis | Bevált eszköz / modell | Mire működött a legjobban? |
|---|---|---|
| **1. Előkészítés és kutatás** | Webes Gemini chat | Releváns cikkek és dokumentációk gyors összegyűjtése; ígéretes forrásokból előzetes összefoglaló kérése az irány kijelöléséhez. |
| **2. Tervezés és architektúra** | Erősebb modellek (`Gemini 3.1 Pro`, erősebb `Gemini 4` variánsok) | Funkciók és architekturális minták kitalálása, a fő struktúra és alapváz elkészítése fejlesztői vezetéssel. |
| **3. Implementáció** | Gyorsabb modellek (`Gemini 3.8 Flash`, könnyebb `Gemini 4` variánsok) | A kijelölt váz alapján a konkrét megvalósítás, különösen hatékonyan, ha a repetitív részekhez előre elkészült egy referencia-minta. |
| **4. Makacs hibakeresés** | Erősebb modellek | Olyan hibák megoldása, amelyeken sem saját erőből, sem a kisebb/gyorsabb modellekkel nem sikerült túljutni – megfelelő iránymutatás mellett ezeket már eredményesen megoldották. |

A generációk közötti összehasonlításban a **Gemini 4-es modellek (Hydrogen, Argon, Carbon, Neon)** érezhetően **költséghatékonyabb és tokenhatékonyabb** munkát végeztek, mint a hozzájuk hasonló kategóriájú 3-as modellek (`Gemini 3.8 Flash`, `Gemini 3.1 Pro`).

### Munkakörnyezetek összevetése

- **Android Studio – Antigravity agent:** Összességében ez adta a legjobb fejlesztői élményt. A teljes kódbázis közvetlen elérése, a célzott fájlszerkesztés, a Gradle-fordítások és tesztek önálló futtatása lényegesen gördülékenyebb volt, mint a korábbi, sima API-tokenes chates megoldás.
- **IntelliJ IDEA – GitHub Copilot Agent (AI chat):** A legkevésbé megbízhatónak bizonyult a kipróbált megoldások közül. A munka alapvetően használható volt vele, de a folyamat nagyon lassúnak érződött, gyakran több nekifutás kellett egy-egy feladathoz, és a végeredmény jellemzően némi kézi feljavítás után vált véglegessé.
- **Webes Gemini chat:** Nem alkalmas összetett, nagy terjedelmű kódbázist érintő problémák megoldására, mert körülményes nagyobb scope-ú kódot és projektkontextust átadni neki. Emiatt elsősorban kutatásra, technológia-választásra, dokumentáció-írásra és korai tervezésre vált be, amikor még nincs kész kód vagy sok belső hivatkozás.

### Visszatérő MI-hibák és korlátok

A fejlesztés és tesztelés során több tipikus, visszatérő hibamintázat jelentkezett:

- **Végtelen javítási ciklusok:** Ha egy modell nem talált megoldást egy problémára, gyakran ugyanazokat a hibás próbálkozásokat futtatta újra és újra körbe-körbe ahelyett, hogy megállt vagy új megközelítést keresett volna.
- **Nehézkes áglefedettség teszteknél:** Tesztírásnál sokszor nagyon pontosan meg kellett adni, hogy pontosan mely sorokat kell lefedni és milyen kimenetet kell ellenőrizni, de a generált teszt gyakran még így sem tudott elérni egy-egy nehezebb ágat.
- **Figyelmen kívül hagyott módosítások:** Számtalanszor előfordult, hogy a modell nem vett észre egy korábbi vagy friss változtatást a kódban, emiatt hibás vagy elavult feltételezésre épülő eredményt adott, amit kézzel kellett korrigálni.
- **Hiányos projekt-átlátás és hosszú fájlok:** A teljes scope átlátásának hiánya miatt több duplikált kód keletkezett, és a modellek sokszor nem használták a már elkészült központi témát. Különösen a gyorsabb modellek könnyen elvesztek a hosszabb (600–900 soros) fájlokban – ezért is bizonyult kulcsfontosságúnak a képernyők kisebb komponensekre bontása.

---

## Összefoglalás

A QuizzApp fejlesztése során az MI nem egyetlen „mindent megoldó” eszközként, hanem **egymásra épülő, specializált munkafolyamatok láncolataként** működött a legjobban: a Figma Make az adatmodellből kiindulva gyors, megosztható UX-prototípust adott még a backend elkészülte előtt; a webes Gemini kiváltotta a hagyományos keresést az előkészítésnél és a dokumentációnál; az erősebb modellek kijelölték az architektúrát és megoldották az elakadt hibákat; a gyorsabb modellek pedig a kész minták alapján hatékonyan elvégezték a rutin implementációt – a legjobb élményt az Android Studio Antigravity agent környezete nyújtotta.

Ugyanakkor a gyakorlat egyértelműen megmutatta, hogy a fejlesztői felügyelet nem spórolható meg: a végtelen hibajavító ciklusok megszakítása, a duplikációk és regressziók kiszűrése, a kontextusméret és a fájlméretek kordában tartása, valamint a tesztek és hivatkozások ellenőrzése továbbra is tudatos mérnöki munkát igényel.
