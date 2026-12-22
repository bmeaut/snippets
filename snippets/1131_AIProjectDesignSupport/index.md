---
layout: default
codename: AIProjectDesignSupport
title: AI-alapú döntéstámogatás és felülettervezés egy mobilalkalmazás fejlesztése során
tags: snippets mieset
authors: Somogyi Norbert
---

# AI-alapú döntéstámogatás és felülettervezés egy mobilalkalmazás fejlesztése során

A projekt során egy edzésnaplózó és testösszetétel-követő mobilalkalmazás készült. Ez az esettanulmány két konkrét példán keresztül mutatja be, hogyan segítette az AI a fejlesztést: egy valós idejű webes dashboard architektúrájának megválasztásában, illetve egy kevésbé jól sikerült mobilképernyő újratervezésében.

A tapasztalatok alapján az AI hasznosságát nem kizárólag a modell képessége határozta meg. Legalább ilyen fontos volt a rendelkezésére álló projektkontextus, a feladat pontos megfogalmazása, valamint az, hogy a javaslatot összevetettem-e a rendszer tényleges állapotával.

## Tanulságok

- A korábban megismert projektkontextus jelentősen csökkentheti az ismételt magyarázat és a pontosítás szükségességét. Hosszú beszélgetések esetén azonban az agent gyakran tömöríti az információkat. A fontosabb részletekre – például arra, hogy milyen platformon dolgozunk – általában emlékszik, a kevésbé hangsúlyos részletek viszont pontatlanná válhatnak, ha hosszabb ideig nem foglalkozunk velük. Ez akár hallucinációkhoz is vezethet.
- Különböző AI-eszközök hasonló technikai megoldásra juthatnak, miközben a javaslatok részletessége és határozottsága eltérhet.
- Architekturális kérdéseknél hasznos, ha a prompt megadja a meglévő technológiai stacket és a rendszer aktuális állapotát.
- Képernyőképek és a jelenlegi design leírása alapján a vizuális AI-eszközök konkrét, a meglévő stílushoz illeszkedő redesigntervet tudnak készíteni.
- A generált terv nem feltétlenül kész, közvetlenül implementálható megoldás: a megvalósíthatóságot és a projekt követelményeivel való összhangot továbbra is a fejlesztőnek kell ellenőriznie.
- A projektkontextus fontossága miatt hasznos lehet egy általános felhasználásra szánt ChatGPT helyett például egy kifejezetten kódolásra szánt eszköz, például a Claude Code használata és VS Code-ba történő telepítése. Így az eszköz közvetlenül hozzáférhet a projekt fájljaihoz, és átfogóbb képet kaphat annak felépítéséről.

## A feladat és a használt AI-eszközök

A projekt egy React Native alapú mobilalkalmazásból, egy Node.js/Express backendből, egy MongoDB adatbázisból és egy React-alapú webes dashboardból áll. A mobilalkalmazásban a felhasználó többek között grafikonokat hozhat létre, módosíthat és törölhet. Felmerült az igény, hogy a grafikonok kiválasztott állapota egy azonos hálózaton lévő számítógép böngészőjében is megjelenjen.

A második feladat egy képernyő újratervezése volt. A képernyőn két működő funkció – a zsírcsökkentési és az izomtömeg-növelési előrejelzés – szerepelt, miközben további, még nem implementált célopciók miatt a felület üresnek tűnt. A cél az volt, hogy a képernyő jobban kihasználja a rendelkezésre álló helyet, miközben megtartja az alkalmazás meglévő vizuális stílusát.

| Feladat | AI-eszköz | Modellverzió |
|---|---|---|
| A dashboard kommunikációs architektúrájának megtervezése | ChatGPT, Claude | GPT-6, Sonnet 5.5 (medium effort) |
| Architekturális javaslat kérése, a ChatGPT válaszának véleményezése | Claude | Sonnet 5.5 (medium effort) |
| A Goals képernyő újratervezése | Claude Artifact | Sonnet 5.5 (medium effort) |


Nem célom általános kijelentést tenni arról, hogy melyik modell a legjobb kódolásra. A példák azt mutatják be, hogy az adott feladatnál és az adott kontextussal melyik eszköz bizonyult hasznosnak.

## 1. Dashboard-szinkronizációs architektúra

### Kiinduló kérdés

A mobilalkalmazás grafikonjait szerettem volna egy ugyanazon Wi-Fi-hálózaton lévő számítógép böngészőjében is megjeleníteni. A megoldás kiválasztásához több lehetőséget mérlegeltem: saját backend-alapú valós idejű kommunikációt, illetve külső, szolgáltatott realtime megoldásokat.

A ChatGPT-nek feltett kérdés:

```text
I’d like to mirror these charts on a computer screen over Wi-Fi, with both devices connected to the same network. What are my options?
```

A ChatGPT válaszának tömörített változata:

```text
There are several ways to achieve this, depending on whether you want to mirror the entire phone screen or display only the charts from your fitness app on a computer.

Since you’re developing a React Native app, I would consider three approaches:

**1. Mirroring the entire phone screen**

The simplest solution is to use a screen-mirroring tool such as `scrcpy` over Wi-Fi for Android, Miracast if supported, or an AirPlay-compatible receiver for iOS.

This requires no changes to the app and mirrors the entire interface, including charts and interactions. However, you cannot display the charts in a separate, larger dashboard layout.

**2. Creating a separate web dashboard**

For a long-term solution, I would recommend building a dedicated web dashboard that displays the same charts as the mobile app.

The mobile app and the dashboard could communicate with the same Node.js / Express backend and retrieve data from the same MongoDB database. The dashboard could also update automatically whenever new data is saved on the phone.

This approach allows you to optimize the charts for a larger screen instead of simply resizing the mobile interface.

**3. Synchronizing charts over WebSockets**

The mobile app could send chart updates to a web client running on the computer through a WebSocket connection.

This would allow the selected chart, time range, and other settings to be synchronized in real time between the two interfaces. However, it would require more development effort than the previous options.

**My recommendation:** If you only need to demonstrate the app, screen mirroring is the quickest solution. If you want a dedicated desktop experience, I would build a separate web dashboard connected to the same backend. WebSockets could then be used to synchronize changes in real time.
```

A válaszát képernyőképekkel is kiegészítette. Ezek sok esetben hasznosak, ebben az esetben azonban nem adtak érdemi többletinformációt. Végül egy interaktív űrlappal zárta a választ, amelyben arra kérdezett rá, milyen telefonon fut az alkalmazás, mit szeretnék pontosan látni a számítógépen, illetve milyen operációs rendszer van a számítógépen. A kérdések feleletválasztós opciókat tartalmaztak, így a válasz elküldéséhez gépelnem sem kellett.

A pontosítások után határozottan egy olyan megoldást javasolt, amely lehetővé teszi, hogy a böngészőben megjelenő grafikonokat telefonról és számítógépről is lehessen vezérelni, Socket.IO-alapú szinkronizációval. Emellett összehasonlította a REST API és a WebSocket használatának lehetőségeit.

A Claude-nak feltett prompt:

```text
I’m developing a React Native mobile app that allows users to create, edit, and delete charts. I’d like to mirror these charts on a computer screen over Wi-Fi, with both devices connected to the same network. What options do I have?
```

Látható, hogy valamivel több kontextust adtam a Claude-nak, de messze nem eleget ahhoz, hogy személyre szabott választ kapjak tőle. Ezért a ChatGPT-től korábban kapott választ is bemásoltam neki, hogy vesse össze azt a saját javaslatával. A Claude válaszának releváns részlete:

```text
This largely reaches the same conclusion as my recommendation: instead of sending an image from the phone, the chart state is synchronized with a separate web dashboard. The main difference between the two approaches is who operates the intermediary layer.

**Where we agree**

- The database is the source of truth, while the real-time channel only notifies clients of changes.
- The dashboard is a separate web app that can be opened in any browser.
- Both the phone and the computer can make changes, and the other side updates immediately.

**Where we differ**

- ChatGPT recommends a custom backend (Node.js/Express, Socket.IO, MongoDB). I suggested a hosted real-time service (Firebase, Supabase, Ably), where you don’t have to implement and maintain the “Socket.IO layer” yourself.
- If you already have an Express backend, Socket.IO is a natural extension and doesn’t require an additional service provider. If you don’t, a hosted solution may involve less work.
```

A két válasz tehát nem alapvetően eltérő architektúrát javasolt. Mindkettő külön webes dashboardban gondolkodott, amely nem a mobilképernyő képét kapja meg, hanem a grafikonok állapotát és konfigurációját. A fő különbség a realtime kommunikációt biztosító réteg üzemeltetésében volt: saját backend vagy külső szolgáltatás.

### A ChatGPT válaszának előnye a projektkontextusban

A ChatGPT a meglévő Node.js/Express és MongoDB alapú backend ismeretében saját szerveroldali megoldást, Socket.IO-t javasolt. Ez a meglévő technológiai stack természetes kiegészítése volt, így nem kellett új szolgáltatót és külön infrastruktúrát bevezetni. A Claude is elismerte, hogy amennyiben már rendelkezésre áll Express backend, a Socket.IO ésszerű választás.

A Claude ugyanakkor hasznos ellenpontot adott: ha nem lett volna meglévő backend, egy hosztolt realtime szolgáltatás kevesebb üzemeltetési feladatot jelenthetett volna. Ez segített megérteni, hogy a javaslatok közötti különbség nem feltétlenül a technológia minőségéről, hanem a kiinduló környezetről és a kompromisszumokról szól.

A Claude arra is felhívta a figyelmet, hogy a „csak helyi Wi-Fi” megoldás nem automatikusan egyszerűbb: a helyi szerver elérhetőségét, a címfeloldást és a mobilplatformok helyi hálózati engedélyeit is kezelni kell. Emellett megjegyezte, hogy a REST és a WebSocket összehasonlítása önmagában nem a legfontosabb döntési kérdés; inkább azt kell mérlegelni, hogy saját vagy szolgáltatott közvetítő réteget használunk.

A tapasztalatom az volt, hogy a ChatGPT korábbi kontextusismerete miatt gyorsabban adott a meglévő rendszerhez illeszkedő, konkrét javaslatot. A Claude második véleménye viszont segített a döntés mögötti alternatívákat és üzemeltetési szempontokat tisztábban látni.

## 2. A Goals képernyő újratervezése Claude Artifact segítségével

### A probléma

Az alkalmazás négy fő képernyőből áll: Home, Goals, Track és Profile. A Goals képernyőn két használható céltervezési eset volt elérhető: a zsírcsökkentési és az izomtömeg-növelési előrejelzés. A felület további célopciókat is megjelenített, amelyek még nem voltak implementálva, és külső okok miatt a közeljövőben sem kerültek volna be a rendszerbe. Emiatt a képernyő vizuálisan üresnek hatott.

![Eredeti Goals képernyő](image/goals.png "Eredeti Goals képernyő")

A Claude-nak a fenti képen kívül három további képernyőképet adtam át az alkalmazásról, hogy lássa a teljes vizuális stílust és a problémás képernyőt is. A prompt:

```text
I have a mobile app. You can see the screens on the attached images: home (with a calendar and a barchart), a goals (with two real usecases: a fat loss prediction and a muscle gain prediction), a tracks (with bunch of charts) and a profile (with the user's data). Not every feature of the goals screen has been implemented, only the fat loss and muscle gain prediction - for the prediction, the user has to give their current body weight, the target body weight and based on their profile data, an algorithm will say how likely the target can be achieved until the given date. Now, the goals screen looks pretty empty since there are features that have not been implemented (you can see in the FAB's options: there are more 1RM options but currently only the fat loss and muscle gain options are working). Redesign the goals screen to fill the whole screen and shouldn't look empty. You also may merge two screens if you want or do whatever you want, just solve the issue, but stick with the current design theme so the new goals screen should fit in the current general design.
```

A promptban több fontos információ szerepelt: a képernyők funkciói, hogy mely funkciók működnek ténylegesen, miért tűnik üresnek a Goals oldal, és mekkora szabadsága van a Claude-nak az újratervezés során. A „stick with the current design theme” kikötés megőrizte az alkalmazás meglévő vizuális irányát, miközben teret adott a layout átalakításának.

Az elsőként generált megoldás tetszett, de még voltak hiányosságai és inkonzisztenciái, ezért pontosítottam:

```text
I like the idea but modify the design:

1. the current date should be displayed on each card (fat loss and muscle gain) which shows when the user initiated the calculation
2. remove the "2 active, 6 coming soon" label
3. remove the arrow up icons on the top right corner
4. on muscle gain card, the calendar and the selected date should be displayed exactly like on the fat loss, shrink the input fields to have enough space horizontally
5. replace yellow the "not realistic" chip with a red one
6. remove everything below "more goals" and "coming soon" section
7. make the remaining content fill the screen vertically
```

### Eredmény

A Claude Artifact egy új Goals képernyőtervet készített. A redesign a célokat két jól elkülönített kártyába rendezte, a felső részen összefoglalta a jelenlegi testadatokat, és a célokhoz állapotjelzést, célértéket, dátumot, valamint becsült elérési időt kapcsolt. A képernyő így jobban kihasználta a rendelkezésre álló helyet, miközben megtartotta a kék-fehér színvilágot és a kártyás megjelenítést.

![Claude Artifact által készített Goals képernyő redesign](image/goals_redesign.png "Goals képernyő redesign")

A generált képernyőterv hasznos kiindulópont volt a probléma megoldásához. Fontos különbség, hogy ez vizuális terv és prototípus volt, nem pedig automatikusan a mobilalkalmazásba integrált, működő implementáció.

## Összehasonlítás és következtetések

A két eset eltérő AI-képességet használt ki. Az architekturális kérdésnél a projekt előzményeinek ismerete volt a legfontosabb: a ChatGPT a meglévő backendhez illeszkedő megoldást tudott javasolni, a Claude pedig a javaslatot összehasonlítva és kritikai szempontokkal kiegészítve segített. A redesignnál a képek és a pontos feladatleírás voltak meghatározók: a Claude Artifact gyorsan készített egy szemléletes, a meglévő designhoz illeszkedő alternatívát.

Ebből nem következik, hogy az egyik modell általánosságban jobb lenne a másiknál. A saját tapasztalatom inkább azt mutatta, hogy az eszköz kiválasztásánál a feladat jellege, a rendelkezésre álló kontextus és a kívánt kimenet számít. Egy már ismert rendszer architekturális döntésénél a projektkontextus, vizuális redesignnál pedig a képi bemenet és a prototípuskészítési képesség volt különösen hasznos.

A generált javaslatokat nem tekintettem automatikusan helyesnek vagy véglegesnek. A technikai döntéseket a meglévő architektúrához kellett igazítani, a vizuális tervet pedig a megvalósított funkciókhoz és a későbbi fejlesztési lehetőségekhez kellett mérlegelni. Az AI így nem helyettesítette a fejlesztői döntést, hanem gyorsította az alternatívák feltárását és a tervezési folyamatot.
