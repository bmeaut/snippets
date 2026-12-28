---
layout: default
codename: PresentationSpeechGenerator
title: Előadói szövegek írása prezentációkhoz MI segítségével
tags: snippets mieset
authors: Kiss Ágoston
---

# Előadói szövegek írása prezentációkhoz MI segítségével

## A feladat leírása

Rendszeresen tartok előadásokat, és ezek a prezentációk sokszor nem egyedül az én munkám: van, amit átvettem, van, amit kollégákkal közösen állítunk össze. Kíváncsi voltam, hogy a mesterséges intelligencia egy kész prezentációhoz milyen előadást írna, és, hogy ellenőrizhető legyen, olyan ppt-ket adtam be neki, amiről én már tartottam előadást, így össze tudtam vetni az MI verziójával.

Három, egymástól nagyon különböző előadáshoz kértem szöveget:

| Előadás | Közönség | Időtartam | Diák száma |
| --- | --- | --- | --- |
| A robotika múltja, jelene és jövője | 60+ korosztály, laikusok | 60–70 perc | 33 |
| Mikrokontroller alapú rendszerek, 1. gyakorlat | Villamosmérnök hallgatók | 90 perc | 26 |
| RobonAUT hardvertervezési szeminárium | A verseny résztvevői (hallgatói csapatok) | kb. 120 perc | 59 |

Mindhárom esetben csak a .pptx fájlt adtam át, és pár szóban leírtam a közönséget, a célt és az időtartamot. Konkrét formai elvárást (jelölések, időbeosztás, kérdések) nem adtam meg, ezeket az MI maga találta ki. A gyakorlathoz később a tantárgyi jegyzetet is megadtam, hogy azzal vesse össze a már megírt szöveget.

A feladatot több gyártó modelljével is kipróbáltam (ChatGPT, Gemini, Claude), de az eredmény minden esetben eléggé hasonló lett, csak apróságokban, hangsúlyokban, arányokban tértek el egymástól. Ezért itt most összehasonlítás helyett csak azokat a generátumokat elemzem, amik számomra a legjobban tetszettek, és ezeket a **Claude Opus** modellje adta. A kész szövegeket az MI nem a chatbe írta, hanem szerkeszthető dokumentumként hozta létre. Először csak a dokumentum vázát (címeket és üres, „folyamatban” jelzésű szakaszokat) tette fel, majd szakaszonként töltötte fel. Így már írás közben olvasni tudtam, utána pedig közvetlenül a dokumentumban tudtam javítani, kommentelni, és az MI is ott tudott módosítani.

## Tanulságok

- Egy prezentáció és két mondat a közönségről elég egy jól használható első változathoz. A szöveg felépítése, hangneme és a magyarázatok mélysége mindhárom közönséghez jól illeszkedett: a laikusoknak hétköznapi párhuzamokkal magyarázott, a hallgatóknak táblás számolásokat és kérdéseket írt várt válaszokkal, a versenyzőknek gyakorlati, tapasztalati tanácsokat.
- Az MI nem csak a diák szövegét olvasta ki, hanem a diákat képpé alakítva az ábrákat is megnézte. Amit viszont nem tudott megnézni (videók tartalma, saját projektjeink részletei), azt a legtöbb esetben nem találta ki, hanem jelölt helyőrzőt hagyott, és a végén fel is sorolta ezeket. Néhány helyen azonban mégis feltételezésekbe bocsátkozott, ezeket csak utólag javította.
- A diákon lévő számokból önállóan további, az előadásba illő számításokat készített, és ezeket kérdésként építette be a szövegbe. Ezek a számítások helyesek voltak, de egy-egy kérdésre adott várt válasz zavarosra sikerült.
- Sokszor említett olyan részeket, vagy hivatkozott olyan részekre, amelyek a prezentációban csak később kerültek elő, ebből is látszik, hogy nem mindig csak az adott diát dolgozta fel, hanem a prezentáció egészét felhasználva próbálta megfelelő kontextusba helyezni az egyes részeket.
- Az esetleges elírásokat vagy elavult adatokat magától észrevette: a robotikás előadásnál webes kereséssel ellenőrizte a statisztikákat, és jelezte, hogy a dián szereplő szám már nem friss.
- A magyar nyelvű szövegben volt azért elgépelés (hiányzó vagy rossz ékezet, összecsúszott betűk, sőt egy nem létező szó is). Az MI ezek többségét a következő írási lépésben magától kijavította, de nem mindet. Elmondás előtt a szöveget mindenképp át kell olvasni.
- Hajlamos magabiztosan kiegészíteni olyan részleteket, amelyeket nem ismer: kitalált tapasztalatra hivatkozott, szabályt írt le, amelyet nem tudhatott, és túlzó állításokat tett. Ezek egy részét saját maga visszavonta, de ezekre olvasáskor külön figyelni kell.
- Ha a módosításokat javaslatként kérjük a dokumentumba, mindegyiket egyenként el lehet fogadni vagy elvetni. Így a végső döntés a miénk marad, és nem kell két változatot összevetni.

## A munkafolyamat tanulságos részletei

### 1. Ismeretterjesztő előadás a robtikáról

Az első előadás egy idősebb, laikus közönségnek szóló ismeretterjesztő előadás volt a robotika történetéről, jelenéről és jövőjéről.

Prompt:

```prompt
Ehhez a prezentációhoz írd meg a szöveget, amit elmondjak (60-70 perc). A célközönség 60+ korosztály, főleg laikusok. A cél az ismeretterjesztés, és a robotika világának közelebb hozása a hétköznapi emberhez.
```

Az MI először kiolvasta a diák szövegét, majd a diákat képpé alakítva megnézte az ábrákat is. Ebből derült ki például, hogy a 4. és az 5. dia tartalma azonos (csak egy animációs átvezetés), a 7. dián pedig egy videó van. Ezután létrehozta a dokumentumot, és szakaszonként töltötte fel. Az elejére egy útmutatót tett időbeosztással és a jelölések magyarázatával, majd diánként jött az elmondandó szöveg, kattintási és szünetjelölésekkel, valamint a közönségnek feltehető kérdésekkel. A legelső dokumentumnál egy kommentet is hagyott a 7. diánál, amelyben a pingpongrobotos videó részleteit kérdezte tőlem.

A szövegben olyan hétköznapi párhuzamokat használt, amelyek ennek a korosztálynak ismerősek: a robot szó cseh eredetét a jobbágyok „robotjával” kötötte össze, az 1969-es eseményeknél a holdraszállást idézte fel, a navigációs algoritmusoknál a telefonos térképalkalmazást hozta példának. Magától beleírta Kempelen Farkas sakkozógépét is, mint magyar vonatkozást, és a végén a várható kérdésekre is írt rövid válaszvázlatokat (pl. „Elveszik a robotok a munkát?”, „Figyel engem a robotporszívóm?”).

Arra is figyelt, hogy egy idősebb közönségnél az idegen szavakat (szenzor, autonóm, humanoid) egyszer magyarul is elmagyarázza, a számokat pedig hétköznapi dolgokhoz kösse (pl. egy hajszál vastagsága, egy mikrohullámú sütő mérete).

#### Friss adatok keresése

A jelenlegi helyzetet bemutató diáknál az MI webes kereséssel ellenőrizte a statisztikákat. Kiderült, hogy a dián szereplő, „közel 4,5 millió” ipari robotról szóló adat már nem friss: az idén megjelent nemzetközi jelentés szerint már 5 millió felett van ez a szám. Az önvezető taxikról szóló résznél is a legfrissebb állapotot írta le. A szövegbe az új számot írta, és jelezte, hogy a diát is érdemes frissíteni.

#### Amit nem tudott, és amit mégis kitalált

Az előadásban szerepelt felirat nélkül egy videó a saját tanszéken fejlesztett pingpongozó robotkarról. A videóról az MI semmit nem tudott, ezért a bevezetőjébe szögletes zárójeles helyőrzőt tett, hogy oda én írjam be a projekt részleteit. Ugyanakkor a videó utáni részbe általánosan helyes dolgokat írt arról, hogy milyen problémákat kell megoldani egy ilyen fejlesztés során, például prediktálni kell a labda mozgását. Először azt írta, hogy „figyeljék meg, a robot már akkor elindul, amikor a labda még csak elhagyta az ellenfél ütőjét”. Ezt nem láthatta, csak feltételezte.

#### Elgépelések

Írás közben az MI rendszeresen talált hibát a saját szövegében, és a következő írási lépéssel együtt ki is javította ezeket. Egy hiba viszont átcsúszott, és csak én vettem észre az átolvasás során:

Prompt:

```prompt
a 29. dia szövegében mit jelent, hogy "hörösségüket összehúzni"?
```

MI:

```MI
A „hörösségüket” nem létező szó, én írtam el. A „szemöldöküket összehúzni” akart lenni: a szociális robotok úgy tudják mozgatni az arcukat, hogy a szemöldökük összeránduljon, ahogy az ember ráncolja a homlokát, ha gondolkodik vagy rosszallóan néz.

A dokumentumban kijavítottam [...]
```

Az MI a hibát elismerte és azonnal javította a dokumentumban. A tanulság az, hogy egy ilyen hosszú szöveget nem lehet átolvasás nélkül elmondani: egy nem létező szón az előadó könnyen megakad.

A végén felsorolta, amit nekem kell ellenőrizni:

```MI
[...]
1. **7. dia (pingpongrobot):** a videóról semmit nem tudtam, ezért a bevezetőben szögletes zárójelben hagytam helyet a részleteknek. Ide tettem egy kommentet is: ha leírod, ki és mikor építette, beírom a szövegbe.
2. **22. dia:** a dián „közel 4,5 millió” robotkar szerepel. A Nemzetközi Robotikai Szövetség idén szeptemberi jelentése szerint 2025 végén már 5 millió ipari robot dolgozott. A szöveg az új számot mondja, ezért érdemes a diát is átírni.
3. **4–5. dia:** a két dia tartalma azonos, ezért egynek vettem őket. A szöveg a 4. diához tartozik, az 5.-nél csak továbbkattintasz.
[...]
```

### 2. Tantárgyi gyakorlat

A második anyag egy gyakorlat anyaga volt a Mikrokontroller alapú rendszerek című tárgyból. Az első feladatban egy i8080-as mikroprocesszorból és a hozzá tartozó támogató áramkörökből kell 8051-et kiváltó mikroszámítógépet tervezni, utána a jelzőbitekről, majd a bitváltozókról van szó.

Prompt:

```prompt
Egy másik prezentációhoz is szeretnék szöveget. Ez egy egyetemi gyakorlat a Mikrokontroller alapú rendszerek tantárgyhoz. 90 perc.
```

Itt az MI az előző tapasztalatok alapján azonnal létrehozta a dokumentum vázát, még a fájl beolvasása előtt. Emiatt a szakaszok kezdetben általános címeket kaptak („Fő rész diánként – a prezentáció feldolgozása folyamatban”), és ezek csak a feltöltéskor kaptak tényleges tartalmat.

A stílus itt teljesen más lett: diánként kérdéseket írt a hallgatóknak, mindegyikhez a várt választ (ezt csak az oktató látja), és jelölte, hol érdemes a táblán közösen számolni. Úgy számolta, hogy a 90 percből kb. 60 perc a beszéd, a maradék a táblás munka és a kérdések. Az útmutatóban azt is jelezte, hogy a szöveg tegezi a hallgatókat, és melyik helyeket kell átírni, ha valaki magázza őket.

#### Kidolgozott számpéldák

A diákon szereplő számokat az MI lépésenként levezette. Az órajel-választásnál (a soros port pontos baudrátájához szükséges, 2 MHz alatti processzor-órajel) bemutatta, miért nem jó sem a 3-as, sem a 4-es osztó a kerek 2 MHz-nél, és hogyan jutunk el az 1,8432 MHz-hez és a 16,5888 MHz-es kvarchoz. Hozzátette azt az érdekességet is, hogy az 1,8432 MHz többszörösei (pl. a 11,0592 MHz) ezért szerepelnek ma is sok mikrokontrolleres panelen.

A túlcsordulás-jelzőbiteknél négy kidolgozott összeadási példát készített, egy táblázatban, előjeles és előjel nélküli értelmezésben is. A példákat úgy választotta, hogy a carry (CY) és az overflow (OV) mind a négy lehetséges kombinációja előforduljon. Ezek a példák helyesek voltak.

#### Zavaros válasz és megalapozatlan indoklás

A memóriatérképnél feltett egyik kérdésre (mi történik, ha a program a 9000h címre ír, részleges címdekódolás mellett) az első változatban zavaros, egymásnak ellentmondó várt választ adott. Ezt a következő írási lépésben magától átírta egy egyértelmű magyarázatra.

Egy másik kérdésnél azt írta várt válaszként, hogy azért került 2 kB RAM a rendszerbe (128 bájt helyett), mert „kisebbet nem nagyon lehetett kapni”. Ezt semmi nem támasztotta alá, csak később, a jegyzettel való összevetéskor cserélte le a jegyzet indoklására.

#### Eltérés a diák és a valós áramkörök között

A diák és a valós áramkörök között az MI talált egy eltérést is: a dia szerint a megszakításvezérlő (i8259) RST utasítást tesz az adatbuszra, a valódi i8259A viszont 8080-as módban három bájtos CALL utasítást ad ki. Ezt egy kihagyható bekezdésben megemlítette, és az útmutatóban külön jelezte, hogy döntsem el, mennyire akarok belemenni.

A 19. dián lévő kérdőjelet úgy értelmezte, hogy a diák arra kérdez rá, mely jelzőbitek hiányoznak a 8051-ből (zero és sign flag). Ez egy ésszerű, de nem ellenőrizhető feltételezés volt, és ezt később maga is jelezte.

### Összevetés a tantárgyi jegyzettel

Ezután átadtam a gykorlat írott jegyzetét PDF-ben, és megkérdeztem, ennek ismeretében min változtatna.

Prompt:

```prompt
Ebben a PDF-ben van a gyakorlat jegyzet anyaga (5-20. oldal) Ez alapján van amit változtatnál az előzőleg írt előadás szövegén?
```

Az MI a jegyzet megadott oldalait képként olvasta be, mert a PDF ábrákat és képleteket is tartalmazott. A módosításokat nem a chatben sorolta fel, hanem 19 javaslatként tette be a dokumentumba, amelyeket egyenként el lehet fogadni vagy elvetni. A javaslatok három csoportba sorolhatók:

| Javaslat típusa | Példa |
| --- | --- |
| Kiegészítés a jegyzetből | A mikroprocesszorok és -kontrollerek történeti háttere (4004, 8048, 8051), a beágyazott alkalmazások hét alapvető eleme, a fejlesztési időre vonatkozó gondolatok |
| Pontosítás | „kb. tíz IC” helyett „legalább 9 LSI integrált áramkör”; az ×1-es soros mód „nem ajánlott”; a számlálók kaszkádosíthatók |
| A jegyzet hangsúlyainak átvétele | A rossz jelzőbit vizsgálata „a lehető legnehezebben felderíthető hibát” okozza; a bitműveletek 3–4-szeres gyorsulást adnak |

Egy érdekes eset is volt a javaslatok között:

```MI
[...]
A jegyzet következetesen azt írja, hogy a 8259 egybájtos RST utasítást tesz az adatbuszra. A szövegemben volt egy betoldás arról, hogy a valódi 8259A 8080-as módban [...] CALL utasítást ad ki. Ez a chipre igaz, de ellentmond a tananyagnak, és összezavarhatja a hallgatókat. Ezért ezt a bekezdést és az útmutatóban hozzá tartozó megjegyzést törlésre javaslom.
[...]
```

Vagyis a saját korábbi, szakmailag helytálló kiegészítését javasolta visszavonni, mert a tananyaggal való összhangot fontosabbnak ítélte. Ugyanakkor azt is jelezte, amit a jegyzet alapján sem tudott eldönteni:

```MI
[...]
**Egy dolgot a jegyzet nem dönt el:** a 19. dián van egy kérdőjel. Úgy értelmeztem, hogy a hiányzó Z és S jelzőbitre kérdez rá, a 8051-nek ugyanis nincs ilyen jelzőbitje. A jegyzetben erről nincs szó, úgyhogy ha a kérdőjel mást jelent (például csak egy animációt), ezt a részt írd át.
[...]
```

A javaslat mód nagyon hasznosnak bizonyult: nem kellett egy teljesen új változatot összevetnem a régivel, hanem minden változtatást a saját helyén láttam, áthúzott és beszúrt szövegként.

### 3. RobonAUT verseny hardveres szeminárium anyaga

A harmadik anyag a tanszéki RobonAUT verseny hardvertervezési szemináriuma volt, négy előadóval, 59 diával, sok mérési eredménnyel és előadói jegyzetekkel.

Prompt:

```prompt
Köszönöm, egy másik prezentációhoz is szeretnék előadás szöveget kérni. Ez a RobonAUT versenyzőinek szól, főként a hardveres, mechanikai kihívásokról, alkatrészekről, ajánlott megoldásokról. Időtartam körülbelül 120 perc
```

Az MI a diák előadói jegyzeteit is felhasználta: ebből tudta, hol kell az autót élőben megmutatni, mely részeket kell kiemelni a szabályzatból, vagy hogy a szervó vezetékeinek színe gyártónként eltér, de a lábkiosztás ugyanaz. A bemutatós részeket külön jelöléssel látta el. Mivel a dián négy előadó szerepelt, az időbeosztásban egy üres oszlopot hagyott, hogy szét lehessen osztani a témákat, és a témahatárokat javasolta váltási pontnak.

Többször előfordult, hogy az egymás utáni diák ugynannak az ábrának egyre több részletét fedték fel, tehát nem teljesen különálló tartalmuk volt, ezt is helyesen felismerte, és jelezte.

#### Számítások a mért adatokból

A dián szereplő mért értékekből több, az előadásba illő számítást is készített:

- a motor ellenállásából és induktivitásából kiszámolta a villamos időállandót (0,8 ms), és ebből magyarázta el, miért nem jó a gyári vezérlő 1 kHz-es kapcsolási frekvenciája, és miért kell 20 kHz fölé menni;
- a motorindításkor mért áramból és akkumulátor-feszültségesésből kiszámolta az akkumulátor belső ellenállását (kb. 47 mΩ), és ebből indokolta, miért kell külön segédakku a vezérlő elektronikának;
- a motoráram-mérés jelszintjéből egy ADC-leolvasási példát készített;
- a vonalérzékelő beolvasási idejéből kiszámolta, mennyit halad az autó 3 m/s sebességnél, amíg egy új mérés elkészül (kb. 2 cm, illetve 0,7 cm).

Ezek a számítások helyesek voltak, és jól illeszkedtek a diák mondanivalójához.

#### Kitalált részletek

Ennél az előadásnál fordult elő a legtöbb olyan állítás, amelyet az MI kiegészítésként, forrás nélkül írt bele. Ezeket utólag ő maga vette észre és javította:

| Eredeti megfogalmazás | Mi volt vele a gond? | Javított változat |
| --- | --- | --- |
| „Egy tanács a két évtized tapasztalatából” | A verseny múltjára vonatkozó kitalált adat | „a korábbi évek tapasztalatából” |
| „Sok csapat több hetet dolgozik egy olyan funkción, amit a szabályzat nem pontoz” | Megalapozatlan általánosítás | „Előfordul, hogy egy csapat…” |
| A költségkeret túllépésére vonatkozó szabály | Kitalált szabály | Helyőrző: pontosítsd a szabályzat alapján |
| A motorvezérlő engedélyező bemenete „lebegő láb esetén letilt” | A kapcsolásból nem következik | „ha a lába alacsony szintre kerül” |

A mikrokontrollerről a dián szereplő adatokon túl a saját tudásából is írt (pl. hogy milyen processzormag és neurális gyorsító van benne). Ezek a részletek ugyan helytállóak, de nem a diáról származnak.

Az első néhány dián egy elírás miatt nem stimmeltek a méretek, erről azt hitte, hogy van egy korábbi és egy aktuális változat az autóból, ezt azóta javítottam a prezentációban.

A végén ezúttal is felsorolta, amit nekem kell kiegészíteni:

```MI
[...]
1. **Fékezési mérések (30–34. dia):** csak a képek és a két videó címe állt rendelkezésemre. Itt a szöveg általánosabb, és helyet hagy a saját magyarázatnak.
2. **Dátumok:** a címdián 2026. szeptember 18., az 57. dián október 12. szerepel, mindkettő már elmúlt. [...]
3. **Költségkeret:** a várható kérdések között nem írtam választ arra, mi történik a 80 ezer forint fölötti költségekkel, mert ezt nem tudom.
[...]
```

A bemenetként adott prezentációk és a hozzájuk tartozó szövegek fájljai megtalálhatóak a [mellékletek](Melleklet/Melleklet.zip) között.