---
layout: default
codename: BoardgameDigitalization
title: Fizikailag létező társasjátékok digitalizálása MI segítségével
tags: snippets mieset
authors: Kiss Ágoston
---

# Társasjátékok digitalizálása MI segítségével – az offline kártyajátéktól az online játékestig

## A feladat leírása

Több olyan társasjátékom is van, amit szívesen játszanék akkor is, ha éppen nincs kivel. Kíváncsi voltam, hogy ha odaadom a mesterséges intelligenciának a játékszabályt és a kártyák képeit, el tud-e készíteni belőlük egy olyan játékot, amit a számítógépemen internetkapcsolat nélkül, gépi ellenfelekkel tudok játszani. Elsőre az UNO-t választottam. Ehhez még fényképeznem sem kellett, egyetlen SVG-fájlban megvolt az összes lap.

Az UNO után következett a Sushi Go!, majd a Cat Lady. Ezekhez már a saját kártyáimat fotóztam le. Mindhárom játékban lapokat gyűjtünk vagy játszunk ki, mégis egészen más feladatot kellett megoldani a programozás során. Az UNO-ban általában egy ember lép, a Sushi Go!-ban egyszerre választunk lapot úgy, hogy egymás döntését nem ismerjük, a Cat Ladyben pedig előfordulhat, hogy csak a játék végén, a macskák etetésekor derül ki, mennyit értek a megszerzett lapjaink.

Amikor már működtek az önálló játékok, felmerült, hogy jó lenne ezeket egymástól távol is együtt játszani. Ha például ketten vagyunk, de négyen szeretnénk Sushi Go!-zni, a másik két helyre ülhessen be két gépi játékos. Innentől az is feladat lett, hogy ugyanazt a játékot lássuk két különböző gépen, lehetőleg úgy, hogy a másik játékosnak csak egy linket kelljen megnyitnia.

A feladatot a **ChatGPT Astra** modellje segítségével oldottam meg. A Work környezetben az MI fájlokat tudott létrehozni, programokat futtatni és böngészőben tesztelni. A játékban szereplő gépi ellenfelek döntéseit az elkészült JavaScript-kód hozza meg. Játék közben nem kell minden egyes lépésnél megkérdezni a ChatGPT-t, hogy melyik lapot tenné le.

Fontos megjegyezni, hogy a játékokat csak magáncélú felhasználásra készítettem, online is csak meghívásos alapon játszhatóak.

## Tanulságok

- **Egy fénykép egy laptípust azonosít, a pakli összetételét még nem adja meg.** A Cat Ladyhez külön megadtam, melyik lapból hány példány van. Még így is szükség volt egy pontosító kérdésre, mert csak a kétfős játékhoz kiválogatott paklit fotóztam le.
- **A játék közben derült ki, mi hiányzik a feladatleírásból.** Pl. a társasjáték szabálya leírja, hogy melyik három lapot kell elvenni, azt viszont nem, hogy egy képernyőn valamennyi ideig mutassuk az ellenfél választását, mielőtt feltöltjük az üres helyeket, ne rögtön történjen a változás, mert az követhetetlen.
- **Érdemes már az első verziókba naplózást kérni.** Az UNO-ban egy kimaradás vagy irányváltás után a naplóból vissza lehetett nézni, hogy miért éppen az adott játékos következik. A következő játékokban már automatikusan benne volt ez a funkció.
- **Önellenőrző tesztek** Az MI saját tesztjátékokat futtatott, hogy megbizonyosodjon arról, mindent jól sikerült-e legenerálni.
- **A saját gépen futó szerver és az internetről elérhető játék két külön ellenőrzést igényel.** A helyi játék működött, a Cloudflare kliens is aktív kapcsolatot jelzett, a vendég mégsem tudta megnyitni a meghívót. A továbblépéshez az MI-vel külön diagnosztikai programot írattam.

## A munkafolyamat tanulságos részletei

### Az első játék - UNO

Prompt:

```prompt
Társasjátékokat szeretnék digitalizálni, és offline formában játszani velük, AI ellenfelekkel. Elsőként egy egszerűbb kártyajátékkal kezdenék, az UNO-val. Csatolom a szabályokat, és az összes kártyát tartalmazó svg fájlt.
```

A két bemeneti fájl a szabályok szövegesen és a kártya képek svg formátumban volt (ezek online elérhetőek). A végeredmény egyetlen `UNO.html` fájl lett. A kártyák grafikáját a program a beágyazott SVG megfelelő részének megjelenítésével állítja elő. Így a HTML-fájl mellé nem kell még egy képeket tartalmazó mappát is átmásolni.

Az eredmény elsőre jól játszható és animált, szépen kinéző felület lett. Kiemeli, milyen lapokat rakhatok le aktuálisan, az UNO "bemondása" továbbra is a játékoson múlik.

Már az elején érdekelt, hogy később meddig használható ez a megoldás.

Prompt:

```prompt
Ha összetettebb játékról lenne szó, pl. 7 csoda, Fröccs stb. azokat is meg lehet valósítani html-ben, vagy komplexebb programozási nyelv kellene?
```

A későbbi játékoknál jól látszott, hogy az „egy HTML-fájl” a felhasználó szempontjából írja le az eredményt. A felület elemeit a HTML, a megjelenést a CSS adja, az osztást, a szabályok ellenőrzését, a pontozást és a gépi játékosok döntéseit pedig a fájlba ágyazott JavaScript végzi. A 7 csoda és a Fröccs itt példaként került szóba, ezekből ebben a beszélgetésben nem készült játék. De például a Mars terraformálása nevű játékot, ami híresen összetett és bonyolult magától rakta bele a listába mondván, hogy nagy nehézségi szinttel, de megvalósítható hasonló formában.

A következő két kérésem már a kipróbálásból adódott, mivel nem voltam biztos benne, hogy minden lépésnél helyesen alkalmazza a szabályokat.

Prompt:

```prompt
Az előző UNO játékot egészítsd ki valamelyik oldalon egy kinyitható log ablakkal, ahol minden lépés regisztrálva van, hogy visszakövethető legyen
```

Például ha valaki +4-es lapot tesz le, az utána következő játékos megkérdőjelezheti, hogy szabályosan játszotta-e ki. Mire újra én következem, már egész más lap lehet a dobópakli tetején. A naplóból kiderül, ki kit gyanúsított meg, jogos volt-e a gyanú, végül ki és hány lapot húzott. Az offline változatból a napló szövegfájlba is elmenthető.

Prompt:

```prompt
Új játék kezdésekor lehessen megadni, hogy hány ellenféllel szeretnénk játszani
```

Az új játék beállításainál végül 1–9 gépi ellenfél, véletlenszerű vagy taktikus játékstílus és háromféle játéktempó közül lehetett választani. Ezek után a következő játéknál már elég volt visszautalnom az UNO-ra.

A végleges kinézet:

![UNO játékkép](Kepek/UNO_jatekkep.png)

### Sushi Go!

A következő játék is csak kézben lévő kártyákkal játszódik, viszont a szabálya már összetettebb. Különbség volt az is, hogy itt már mind a szabályzatot, mind a kártyák képét én fotóztam, és azt adtam át az MI-nek.

Prompt:

```prompt
A Sushi Go nevű játékból is tudnál csinálni hasonlót?
```

```prompt
Az alap Sushi Go!-t szeretném. Csatolom a szabálykönyvet és a kártyák fotóit.
```

A szabályzat mellé csak típusonként egy fényképet adtam, mivel az egyes darabszámok kiderülnek a szabályzatból Az egy, kettő és három makitekercset ábrázoló lapok például első ránézésre szinte egyformák. A nagy rajz mindhárom kártyán ugyanaz, a bal felső sarokban lévő kis tekercsek száma határozza meg, melyik mennyit ér a kiértékelésnél. Az elkészült programban a 12 képhez a megfelelő példányszámok tartoznak, így áll össze a 108 lapos pakli.

Minden játékos kiválaszt egy lapot, majd a többieknek továbbadja a kezében maradt lapokat. Ebből adódik egy érdekes programozási feladat az evőpálcikáknál. Ha korábban már kijátszottam egy ilyen lapot, egy későbbi lépésben két kártyát is választhatok. Ekkor a pálcikát vissza kell tennem a továbbadott lapok közé. Ha ez az utolsó művelet kimaradna, a következő játékos eggyel kevesebb lapot kapna.

Az első változat tökéletesen játszható volt, csak a kinézet, design nem illett a játék hangulatához. Ezzel kapcsolatban a következő volt a visszajelzésem.

Prompt:

```prompt
Kipróbáltam, jól működik a játék. A hátteret és a design-t alakítsd a játékhoz, ez a piros-fekete-barna, bambuszos világ legyen
```

A `SushiGo.html` végül bambuszos hátteret, sötét játékfelületet, piros kiemeléseket és bambuszszőnyegre emlékeztető kártyatartót kapott. Ennek a rövid promptnak később még egyszer jelentősége lett, amikor később az online változatban mindhárom játék ugyanazzal a zöld háttérrel jelent meg.

A végleges kinézet:

![Sushi Go játékkép](Kepek/SushiGo_jatekkep.png)

### Cat Lady

A következő játékban már nem csak a játékos kezében lévő pakli kártya játszik szerepet, összetettebb kissé a játékmechanika.

Prompt:

```prompt
A Cat Lady társasjátékból is szeretnék. Ez már kicsit összetettebb. Itt egy videó is róla (https://www.youtube.com/watch?v=P_UaoY1ozZk), de csatoltam a szabályt, a lapok fotóit (Van két fotó a kétféle hátlapról is), és egy fájlt, amiben a lapok darabszáma van. Ami ebben a listában nincs benne, abból 1db van.
```

A bemenet itt is a szabályzat, a lapok fotói voltak, viszont itt meg kellett adnom, hogy az egyes típusokból hány darab van.

Azt elfelejtettem megírni neki, hogy csak a 2 játékos mód pakliját fotóztam be, de erre a képek és a lista összevetése után rá is kérdezett.

MI:

```MI
A fotók és a darabszámok 74 normál lapot adnak ki, a szabálykönyv 102-t ír. A 3+ és 4 jelű lapokat külön tetted?
```

Prompt:

```prompt
Igen, egyelőre a kétfős paklival készüljön
```

Ezt a számot később a program ellenőrzésére is lehetett használni. Két lapot a játék elején véletlenszerűen félreteszünk, kilencet kirakunk az asztalra. A húzópakliban 63 lap marad, ami 21 teljes feltöltéshez elegendő. A 22. alkalommal még el lehet venni a kiválasztott három kártyát, de a helyüket már nem lehet feltölteni. Ekkor kell befejeződnie a játéknak.

### Javítások

Az első változat már kezelte a macskák automatikus etetését is. A játék végén a program javaslatot tett arra, hogy a rendelkezésre álló ételekből melyik cicákat érdemes megetetni. Ezt felül lehetett bírálni. Az MI a következőképpen számolt be az ellenőrzésről.

MI:

```MI
A program 60 automatikus próbajátszmát sikeresen teljesített. A ritkább különleges kártyakombinációk pontozását még érdemes játék közben is ellenőrizni.
```

A kipróbáláskor egészen mással volt problémám. A 3×3-as elrendezésből kiválasztottam egy sort, majd mire megnéztem volna, mi történt, a gép is lépett. Az asztalon akár hat helyen is más lapot láthattam. A valós, fizikai játéknál végignézhetem, hogy a másik játékos mit vesz el és mit tesz a helyére. Itt ez az információ hiányzott.

Prompt:

```prompt
Legyen külön lépésként animálva, ahogy az üres sort/oszlopot feltöltjük a húzópakliból, és az is követhető legyen, lassabb tempóban, hogy az ellenfél melyik sort/oszlopot választja. A végén a pontozás után lehessen megnézni az egyes kategóriáknál, hogy milyen lapjaim voltak, vagy az ellenfélnek, tehát mikből jöttek ki a pontok
```

MI:

```MI
A húzópakliból egyenként érkeznek és fordulnak fel a lapok.
Mici választása két másodpercig kiemelve látható.
[...]
A végeredménynél a kategóriák nevére kattintva egymás mellett megtekinthetők mindkét játékos lapjai és pontjai.
```

A pontozás részletezése a macskajátékoknál különösen hasznos. Ha például van három plüssegerem, két kaparótornyom és egy tollas pálcám, akkor először összeállíthatok egy háromféle játékot tartalmazó készletet. A maradékból kijön egy kétféle játékot tartalmazó készlet, végül marad egy plüssegér. Ezért 5 + 3 + 1 = 9 pont jár. A második verzióban a 9 pontra magyarázatot is kaptam, a kategóriát megnyitva készletenként megjelentek a fényképek.

A következő módosítás egyetlen grafikai elemre vonatkozott.

Prompt:

```prompt
A sor/oszlop szélén a macska jelölő a szabályzatban is látható nagyobb szürke figura legyen, így alig látszik
```

A macskafigura azt mutatja, hogy melyik sort vagy oszlopot nem szabad elvenni. A harmadik változatban a kis emoji helyére a szabálykönyv ábrája alapján megrajzolt, körvonalas SVG került. Bár ez nem az a figura volt, mint az eredeti játékban, ezzel nem foglalkoztam tovább, a játékélményen nem változtat.

Ezután vettem észre még egy kis hibát az animációban.

Prompt:

```prompt
Az új sor lerakásakor a már lent lévő kártyák is forognak egyet, ez így zavaró
```

MI:

```MI
Javítottam a hibát. Mostantól csak az újonnan lerakott kártyák fordulnak fel, a már asztalon lévő lapok mozdulatlanok maradnak.
Mindhárom sor és oszlop feltöltését ellenőriztem.
```

A negyedik verzió hibája később az online változatban újra előjött. Ott már azt is meg lehetett nézni, hogy az MI miért nem vette észre a saját tesztjeivel.

A végleges kinézet:

![Cat Lady játékkép](Kepek/CatLady_jatekkep.png)

### Hogyan tudna egy másik ember is online bekapcsolódni?

Prompt:

```prompt
Hogyan lehetne megoldani ezeknél a játékoknál, hogy online egy másik ember is becsatlakozzon és együtt tudjunk játszani, akár gépi ellenfelekkel együtt?
```

MI:

```MI
Én egy Node.js + Socket.IO alapú központi játékszervert készítenék, amely az összes későbbi társasjátékot is képes kiszolgálni.
```

Az MI több lehetőséget is felsorolt, a helyi hálózaton futó szervertől a felhőszolgáltatáson át a saját Raspberry Pi-ig. Számomra lényeges volt, hogy az alkalmankénti játék miatt ne kelljen folyamatosan szervert bérelnem.

Prompt:

```prompt
ha internetes elérést szeretnék, mindenképp fizetős alternatívák vannak csak?
```

A javaslatok közül azt választottam, hogy a saját gépemen csak a játék idejére indítok egy szervert. A Cloudflare Quick Tunnel biztosít hozzá egy ideiglenes internetes címet, amit el lehet küldeni a többieknek.

Prompt:

```prompt
Csináljuk a saját számítógép + CloudFare verziót. Te is létrehozhatod a mappákat, fájlokat
```

Ekkor készült el a **Játékest** első változata, a `Tarsasjatekok.zip`. Az első tervben még az UNO-val kezdtünk volna, a csomagba végül mindhárom játék bekerült. A házigazda létrehoz egy szobát, a többiek a szoba linkjét vagy QR-kódját használva belépnek, majd a házigazda beállítja a gépi játékosok számát.

Érdekes különbség volt a javaslat és a tényleges megvalósítás között. A szerver valóban Node.js-ben készült, a kódban viszont a Socket.IO helyett a Node.js beépített HTTP-kiszolgálója és a böngésző `fetch` függvénye szerepel. A böngésző elküldi, hogy a játékállapot melyik változatát látta utoljára. Ha azóta nem történt semmi, a szerver legfeljebb 16 másodpercig nyitva tartja a kérést. Ha közben valaki lép, azonnal válaszol. A kliens ezután újabb kérést indít. Ezt hívják *long pollingnak*.

Az online változat elkészítésekor az offline játék egyes kényelmi funkcióit is újra kellett gondolni. Az UNO naplója például osztáskor felsorolta a saját lapjaimat. Ha ezt változtatás nélkül minden kliens megkapná, a vendég a naplóból kiolvashatná a házigazda lapjait. A közös naplóból ezért kikerült ez a felsorolás. A szerver mindenkinek csak a saját kezét és a többiek lapjainak darabszámát küldi el.

A Sushi Go!-ban két ember teljesen szabályosan küldhet be döntést ugyanarra a játékállapotra. Ha az első döntés beérkezése miatt a szerver a másodikat már elavultnak tekintené, az egyik játékosnak újra kellene választania. Itt azt is ellenőrzi a program, hogy ugyanahhoz a fordulóhoz és lépéshez tartozik-e a választás. A lapokat csak akkor fedi fel, ha minden ember döntött.

### A helyi próba sikerült, a meghívó mégsem működött

Prompt:

```prompt
Nem lehet 0 gépi játékost kiválasztani, másrészt a linket ha elküldöm, nem érhető el a másik gépről
```

Az első hiba oka az volt, hogy a program rögtön a szoba létrehozásakor legalább két játékossal számolt. Amíg egyedül voltam a szobában, legalább egy gépi ellenfelet rendelt mellém. Pedig pont azért hoztam létre a szobát, hogy megvárjam a másik embert. A javítás után már a váróteremben beállítható a 0 gépi játékos, a minimális létszámot az **Indítás** gombnál ellenőrzi a program.

A másik problémánál az MI először megkérdezte, hogy a link `127.0.0.1` vagy `trycloudflare.com` címmel kezdődik-e. Ez fontos különbség, mert a `127.0.0.1` minden gépen az adott gépet jelenti. A vendég ezen a címen a saját számítógépén keresné az én játékszerveremet. Én viszont már a Cloudflare címét küldtem el, és a másik gépen DNS-hibát kaptam.

Az MI az első javításban beépített egy ellenőrzést. A szerver az internetes címen visszahívta saját magát, és csak akkor mutatta meg a meghívót, ha a megfelelő válasz érkezett. A következő próbánál ez történt.

Prompt:

```prompt
nem kap címet, nincs link, folyamatosan újrapróbálkozik
```

MI:

```MI
Megtaláltam az előző javítás hibáját. A Cloudflare már kiosztotta a címet, de a program elrejtette, amíg az elérhetőségi ellenőrzés sikertelen volt.
```

A következő változatban a link azonnal megjelent, mellette az ellenőrzés eredményével. A program négy próbálkozás után leállt az ismétléssel. Az MI azt javasolta, hogy kikapcsolt Wi-Fi mellett telefonról is próbáljam megnyitni a címet.

Prompt:

```prompt
mobilnetről sem tudom megnyitni
```

### Diagnosztikai programot is az MI írt

Az MI készített egy `Kapcsolatproba.zip` nevű csomagot. A benne lévő programot a játékszerver mellett kellett elindítanom, majd a keletkezett `kapcsolat.txt` fájlt visszaadtam az MI-nek. Az eredmény az ideiglenes címet kihagyva a következő volt.

```text
Játék helyi ellenőrzése: OK
Cloudflare kapcsolat: HTTP 200 (aktív)
Windows DNS: ENOTFOUND
Cloudflare DNS: OK
Internetes próba: ENOTFOUND
```

Az eredmények elsőre ellentmondásosnak tűnhetnek. A HTTP 200-as válasz azonban a gépemen futó Cloudflare kliens állapotjelző végpontjától érkezett. Azt mutatta meg, hogy a kliensnek van aktív kapcsolata a Cloudflare felé. A vendégnek ettől még fel kell tudnia oldani a meghívóban szereplő gépnevet, majd azon keresztül el kell érnie a játékszervert.

A közvetlenül megkérdezett Cloudflare DNS adott választ, a Windows névfeloldása ugyanarra a névre hibát jelzett. Az MI ezért a böngésző biztonságos DNS-beállításának módosítását javasolta, és készített egy változatot, amelyben a szerver is megpróbálja egy másik névfeloldással ellenőrizni a címet.

Prompt:

```prompt
nem tudom a chrome-ban beállítani, le van tiltva
```

Még ha a saját gépemen sikerült is volna átállítani a DNS-t, a vendégek telefonján továbbra is fennállhatott volna ugyanez a probléma. A mérésből a házigazda gépén jelentkező hiba látszott, a mobilnetes hiba pontos okát nem sikerült igazolni. Ezen a ponton másik szolgáltatást választottam.

### Áttérés ngrokra

Prompt:

```prompt
próbáljuk ki a ngrok-ot
```

MI:

```MI
Elkészítettem az ngrok alapú változatot, a korábbi Cloudflare-es működés megtartásával.
[...]
A szerver működését szimulált ngrok-kapcsolattal ellenőriztem. Az éles internetes próbához még szükséges a saját fiókod hitelesítése.
```

Az új változat saját indítófájlt kapott, így a `Jatek_ngrok.bat` indításával lehetett kipróbálni. A regisztráció miatt még egy kérdés felmerült.

Prompt:

```prompt
a vendégeknek nem kell regisztrálni?
```

MI:

```MI
Nem, csak a szervert üzemeltető személynek kell ngrok-fiók, tehát jelen esetben neked.
```

A házigazdának egyszer létre kell hoznia a fiókját, az indító pedig szükség esetén bekéri a hitelesítéshez tartozó tokent. A vendég a meghívót kapja meg, az ngrok figyelmeztető oldalán továbblép, majd a játékban megadja a becenevét. Azt, hogy sikerült-e végre interneten keresztül játszani, a következő promptom első néhány szava foglalja össze.

Prompt:

```prompt
működik a játék, de animációk nincsenek, és a háttér se ugyanolyan
```

### Az offline változatban már egyszer megoldottuk

Az online változat saját felületet kapott. Miközben a csatlakozást próbálgattuk, kevésbé volt feltűnő, hogy mindhárom játéknak ugyanaz a zöld háttere van. A játék során viszont az is kiderült, hogy az ellenfél lépése után a program egyszerűen újrarajzolja az asztalt. A Cat Ladyben ezzel visszajutottunk oda, ami miatt az offline játék második verzióját kértem.

Az MI a `Jatekest_animaciok.zip` csomagban visszaépítette az UNO zöld játékasztalát és a kártyák mozgatását, a Sushi Go! bambuszos megjelenését és lapátadását, valamint a Cat Lady szürke macskafiguráját és a lapok egyenkénti feltöltését. A böngészős próbán az animációk elindultak. Amikor ténylegesen játszottam, ezt tapasztaltam.

Prompt:

```prompt
nem jók az animációk, nem az a sor/oszlop jön fel amelyiket választom, van, hogy nem is ugyanabba a sorba teszi a 3 kártyát
```

MI:

```MI
Megvan a hiba. A böngésző a húzópaklit is beleszámolta a kilenc mezőbe, ezért a kijelölés és a feltöltés egy hellyel elcsúszott. Minden mező saját azonosítót kap, így a pakli helye többé nem befolyásolja az animációt.
```

A program a bal felső saroktól kezdve, sorfolytonosan, 0-tól 8-ig számozza a kilenc mezőt. Az animációhoz az alábbi utasítással gyűjtötte össze a felületen található lapokat és üres helyeket.

A javítás után az MI mind a hat választási lehetőséget megvizsgálta a saját és az ellenfél nézetében is. A 12 próbánál már összehasonlította a ténylegesen elhalványított és feltöltött mezők azonosítóit az elvártakkal. A tesztben az üres helyekre szándékosan ugyanazok a lapképek kerültek vissza, mint amilyenek előtte is ott voltak. Ennek azért van jelentősége, mert két egyforma kártya cseréjét pusztán a régi és az új kép összehasonlításából nem lehetne észrevenni.

### Mi történjen, ha félúton másik játékhoz lenne kedvünk?

Prompt:

```prompt
Most már jók az animációk. Olyan funkciót szeretnék még a játékokhoz, hogy a vége előtt is abba lehessen hagyni, és akár egy másik játékot elkezdeni
```

MI:

```MI
Játékváltáskor nem kell új meghívólinket küldeni. Például egy félbehagyott UNO után azonnal indíthattok egy Sushi Go!-t ugyanazokkal a játékosokkal.
```

A `Jatekest_jatekvaltas.zip` változatban külön lehet befejezni a partit és bezárni a szobát. A **Parti befejezése** után az addigi állás törlődik, az emberek visszakerülnek a váróterembe. A házigazda másik játékot választhat és újra beállíthatja a gépi ellenfelek számát. A **Szoba bezárása** az egész társaságot kilépteti, a korábbi meghívó is érvényét veszti. Ha egy vendég lép ki játék közben, a többiek a váróterembe kerülnek.

Az egyik, számomra kevésbé kézenfekvő teszteset az volt, hogy mi történik, ha éppen a gépi ellenfél gondolkodása közben szakítom meg a játékot. A gép lépését egy időzítő késlelteti, hogy legyen időm követni az eseményeket. Ha közben már másik játék indul, a régi időzítő még lejárhat. A javításkor az MI a parti befejezésénél törölte az időzítőt, a késleltetett függvényben pedig azt is ellenőrizte, hogy még mindig ugyanaz a játék van-e folyamatban.

A játékváltást az MI helyben, szimulált ngrok-kapcsolattal tesztelte.
