---
layout: default
codename: DataEngineeringNotes
title: Tananyag készítése Data engineering tárgyhoz
tags: snippets mieset
authors: Honvéd Péter
---

# MI-esettanulmány – Tananyag készítése a `Data Engineering a gyakorlatban` tárgyhoz

## Ötlet

Lehetőségem nyílt tananyagot és labort kidolgozni egy data engineering fókuszú tárgyhoz, azon belül is Spark, Delta lake és további Big Data technológiákkal kapcsolatban. Ugyan tanulmányaim során rengeteg prezentációt tartottam, egyetemi előadói szerepben még nem próbálhattam ki magam, így nyitott vagyok az AI segítségével javítani a munkám minőségét és felgyorsítani a folyamatot.  
Magának a tananyagnak a gyártásában bátran merek ágensekkel tartalmat generálni, mivel szerencsére többéves tapasztalattal rendelkezem a területen és így felül tudom azt biztosan vizsgálni.

Az AI kétségtelenül hatalmas segítség tud lenni közel bármilyen területen és ha a lehetőség adott érdekes lehet kipróbálni. A célom elsősorban ugyanakkor nem a feladat felgyorsítására irányul. A kidolgozás során azt szeretném vizsgálni, hogy lehetséges-e olyan tananyag és laborfeladat elkészítése AI eszközökkel, amely humán erőforrással kivitelezhetetlen lenne. Nem a feladatra szánt munkámat és időmet spórolnám meg magamtól, hanem azt inkább AI használatába fektetném, hogy a végtermék jóval túlmutasson azon, amit én kézzel valaha is el tudnék készíteni. Szeretnék egy olyan minőségű és mennyiségű tudásbázist elkészíteni, amely nem csupán jövőálló, hanem hatékonyan továbbfejleszthető és a hallgatót is jobban megfogja.

## Célkitűzés
A következő feladatok készítése ágensek segítségével:
- átfogó jegyzet
- 3 előadás diasorai
- hallgatóknak szánt laborfeladat

## Használt modell

Az ötletelés részhez a ChatGPT ingyenes verzióját, a további feladatokhoz az Anthropic Claude `Opus 5.5` modelljét használtam `Low, Medium, High` effort szinteken.

## Ötletek összegyűjtése

A gyakorlati tudás, illetve a téma hatékony átadása közel sem azonos. Hiába használom a technológiákat nap mint nap, nekem is össze kell gyűjtenem a gondolataimat, amelyekből az egyes előadásokat, illetve a labort össze szeretném állítani, hogy azok minőségiek legyenek, amelyből könnyedén meg lehet ismerkedni az alapkoncepciókkal.

A következő témákat akartam főként érinteni: Apache Spark, Open table format (azon belül is delta lake), Big data koncepciók, platformok és azok összehasonlítása (főként Databricks és Snowflake). 
Ezek alapján összeírtam magamnak felsorolásszerűen egy listát, azokról a részletekről, amelyeket mindenképp ki szerettem volna fejteni, amely első ránézésre meglehetősen csekély méretű lett. Ezt követően az MI-t megkérdeztem, a különböző témákkal kapcsolatban:

```txt
Egy tananyagot szeretnék kidolgozni általánosságban Big data technikákkal, technológiákkal, architektúrákkal, platformokkal kapcsolatban. Vázlatszerűen milyen konkrét témákat érdemes megemlíteni egy 90 perces előadás keretén belül BSc, illetve MSc informatikus hallgatóknak? 
```

```txt
Egy tananyagot szeretnék kidolgozni Apache Spark-kal kapcsolatban. Szeretnék beszélni az architektúrájáról, működéséről, map reduce-ról, query engine-ről, execution engine-ről, optimalizálási technikákról, memóriakezelésről, transformation-action-ökről, batch-stream api-ról, adatstruktúrákról, best practice-ekről. Vázlatszerűen milyen konkrét témákat érdemes megemlíteni BSc, illetve MSc informatikus hallgatóknak? 
```

```txt
Egy tananyagot szeretnék kidolgozni Delta Lake-kel kapcsolatban. Szeretnék beszélni a parquet-ről, az adat valódi tárolási mechanizmusáról, előnyökről, timetravel-ről, vacuum-ról, optimalizációs technikákról, particionálásról. Vázlatszerűen milyen konkrét témákat érdemes megemlíteni BSc, illetve MSc informatikus hallgatóknak? 
```

```txt
Egy tananyagot szeretnék kidolgozni Databricks-szel kapcsolatban. Szeretnék beszélni a történetéről, az ajánlott architektúrákról, megoldásokról amit ajánl, medallion architektúráról és a best practice-ekről. Vázlatszerűen milyen konkrét témákat érdemes megemlíteni BSc, illetve MSc informatikus hallgatóknak egy 45 perces előadás keretén belül? 
```

```txt
Egy tananyagot szeretnék kidolgozni Snowflake-kel kapcsolatban. Szeretném kiemelni a sajátosságait, az előnyeit, illetve összehasonlítani a Databricks-szel. Vázlatszerűen milyen konkrét témákat érdemes megemlíteni BSc, illetve MSc informatikus hallgatóknak egy 45 perces előadás keretén belül? 
```

### Eredmények

A promptok eredményeként egy hatalmas ötlethalmaz gyűlt össze és rendkívül hasznos volt az AI segítsége.

Nagyon meglepődtem, hogy mennyi minden technológiai sajátosságról feledkeztem meg, amikor csak saját magam próbáltam összegyűjteni azokat. Sőt, az egyes javaslatokat olvasva további ötletek is jutottak eszembe, amelyeket érdemesnek szántam kifejteni. Azért volt továbbá ez a stádium rendkívül hasznos, mivel bár a gondolatok nagy része később is (amikor valóban elkezdem az előadásokat kifejteni) valószínűleg felmerült volna, azonban korai, tervezési fázisban, ahol lényeges szerepe van, hogy az egyes előadásokba mi fér is bele és mi nem, hatalmas segítséget nyújt.

### Tanulságok

- Brainstorming-ra hatalmas segítség az AI. Csupán beszélgetve vele rengeteg kreatív megoldással és ötlettel tud az ember előállni, látva a kapott javaslatokat. Annak ellenére, hogy a technológiákkal napi szinten foglalkozom és lényeges elméleti tudással is rendelkezem, furcsa volt látni, hogy erőltetve mennyi mindenről feledkeztem meg.   

## Magas szintű leírás kidolgozása

Miután elkészült a lista, hogy az egyes előadások mely témák alapján készüljenek, következhetett azok válogatása, az előadások ledefiniálása, illetve a labor koncepciójának elkészítése. A cél ebben a stádiumban egy magas szintű leírás elkészítése a `Req.md` fájlba, amely alapján további ágensek az egyes részleteket ki tudják részletesebben dolgozni, majd azokat én felül tudom vizsgálni és ki tudom egészíteni.
Ezt kezdetben a saját kiinduló ötleteimmel töltöttem fel, majd azt több iteráción keresztül finomítottam és egészítettem ki az ágens segítségével.

Fontosnak tartottam az egyes pontok kifejtése mellett irányelveket, célokat is definiálni. E mögött az indíték az igény volt a minőségibb végtermékre. Azaz igyekeztem ledefiniálni a hogyant, kiknek és a milyen módon is.

Kíváncsi voltam, hogy ezen célokra az AI milyen megoldási ötletekkel igyekszik törekedni.
Pár fontos cél:
- törekvés az érthetőségre
- látványos és magyarázó vizualizációk
- jól összeszedett struktúra
- érdekes és motiváló laborfeladat
- olyan laborfeladat kialakítása, ahol a hallgató AI eszközök használatával is szerez gyakorlati tudást

Tudván, hogy AI eszközök állnak rendelkezésemre, a laborfeladat kitalálása során igyekeztem szabadjára engedni a gondolataimat, hogy olyan minőségű és érdekességű álljon elő, amely motiválja a hallgatót, hogy valóban elsajátítson koncepciókat. 

A laborfeladat egy képzeletbeli cégről szól, amely régi, törékeny, lassú eljárásokkal tölt adatokat.
A feladat során a hallgató mint alkalmazott kell, hogy hibajegyeken dolgozzon, amelyekkel nem csupán a gyakorlatban használja a tanultakat, hanem szembesül annak hatásaival, eredményével. A hibajegyek bizonyos story point-okat érnek és a labor eredménye pedig a helyesen elvégzett story point-ok alapján tevődik össze. 
Az egyes ticket-ek különböző story point kategóriákba esnek. Vannak egyszerű ticket-ek, amelyeket könnyű implementálni és egyszerűen megoldhatók, azonban a magasabb, komplexebb ticket-ek megoldása esetén gyakran nem létezik egyértelmű megfejtés, a hallgatónak kell esetlegesen workaround-ok alkalmazásával megoldást javasolnia és implementálnia.
Egy ilyen nyílt homokozó stílusú labor előkészítése rengeteg időt, energiát, tesztelést igényelne, azonban AI használatával abban reménykedem, hogy hatékonyan ki tudom dolgozni a terveket, hogy egy ágens pontosan tudja azt implementálni.

Az egyes részletek kifejtését követően pedig egy tervet és ahhoz egy végrehajtási ajánlást kértem.

Megkértem továbbá az ágenst, hogy adjon javaslatot arra, hogy a következő lépéseket melyik modellel, milyen effort szinten és milyen prompttal érdemes elvégezni.

### Eredmények

A modell az iterációk során rengeteg hasznos javaslatot tett
- Nagy segítséget nyújtott a struktúra kialakításában, mely előadásokon mire érdemes kitérni, mi kevésbé fontos, mit-mi kövessen.
- Hatékonyan tudtuk csökkenteni és priorizálni a témákat, hogy biztosítva legyen a legfontosabbak említése és kifejtése.
- Annak kivédésére, hogy a hallgató 1 prompttal megoldja a feladatot, a modell egy rendkívül kreatív megoldással állt elő (AI próba), azt javasolta, hogy megpróbálja ő is 1 prompt alapján megoldani és ha sikerül neki, akkor nehezít a feladaton.
- Sikerült egy poénos koncepciót kidolgozni a laborra, amely koherens, könnyen megfeleltethető valódi világbeli problémákkal

### Tanulságok

- Nagy segítség volt a struktúra kialakításában. Remekül tudott priorizálni a témák között és tett javaslatokat arra, hogy melyik részre mennyi időt érdemes szánni.
- Remek analógiák. Rendkívül tetszetős és passzoló analógiákkal tudott összekötni egy kitalált világot, egy ahhoz kicsit sem illeszkedő problémahalmazzal. A válaszok gyakran érződtek kreatívnak, mintsem generált butaságnak.

## Fejlesztés kialakítása

A magas szintű terveket követve elkezdődött az ágenseknek a projekt előkészítése, hogy hatékonyabban tudják implementálni a részfeladatokat.
Ez a következőket foglalta magába:
- workflow és lépések ledefiniálása
- nyitott kérdések tisztázása
- az egyes lépések összerendelése modellekkel (melyik modellel, milyen effort szinten érdemes a feladatot végeztetni)
- alapelvek tisztázása

Az LLM a magas szintű leírást követően magától belekezdett a megvalósítási lépések tervezésébe és kifejtésébe.
A limitált tokenmennyiség hatékony kihasználása érdekében fontosnak éreztem tisztázni a modellel, hogy mely stádiumokat, milyen modellel milyen effort szinten kell végezni, amelyekre, ugyan kaptam egy ajánlást, annak helyességét ellenőrizni nem tudtam.

### Eredmények

Az ágens olyan apró részletek kidolgozásába is belekezdett, amelyeknek nem kifejezetten láttam jelentőségét. Pl.: kidolgozott egy glossary szótárat, 3 külön részletességi szinten akart kidolgozni 1 diasort.
Ezek nagy része redundáns volt és csak nehezítették számomra az ellenőrizhetőséget.

### Tanulság

Ha törekedni szeretnénk, hogy az ágens pontosan dolgozzon és csak a lényegre koncentráljon, ahhoz rengeteg előkészítés szükséges rengeteg dokumentum, pontos definíciókkal, előkövetelményekkel, és ellenőrzési pontokkal továbbá contract-okkal. Ugyanakkor ezek mind nehezítik a felhasználó feladatát, mivel mindet hatékonyan ellenőrizni és helyesen átlátni egy bizonyos stádium után közel lehetetlen.
Erre lehet további független modelleket használni, azonban azok sem tökéletesek, mivel azoknak is át kell adni a felhasználó igényeit. Összességében tehát ez egy trade-off, amelyet tervezőként vállalni kell és le kell mondani a kezdeti gyors fejlesztésről ha hatékony eredményt várunk cserébe.

## 1. Diasor 

Következhetett a diasorok elkészítése. 

Ebben az esetben az első diasor egy pilot diasorként szolgált, ahol igyekeztünk minél személyre szabott prezentációt összerakni. A folyamat közben pedig törekedtünk a részletek, igények és módszerek definiálására, hogy a többi diasor már hatékonyabban készülhessen el.


A diasor elkészítése a következő lépéseken keresztül vezetett:
1. Az adott diasorhoz tartozó `brief.md` elkészítése, amely a diasort helyezi el a témában és a többi között, kiemeli, hogy miről szól, milyen kérdéseket válaszol meg és hogyan készüljön el (milyen hangulatban, kiknek, milyen nyelven stb.).
2. A brief alapján következett egy `outline.md`. Ez tartalmazta, hogy milyen diák lesznek, milyen sorrendben, minden dia összefoglalva 1 mondatban, az előadási idő adott diához, azaz egy rövid vázlat. Ezentúl tartalmazott egy részletes leírást a vizualizációkra: milyen dián, milyen ábra szerepeljen, az léptethető-e, hogyan legyen animálva, színek és dizájn elemek használata. Itt gyakran merültek fel kérdések, illetve ellenőrzendő részletek, amelyeket egy `fact-check` ágens ellenőrzött, továbbá a nyitott kérdéseket pedig egy `outline-answers.md` fájlon keresztül iteráltunk és vezettük be
3. Jóváhagyást követően az `outline.md` alapján a modell méréseket és példákat készített az egyes diagramokhoz és példakódokhoz
4. A rendelkezésre álló anyagokból elkészítette a modell a `slides.md` fájlt, amely már maga vetítésre szánt diasor, továbbá a vizualizációkat a components mappán belül.

### Eredmények

Az első diasor készítése közel sem spórolta meg a várt időt és energiát. Rengeteg iteráción és javításon ment keresztül a fejlesztés, mielőtt elfogadhatónak minősítettem.


**Tartalom**

Egyes esetekben példa kódra volt szüksége a modellnek, hogy azt beletegye a diasorba, például parancs kimenete, létrejött fájlok. Ebben az esetben, hogy minél autentikusabb eredménnyel tudjon szolgálni, az ágens felépített egy teljes környezetet Docker-ben és ott hajtotta végre a parancsokat. Ennek minősége és eredményessége tökéletesen megfelelt és remek példákkal tudott szolgálni, ugyanakkor gyakran a kimenet és mért eredmények hosszúak voltak, és abban már nehezére esett kiemelni a lényeges részeket elsőre.

Sok esetben a modell bár az `outline.md`-ben ígéretes összefoglalást írt a diákhoz és valóban jelentőségteljes tartalmat ígért, a gyakorlatban ez nem valósult meg. A diákat levetítve egyáltalán nem érződött a dia fókusza, nem jött hatékonyan át a prezentálni kívánt tartalom. 

Hiába fordítottam a tervezési fázisban jelentős energiát a struktúra kialakítására, az implementálást végző ágens nem volt képes ezt hatékonyan megvalósítani. A diák között nem lehetett érezni a kohéziót, nem egy történetet meséltek el egy egyértelmű struktúra mentén, hanem inkább látszódott random információk és tények össze-vissza prezentálásának.

A modell túlságosan is törekedett továbbá a technológiai és történelmi helyességre. Pl.: 3 iteráció volt mire eldöntötte, hogy Delta Lake esetén a valós megjelenési dátumot, vagy a publikussá tételi dátumot helyezze fel a diára. Az apró részletek aprólékos ellenőrzése egyfelől rengeteg tokent emésztett fel, másfelől irrelevánsak voltak a diasor egészét tekintve, továbbá a túlzott pontosság még néhol el is vett az anyag érthetőségéből, hiába volt maga az érthetőség az egyik fő cél.

Probléma volt továbbá, hogy ezek összessége csak az első vetítését követően jött elő, amely azt indukálta, hogy minden hibát újra ki kellett gyűjteni, újragondolni a terveket és újragenerálni azok alapján a diasor érintett részeit.

A modell túlságosan törekedett a 90 perces időkeret betartására. Sok esetben lehagyott tartalmat vagy vágott ki érdekes részeket, csak mert az általa becsült előadási idő 90 fölé ért pár perccel.

Összességében a modell eltúlozta a tervezést és ezt az érthetőség csökkentésére tette. Az előadásban nem hagyott teret az előadó személyének, hanem egy script-elt diasort készített, amelyet bárki elő tud adni elég gyakorlással, még az is aki nem ért a témához. Ez lelketlenné, unalmassá tette az előadás hangulatát, elvette a lehetőséget az előadótól, hogy saját stílusában és készségeivel adja át az anyagot, teljesen elvetette az improvizálás lehetőségét. 
Alapvetően ez is lehet egy kívánt kimenet, de ugyanakkor nem volt a definícióban sehol instrukció erre, sőt helyeken direkt kértem, hogy hagyjon az előadónak teret, amelyet nem sikerült megvalósítania.

**Dizájn**

A diák első esetben egész kerek összetett mondatokból álltak, kulcsszavak helyett. Ez nem csupán rengeteg helyet vett el az ábráktól és túlzsúfolttá tette az összhatást, de megkötötte az előadót is, hogy saját szavaival fogalmazza meg a mondanivalóját.

Az ábrák eleinte lelógtak és rosszul voltak méretezve, nehezen olvashatóak voltak. Ezeket pontosan jelezve hatékonyan tudta javítani.

Két különböző ábra típust készített, amelyek látványosan elütöttek egymástól, de ezeket is tudta javítani aránylag hatékonyan.

Túlzottan pontosan igyekezett mindent megjeleníteni. Például csak lényeges kódsorok mutatása helyett olyan teljesnek mondható kódrészleteket adott, amelyekkel a hallgató tökéletesen tudja reprodukálni a látottakat, amely elvette a fókuszt a lényeges sorokról és nem lehetett kivenni rendesen a hatásukat.
Az ábrák is néhol túl pontosak voltak. Például tárolás esetén fontosnak tartotta az összes létrejövő fájlt mutatni (még ha abból csupán csak egy töredéke lényeges, a magyarázat szempontjából) ezzel értékes helyet véve el a dia többi részétől és bonyolítva az összképet.

Rengeteg felsorolást vagy tagolt részeket eleinte elrejtett, majd csak kattintásra animálva jelenítette meg, ezzel adva struktúrát a mondanivalónak. Ez alapvetően jó kezdeményezés, azonban ezzel szintén az előadó kezét köti meg. Ezeket több iteráción keresztül javítani kellett.

**Pilot diasor**

Az első diasor javítása rengeteg iteráción ment keresztül, mire sikerült egy általam is elfogadható végterméket készíteni.
Rengeteg lépést kellett újra és újra ellenőrizni, hogy a minőség meghaladja a kívánt szintet.

Személyesen én a modell vízesés tervezési modelljétől eltérően diasorokat agilisabban szoktam készíteni, amely lehet több probléma valódi forrása volt. Ugyanakkor kijelenthető, hogy vízesés modellel nem lehet diasort hatékonyan készíteni, mivel rengeteg részlet, pontatlanság, javítási lehetőség csak az elpróbálásokkal derül ki, amelyhez gyakran előkövetelmény egy közel kész diasor. 

A modell hatékonyan tudta visszavezetni a kéréseimet a diasorba, továbbá a pilot-ból kiindulva kiegészítette a második és harmadik diasor brief-jeit, igyekezve már a pilot esetén elkövetett hibák kizárására.

### Tanulságok

- Igényes ábrákat készített gyönyörű és szemléletes animációkkal. Hasonló animációk kézzel készítve rengeteg időt emésztettek volna fel.

- Hatékony vázlat generáció. Mielőtt a fejlesztő nekiállna a diasor elkészítésének, érdemi segítséget tud nyújtani a struktúra kialakításában. Bár érdemes eltérni tőle, de sokat tud segíteni a javaslata, hogy mire mennyi időt érdemes szánni, mi-miután érdemes, hogy következzen.

- Túlzottan igyekezett precizitásra, jelentéktelen részletek ellenőrzésére, nem tudott hatékonyan priorizálni a részletek között. Rengeteg token és idő ment el felesleges részletek aprólékos ellenőrzésére. A végeredményt nagyban rontotta a túlzott precizitásra való törekvés, ezzel más alapvetően fontosabb ugyanakkor kevésbé materializálható, definiálható értékekkel szemben.

- A hatékony ágens alapú fejlesztés túlzottan megnövelte a dokumentumok mennyiségét és nehezen ellenőrizhetővé tette azokat. A sok dokumentum között elvesztek apró hibák, amelyek a késői stádiumban a kész végtermékben jelentek csak igazán meg.

- Vízesés alapú top-down fejlesztést javasol agilissal végezhető problémákra is. A diasor pont egy olyan végtermék, ahol csak sokszori előadást követően tökéletesedik a végtermék. Ebből kifolyólag nem lehet már az elején minden részletet megfogalmazni és várni a megrendelőtől, hogy tudja, hogyan nézzen ki a diasor a végére, mivel az egy iteratív folyamat eredménye.

## Második és harmadik diasor

Az első diasor elkészültével az ágens ledokumentálta az észrevételeket és előjött hibákat, hogy a maradék két diasor elkészítése hatékonyabb legyen.

Ezt követően egy új ágens el is tudta kezdeni az első diasor elkészítése során használt tervezési, majd megvalósítási, illetve illusztrációs lépéseket.

A harmadik diasorral kapcsolatban, azonban kifejezetten alacsony igényeim és elvárásaim voltak, mivel az abban szerepeltetett példákat magam is ki akartam próbálni az egyes platformokon és onnan befotózni, hogy egyszerűbb legyen elképzelni őket, továbbá, hogy a hallgatók ismerkedjenek minimálisan a felhasználói felülettel is.
 
Példa pár ábrára:
![Komplex ábra](complex.png)
![Komplex ábra 2](complex2.png)

### Eredmények

Az ágensek a maradék diasorok esetén már észrevehetően ügyesebbek voltak.
A második diasorhoz a korábbi Docker-környezetet teljes mértékben újra tudta használni a Spark-kódok futtatására.

Az elkészült diasorok esetén elég volt csupán pár javítási iterációt elvégezni, hogy minőségben elérje az első diasorét. A javítások főként apróbb vizuális hibák voltak csupán, illetve pár tartalmi inkonzisztencia.

Fontos kiemelni azonban, hogy a struktúra még mindig erősen kifogásolható volt. Hiányzott a kohézió a diák között, nem tűnt egybefüggőnek a végső összkép. A végső stádium azonban csupán elpróbálási iterációkkal érhető el, amely azonban az előadón múlik.

Az első átnézést követően kiszúrt problémák változtatásait hatékonyan alkalmazta. Ez alapvetően előnynek tűnhet ugyanakkor egy rendkívül nagy problémát is bevezet egyszerre. Az egyes változtatások sajnos ágens munkáját kívánják meg. Bár lehetőség van rá, hogy kézzel megmódosítsam a diasort, az ahhoz szükséges idő és energiaráfordítás több és komplexebb, mintha egy hagyományos eszközzel pl.: PowerPoint-tal készítettem volna el az előadást. Ugyan PowerPoint-ban is létezik integráció ágensek használatára, az eredmény kevésbé látványos és a jelen feladat komplex animációi megkívánták modernebb eszközök használatát.

A harmadik diasor esetében az ábrák meglepően ígéretesnek tűntek annak ellenére, hogy első meglátásra saját képekkel akartam illusztrálni a platformokat.

### Tanulságok

- A modell hatékonyan alakított ki egy rám vonatkozó igényhalmazt (rám vonatkozó skill-t). Az első diasoron tanulva az igények nagy részét hibátlanul lefedte ezzel rengeteg hibát és tokent megspórolva.

- Kiváló vizualizációkat, ábrákat és animációkat készített a modell. A feladat során az iparban elterjedt koncepciókról kellett csupán ezeket elkészítenie, így felmerül a kérdés, hogy ez egyéni, rendhagyó igények esetén is hasonlóan hatékony tud-e maradni, azonban ezen kérdés nyitott marad a jelenlegi alkalmazás mellett. 

## Labor

A laborfeladat esetén egy olyan feladatot szerettem volna kitalálni, amely a hallgatónak egyszerre szemlélteti, hogy hogyan használják az ismertetett technológiákat a gyakorlatban és teszi azt érdekesen, hogy távol tartsa őt attól, hogy gondolkodás nélkül egy prompttal oldja meg azt (vagy ha mégis, legyen kedve elemezni a megoldást).

Példának erre az Advent of Code-ot hoznám fel, ahol a megoldó bár használhat AI-t, ugyanakkor motivált arra, hogy anélkül oldja meg, mivel a megoldással önmagának bizonyít.

A fent leírtak alapján a nagyvállalati világ és az Advent of Code sztori alapú részfeladatmegoldásának keresztezéséből a következő koncepciót dolgoztam ki a modell segítségével.

```txt
A hallgatónak egy állatokat foglalkoztató titkosügynök-szolgálat adatosztályán kell feladatokat megoldania.
Rengeteg adat van titkos ügynökökről, kütyükről stb., viszont az adatkezelés, a betöltések, optimalizáció rendkívül visszamaradott.

A hallgató feladata a különböző feladatok megoldása ticket-ek formájában, amelyek a különböző funkcionalitásokra, optimalizációkra, architektúrális elemekre hoz példát.
```

A történet során az egyes problémákhoz van egy minimális történeti szál is rendelve, ahol gyakran párhuzamba vannak hozva a data engineering feladatok/hibák/problémák az egyes állatfajok sztereotípiájával. Pl.: 
- aranyhalak rossz memóriájából kifolyólag mindent többször reportálnak -> hatékony adattisztítás deduplikáció
- mókusok minden reportot külön fájlba tesznek, de már nem emlékeznek hova, így lassú a query -> optimize parancs összevonja a fájlokat, particionálás használata.

Ugyanakkor van egy független feladatleírás, amely mellőzi a mese elemeit, hogy ne legyen a hallgatóra ráerőltetve, ha nem igénye ez a fajta humor.

Ebben az esetben a modellnek egyszerre kell kreatívnak és hatékonynak lennie, hogy érdekes és tanulságos feladat ötletekkel álljon elő.

A modell készít továbbá:
- Súgókat (Hint-ek), hogy hogyan érdemes a feladatot megközelíteni. Minden feladathoz tartozik kisebb, közepes és nagyobb súgó, ha a hallgató elakadna.
- Elfogadási kritériumokat
- Ellenőrzési javaslatot
- Megoldási javaslatokat
- Hibalehetőségeket, amiket általános AI egy prompt-ból valószínűleg vétene
- Elvárt kimenetet
- Példát a problémára 
- Valós világbeli példával megfeleltetést

### Eredmények

Az ágens ezt a feladatot is több lépésben valósította meg.

A következő dokumentumok foglalták össze a dokumentációt az ágenseknek a labor elkészítéséhez:
- `Labor_tema.md` a képzeletbeli világ kidolgozása (alaptörténet, szereplők), az egyes ticket-ek ötletei, párhuzam készítése a valós világbeli problémák és a gondolatvilág között
- Illetve az egyes ágenseknek
    - `lab-builder.md` a labor környezet kialakításáért felelős ágens instrukciói
    - `lab-designer.md` a labor részleteinek és feladatainak kidolgozása a környezetben
    - `naive-student.md` az AI-t promptoló hallgatót modellező ágens, aki gondolkozás nélkül próbálja megoldani a feladatot
    - `grader-builder.md` pontszámok kialakításáért felelős ágens
    
Először a témát kellett véglegesíteni. Sajnos az ágens túlságosan is sok poént akart vinni a laborba, amely fárasztóvá és eltúlzottá tette azt, nem vette eléggé figyelembe, hogy a humor szubjektív és ezt egyetemi hallgatók fogják megoldani. Például teljes viccgyűjteményt készített az egyes kulcsszavakra, szakzsargonokra. A humort ezt követően több iterációban és néhol manuálisan kellett kiirtani a dokumentáció halmazból, hogy elfogadható mennyiségűre csökkenjen.

Ezt követte az ellenőrizhetőség kialakítása. Egy olyan környezetben egyeztünk meg, amely minden hallgató számára klónozható, azonban az adat egy hallgatónkénti seed-ből lesz generálva, hogy az visszaellenőrizhető legyen.

Miután az adat is eldőlt kialakítottuk a feladatokat. Itt meglehetősen kreatív volt és remek példákkal állt elő az egyes technikák kipróbálására.

Miután sikerült összekötnöm a Databricks CLI eszközzel, el is kezdte a laborkörnyezetet és a feladatokat kialakítani. Sajnos itt rengeteg problémába ütközött. A Databricks ingyenes verziója csak limitált mennyiségű számítási kapacitást enged, így rengeteg megoldásról kiderült, hogy nem kivitelezhető. A problémák forrása rendszerint, hogy túl sok az adat, annak lassú generálása és az erre építő ellenőrzés is lelassul.
A problémákat konstatálva rengeteg változtatást kellett eszközölni a kezdetleges terveken.
- jelentősen vissza kellett venni a generált adat minőségén
- az ellenőrzést ki kellett szervezni a hallgató oldalára, amely helyet enged részükről további csalási lehetőségekre

A laborkörnyezetet és a feladatokat hatékonyan ki is alakította. Mindegyik feladathoz készített példamegoldásokat és dokumentálta a hallgatónak szánt megoldási workflow-t.

Maga a Databricks környezet lassúnak bizonyult. Tesztelésnél (és egyes implementációs szakaszokban) a Databricks-re kellett várni, amely a tervezéssel szemben vet fel kérdéseket, hogy valóban a helyes platformra esett-e a választás. A modellt ösztönöztem az adatmennyiség csökkentésére, azonban anélkül nehéz szemléltetni egy big data platform bizonyos előnyeit.

A modellt ezt követően megkértem, hogy alakítson ki egy hallgatói környezetet, ahol szúrópróbaszerűen megoldottam 1-1 feladatot. A megoldás menete azonban kevésbé volt egyértelmű, mint amire számítottam.

A feladatok bár átadták a bemutatandó funkcionalitást, kényelmetlenül sok kódot és nyelvi elemet tartalmaztak egy a platformhoz teljesen idegen számára.

Példa egy ticket-re:
>## PAWS-101 – "Pip stored everything as strings" (Easy, 2 TP)
>
>**Symptom.** Professor Hootsworth tried Pip's "typed" copy of the safe-house register and could not find the old-town safe house. Then he asked for the average gadget weight and got a number, without an error or a warning, that nobody could vouch for. Pip's comment in the notebook: `# everything is a string, so nothing breaks`.
>**Example** *(measured on the public development dataset, SF 0.02, 2026-12-08)*:
>| where | what Hootsworth saw |
>|---|---|
>| safe-house register, raw CSV | `0042 – Old Town` |
>| Pip's typed experiment | `42 – Old Town` |
>| `avg(weight_g)` on Pip's gadgets table (a STRING column) | 1245.3003112033196 |
>
>**What we ask.** Typed silver tables for `species`, `gadgets`, `safe_houses`, `offices` and `mission_participants`, whose values mean exactly what they meant in the source.
>**Expected result** *(format example – values are not the answer)*:
>- **Deliverable:** five tables `paws_silver.species`, `paws_silver.gadgets`, `paws_silver.safe_houses`, `paws_silver.offices`, `paws_silver.mission_participants`, written by `solution/PAWS-101.ipynb`.
>- **Schema and grain:** column names and types exactly as in the appendix of `TICKETS.md`, no extra columns; one row per source row (no row added or lost).
>- **Format example** (`DESCRIBE TABLE paws_silver.gadgets`, excerpt; Hootsworth's question works again):
>| col_name | data_type |
>|---|---|
>| `gadget_id` | *as in the appendix* |
>| `weight_g` | `INT` |
>| `is_recalled` | `BOOLEAN` |
>
>- **Before you submit:** `self_check` shows PASS for PAWS-101 (schema and fingerprint of all five tables); `avg(weight_g)` returns a number.
>- **Measure first:** `string_columns_before`, `string_columns_after`, `null_weight_g`.
>**Specification.** Target column names and types: appendix of `TICKETS.md`.
>**A good answer** (standard wording, §5): your hypothesis for each symptom, the profiling query that tested it, the fix; *Before/After*: `string_columns_before`, `string_columns_after`, `null_weight_g`.
>
>**In the real world…** Schema-on-read without explicit schemas silently corrupts identifiers such as postal codes, account numbers or product codes with leading zeros. Explicit schemas are a data contract between ingestion and consumers.
>
>Hints: H1–H3 available outside the repo (see README).

> A példa feladat mintamegoldása:
>![Első feladat mintamegoldás](first.png)

>Komplex feladat mintamegoldása
>![Utolsó feladat mintamegoldása](last.png)

Sajnos ebben az esetben ugyanakkor nehéz előnyösebb példákat készíteni, mivel a cél részét képzi az is, hogy a hallgató szembesüljön a valós alkalmazással, amely viszont a modell által kínált megvalósításhoz áll közelebb, mintsem egy egysoros megoldáshoz. Ebből kifolyólag itt nekem mint előadónak kell ezt mélyebben átgondolni és átdolgozni.

Ugyan a modell rengeteg dokumentumot készített dokumentációra, azok főként a logikára, esetlegesen a funkcionalitásra terjedtek ki. Úgy érződött, mintha a feladat megoldásának előismerete volna a platform felhasználói felületének, működésének ismerete. Ezt a hiányosságot is hatékonyan tudta pótolni a modell (ugyan az előadásokon is ismertetve lesz).

Összességében, azonban egy kitűnő környezetet sikerült kialakítani, ahol egy motivált hallgató tényleg hatékonyan tudja a funkciókat kidolgozni. Ugyan még rengeteg finomítást és tervezést igényel, amíg ez eljuthat a hallgatókhoz, ugyanakkor a modell segítsége valóban elérte a kívánt célt.

### Tanulságok

- A modellek rendkívül hasznosak poénok és analógiák keresésében. Meglepően szellemes és teljes hasonlatokat sikerült találnia a valós problémák és a kitalált világ elemei között.
- A modell nem képes (vagy csak nagyon körülményesen) tartalom törlésére, korábbi állapotra történő visszaállásra. Hiába kértem meg, hogy vegye ki a nem tetsző részeket (csökkentse a humorfaktort), valójában nem tette meg, hanem csak további instrukcióként írta az ágenseknek szánt dokumentációba. A végére manuálisan vizsgáltam felül és vágtam ki a részeket, elkerülve hogy eljusson a hibás rész az ágens kontextusáig. 
- Az ágens a tervezés során nem végez elég vizsgálatot afelől, hogy a kigondolt tervek valóban megvalósíthatók-e. Ugyan rengeteg helyen igyekszik a pontosságra és külön fact-checker ágensekkel végez ellenőrzéseket, sajnos teljesítménymérő POC-ok helyett egyből fejlesztésbe kezdett és utólag konstatálta a teljesítményből adódó problémákat. 
- Hatékony kódolás és implementáció. Hasonló méretű projektek esetén a kézi implementációhoz képest rengeteg időt és energiát spórolt meg, továbbá érezhető, hogy egyre kevesebb hibát hagy a végtermékben.

## Tanulságok összefoglalva

- Hatékony brainstorming és visszacsatolás
> Annak ellenére, hogy a kidolgozott témákban jártas voltam ugyan, eleinte meglepően kevés aspektust tudtam magamtól felsorolni. Kifejezetten hasznosnak bizonyult megkérdezni, hogy ő miket hozna fel és az alapján kiegészíteni a találtakat.

- Humor és analógiák tekintetében rendkívül eredményes.
> Faviccek és analógiák keresésében kifejezetten hatékonyan teljesített. Ijesztő, hogy milyen aprólékosan kifinomult megfeleltetésekkel és példa ötletekkel tudott előállni. Sok esetben nem is volt igény egyáltalán a kreativitásomra, mivel a modell szemléletesebb példákkal jött elő.

- Hatékony szemléletes vizualizációk készítésében.
> Gyakran egyszerűbb megérteni egy koncepciót egy ábráról, mint azt szöveg alapján elképzelni. Manuálisan ábrák készítése rengeteg időt el tud vinni, azonban az ágensek, modern eszközökkel rendkívül szemléletes vizualizációkat tudtak készíteni. A kész ábrák tartalmaztak továbbá igényes animációkat, amelyek tovább fokozták azok minőségét és egyszerűsítették azok megértését. Hasonló ábrákat kézzel nem érte volna meg egyáltalán készítenem.

- Kezdetleges struktúra kialakításában sokat tud segíteni
> Kezdeti fázisban, amikor még nem teljesen tisztázott a feladat menete, remek javaslatokkal tud előállni a struktúra készítésére. Az elkészült javaslat kohézív és jól összeszedettnek érződott. Remek javaslatokat tett, hogy hol és min legyen a hangsúly, mire mekkora fókuszt érdemes fektetni, remek prioritáslistát volt képes felállítani.

- Túlzottan is igyekszik precizitásra.
> Zavaróan erősen törekedett a pontos verziószámokra, apró részletek pontos átadására, amely gyakran a végcéllal szembement. Alapvetően ez képes hasznos tulajdonság is lenni, de amikor nincs erre igény (pl.: csak koncepciók szemléltetése a cél), akkor képtelen volt ennek elengedésére és rontotta a végkimenet minőségét.

- Törekedett a vízesés alapú top-down alapú módszertanokra
> A fejlesztés során igyekezett mindig előbb magas szintű terveket kialakítani, majd azokat szépen finomítani. A modell arra alapozott, hogy az egyes fázisokban képes vagyok az igényeimet kifejteni, neki elég csak azokat finomítani és implementálnia azokat. Ennek ellenére a diasor készítése olyan feladatnak bizonyult, amely erre kifejezetten alkalmatlan, mivel rengeteg probléma csak előadás során derül ki, azok változtatásai pedig érinthetik a kezdeti terveket, amelyek egy teljes újratervezést igénylnek.

- Rengeteg szöveget és dokumentumot készít
> Hasznos tulajdonság, hogy mindenről készít leírást, dokumentációt, továbbá azokat elérhetővé teszi és az ágenseket csak azok alapján dolgoztatja, ugyanakkor ez egy trade-off is az érthetőség rovására. Az elkészített dokumentumok a projekt végére elkezdtek átláthatatlanná válni és gyakran ismétlődő részek miatt kifejezetten nehéz hatékonyan ellenőrizni azokat nem beszélve a hibák kiszúrásáról. 

- Nem tud korábbi verzióra visszaállni, hatékonyan törölni.
> A git használata gyakorlatilag elengedhetetlen ágensekkel való munka során. Többször is volt, hogy nemtetszésemet fejeztem ki és ahelyett, hogy visszaváltoztatta volna, csupán megváltoztatta. Ahol mindenképpen el kellett tüntetni valamit, ott manuálisan kellett kitörölnöm az érintett részeket. Olyan élményt nyújtott mintha csak írni és olvasni tudna de törölni nem. Ugyanakkor, ha dokumentációról van szó, amelyet később más ágens használ fel, ott a ki nem törölt részletekkel csak a kontextusát szennyezzük és a lényegesebb részletektől vesszük el a hangsúlyt. 

- Sok mindent előbb jelent ki és csak utána ellenőriz.
> Ötletelésre ugyan hasznos, de gyakran javasol megvalósíthatatlan megoldásokat. Ezek kiszűrése pedig gyakran csak már késői fázisokban lehetséges, amely teljes újratervezést igényelhet. Fejlesztőnek hatékony, de a senior-i rutin gyakran hiányzik a javaslataiból.

- Skill-ek készítése.
> Alapvetően a feladat 3 diasor elkészítése. Mivel ezek mondhatni egyediek, saját igényeim szerint készültek, így nekem kell hozzájuk az igényeimet, illetve a tudásbázisomat meghatározni. Ezt nagyobb projektek esetében érdemes skill-ek formájában letárolni, hogy később újrahasznosítható legyen más projektek esetében is. Gyakorlatilag most itt is valami hasonlót sikerült megvalósítani. Komoly kérdést jelent önmagában az is, hogy mikor érdemes skill-eket készíteni adott feladathoz vagy feladat előtt. Én úgy gondoltam, hogy ilyen egyszeri esetben több idő menne el a skill elkészítésével mint az extra iterációkkal, azonban a modell itt egy köztes megoldást alkalmazott, hogy az első diasoron megfigyelte a preferenciáimat, majd azokat ledefiniálva állt csak neki a következő kettőnek, hogy azok már jóval hatékonyabban elkészüljenek. 

- Hatékony implementáció
> A magas szintű tervek kialakítását követve az implementáció gyakorlatilag hibamentesen folyt. Ugyan jöttek elő problémák, de azok túlnyomó része tervezői szinten igényelt változtatást és az újraimplementálás hiba nélkül javította is azokat.

## Záró gondolatok
A leírt esettanulmány összefoglalja, hogy egy hallgatóknak szánt tananyag kidolgozásában, hogyan tudott segítségemre lenni az AI.
Rengeteg morális kérdés merült fel bennem a labor és a tananyag elkészítése során:
- ha az AI ilyen jól el tudja magyarázni, van-e szükség egyáltalán előadókra?
- ha a hallgatókat igyekszünk ösztönözni az AI limitált használatára, az oktatóknak miért lenne szabad használnia?
- egyáltalán elő lehet-e adni élvezetesen, annak ellenére, hogy nem teljesen a saját gondolataim formálták a diasorokat, csak csupán, amit abból az AI-nak meg tudtam fogalmazni
- van-e értelme a tananyagnak, ha a hallgatók egy része az AI-t fogja kérni, hogy foglalja össze, oldja meg és csak abból fog felkészülni (rosszabb esetben az AI vizsgázik helyette)
- van-e értelme részletekbe menni, ha pár év után valószínűleg az AI fogja csak generálni ezeket a kódokat

Vannak akik megvetik az ilyen eszközök használatát és vannak akik kifejezetten előnyben részesítik. Ebből kifolyólag minden kérdés cáfolható és egyben alátámasztható is; a kérdés válasza csupán a felhasználótól függ. Úgy gondolom, hogy ha valaki igényes munkára használja fel, valóban elsajátítja az ismereteket és bátran ki mer állni az elkészült eredmény mellett, akkor megérte a használatát.

Érdemes azt is figyelembe venni, hogy a tananyag kidolgozása esetén nem az idő megspórolása vagy a gyors eredmény volt a cél, hanem ezek csupán mint eszközök voltak használva. Egy olyan különleges tananyag kidolgozása volt a cél, amely csupán ágensek használatával elég hatékony ahhoz, hogy meg is tudjon valósulni a gyakorlatban.

Az elkészült diasorok még rengeteg iteráción és próbán át fognak esni, mielőtt elérik a hallgatóságot. 
Ez igaz a laborokra is. Nem lesz olyan feladat kiadva, amely nincs megfelelő részletességgel ellenőrizve, kitapasztalva, letesztelve, különben a felhasználás során kitűzött eszmék valóban sérülnek.