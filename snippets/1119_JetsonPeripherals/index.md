---
layout: default
codename: JetsonPeripherals
title: Külső perifériák illesztése NVIDIA Jetson AGX Orin számítógéphez MI segítségével
tags: snippets mieset
authors: Kiss Ágoston
---

# Külső perifériák illesztése NVIDIA Jetson AGX Orin számítógéphez MI segítségével

## A feladat leírása

Egy NVIDIA Jetson AGX Orin számítógéphez készült saját tervezésű hardver több olyan perifériát is tartalmaz, amelyek nem működnek önállóan, hanem a Jetsonról kell őket lekérdezni vagy vezérelni. A tápegység hőmérsékletét egy digitális hőmérővel lehet mérni, a tápegységet hűtő ventilátor fordulatszámát PWM jellel lehet befolyásolni, egy kamerához használt infravörös LED áramát pedig egy SPI kommunikációval vezérelhető digitális potméterrel lehet állítani. Emellett egy CAN buszos kezelőegység (Blink Marine PowerTrack) is csatlakozik a rendszerhez, amely nyomógombokat, forgó enkódert és külön vezérelhető LED-eket tartalmaz.

Azt szerettem volna, hogy ezekhez ne nekem kelljen egyesével megkeresnem az IC-k adatlapjaiban a kommunikációhoz szükséges regisztereket, a Jetsonon használható könyvtárakat, illetve a Linuxon a perifériák inicializálásának módját, hanem az MI segítségével gyorsan eljussak egy-egy kipróbálható programig. Az egyes funkciókat először külön-külön próbáltam ki. Utána, ahol szükség volt rá, automatikus indulást és a beállítások megőrzését is kértem.

A feladathoz a **ChatGPT Sol** modelljét használtam. A hardverhez kapcsolódó információkat, a kapcsolási rajzot, az alkatrésztípusokat, majd a kipróbálás során szerzett tapasztalataimat adtam meg neki. Az MI a Python-programokat és a Linuxos konfigurációs fájlokat generálta, valamint leírta a telepítéshez és a futtatáshoz szükséges terminálparancsokat. A programokat én tudtam futtatni a tényleges Jetsonon. Ez fontos különbség a tisztán szoftveres feladatokhoz képest: az MI nem tudta közvetlenül megfigyelni sem a ventilátor forgását, sem a LED áramát, sem a CAN kezelőegység világítását.

A feladatban négy különböző periféria, illetve három soros kommunikációs protokoll és egy PWM kimenet szerepelt:

| Periféria | Típus | Illesztés | Cél |
| --- | --- | --- | --- |
| Digitális hőmérő | PCT2075D | I²C, 1-es busz, `0x48` cím | Tápegység hőmérsékletének lekérdezése |
| Tápegység ventilátora | SUNON PF36281BX-000U-S99 | Hardveres PWM, GPIO35 | Hőmérsékletfüggő hűtés |
| Digitális potméter | AD5162, 2,5 kΩ | SPI | Infra LED meghajtóáramának állítása |
| CAN kezelőegység | Blink Marine PowerTrack | `can1`, CANopen | Gombok és enkóder beolvasása, LED-ek vezérlése |

## Tanulságok

- **A kapcsolási rajz és a pontos alkatrésztípus megadása sokat segít.** Egy periféria neve önmagában kevés a működő kódhoz. Az MI-nek tudnia kell, melyik buszra van kötve, milyen címen érhető el, melyik lábon van a PWM jel, illetve milyen módon kell az adatokat értelmezni.
- **A kívánt viselkedést sokszor egyszerűbb természetes nyelven megadni, mint előre megírni az algoritmust.** A ventilátornál megadtam a hőmérsékleti határokat, a maximális PWM kitöltést és a hiszterézist; a kezelőegységnél pedig azt, hogy melyik műveletre milyen színnel világítson. Az MI ezekből állapotkezelést és időzítést is implementált.
- **Az MI által választott alapértelmezéseket ellenőrizni kell.** Ilyen például a mintavételi idő, a minimális kitöltési tényező, a gyári CAN-cím vagy a forgó enkóder LED-visszajelzésének időtartama. Attól, hogy az MI leír egy konkrét értéket, az még nem feltétlenül következik az adatlapból vagy a kérésemből.
- **A systemd szolgáltatásokkal a tesztprogramokból önállóan induló funkciók alakíthatók ki.** Az MI nem csak a Python-kódot adta meg, hanem felismerte, hogy egy-egy funkcióhoz érdemes system service szolgáltatásokat is csinálni, hogy bekapcsoláskor azonnal elinduljanak.

## A munkafolyamat tanulságos részletei

A beszélgetés során nem egyetlen, minden perifériát kezelő alkalmazást kértem. Mindig csak az aktuálisan szükséges funkcióval foglalkoztunk, a generált programot pedig a tapasztalataim alapján módosíttattam.

### A ventilátor vezérlése PWM jellel

A tápegységhez tartozó ventilátort nem a Jetson saját hűtőventilátorának vezérlésével szerettem volna szabályozni, mivel az elektronika külön, a Jetson alatt, beburkolva helyezkedik el. A saját hardveren egy külön ventilátor van, amelynek PWM bemenete a Jetson GPIO35 jeléhez csatlakozik. Megadtam a ventilátor pontos típusát is.

Az első feladat az volt, hogy a Jetson 40 pólusú csatlakozóján lévő megfelelő kimeneten elő lehessen állítani a ventilátor szabályozásához szükséges PWM jelet, és annak kitöltési tényezőjét programból lehessen változtatni.

Prompt:

```prompt
Van a tápegységhez egy ventilátor, előbb azt szeretném feléleszteni. A mellékelt pdf-ben van a bekötése, PWM jelet szeretnék küldeni a Jetson GPIO35 lábán keresztül, ami a 40 pines csatlakozóra van kivezetve.
```

Az MI a GPIO35 jelhez a csatlakozó 18-as fizikai lábát (BOARD 18) és a PWM5 funkciót rendelte, és 25 kHz-es hardveres PWM-et javasolt. A Jetsonon a fizikai lábszám, a GPIO elnevezése és a Linux PWM perifériájának számozása nem ugyanaz, ezért ezt fontos volt tisztázni. Az MI kitért a pinmux beállítására is: önmagában attól, hogy a Python-kód PWM kimenetet kér, még nem biztos, hogy a csatlakozó lába megfelelő funkcióban van.

Ezt a beépített Jetson-IO felületen lehet beállítani.

MI:

```MI
A Jetson termináljában indítsd el a Jetson-IO konfigurációs programot:
[...]
A menüben válaszd ki:
Jetson Expansion Header Tool

Configure Jetson 40pin Header
Configure header pins manually
[ ] pwm1 (15)

[*] pwm5 (18)

[ ] pwm8 (13)

Back

Save pin changes

Save and reboot to reconfigure pins
[...]
A mentést követően újra kell indítani a Jetson rendszert.
```

Itt már beállítottam előre a többi perifériához szükséges láb funkciókat is.

Nem volt szükségem arra, hogy a ventilátor fordulatszámát is megmérjem (és hardvermódosítások is kellettek volna hozzá). A visszacsatolást a későbbiekben a tápegység hőmérséklete adja, a ventilátorra csak a PWM kitöltési tényezőt kell kiadni. Így az első próbaprogram feladata mindössze az volt, hogy a megfelelő frekvencián változtatható kitöltésű jelet állítson elő.

A ventilátor adatlapjával kapcsolatban külön szempont volt a tápfeszültség is. Az MI jelezte, hogy a közvetlen VBAT táplálásnál a tényleges tápfeszültséget össze kell vetni a ventilátor megengedett tartományával. Ez nem olyan probléma, amit a PWM-et előállító program meg tud oldani.

Az MI által generált python kód elsőre működött, a beírt fordulatszámon pörgött a ventilátor.

### A hőmérséklet lekérdezése I²C-n keresztül

A következő periféria a tápegység hőmérsékletét mérő PCT2075D digitális hőmérő volt. Elsőre itt sem egy komplett szabályozóprogramot kértem, csak azt szerettem volna elérni, hogy a Jetson ki tudja olvasni a mért hőmérsékletet, és kiírja a terminálra.

Prompt:

```prompt
először csak írj egy olyan python kódot, amivel a hőmérőből tudom kiolvasni a hőmérsékletet
```

Az MI az I²C eszköz felderítéséhez és ellenőrzéséhez terminálparancsokat, majd a hőmérsékletregiszter kiolvasásához egy Python-programot adott. A programban a buszszámot és az eszközcímet külön paraméterként kezelte. A végleges beállítás az 1-es busz és a `0x48` cím lett.

A hőmérő nem közvetlenül Celsius-fokban, szövegként adja vissza a hőmérsékletet, hanem a regiszterből kiolvasott bináris értéket kell a megfelelő bájtsorrendben és előjeles formátumban értelmezni. Az MI ebben is segített, így nem kellett a szenzor regiszterkezeléséhez külön illesztőprogramot írnom.

![I2C hőmérő regiszter](Kepek/I2C_homerseklet.png)

A dekódolás elvét a következő rövid, szemléltető kódrészlet mutatja (nem az eredeti teljes tesztprogram szó szerinti másolata):

```python
raw = (data[0] << 8) | data[1]
raw >>= 5
if raw & 0x400:
    raw -= 0x800
temperature = raw * 0.125
```

A hőmérő kiolvasására kapott első program működött. Ezután már nem kellett a hőmérsékletméréssel és a ventilátor vezérlésével külön foglalkozni, hanem össze lehetett kapcsolni a két funkciót.

### Hőmérsékletfüggő ventilátorvezérlés

Azt szerettem volna, hogy alacsony hőmérsékleten a ventilátor egyáltalán ne forogjon, magasabb hőmérsékleten pedig a hőmérséklettel együtt növekedjen a kitöltési tényező. Nem volt szükség PID szabályozóra vagy a fordulatszám külön szabályozására; egy egyszerű, paraméterezhető karakterisztika megfelelő volt a feladathoz. (A maximum fordulatszám azért lett 50%, mert egy kifejezetten erős ventilátorról van szó, és magasabb fordulaton nagyon hangos lett volna)

Prompt:

```prompt
működik, akkor írd meg légyszíves az egyesített hőmérséklet szabályozó programot. A ventilátor maximális megengedett PWM-je legyen 50%. 30 fokos hőmérséklet alatt nem kell fújni, és a maximális PWM (50%) 70 foknál legyen
```

Az MI összevonta a hőmérséklet kiolvasását és a PWM vezérlést egyetlen Python-programba. A PWM frekvenciája állandó maradt, csak a kitöltési tényező változott. A választott megoldás egy lineáris karakterisztika, amelynél a bekapcsolt ventilátorhoz minimális kitöltési tényező is tartozik, hogy ne nagyon kis értékkel próbálja elindítani.

![Hőmérséklet-PWM karakterisztika v1](Kepek/homerseklet_pwm_kar.png)

Itt még volt egy olyan részlet, amit az első feladatleírás nem tartalmazott: ha a hőmérséklet éppen 30 °C körül ingadozik, akkor nem szeretném, hogy a ventilátor minden egyes méréskor ki- és bekapcsoljon.

Prompt:

```prompt
tegyél egy hiszterézist a ventilátor PWM-éhez, mert így a 30 fok körül folyamatosan ki-be kapcsol. Ha nő a hőmérséklet, csak 31 foknál kapcsoljon be, ha csökken a hőmérséklet, akkor 30 foknál ki
```

Ehhez az MI már nem csak az aktuális hőmérsékletet vette figyelembe, hanem eltárolta a ventilátor előző állapotát is. A két határérték között nem változik a be- vagy kikapcsolt állapot. A lényeg a következő:

```python
if fan_enabled:
    if temperature <= 30.0:
        fan_enabled = False
else:
    if temperature >= 31.0:
        fan_enabled = True
```

A szabályozó kialakított paraméterei:

| Paraméter | Érték |
| --- | --- |
| Bekapcsolási hőmérséklet | 31 °C |
| Kikapcsolási hőmérséklet | 30 °C |
| Maximális kitöltéshez tartozó hőmérséklet | 70 °C |
| Minimális aktív PWM kitöltés | 10% |
| Maximális PWM kitöltés | 50% |
| PWM frekvencia | 25 kHz |
| Mintavételi idő (későbbi beállítás) | 2 s |

A 10%-os minimális kitöltés az MI által választott kiindulási érték volt, nem egy általam bemért indulási határ. Az ilyen paramétert a konkrét ventilátoron érdemes ellenőrizni. A 2 másodperces mintavételi időt később a programban módosítottam.

A hiszterézis miatt például 30,5 °C-nál két különböző állapot is lehetséges: ha addig melegedett a rendszer, és még nem érte el a 31 °C-ot, akkor a ventilátor kikapcsolva marad. Ha viszont korábban már bekapcsolt, és éppen hűl a rendszer, akkor 30,5 °C-nál még forog. Ettől lesz kevésbé érzékeny a kapcsolgatás a mérési zajra.

![Hiszterézises karakterisztika](Kepek/hiszterezis_szabalyzas.png)

### A ventilátorvezérlés automatikus indítása

Nem szerettem volna minden egyes alkalommal külön terminálból elindítani a hőmérsékletfigyelő Python-programot, amikor a Jetson bekapcsol. A ventilátorvezérlésnek folyamatosan futnia kell, hiszen a hőmérséklet működés közben változik. Ekkor kértem az MI-től, hogy legyen belőle automatikusan induló Linux szolgáltatás.

A program a systemd konfigurációjába került. Az MI leírta, hogyan lehet a szolgáltatást engedélyezni, elindítani, módosítás után újraindítani, valamint a futás közbeni üzeneteket megnézni.

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now psu-fan-control.service
systemctl status psu-fan-control.service
sudo journalctl -u psu-fan-control.service -b
```

A végső kialakításban tehát a hőmérő I²C-n keresztül szolgáltatja a mérési eredményeket, a Python-program a hőmérséklet és az előző állapot alapján kiszámolja a kitöltést, a hardveres PWM pedig a CPU folyamatos bitenkénti vezérlése nélkül állítja elő a ventilátor jelét. Az egész hőmérséklettartományon nem tudtam tesztelni, de 30-40 celsius fok környékén helyesen működött.

### Az infra LED áramának állítása digitális potméterrel

A saját hardveren az infra LED meghajtóárama egy AD5162 típusú digitális potméterrel állítható. A konkrét alkatrész 2,5 kΩ-os változat. A potméter egyik csatornája egy fix, 82 Ω-os ellenállással együtt a LED-meghajtó árambeállító lábához csatlakozik. Így a Jetson nem közvetlenül állítja elő a nagyáramú LED áramát, hanem SPI-n keresztül beállít egy ellenállásértéket, amely a meghajtó IC áramát befolyásolja.

A kezdeti problémám az volt, hogy az adatlap szerinti bekapcsoláskori középállás helyett úgy tűnt, mintha a potméter közel 0 Ω-os ellenállást állítana be: az infra LED árama a maximális érték közelében volt. Mivel a hardver már össze volt szerelve, a potméter lábain nem tudtam egyszerűen méréseket végezni. A kimeneti áram változásából következtettem a potméter működésére.

Prompt:

```prompt
Térjünk át az infra LED-re, a korábban mellékelt kapcsolási rajzban láthatod. Elvileg az SPI-os digitális potméter középen kellene álljon bekapcsoláskor, de mégis szinte 0 ohm az ellenállása, és a LED meghajtó kimenetén maximális áramot mérek
```

Elsőként ezért egy olyan SPI tesztprogramot kértem, amellyel különböző értékeket lehet kiküldeni az AD5162-nek, és közben meg lehet figyelni, hogyan változik a LED árama.

Az MI a kapcsolási rajz alapján az első potmétercsatornát választotta, a kommunikációhoz a Python `spidev` könyvtárát használta. Az elkészült változatban a Jetson `/dev/spidev0.0` interfésze, SPI mode 0 és 100 kHz-es órajel szerepelt. A potméter beállítása két bájtos üzenettel történt:

```python
spi.xfer2([0, value])
```

Az első bájt a csatornaválasztást, a második a 8 bites potméterértéket tartalmazza. A program a kód mellett a névleges ellenállást is kiírta a terminálra, a csúszka saját ellenállása nélkül számítva:

```python
resistance = 2500.0 * value / 256.0
```

| Digitális érték | Hexadecimálisan | Névleges ellenállás (a csúszka ellenállása nélkül) |
| --- | --- | ---: |
| 4 | `04` | 39,1 Ω |
| 64 | `40` | 625 Ω |
| 128 | `80` | 1250 Ω |
| 192 | `C0` | 1875 Ω |
| 255 | `FF` | 2490,2 Ω |

A tényleges LED-áramát egy sorba kapcsolt multiméterrel mértem.

#### Az első SPI tesztprogram módosításai

Az SPI kommunikáció működött: a különböző értékek kiküldésére megváltozott a LED árama. Ezután már nem a kommunikáció megvalósítása volt a kérdés, hanem az, hogy a próbaprogram mikor és milyen értéket írjon a potméterbe.

Két dolgot pontosítottam a program működésével kapcsolatban:

- A programból történő kilépéskor maradjon meg az utolsó beállított érték, ne írja vissza a potmétert alaphelyzetbe.
- A legkisebb megadható érték 4 legyen, ennél kisebb értéket ne lehessen kiküldeni.

Az MI ennek megfelelően a program indításakor sem küldött automatikus beállítást, csak akkor, amikor megadtam egy új értéket. A kilépéskor a SPI interfész bezárása történt, külön potméterírás nélkül.

A programban az ellenőrzés lényegében így nézett ki:

```python
POT_MIN = 4
POT_MAX = 255

if not POT_MIN <= value <= POT_MAX:
    raise ValueError("Allowed range: 4-255. Potentiometer unchanged.")

spi.xfer2([0, value])
```

A potméterhez tartozó áramkörben a kis ellenállás nagy LED-áramot eredményez, és a méréseim alapján a legalacsonyabb potméter állások a LED meghajtó áramkört túlvezérelnék, ezért kellett egy minimum érték.

#### A bekapcsoláskor megugró LED-áram

Miután már tudtam állítani a potméter értékét, pontosabban megfigyeltem a bekapcsolás folyamatát. A fontos különbség az volt, hogy a kezdeti állapot és a Jetson bootolása utáni állapot nem egyezett meg.

Prompt:

```prompt
bekapcsolásnál beáll középértékre, aztán mikor bebootol a jetson, felugrik a maximális áramra
```

Ez alapján az MI már nem magának a potméternek a bekapcsoláskori alapértékét tartotta a legvalószínűbb problémának, hanem a Jetson indulása közben bekövetkező, nem szándékos SPI-írást. Az AD5162 a CS jel megfelelő élére tárolja el az átküldött adatot, ezért a lábak inicializálása során fellépő átmeneti jelek is befolyásolhatják a beállítást.

A következő lehetséges megoldásokat javasolta:

- a SPI jelek és a CS alapállapotának ellenőrzése;
- a CS jel megfelelő felhúzása, szükség esetén hardveres módosítás;
- a LED-meghajtó hardveres tiltása az inicializálás végéig;
- a kívánt potméterérték automatikus újraküldése a Jetson bootolásakor.

Az első három megoldás a hiba okának feltárását, illetve a nem kívánt átmenet megelőzését szolgálná. Az utolsó viszont a már összeszerelt hardver esetében szoftveresen megvalósítható. Az MI először egy fix, 128-as értéket kiküldő systemd szolgáltatást ajánlott. Én ennél inkább azt szerettem volna, hogy az eszköz a legutóbbi beállítással induljon.

#### Az utolsó potméterérték megjegyzése

Prompt:

```prompt
Legyen a korábbi system service verzió, hogy egy fájlba mindig elmenti a legutolsó értéket, és bootolásnál azt küldi le SPI-on
```

MI:

```MI
Erre a legegyszerűbb megoldás, ha a korábbi interaktív ad5162_test.py programot kiegészítjük egy --restore indítási paraméterrel. Így nem kell két külön Python-programot karbantartani.
[...]
- Minden sikeres SPI-írás után elmenti a beállított értéket egy fájlba.
- Csak a 4–255 közötti értékeket fogadja el.
- Kilépéskor nem módosítja a potméter állapotát.
- A Jetson bootolásakor a systemd service beolvassa az elmentett értéket, kiküldi SPI-on, majd leáll.
- Ha még nincs mentett érték, vagy a fájl tartalma hibás, akkor a gyári középértéket (128) állítja be.
[...]
```

Az MI tehát ugyanannak a programnak két futási módot készített. Normál indításnál a terminálból lehet új értékeket megadni, `--restore` paraméterrel viszont nem vár felhasználói beavatkozásra, hanem azonnal beállítja a mentett értéket.

A mentéshez egy egyszerű szövegfájlt választott, nem kellett hozzá adatbázis vagy külön konfigurációs formátum. A fájl egyetlen egész számot tartalmaz. Az MI magától beépített egy ideiglenes fájlba történő írást, majd fájlcserét is, hogy kisebb legyen a sérült állapotfájl előfordulásának esélye.

A szolgáltatás lényeges része:

```ini
[Service]
Type=oneshot
User=root
WorkingDirectory=/opt/ir-led-control
ExecStartPre=/usr/bin/test -c /dev/spidev0.0
ExecStart=/usr/bin/python3 -u /opt/ir-led-control/ad5162_control.py --restore
RemainAfterExit=yes
Restart=on-failure
RestartSec=2

[Install]
WantedBy=multi-user.target
```

A `Type=oneshot` miatt a szolgáltatásnak nem kell folyamatosan futnia. Az SPI eszköz meglétét indulás előtt ellenőrzi, és sikertelen indulás esetén újrapróbálkozást kér a systemd-től. A visszatöltés után a program bezárja a SPI interfészt, az utolsó beállítás pedig a potméterben marad, amíg újabb írás vagy áramtalanítás nem történik.

A kézi beállítást, a mentést és a visszatöltést külön is lehet ellenőrizni.

A digitális potméter értéke így a Jetson fájlrendszerében megőrizhető. Az AD5162 esetében nincs tényleges visszaolvasás: a fájl az utolsó kiküldött értéket tartalmazza, nem az IC által visszaigazolt állapotot. Az MI azt is jelezte, hogy a szolgáltatás a bootolás közben bekövetkező esetleges átmeneti áramugrást nem szünteti meg; csak az indulása után állítja vissza a kívánt értéket. Ez a végleges felhasználásban azért nem jelent problémát, mert nem egy folyamatosan világító LED-ről van szó, hanem azt is egy boot után elinduló program engedélyezi.

![Az infra LED árambeállítás](Kepek/LED_system.png)

### CAN buszos kezelőegység – a Blink Marine PowerTrack

A következő feladat már nem közvetlenül az elektronikához kapcsolódott, hanem a Jetsonhoz illesztett, CAN buszos kezelőfelület kipróbálásához. A PowerTrack hat nyomógombból, egy megnyomható forgó enkóderből, állapotjelző LED-ekből és egy megvilágított gyűrűből áll. Az egység a Jetson `can1` interfészéhez csatlakozott. A gyártó termékoldalát és a kétoldalas adatlapot is megadtam az MI-nek.

Prompt:

```prompt
Van egy ilyen CAN-es gombos, tekerős egység csatlakoztatva a can1 buszhoz: https://blinkmarine.com/products/powertrack/. Ezt is szeretném kipróbálni. Írj egy szkriptet ami kiírja, ha megnyomták valamelyik részét, és lehessen a rajta lévő LEDeket is világíttatni
```

![Powertrack](Kepek/powertrack.png)

A mellékelt adatlapból kiderült, hogy az eszköz CANopen és J1939 kommunikációs protokollal is elérhető. Az adatlap azonban csak a támogatott funkciókat, az elektromos és mechanikai paramétereket ismerteti, a konkrét CAN üzenetek összeállításához ennél részletesebb kommunikációs leírásra volt szükség.

Az MI a válaszában mindkét protokollhoz megadta a gyártói kézikönyv linkjét, és a következő kiindulási beállításokat javasolta:

| Paraméter | CANopen | J1939 |
| --- | --- | --- |
| Feltételezett gyári bitsebesség | 125 kbit/s | 250 kbit/s |
| Feltételezett gyári eszközcím | `0x15` | `0x21` |
| CAN-azonosító | 11 bites | 29 bites |

Mivel még nem adtam meg, melyik protokollra van konfigurálva a saját példányom, az MI az első Python-programban mindkettőt megpróbálta támogatni. A `--protocol` indítási paraméterrel lehetett választani közöttük. A `--raw` paraméterrel a nyers CAN üzeneteket is kiírta, ami a későbbi hibakereséshez hasznos lehet.

A tesztprogramban a CAN üzenetek fogadása külön szálon történt, így közben a terminálból LED-vezérlő parancsokat is lehetett megadni. Az MI a gombok és a forgó enkóder eseményeinek megjelenítésén túl saját ötletként egy automatikus LED-tesztet is beépített. Az egyes LED-eket, a három LED-ből álló gombcsoportokat, a gyűrűt vagy az összes LED-et egyszerre lehetett vezérelni.

Például:

```text
led 1 red
key 3 green
ring blue
all green
off
test
```

A Python-programhoz a `python-can` könyvtárat, a terminálból történő közvetlen CAN kommunikációhoz a `can-utils` csomagot használta. A teljes tesztprogram kipróbálása előtt először magát a buszt és az eszköz kommunikációját kellett ellenőrizni.

#### A meglévő CAN inicializáló szolgáltatás bővítése

A Jetson egyik CAN interfészéhez már korábban készítettem egy systemd service-t, amely betöltötte a szükséges kernelmodulokat, majd 500 kbit/s sebességgel inicializálta a `can0` interfészt. Nem szerettem volna ezt a meglévő működést elveszíteni, ezért a teljes szolgáltatásfájlt bemásoltam az MI-nek.

Prompt:

```prompt
van már egy ilyen system service a can0 miatt:

[...]
```

MI:

```MI
A meglévő systemd service-t egyszerűen ki lehet egészíteni a can1 interfész inicializálásával. Nem szükséges külön szolgáltatást létrehozni, a kernelmodulokat is elegendő egyszer betölteni.
[...]
A can0 maradjon 500 kbit/s sebességen, a can1 pedig első körben legyen 125 kbit/s, a PowerTrack CANopen gyári konfigurációjának megfelelően.
```

A két interfészhez külön bitsebességet állított be, és mindkettőnél kiegészítette a konfigurációt a `restart-ms 100` paraméterrel, amely BUS-OFF állapotból automatikus visszaállást kér. Ez az MI saját kiegészítése volt, az eredeti szolgáltatásban nem szerepelt.

A CANopen kommunikáció kipróbálásához a következő parancsokat adta:

```bash
# Egy terminálban a CAN busz figyelése
candump can1

# Másik terminálban az eszköz aktiválása
cansend can1 000#0115
```

Az aktiváló üzenet a `0x15` node ID-val rendelkező eszköznek küldött CANopen NMT Start Remote Node parancs. Ezzel az eszköz Operational állapotba kerülhet. A külön terminálban futó `candump` segítségével a beérkező üzenetek a Python-program nélkül is megfigyelhetők.

A kipróbálás után a következő visszajelzést adtam:

```prompt
működik a canopen
```

Ettől kezdve a J1939 támogatásra már nem volt szükség.

#### A világítási beállítások megőrzése

A digitális potméternél már felmerült, hogy mi történjen a beállított értékkel áramtalanítás után. A PowerTrack esetében is kíváncsi voltam erre, mert szerettem volna alapértelmezett világítást beállítani.

Prompt:

```prompt
a gomb megjegyzi a világítást, vagy minden bekapcsolásnál le kell futtatni egy sor parancsot?
```

MI:

```MI
A Blink Marine PowerTrack CANopen kézikönyve alapján a háttérvilágítás alapértelmezett színét és fényerejét tartósan el lehet menteni, az egyedileg vezérelt állapotjelző LED-ek világítását viszont minden bekapcsoláskor újra be kell állítani.
[...]
Nem kell minden LED-hez külön CAN-üzenetet küldeni. Egyetlen 8 bájtos CAN-üzenetben mind a 26 LED állapota beállítható.
```

#### A CAN üzenetek bitkiosztásának megértése

Nem elégedtem meg azzal, hogy a programban van néhány előre megadott világítási parancs, hanem szerettem volna érteni, hogy hogyan tudok tetszőleges LED-kombinációt összeállítani a későbbi saját programjaimban.

Prompt:

```prompt
hogy épül fel egy világítás üzenet pontosan, melyik hexa karakter mit takar?
```

Az MI a válaszában a teljes CAN üzenetet bájtokra, majd bitekre bontotta. A `0x215` COB-ID a `0x200` alapazonosítóból és a `0x15` eszközcímből adódik. Az ezt követő nyolc adatbájt 64 bitje közül az egyes bitek külön LED-ek különböző színkomponenseit vezérlik.

A beszélgetésben alkalmazott LED-kiosztás szerint a gombokhoz összesen 18 kétszínű LED, a tekerőhöz 8 színes LED tartozik. Az MI a következő táblázatot használta az üzenet összeállításához. A G a zöld, az R a piros, a B a kék színkomponenst jelöli, a vonás nem használt bitet jelent.

| Bájt | Bit 7 | Bit 6 | Bit 5 | Bit 4 | Bit 3 | Bit 2 | Bit 1 | Bit 0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B0 | G8 | G7 | G6 | G5 | G4 | G3 | G2 | G1 |
| B1 | G16 | G15 | G14 | G13 | G12 | G11 | G10 | G9 |
| B2 | R4 | R3 | R2 | R1 | – | – | G18 | G17 |
| B3 | R12 | R11 | R10 | R9 | R8 | R7 | R6 | R5 |
| B4 | – | – | R18 | R17 | R16 | R15 | R14 | R13 |
| B5 | R26 | R25 | R24 | R23 | R22 | R21 | R20 | R19 |
| B6 | G26 | G25 | G24 | G23 | G22 | G21 | G20 | G19 |
| B7 | B26 | B25 | B24 | B23 | B22 | B21 | B20 | B19 |

Például a teljes LED-gyűrűt kékre állító üzenetben az utolsó bájt minden bitje 1:

```bash
cansend can1 215#00000000000000FF
```

Ha a K1 gomb három LED-jét zöldre, a K6 gomb három LED-jét pirosra és a teljes gyűrűt kékre szeretném állítani, akkor a három bitmaszkot egyesíteni kell:

```text
K1 zöld:       07 00 00 00 00 00 00 00
K6 piros:      00 00 00 00 38 00 00 00
Gyűrű kék:     00 00 00 00 00 00 00 FF
               -----------------------
Eredmény:      07 00 00 00 38 00 00 FF
```

A hozzá tartozó terminálparancs:

```bash
cansend can1 215#07000000380000FF
```

Az MI egy Python-függvényt is adott a maszkok automatikus összeállításához. Ezzel a későbbiekben nem kell minden LED-kombinációhoz kézzel kiszámolni a hexadecimális adatmezőt.

Az egyik fontos megjegyzése az volt, hogy a teljes LED-állapotot tartalmazó üzenet az összes LED-re vonatkozik. Ha csak egyetlen LED színét szeretném módosítani, a többi LED aktuális beállítását is bele kell foglalni az új üzenetbe. Ezért a tesztprogramban külön változó tárolta minden LED kívánt színét.

A táblázat és a példák az MI által a kommunikációs kézikönyvre hivatkozva megadott kiosztást mutatják. A teljes kiosztást és a színkeverést nem igazoltuk LED-enként dokumentált hardveres próbával; a CANopen kommunikáció sikerességéről viszont visszajeleztem.

#### Automatikus vizuális visszajelzés a gombokhoz és az enkóderhez

Eddig a program a gombnyomásokat a terminálban jelezte, a LED-eket pedig külön parancsokkal lehetett vezérelni. Szerettem volna összekapcsolni ezt a két funkciót, hogy a kezelőegységen rögtön látszódjon, milyen eseményt érzékelt a program.

Prompt:

```prompt
egészítsd ki úgy a python scriptet, hogy minden gomb megnyomásakor, a gomb ledjei zöldek legyenek, az elengedéskor pedig kapcsoljanak ki. A tekerő megnyomásakor legyen a gyűrű zöld, CW tekeréskor kék, CCW tekeréskor piros
```

MI:

```MI
Mivel nálad már működik a CANopen kommunikáció, a J1939 támogatást elhagyhatjuk, így a program is lényegesen egyszerűbb lesz. A korábbi manuális LED-vezérlő parancsokat megtartottam.
[...]
A forgatási visszajelzés időtartama paraméterezhető. Minden újabb enkóderimpulzus újraindítja a fél másodperces időzítést, így folyamatos forgatás közben a gyűrű folyamatosan világít.

A tekerő lenyomásának elsőbbsége van a forgatással szemben.
```

Itt több olyan részletet is megoldott magától az MI, amit külön nem adtam meg. A gombok állapotát bitmaszk formájában tárolta, az előző és az aktuális állapot kizáró VAGY kapcsolatával határozta meg, melyik gomb állapota változott. Ez lehetővé teszi, hogy több gomb egyidejű lenyomását is kezelje. A gyűrű forgatási visszajelzéséhez fél másodperces időzítést választott. Ha a tekerő le van nyomva, a zöld színnek adott elsőbbséget a forgatással szemben.

A gombok és az enkóder kezelése a programban külön állapotváltozókkal történt, így a gyűrű színének megváltoztatása nem kapcsolja ki az éppen nyomva tartott oldalsó gombok LED-jeit. A LED-vezérlő adatmezőt az MI minden alkalommal a teljes aktuális állapotból állította elő, és csak akkor küldött új CAN üzenetet, ha a korábbihoz képest megváltozott.

A forgatás időzítéséhez nem blokkoló várakozást alkalmazott. Az elv a következő (az eredeti programból kiemelve és rövidítve):

```python
rotation_color = color
rotation_deadline = time.monotonic() + ROTATION_LED_TIMEOUT
```

A CAN üzenetek fogadása külön szálon, 50 ms-os fogadási időkorláttal történt. Így akkor is ellenőrizhető a forgatási visszajelzés időzítésének lejárta, ha éppen nem érkezik új üzenet. Ez jobb megoldás, mintha minden egyes forgatási eseménynél fél másodpercre megállna a program, mert közben a többi gomb eseményei is feldolgozhatók.

A manuális funkciókat sem törölte ki, hanem két üzemmódot alakított ki. Alapértelmezetten az automatikus visszajelzés aktív. Ha azonban kézi LED-parancsot adok ki, a program átvált manuális módba, hogy az automatikus funkció ne írja felül rögtön az általam beállított színt. Az `auto on` paranccsal lehet visszatérni az automatikus működéshez.

| Parancs | Funkció |
| --- | --- |
| `auto on` | Automatikus vizuális visszajelzés |
| `auto off` | Manuális LED-vezérlés |
| `key 1 red` | Egy gomb három LED-jének vezérlése |
| `ring white` | A gyűrű színének beállítása |
| `test` | Automatikus LED-teszt |
| `off` | Minden állapotjelző LED kikapcsolása |
| `q` | Kilépés |

A több szálból történő állapotmódosításokhoz az MI zárolást (`threading.RLock`) is használt. Ez szintén nem szerepelt külön a promptban, de a manuális és automatikus LED-vezérlés közös állapotkezeléséhez indokolt megoldás.
