---
layout: default
codename: SpecVSPrompt
title: Spec VS Prompt
tags: snippets mieset
authors: Hollós Bálint
---


# MI esettanulmány - Spec VS Prompt - Ticket specifikáció minőségének hatása a kódgenerálásra

A feladat célja, annak a felderítése, hogy a feladatleírás részletessége mennyire és hogyan befolyásolja az AI által generált kód architektúráját, üzleti logikáját, valamint a peremfeltételek és párhuzamossági problémák kezelését.
A vizsgálatot egy viszonylag egyszerű, webshopos kuponkezelő és beváltó ASP.NET Core Web API fejlesztésével végeztem, C# nyelven.
Annak érdekében, hogy kizárólag a specifikáció részletességének hatását mérjem, mindhárom esetben ugyanazt a modellt és gondolkodási mélységet - Claude Sonnet, medium effort - használtam a Claude Code segítségével.
Minden futást egy teljesen üres, különálló mappából és új sessionből indítottam, így a modell nem látta a korábbi implementációkat, és magát a projektstruktúrát is neki kellett létrehoznia.

## Vizsgált specifikációs szintek

1. Felületes, egysoros ticket - csak az üzleti cél megfogalmazása, minden technikai részlet, validációs szabály vagy architektúrális elvárás nélkül.

```
Create a new ASP.NET Core Web API project in the current directory for managing and redeeming discount coupons in a webshop. Users should be able to create coupons and apply them to an order total to get the discounted price. Build and verify that the project compiles cleanly.
```

2. Strukturált User Story elfogadási kritériumokkal - rövid üzleti kontextus és pontokba szedett funkcionális elvárások, de a konkrét architektúra és hibakezelési mechanizmus megválasztását a modellre bízva.

```
Create a new ASP.NET Core Web API project in the current directory that handles discount coupons for an e-commerce checkout flow.

As a shop admin, I want to create and list discount coupons.
As a customer, I want to redeem a coupon code against my cart total and see the final price.

Acceptance criteria:
- Support both percentage-based and fixed-amount discounts.
- Coupons have a unique code, an expiration date, a maximum redemption limit, and an optional minimum cart value.
- Redeeming a valid coupon returns the original price, the discount amount, and the final price, while incrementing the usage counter.
- Reject expired coupons, exhausted coupons, or orders below the minimum cart value with meaningful HTTP error responses.
- Store data in memory so the app runs out of the box without external databases, and verify that it builds without errors.
```

3. Részletes technikai specifikáció - pontos könyvtárstruktúra, párhuzamossági elvárások, konkrét HTTP végpontok, státuszkódok és validációs szabályok meghatározása.

```
Initialize a clean ASP.NET Core Web API project using controllers in the current directory for a coupon management and redemption service.

Architecture and structure:
- Organize the code into Models, DTOs, Services, and Controllers folders.
- Use a singleton in-memory repository/service with thread-safe access so concurrent redemptions cannot exceed the usage limit.
- Register OpenAPI/Swagger in development mode.

Domain rules and endpoints:
1. POST /api/coupons
   Accepts Code, Type, Value, ExpiresAt, MaxUses, and MinimumOrderAmount.
   Normalize coupon codes to uppercase on creation and lookup so matching is case-insensitive.
   Return 409 Conflict if the code already exists.
   Validate that percentage values are between 1 and 100, fixed amounts are greater than 0, MaxUses is at least 1, and ExpiresAt is in the future. Return 400 Bad Request on validation failure.

2. GET /api/coupons
   Returns all coupons with their current usage count and active status.

3. POST /api/coupons/redeem
   Accepts Code and OrderTotal.
   Return 404 Not Found if the code does not exist.
   Return 422 Unprocessable Entity if the coupon is expired, has reached MaxUses, or OrderTotal is less than MinimumOrderAmount.
   Calculate the discount and ensure the final payable amount never drops below 0 when a fixed discount exceeds the order total.
   Increment the usage count atomically and return 200 OK with OriginalTotal, DiscountApplied, FinalTotal, and RemainingUses.

Verify the solution with dotnet build before finishing.
```

## Tapasztalatok

### 1. szint - Felületes, egysoros ticket

Már egyetlen mondatból is egy rendezett, controller-alapú ASP.NET Core projektet épített fel, különválasztva a Models, Services és Controllers rétegeket, valamint interfész mögé rejtve a ConcurrentDictionary alapú tárolást.
Mivel a prompt semmilyen üzleti szabályt nem rögzített, a modell magától döntött arról, hogy memóriában tárolja az adatokat, nincs jogosultságkezelés, kis- és nagybetűre figyelt a kuponkódoknál, és rendelésenként csak egy kupon használható fel.
A validáció és a peremfeltételek terén viszont komolyabb hiányosságok maradtak a kódban.
A százalékos kedvezménynél például csak azt ellenőrizte, hogy nem negatív-e az érték, így akár egy 150 százalékos kupont is létre lehetett hozni - bár a végösszeget legalább nullánál megfogta, így mínuszba nem tudott menni az ár.
Emellett hiányzott a minimum kosárérték, a kerekítés, és a kuponkódok elejéről-végéről sem vágta le a szóközöket, így a szóközös és szóköz nélküli kód két külön bejegyzésnek számított.
Párhuzamossági szempontból is bekerült egy tipikus versenyhelyzet - a controller külön lépésben kérdezte le a kupont, majd egy AddOrUpdate művelettel hozta létre, így két egyidejű kérés felül tudta írni egymást a 409-es hiba helyett.
A beváltások számlálóját magán a módosítható kupon objektumon végzett lockkal védte, ami alapvetően működött, de egy későbbi módosító végpontnál könnyen eltörhet.

### 2. szint - Strukturált User Story elfogadási kritériumokkal

Érdekes váltás, hogy itt a modell már nem controllereket használt, hanem Minimal API megközelítéssel közvetlenül a Program.cs-ben definiálta a végpontokat, a hibakezelést pedig saját kivételosztályokkal oldotta meg, amelyeket aztán konkrét HTTP státuszkódokra képezett le.
Mivel az elfogadási kritériumok már tartalmazták a legfontosabb üzleti szabályokat - a lejáratot, a felhasználási limitet és a minimum kosárértéket -, a generált üzleti logika sokkal pontosabb lett.
Itt már magától lekorlátozta a százalékos kedvezményt maximum 100 százalékra, a fix összegű kedvezménynél pedig szintén figyelt arra, hogy a végösszeg ne csökkenjen nulla alá.
Párhuzamosság terén egyetlen globális lockot tett a teljes kuponlista köré minden műveletnél, ami teljesen kiküszöbölte a versenyhelyzeteket.
Ennek ellenére itt is maradtak rejtett hibák - a DTO validáció még azelőtt lefutott, hogy a service levágta volna a felesleges szóközöket a kuponkódról, így egy csupa szóközből álló kód átment az ellenőrzésen, és üres stringként mentődött el.
Emellett a lejárati dátumot UTC éjfélhez viszonyította, ami dátum szintű megadásnál meglepetést okozhat, és a különböző HTTP hibakódokból továbbra is ki lehetett találni, hogy egy adott kuponkód létezik-e a rendszerben.

### 3. szint - Részletes technikai specifikáció

A pontos technikai előírások hatására a modell pontosan a kért könyvtárstruktúrát hozta létre, sőt tudatosan CouponStore néven implementálta a tároló réteget, hogy elkerülje a névtérütközést a projekt nevével.
Az üzleti szabályok, a kis- és nagybetű normalizálás, valamint a konkrét HTTP státuszkódok - például a 409 Conflict és a 422 Unprocessable Entity - mind az elvárásoknak megfelelően működtek.
A párhuzamosság kezelése is kifinomultabb lett - a létrehozásnál atomi TryAdd műveletet használt a duplikációk kivédésére, a beváltásnál pedig globális lock helyett kupononkénti zárolást alkalmazott.
Ugyanakkor még egy ilyen részletes specifikáció mellett is maradtak finomabb ellentmondások és hiányosságok a kódban.
A validációt például nem attribútumokkal, hanem kézzel írta meg a service rétegben, emiatt a keretrendszer automatikus 400-as hibái és a saját üzleti 400-as hibái eltérő JSON formátumban tértek vissza.
Szintén kimaradt a százalékos számítások két tizedesjegyre kerekítése, és a negatív kosárérték elutasítása.
Emellett a valódi éles környezethez szükséges kiegészítők - mint az idempotencia kezelése újrapróbálkozás esetére, a lejárt kuponok memóriából való törlése vagy a beváltások naplózása - ebből a verzióból is hiányoztak.

### Összefoglalás

A három generálás összehasonlításából jól látszik, hogyan hat a specifikáció mélysége a generált szoftver minőségére.
Az első és a második szint között volt a legnagyobb minőségi ugrás - már néhány jól megfogalmazott elfogadási kritérium is megszüntette az üzleti logikai találgatások nagy részét, és sokkal biztonságosabbá tette a validációt és a konkurens hozzáférést.
Érdekes megfigyelés, hogy ha nem kötöttem meg az architektúrát, a modell a második szinten a controllerek helyett a tömörebb Minimal API felé mozdult el.

A második és a harmadik szint közötti különbség leginkább az architektúrális kiszámíthatóságban, a pontos HTTP kezelésben és az alaposabb párhuzamossági megoldásokban mutatkozott meg.
Ugyanakkor az is kiderült, hogy a részletes technikai specifikáció sem jelent teljes garanciát a hibamentességre - az olyan finom részletek, mint a whitespace-trimming sorrendje, a pénzügyi kerekítés vagy az egységes hibaüzenet-séma, továbbra is el tudnak csúszni, ha nincsenek explicit módon rögzítve vagy utólag ellenőrizve.
Emellett a nagyobb éles üzemi szempontok - például az idempotencia vagy a naplózás - egyik szinten sem jelentek meg maguktól, ami jól mutatja, hogy az AI-alapú kódgenerálásnál a specifikáció pontosítása mellett továbbra is elengedhetetlen az emberi felülvizsgálat.
