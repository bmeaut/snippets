---
layout: default
codename: GeminiKepgeneralas
title: Képgenerálás és -szerkesztés Geminivel
tags: snippets mieset
authors: Somogyi Norbert
---

# Képgenerálás és -szerkesztés Geminivel

A feladat egy mobilalkalmazás egyik képernyőjén használható illusztráció elkészítése volt. Egy középkori vásári alkimista standot ábrázoló képre volt szükségem, amely illeszkedik a *Kuruzslók Quedlinburgban* című társasjáték vizuális világához. Kiindulási alapként a társasjáték szabálykönyvéből választottam ki egy illusztrációt, amelyet referenciaképként csatoltam a beszélgetéshez. A cél az volt, hogy ebből a képből kiindulva eltávolítsam a nem kívánt elemeket, majd a standot lépésről lépésre a kívánt formára alakítsam.

A feladathoz a **Google Geminit** és annak beépített képgeneráló, illetve képszerkesztő képességét használtam. A munka két beszélgetésben zajlott. Az első három lépés mindkét változatban azonos volt, ezt követően azonban az eredeti beszélgetés rossz irányba haladt. Ezért a harmadik válasznál új beszélgetési ágat (forkot) indítottam, és végül ezen az ágon jutottam el a kívánt eredményhez.

A képgenerálásnál a pontos megfogalmazás és a vizuális részletek egyértelmű meghatározása különösen fontos. A modellnek nemcsak azt kell megértenie, hogy milyen képet szeretnénk, hanem azt is, hogy milyen nézőpontból, milyen képkivágással, milyen háttérrel és milyen tárgyelrendezéssel készüljön el. A tapasztalatok azt is megmutatták, hogy a képi visszajelzés bizonyos esetekben hatékonyabb lehet, mint a szöveges utasítások további pontosítása.

## Tanulságok

- **A képgenerálás pontosabb megfogalmazást igényel, mint sok kódgenerálási feladat.** Kód esetében egy általánosabb leírásból is gyakran megfelelő eredmény születhet, képgenerálásnál azonban minden pontatlan vagy kétértelmű kifejezés a modell saját értelmezése szerint egészül ki. Érdemes ezért pontosan meghatározni a nézőpontot (szemből vagy oldalról), a formátumot (fekvő vagy álló), a képkivágást, a kép fő témáját, valamint azt is, hogy milyen elemek ne jelenjenek meg.
- **A kétértelmű kifejezések félreértelmezhetők.** A „stég” szót a stand vagy bódé értelemben használtam. Amíg a referenciaillusztráció is a beszélgetés része volt, a modell helyesen értelmezte a szándékot. Egy későbbi promptban azonban, amelyben azt kértem, hogy „a stég töltse ki az egész képernyőt”, már szó szerint vette a kifejezést, és egy valódi, tóparti fa stéget generált naplementével. Érdemes ezért pontos, egyértelmű megnevezéseket használni, például „vásári stand” vagy „árusbódé”, és szükség esetén minden promptban megismételni, hogy pontosan mire vonatkozik a kérés.
- **Képszerkesztésnél érdemes vizuálisan kijelölni a módosítandó területet.** A „tüntesd el a flaskákat a pult közepéről” típusú szöveges kérés nem feltétlenül határozza meg elég pontosan, mely tárgyakat kell eltávolítani. A képen pirossal bekarikázott terület viszont egyértelművé tette a módosítás helyét. A modell így eltávolította a kijelölt tárgyakat, miközben a közelükben lévő más elemeket és a kép többi részét lényegében változatlanul hagyta.
- **Ha a beszélgetés rossz irányba halad, érdemes egy korábbi, még megfelelő állapotból új ágat indítani.** Ha a hibás eredményt próbáljuk tovább javítani, a korábbi képek és utasítások továbbra is a beszélgetés kontextusának részét képezik, és befolyásolhatják a következő generálást. Egy korábbi, megfelelő állapotból indított fork lehetőséget ad arra, hogy a folyamatot a nem kívánt irányba vezető későbbi lépések nélkül folytassuk.
- **Előfordulhat, hogy a modell a kérés ellenére alig módosítja a képet.** Az egyik lépésben a papírszerű oldalsó háttér eltávolítását kértem, de gyakorlatilag ugyanazt a képet kaptam vissza. Ilyenkor nem feltétlenül érdemes ugyanazt az utasítást megismételni. Hasznosabb lehet a kívánt vizuális változást másképp, konkrétabban leírni – például azt kérni, hogy a pult legyen szélesebb, és érjen ki a kép két széléig.
- **Célszerű egyszerre kevés, jól körülhatárolt módosítást kérni.** Az olyan egyszerű utasítások, mint a nézőpont megváltoztatása, a fekvő képarány beállítása vagy egy üst eltávolítása, jól kezelhetők voltak. Több, egymástól független változtatás egyidejű kérésekor nagyobb volt az esélye annak, hogy a modell valamelyik részletet nem megfelelően módosítja, vagy egy korábban már elfogadható elemet is megváltoztat.
- **A referencia és a szöveges utasítás együtt adja a legjobb eredményt.** A kiinduló illusztráció segített meghatározni a kívánt rajzstílust és a stand jellegét, a szöveges promptok pedig a konkrét átalakításokat írták le. A folyamat során a referenciakép önmagában nem volt mindig elegendő: a pontosabb eredményhez a módosítások célját és határait is meg kellett határozni.

## Az eredmény

A végeredmény egy fekvő formátumú, szemből ábrázolt alkimista stand lett. A pult széles, a kép teljes szélességét kitölti, középső része pedig szabadon maradt. Ez lehetővé teszi, hogy az illusztráció az alkalmazás képernyőjén további tartalom vagy kezelőfelületi elemek mellett is jól használható legyen.

![Végeredmény](image/B8_vegeredmeny.jpg "Végeredmény")

## A munkafolyamat tanulságos részletei

### Közös kezdés – mindkét beszélgetésben azonos

Kiindulásként két képet csatoltam: a társasjáték szabálykönyvéből kivett illusztrációt, amely a stand vizuális referenciájaként szolgált, valamint egy kézzel rajzolt vázlatot, amely a pulton elhelyezni kívánt papírok formáját mutatta.

Input 1 – referencia a standhoz:

![1. input: referencia](image/input_01_referencia.jpg "A stand referenciaképe")

Input 2 – kézzel rajzolt vázlat (az eredeti halványsárga vonalakat a jobb láthatóság érdekében itt sötétebbre színeztem):

![1. input: vázlat](image/input_01_papirok.jpg "Kézzel rajzolt vázlat")

Az első promptban azt kértem, hogy a modell a referencia alapján különítse el a standot a környezetétől, és helyezze el rajta a vázlaton látható papírokat:

```text
Kérlek, készíts egy illusztrációt a csatolt referencia alapján. A képen kizárólag a középkori vásári alkimista stand szerepeljen, a környező háttérelemek nélkül. A stand pultjára helyezz el két papírlapot, amelyek formája és elrendezése a második, kézzel rajzolt referenciaképen látható mintát kövesse.

Őrizd meg az eredeti illusztráció rajzstílusát, színvilágát és hangulatát. A stand legyen jól felismerhető, a pulton lévő két papír pedig jól elkülönülten jelenjen meg. A kompozícióban a stand és a pult legyen a kép központi eleme.
```

**A modell válasza:** A stand alapvetően jól sikerült, azonban ferde nézetből, álló formátumban készült, és egy nagy üst is megjelent a pult előtt.

![1. válasz](image/01_elso_valasz_ferde.jpg "1. válasz: ferde nézet")

A következő lépésben a nézőpontot pontosítottam:

```text
Kérlek, módosítsd a képet úgy, hogy a stand pultjára pontosan szemből lássunk. A kamera nézzen merőlegesen a pult síkjára, ne oldalról vagy ferdén. A stand többi részletét, a rajta lévő tárgyakat és az eredeti illusztráció stílusát lehetőség szerint tartsd változatlanul. A módosítás elsődleges célja kizárólag a nézőpont korrigálása.
```

**A modell válasza:** A standot szemből ábrázolta, de közben egy második üst is megjelent a pulton.

![2. válasz](image/02_szemben.jpg "2. válasz: szemből, két üsttel")

Ezután a képkivágást és a képarányt módosítottam, valamint kértem az üstök eltávolítását:

```text
Alakítsd át a kompozíciót fekvő tájolású képpé. A stand pult feletti része töltse ki a kép nagy részét, a stand két oldalán pedig ne maradjon felesleges háttér vagy más környezeti elem. Távolítsd el az összes üstöt a képről, a pulton és előtte se maradjon üst.

Tartsd meg a szemből történő ábrázolást és az eredeti rajzstílust. A módosítás során a stand egyéb fontos részleteit lehetőség szerint őrizd meg.
```

**A modell válasza:** A kép fekvő formátumú lett, és az üstök is eltűntek. Ez az eredmény már megfelelő kiindulópontnak bizonyult; a későbbi forkot ebből a válaszból indítottam.

![3. válasz](image/03_fektetett.jpg "3. válasz: fekvő, üst nélkül – a fork kiindulópontja")

### „A” ág – amikor rossz irányba haladt a beszélgetés

Ebben az ágban a társasjáték borítóját csatoltam, hogy a modell a városképet is felhasználhassa a háttér kialakításához.

![A ág, 4. input](image/input_A4_varos.jpg "A városkép referenciája")

A promptban azt kértem, hogy a stand mögött jelenjen meg a referencián láthatóhoz hasonló város:

```text
A csatolt képen a társasjáték borítója látható, amely a történet helyszínéül szolgáló város vizuális referenciája. Kérlek, a stand mögötti háttérben jeleníts meg ehhez hasonló, középkori városképet.

A város illeszkedjen a stand meglévő rajzstílusához, színvilágához és hangulatához, és természetes módon épüljön be a jelenetbe. A stand maradjon a kép előterében, jól elkülöníthetően és változatlan formában. A városkép a stand mögött jelenjen meg, ne takarja el annak részleteit.
```

**A modell válasza:** A várost a stand mögé helyezte, de a korábbi pergamenszerű háttér is megmaradt. Emiatt a kép kettős, összevágott hatást keltett, a kétféle háttér nem alkotott egységes kompozíciót.

![A ág, 4. válasz](image/A4_varos_hatter.jpg "Városi háttér – nem megfelelő eredmény")

A következő kérésben azt szerettem volna elérni, hogy maga a stand töltse ki a teljes képet:

```text
A jelenlegi háttér és a stand elrendezése nem felel meg a kívánt kompozíciónak. Kérlek, távolítsd el a városképet és a pergamenszerű háttérelemeket is. A középkori vásári alkimista stand legyen a kép egyetlen témája, és töltse ki a teljes képkivágást.

Ne jeleníts meg tóparti, kültéri vagy más, a standtól független környezetet. Kizárólag magát az árusbódét és annak pultját ábrázold, szemből nézve, az eredeti illusztráció rajzstílusát megőrizve.
```

**A modell válasza:** A „stég” szó korábbi használata miatt a modell a stand helyett egy valódi, fotórealisztikus tóparti fa stéget generált naplementével. Ez jól mutatja, hogy egy korábban egyértelműnek tűnő, de több jelentéssel rendelkező kifejezés később félreértéshez vezethet.

![A ág, 5. válasz](image/A5_steg_molo.jpg "A „stég” szó félreértése")

Ezen a ponton nem láttam értelmét annak, hogy ugyanebben a beszélgetésben próbáljam tovább javítani az eredményt. A harmadik válaszból új ágat indítottam, és a továbbiakban egyértelműen a „vásári stand” vagy „árusbódé” megnevezést használtam.

### „B” ág – a fork, amely a végeredményhez vezetett

A harmadik válaszból indított új beszélgetési ágban először azt kértem, hogy a pult töltse ki a kép teljes szélességét:

```text
Kérlek, módosítsd a kompozíciót úgy, hogy a középkori vásári alkimista stand pultja töltse ki a kép teljes szélességét. A pult legyen szélesebb, és érjen ki egészen a kép bal és jobb széléig.

Őrizd meg a stand eredeti rajzstílusát, a szemből történő nézőpontot és a már kialakított vizuális részleteket. A módosítás elsősorban a pult szélességére és a képkivágásra vonatkozzon.
```

**A modell válasza:** A pult szélesebb lett, és több üveg is került rá, de az oldalsó pergamenszerű háttér megmaradt.

![B ág, 4. válasz](image/B4_pult_kitolti.jpg "A pult kitölti a kép nagy részét")

A következő promptban pontosítottam, hogy nem csupán a pult szélesítését szeretném, hanem az oldalsó háttér teljes eltávolítását is:

```text
A pultnak nem csupán szélesebbnek kell lennie: a kép teljes vízszintes területét foglalja el, egészen a bal és jobb képszélig. Távolítsd el teljesen a pult két oldalán látható pergamenszerű hátteret és minden egyéb háttérelemet.

A képen kizárólag a középkori vásári stand és annak pultja maradjon, a környezet ne legyen látható. A standot és a rajta lévő tárgyakat az eredeti illusztráció stílusában őrizd meg.
```

**A modell válasza:** A kép gyakorlatilag változatlan maradt, a kérés nem érte el a kívánt hatást.

![B ág, 5. válasz](image/B5_papir_hatter_nelkul.jpg "Szinte változatlan eredmény")

Ezután a kérést másképp fogalmaztam meg, és a pult közepére vonatkozó igényt is hozzáadtam:

```text
Kérlek, szélesítsd ki a középkori vásári stand pultját úgy, hogy az a kép teljes szélességét kitöltse, és ne maradjon látható pergamenszerű háttér egyik oldalon sem.

A pult középső részéről távolíts el minden üveget és egyéb tárgyat, hogy ott egy nagyobb, üres felület maradjon. A pult szélein elhelyezett tárgyakat és a stand többi részletét lehetőség szerint őrizd meg. Az eredmény továbbra is szemből ábrázolt, fekvő formátumú illusztráció legyen.
```

**A modell válasza:** A pult kiszélesedett, a háttér eltűnt, a középső terület nagyrészt kiürült, de néhány flaska és egy mozsár még ott maradt.

![B ág, 6. válasz](image/B6_szelesebb_pult.jpg "Szélesebb pult")

A megmaradt tárgyakat szövegesen nehéz lett volna egyértelműen megnevezni, ezért a képen pirossal bekarikáztam az eltávolítandó elemeket, és ezt csatoltam a következő prompthoz.

![Bekarikázás](image/B7_bekarikazas.jpg "A törlendő rész bekarikázva")

A kérést a vizuális kijelölésre hivatkozva fogalmaztam meg:

```text
A csatolt képen piros körvonallal jelöltem azokat a flaskákat, amelyeket el szeretnék távolítani. Kérlek, kizárólag a pirossal megjelölt flaskákat töröld a képről, és a mögöttük lévő pultfelületet, illetve hátteret természetes módon rekonstruáld.

A kijelölt területen kívül semmilyen más tárgyat, részletet vagy kompozíciós elemet ne módosíts. Különösen ügyelj arra, hogy a közelben lévő mérleg, könyv és egyéb tárgyak változatlan helyen és formában maradjanak.
```

**A modell válasza:** A bekarikázott területről eltüntette a flaskákat. Az ott lévő többi tárgyhoz – például a mérleghez és a könyvhöz –, valamint a kép többi részéhez nem nyúlt érdemben. Ez lett a végleges illusztráció.

## Összegzés

A feladat során a Gemini nem egyetlen prompt alapján készítette el a végleges képet, hanem több egymásra épülő szerkesztési lépésben jutottunk el a kívánt eredményhez. A folyamat legfontosabb tanulsága az volt, hogy a képgenerálásnál a pontos, vizuálisan is jól körülhatárolt utasítások különösen fontosak. A referenciaillusztráció meghatározta a kívánt stílust és hangulatot, a fokozatos módosítások pedig lehetővé tették, hogy a kompozíció egyre közelebb kerüljön a felhasználási célhoz.

A tapasztalatok alapján a modell jól használható egy meglévő illusztráció átalakítására és finomítására, de nem minden módosítás sikerül elsőre. A kétértelmű megfogalmazások félreértésekhez vezethetnek, egyes utasítások hatástalanok maradhatnak, és előfordulhat, hogy a modell a kérésen túl más képrészleteket is megváltoztat. Emiatt a folyamatot érdemes kisebb lépésekre bontani, minden eredményt ellenőrizni, és szükség esetén egy korábbi, megfelelő állapotból folytatni a munkát.

A legpontosabb módosítást végül nem egy hosszabb szöveges utasítás, hanem a képen közvetlenül megjelölt terület tette lehetővé. Ez jó példa arra, hogy a képszerkesztésben a vizuális visszajelzés és a szöveges prompt egymást kiegészítve használható a leghatékonyabban. A megfelelő eredmény eléréséhez tehát nemcsak a modell képességei számítanak, hanem az is, hogy a felhasználó mennyire tudja pontosan meghatározni a kívánt változtatásokat, és mennyire következetesen ellenőrzi az egyes generálási lépések eredményét.
