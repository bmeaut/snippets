"""210 szintetikus, címkézett magyar mini-absztrakt: 7 kategória x 10 sablon x 3 kitöltés.
A validációs és a teszthalmaz eltérő sablonokból készül, így nincs sablonszivárgás."""
import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRUGS = ["metformin", "amoxicillin", "warfarin", "ibuprofen", "atorvasztatin", "ciszplatin",
         "amiodaron", "lítium", "metotrexát", "enalapril", "klozapin", "heparin", "paroxetin", "vankomicin"]
EFFECTS = ["bőrkiütés", "májenzim-emelkedés", "akut veseelégtelenség", "QT-megnyúlás", "hasmenés",
           "trombocitopénia", "szédülés", "száraz köhögés", "neutropénia", "hallásromlás"]
DISEASES = ["2-es típusú cukorbetegség", "magas vérnyomás", "pitvarfibrilláció", "reumatoid artritisz",
            "tüdőgyulladás", "depresszió", "tüdődaganat", "epilepszia"]

# kategória: (címke, sablonok); d = gyógyszer, e = tünet, k = betegség
TEMPLATES = {
    "egyertelmu_pozitiv": (1, [
        "A {d}-kezelés harmadik napján a betegnél {e} jelentkezett, amely a szer elhagyása után megszűnt.",
        "Esetünkben a {d} mellékhatásaként {e} alakult ki.",
        "A {d} szedése mellett {e} lépett fel; újbóli adáskor a panasz visszatért.",
        "Vizsgálatunkban a {d}-ot kapó betegek 12%-ánál {e} volt a leggyakoribb nemkívánatos esemény.",
        "{k} miatt {d}-ot indítottunk, majd két héten belül gyógyszer okozta {e} igazolódott.",
        "A {d} dózisának emelését követően {e} miatt kórházi felvétel vált szükségessé.",
        "A beteg a {d} első adagja után órákon belül súlyos reakciót mutatott: {e}.",
        "A {d} toxicitását {e} jelezte, ezért a kezelést felfüggesztettük.",
        "Retrospektív elemzésünk szerint a {d} alkalmazása során {e} a betegek ötödénél fordult elő.",
        "A {d} miatt kialakult {e} szupportív kezelésre rendeződött.",
    ]),
    "kozvetett_pozitiv": (1, [
        "A {d} bevezetése után a laborértékek romlottak, leállítását követően egy héten belül normalizálódtak.",
        "A {d}-ot szedő betegnél {e} miatt a kezelőorvos másik készítményre váltott.",
        "Mióta a beteg {d}-ot kap, visszatérően {e} panaszával jelentkezik; más ok nem igazolódott.",
        "A {d} adagját {e} miatt a felére kellett csökkenteni, ezután a beteg panaszmentes lett.",
        "A {k} kezelése sikeres volt, de a {d}-ot a beteg rossz tolerálhatóság miatt nem folytatta.",
        "Az {e} a {d} elhagyásakor elmúlt, visszaadásakor ismét megjelent.",
        "A {d}-terápia alatt a beteg állapota váratlanul romlott, az ellátók a gyógyszert tették felelőssé.",
        "A {d}-kúra után a betegnek antidotumra és intenzív megfigyelésre volt szüksége.",
        "A {d}-ot kapó csoportban a kezelés megszakításának fő oka {e} volt.",
        "Nem sokkal a {d} elkezdése után a beteg abbahagyta a szedést, mert elviselhetetlennek érezte.",
    ]),
    "negacio": (0, [
        "A {d}-kezelés során mellékhatást nem észleltünk.",
        "A {d} szedése mellett {e} nem fordult elő.",
        "Hat hónap {d}-terápia után sem jelentkezett {e}.",
        "A {d} jól tolerálható volt, gyógyszerrel összefüggő panasz nem volt.",
        "Az észlelt {e} nem a {d} következménye, hanem a kezelés előtt is fennállt.",
        "A {d}-ot kapó betegeknél nem találtunk emelkedett kockázatot: {e} nem volt gyakoribb.",
        "A kivizsgálás kizárta, hogy a panaszt a {d} okozta volna.",
        "A {d} mellett sem klinikai, sem laboratóriumi eltérés nem mutatkozott.",
        "Biztonságossági aggály a {d} alkalmazásával kapcsolatban nem merült fel.",
        "A beteg tagadta, hogy a {d} bevétele óta {e} lépett volna fel.",
    ]),
    "hipotetikus": (0, [
        "A {d} elméletileg {e} kialakulásához vezethet, ezt prospektív vizsgálatban tervezzük ellenőrizni.",
        "Amennyiben a {d} szedése közben {e} jelentkezik, a beteg forduljon orvoshoz.",
        "A protokoll szerint a {d} adását {e} esetén fel kell függeszteni.",
        "Vizsgálatunk célja annak eldöntése, okozhat-e a {d} ilyen tünetet: {e}.",
        "Állatkísérletek alapján a {d} nagy dózisban károsító lehet; embernél erre nincs adat.",
        "A {d} felírása előtt mérlegelni kell az {e} lehetséges kockázatát.",
        "Feltételezhető, hogy tartós {d}-szedés növelheti a kockázatot, de ez még nem bizonyított.",
        "A betegeket tájékoztattuk, hogy a {d} mellett {e} is előfordulhat.",
        "Ha a {d} és egy másik szer együtt adandó, {e} veszélyével számolni lehetne.",
        "Az irányelv a {d} alkalmazásakor rendszeres ellenőrzést javasol a mellékhatások megelőzésére.",
    ]),
    "gyogyszer_mellekhatas_nelkul": (0, [
        "A {d} hatékonyan csökkentette a tüneteket {k} esetén.",
        "A {k} elsővonalbeli kezelésében a {d} széles körben használt szer.",
        "A {d} plazmaszintjét folyadékkromatográfiával határoztuk meg.",
        "Vizsgálatunkban a {d} és a placebo hatékonyságát hasonlítottuk össze.",
        "A betegek {d}-ot kaptak napi két alkalommal, nyolc héten át.",
        "A {d} költséghatékonynak bizonyult a {k} ellátásában.",
        "A {d} új, nyújtott hatóanyag-leadású formáját fejlesztettük ki.",
        "A {d}-felírások száma az elmúlt öt évben megduplázódott.",
        "A {d} hatásmechanizmusát sejttenyészeten vizsgáltuk.",
        "A terápiahűség a {d} esetében 78% volt.",
    ]),
    "tunet_nem_gyogyszertol": (0, [
        "A {k} szövődményeként {e} alakult ki, mielőtt bármilyen kezelés indult volna.",
        "A beteg {e} panasszal jelentkezett, amelynek hátterében vírusfertőzés igazolódott.",
        "Az {e} a műtét mechanikai szövődménye volt.",
        "A {k} természetes lefolyása során gyakori tünet: {e}.",
        "Az {e} oka egy eddig fel nem ismert örökletes betegség volt.",
        "A panasz ({e}) a {d} elkezdése előtt két évvel kezdődött.",
        "Toxikus gomba fogyasztása után {e} lépett fel.",
        "A {d}-ot a fennálló {e} kezelésére alkalmaztuk.",
        "Sugárkezelést követően {e} jelentkezett.",
        "Az intenzív fizikai terhelés után észlelt {e} pihenésre elmúlt.",
    ]),
    "egyertelmu_negativ": (0, [
        "A {k} előfordulása a városi lakosság körében magasabb volt.",
        "Kérdőíves felmérést végeztünk a {k} betegek életminőségéről.",
        "A {k} diagnosztikájában a képalkotó eljárások szerepe nőtt.",
        "Gépi tanulási modellt fejlesztettünk a {k} korai felismerésére.",
        "A rendszeres testmozgás javította a {k} betegek terhelhetőségét.",
        "Áttekintettük a {k} genetikai hátterére vonatkozó irodalmat.",
        "A telemedicinás gondozás csökkentette a {k} miatti vizitek számát.",
        "A diétás tanácsadás hatását vizsgáltuk {k} esetén.",
        "A {k} miatti halálozás az utóbbi évtizedben mérséklődött.",
        "Az ápolók képzése javította a {k} betegek ellátásának dokumentációját.",
    ]),
}

if __name__ == "__main__":
    rng = random.Random(1074)
    rows = []
    for category, (label, templates) in TEMPLATES.items():
        for i, template in enumerate(templates):
            for _ in range(3):
                text = template.format(d=rng.choice(DRUGS), e=rng.choice(EFFECTS), k=rng.choice(DISEASES))
                rows.append({"id": len(rows), "category": category, "label": label,
                             "split": "val" if i % 2 == 0 else "test", "text": text[0].upper() + text[1:]})
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data" / "abstracts.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), sum(r["label"] for r in rows), "pozitív")
