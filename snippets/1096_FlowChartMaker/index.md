---
layout: default
codename: FlowChartMaker
title: Kézzel rajzolt ábrák digitalizálása MI segítségével
tags: snippets mieset
authors: Kiss Ágoston
---

# Kézzel rajzolt ábrák digitalizálása MI segítségével

## A feladat leírása

A különböző dokumentációkhoz sokszor kell különböző ábrákat készíteni, pl. folyamatábrákat algoritmusokhoz, blokkvázlatokat különböző rendszerekhez, de akár tervezéskor is kiindulhatunk ilyen rajzokból. Ezeket tapasztalatom szerint gyorsabb kézzel, papírra felvázolni, de a szép, szabványos digitális változat elkészítése egy szerkesztőprogramban már időigényes. Ha pedig kész programkódról szeretnénk ábrákat, akkor a kézzel rajzolást kis is lehet hagyni, és egyből a kódból generálni folyamatábrát.

Azt szerettem volna kipróbálni, mennyire tudja ezt az MI átvenni. Az elsődleges cél az volt, hogy egy lefotózott rajzból szabályos, szabványos ábra legyen, sima képként és szerkeszthető fájlként is. Ezután azt is kipróbáltam, hogy az ábrához íjon kódot, illetve kódból rajzoljon ábrát. Végül a kört blokkvázlatokra és kapcsolási rajzokra is kiterjesztettem.

A beszélgetés során a bevált munkamenetből skill lett, a végén pedig egy webes felület, ahol ezeket a funkciókat bárki használhatja telepítés nélkül.

A feladatot a **Claude Opus** modellel oldottam meg. Az MI hozzáfért a helyi projektmappához, és parancsokat is tudott futtatni a gépemen.

## Tanulságok

- A fotóból való digitalizálás meglepően jól ment. Akármilyen csúnyán (de reálisan) írtam, felismerte a szövegeket. Az alakzatok és vonalak rendezetten, szabályosan helyezkedtek el, függetlenül a rajz pontatlanságaitól.
- Kódból elsőre szó szerint a kódot írta a dobozokba. Ha a lépések jelentését szeretnénk látni, azt külön kérni kell, de utána ezt meglepően jól kitalálja a változónevekből és konstansokból.
- A kézi rajzot ki is tudja pótolni, az egyértelmű satírozásokat, javítgatásokat is felismeri és kezeli.
- Ha nem is adunk meg példát korábbi, saját munkáinkból egy feladathoz, megpróbál keresni a számítógépen olyan projektet, amiből ki tud indulni. (Persze csak ha van hozzáférése)
- Az MI-t érdemes lehetőségekről is kérdezni. A webes felületnél leírta a választható megoldások előnyeit és hátrányait, és ezek alapján könnyű volt dönteni.
- A platformok korlátait az MI ismeri és megkerüli. Amikor a webes felületről nem lehetett `.drawio` kiterjesztésű fájlt letölteni, zip-be csomagolta.
- A skill a beszélgetés során folyamatosan bővült. Minden új bemenettípus (blokkdiagram, kapcsolási rajz) után kérés nélkül is frissítette a leírást és a szkripteket.

## A munkafolyamat tanulságos részletei

### Kezdő prompt

Kezdésként egy kézzel rajzolt, egyszerű ciklust tartalmazó folyamatábra fotóját csatoltam a kéréshez. A célom a minél gyorsabb skiccelés volt, nem figyeltem a szép írásra, vagy a vonalak egyenességére. Még egy lesatírozás is szerepelt a rajzon.

Prompt:

```prompt
A mellékelt képen látható folyamatábrát szeretném digitalizálni. A folyamatábrák szabványos formátumát betartó, szabályos verzió legyen. Legyen egy sima kép, illetve egy szerkeszthető verzió is, amit a draw.io oldalon tudok tovább szerkeszteni.
```

Az eredménybe nem lehetett belekötni.
Az MI egy PNG képet és egy `.drawio` fájlt készített. A draw.io fájlban az élek az alakzatokhoz kapcsolódnak, így ha egy dobozt arrébb húzok, a nyilak vele mennek.

A gépen nem volt Python, ezért az MI a Windows beépített rajzolókönyvtárával (System.Drawing) PowerShellből rajzolta meg a képet, a draw.io fájlt pedig közvetlenül XML-ként írta meg. Ezzel nekem nem kellett foglalkoznom.

<p align="center">
    <img src="Kepek/folyamatabra1_foto.jpg" width="45%">
    <img src="Kepek/folyamatabra1.png" width="45%">
</p>

### Kód a folyamatábrához

Ezután kódot kértem az ábrához, előbb C nyelven, majd RISC-V assemblyben.

Prompt:

```prompt
RISC-V assembly nyelven is írj egy kódot hozzá
```

Az assembly kódban a RARS szimulátor rendszerhívásait használta, és a fájl elejére regisztertáblázatot írt. A kódhoz próbaprogramot is adott, amit megjegyzésben elkülönített a folyamatábrának megfelelő résztől. Fordítható és futtatható volt egyből a végeredmény.

### Összetettebb ábra, belejavításokkal

A második rajz több részből állt, és szándékosan szerepelt benne egy utólag belenyilízott rész is, ami így csak a rajz oldalára fért el. A vonalak és az íráskép továbbra is egy gyors skiccelést tükröztek.

Az MI kérdés nélkül berakta a megfelelő helyre az utólag odarajzolt részt, és ismét egy szabályos, szép ábra lett az eredmény.

<p align="center">
    <img src="Kepek/folyamatabra2_foto.jpg" width="45%">
    <img src="Kepek/folyamatabra2.png" width="45%">
</p>

### Hiányzó alakzatok pótlása

A harmadik rajzomon csak szövegek és nyilak voltak, keretek nélkül. Kíváncsi voltam, felismeri-e, melyik szöveg milyen alakzatba való.

Prompt:

```prompt
a folyamatabra3_foto.jpg képből is szeretnék ugyanolyan kimeneteket. Itt hiányoznak az alakzatok, azokat pótold
```

A kérdésszerű, „igen/nem” ágakkal folytatódó szövegből rombusz lett, a „Start” és „Return” feliratokból ovális, az értékadásokból téglalap. Itt is készült szerkeszthető változat és programkód is az ábrához.

<p align="center">
    <img src="Kepek/folyamatabra3_foto.jpg" width="45%">
    <img src="Kepek/folyamatabra3.png" width="45%">
</p>

### Kódból folyamatábra, szemantikus feliratokkal

A fordított irányt is kipróbáltam. Először egy RISC-V házi feladat egyik szubrutinjából kértem folyamatábrát, majd bemásoltam egy C függvényt (`Is_servo_at_home`), egyéb magyarázat nélkül. Az MI felismerte, hogy ebből is folyamatábrát szeretnék, és megkérdezte, kérek-e mellé assembly kódot is.

```cpp
uint8_t Is_servo_at_home()
{
	Get_Axes_pos(3);
	if(SERVO_CENTER_MIN < Current_Pos[0] && Current_Pos[0] < SERVO_CENTER_MAX)
	{
		if(SERVO_CENTER_MIN < Current_Pos[1] && Current_Pos[1] < SERVO_CENTER_MAX)
			{
				if(SERVO_CENTER_MIN+2 < Current_Pos[2] && Current_Pos[2] < SERVO_CENTER_MAX-2)
					{
						return 1;
					}
				else
				{return 0;}
			}
		else
		{return 0;}
	}
	else
	{return 0;}
}
```

Az első változatban a dobozokban szó szerint a kód szerepelt, például `SERVO_CENTER_MIN < pos[0] < SERVO_CENTER_MAX`. Ez helyes volt, de egy folyamatábrától inkább azt várnám, hogy elmagyarázza, mit csinál a kód.

Prompt:

```prompt
A szövegeket úgy írd meg, hogy ne a kód részei legyenek benne, hanem a szemantikai jelentésük. Próbáld meg kitalálni, mit csinálhat a függvény, és az alapján
```

Az MI a függvény- és változónevekből, valamint a konstansokból kikövetkeztette, hogy a függvény egy három tengelyes, szervós rendszer alaphelyzetét ellenőrzi. Ehhez a feliratokat is átírta, és mellé adott egy táblázatot, hogy melyik kódrészletből melyik felirat lett:

| Kód | Felirat |
|---|---|
| Get_Axes_pos(3) | A 3 tengely aktuális pozíciójának lekérdezése |
| MIN < pos[0] && pos[0] < MAX | Az 1. tengely a középállás tűréssávjában van? |
| MIN+2 < pos[2] < MAX-2 | A 3. tengely a középállás szűkebb tűréssávjában van? |
| return 1 / return 0 | Eredmény: a szervó alaphelyzetben van / nincs alaphelyzetben |

Azt is magától csinálta, hogy a 0-tól számozott tömbindexekből „1. tengely” lett, a több helyről induló `return 0` ágakat pedig egy közös gyűjtővonalra vezette, egyetlen eredménydobozba.

![Folyamatábra kódból](Kepek/Is_servo_at_home.png)

### Skill létrehozása

Mivel a munkamenet bevált, szerettem volna máskor is használni anélkül, hogy újra el kelljen magyaráznom.

Prompt:

```prompt
csinálj ezen beszélgetés alapján egy skill-t. Bemenetként ha képet kap, csinál digitális folyamatábrát, és mindig megkérdezi, hogy írjon-e kódot hozzá és, hogy milyen nyelven. Ha kódot kap, csinál hozzá folyamatábrát, igyekszik a szemantikai tartalmat belefoglalni, ha lehetséges
```

A skill egy mappa lett, benne a leírófájllal (`SKILL.md`), egy általánosított renderelő szkripttel és két kipróbált mintaleírással. A leírásba a beszélgetés során kiderült szabályok is bekerültek: az alakzatok jelentése, az elrendezés bevált méretei, a szemantikus feliratok szabályai példákkal, és az, hogy fotó esetén mindig kérdezzen rá a kódra.

### Blokkdiagram

A következő bemenet egy szabályozási kör blokkdiagramja volt, kódot ehhez nem kértem. A renderelő eddig csak folyamatábra-alakzatokat ismert, ezért az MI kibővítette: keret nélküli jelnevekkel (R, Y), teli elágazási pontokkal és nyíl nélküli vonalakkal. A skill leírását is frissítette, hogy blokkdiagramnál ne kérdezzen rá a kódra.

Két apró eltérést jelzett az eredeti rajzhoz képest: a kimenetre odaírt egy „Y” feliratú nyilat, mert a rajzon nem volt jelölve, és minden elágazási pontot teli körrel jelölt, mert a rajzon csak az egyik volt bepöttyözve.

<p align="center">
    <img src="Kepek/control_system.jpg" width="45%">
    <img src="Kepek/control_system.png" width="45%">
</p>

### Kapcsolási rajz Altium formátumban

Ezután egy kézzel rajzolt kapcsolási rajzzal is próbálkoztam, mivel időnként, egy-egy kapcsolás tervezgetésekor sokszor szintén csak papírra szoktam rajzolgatni, mielőtt egy tervező szoftverben elkezdem a munkát. Ebből is kértem szagályos verziót képként, valamint Altium Designer `.SchDoc` formátumban is.

Prompt:

```prompt
a schematic1_foto.jpg képen egy kapcsolási rajz van. Ebből szeretnék digitális verziót képként, illetve altium designer SchDoc formátumban
```

A rajzon pontokkal volt jelölve, hogy a nyolc kimenetből csak az elsőt és az utolsót rajzoltam ki. Az MI mind a nyolc ágat kirajzolta, hogy a kapcsolás teljes legyen, és ezt külön jelezte. Alkatrészértékeket nem talált ki, mert a rajzon sem szerepeltek.

<p align="center">
    <img src="Kepek/schematic1_foto.jpg" width="45%">
    <img src="Kepek/schematic1.png" width="45%">
</p>

A `.SchDoc` az Altium saját, bináris formátuma. Az MI egy nyilvános, nem hivatalos formátumleírás alapján állította össze, a Windows beépített tárolókezelőjével. Megnyitni nem tudta, ezt jelezte is. Én kipróbáltam: a fájl megnyílt, de nem voltak alkatrész szimbólumok, csak rajzolt alakzatok, téglalapok, egyenesek stb.

Prompt:

```prompt
Most az SchDoc fájlban csak grafikai elemekként jelennek meg az alkatrészek. Át tudod alakítani, hogy az Altium beépített könyvtárából vegye az alkatrészeket? Legalább a LEDeket, ellenállásokat
```

Az MI végigkereste a mappáimat a gépemen, és megtalálta a korábbi Altium-projektjeimet. Ezeket visszaolvasva összevetette a saját fájljával, és így megtalálta a hibát:

MI:

```MI
[...]
A meglévő Altium-projektjeidből kiderült, mi a baj. Az eredeti fájlokban a valódi alkatrészek grafikai elemei IsNotAccesible=T jelölést kapnak, ettől viselkednek egyetlen alkatrészként. Az én fájlomból ez hiányzott, ezért lehet egyenként kijelölni a vonalakat.
[...]
```

Azt is kiderítette, hogy a gépemen lévő Altium 25 már nem telepít helyi alkatrészkönyvtárat (a régi „Miscellaneous Devices” könyvtárat), a beépített alkatrészek csak a felhőből érhetők el, oda pedig fájlból nem lehet hivatkozni. Két megoldást ajánlott: a régi könyvtárra hivatkozik, amit nekem kell letöltenem, vagy készít egy saját alkatrészkönyvtárat (`.SchLib`) a rajz mellé. Az utóbbit választottam.

A könyvtárfájl formátumát egy, a gépemen talált korábbi könyvtárból fejtette vissza, a lábak bináris rekordjait bájtonként. Ellenőrzésként egy kis szkripttel visszaolvasta a saját fájljait, és megnézte, hogy minden láb vezetékre csatlakozik-e. Ezután Altiumban kipróbáltam: az alkatrészek már egy egységként jelölhetők ki, és a könyvtárra hivatkoznak.

### Webes felület

Végül szerettem volna, ha a skill funkcióit olyanok is használhatják, akik nem a Claude asztali alkalmazásával dolgoznak. Itt először csak tanácsot kértem.

Prompt:

```prompt
Szeretnék egy felületet, ahol fel lehet tölteni fotókat, vagy be lehet írni kódot, és ennek a skillnek a funkcióit valósítja meg. Mi lenne erre a legmegfelelőbb, html?
```

MI:

```MI
A felület lehet HTML, de egy sima HTML-oldal önmagában nem elég. A skill lényege, hogy valaki értelmezze a fotót vagy a kódot, és ehhez Claude kell a háttérben.
[...]
1. Helyi webalkalmazás (ezt javaslom)
[...] minden eddigi munka változtatás nélkül újrahasznosul [...] API-kulcs kell, és használatonként fizetni kell.
2. Claude.ai-on futó oldal (Artifact)
Egy megosztható link, amely mögött nincs saját szerver és nem kell API-kulcs: az oldal maga kérdezi Claude-ot.
[...]
```

A claude.ai-os oldalt választottam, és jeleztem, hogy kapcsolási rajzhoz itt elég a kép, Altium-fájl nem kell. Az MI a renderelőket átírta JavaScriptre, így az oldal mindent a böngészőben csinál. A fotó vagy a kód értelmezéséhez az oldal annak a Claude-fiókját használja, aki megnyitja. Az eredményt egy mezőben szövegesen is lehet javíttatni, az oldal pedig magától jelzi a gyanús részeket, például az átfedő alakzatokat vagy a be nem kötött lábakat.

Egy korlátba itt is belefutottunk: a claude.ai csak bizonyos kiterjesztésű fájlok letöltését engedi, a `.drawio` nincs köztük. Az MI először egy olyan `.drawio.svg` fájllal oldotta meg, amit a draw.io szerkeszthetőként nyit meg. Én viszont külön szerettem volna a képet és a szerkeszthető fájlt.

Prompt:

```prompt
a draw.io fájl .svg kiterjesztésű, legyen külön .svg és külön .drawio fájl letölthető
```

Erre a sima SVG külön gombot kapott, a `.drawio` fájlt pedig az oldal zip-be csomagolja, mert a zip engedélyezett kiterjesztés. A zip-készítőt is ő írta meg, és Windowsszal kicsomagolva ellenőrizte, hogy a benne lévő fájl ép-e.

A weboldalelőnézete:

![weboldal screenshot](Kepek/weboldal.png)

### Kipróbálás

Az elkészült felület a claude.ai-on érhető el: [Ábra-digitalizáló](https://claude.ai/artifact/Ba95T7oJRC4fGLbg4r4zfK). Használatához claude.ai-fiók kell, a digitalizálás mindenkinek a saját használati keretéből fogy.
