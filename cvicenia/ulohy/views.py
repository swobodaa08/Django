from django.shortcuts import render, HttpResponse
import datetime

def ahoj(request):
    return HttpResponse("Ahoj svet")

def o_mne(request):
    kontext = {
        "meno": "Samuel",
        "vek": 18,
        "zaluby": ["futbal", "gym", "puh"],
    }
    return render(request, "ulohy/o_mne.html", kontext)

def rozvrh(request):
    hodiny = [
        {"cislo":1, "predmet": "Programovanie"},
        {"cislo":2, "predmet": "Programovanie"},
        {"cislo":3, "predmet": "Matematika"},
        {"cislo":4, "predmet": "Fyziku"},
        {"cislo":5, "predmet": "Anglický jazyk"},
        {"cislo":6, "predmet": "Prax"},
        {"cislo":7, "predmet": "Telesná výchova"},
    ]
    return render(request, "ulohy/rozvrh.html", {"den": "Pondelok", "hodiny": hodiny})

def pozdrav(request):
    meno = request.GET.get("meno", "") # .get() je metoda, ktora ziskava hodnotu z GET requestu. Ak parameter "meno" nie je v requeste, vrati sa prazdny string.
    return render(request, "ulohy/pozdrav.html", {"meno": meno})

def sucet(request):
    vysledok = None
    if request.method == "POST":
        cislo1 = float(request.POST["cislo1"])
        cislo2 = float(request.POST["cislo2"])
        vysledok = cislo1 + cislo2

    return render(request, "ulohy/sucet.html", {"vysledok": vysledok})

def kalkulacka(request):
    vysledok = None
    if request.method == "POST":
        cislo1 = float(request.POST["cislo1"])
        cislo2 = float(request.POST["cislo2"])
        operacia = request.POST["operacia"]
        if operacia == "+":
            vysledok = cislo1 + cislo2
        elif operacia == "-":
            vysledok = cislo1 - cislo2
        elif operacia == "*":
            vysledok = cislo1 * cislo2
        elif operacia == "/":
            if cislo2 != 0:
                vysledok = cislo1 / cislo2
            else:
                vysledok = "Chyba: Delenie nulou nie je povolené."

    return render(request, "ulohy/kalkulacka.html", {"vysledok": vysledok})

def obdlznik(request):
    obsah, obvod = None, None
    if request.method == "POST":
        dlzka = float(request.POST["dlzka"])
        sirka = float(request.POST["sirka"])
        obsah = round(dlzka * sirka, 2)
        obvod = round(2 * (dlzka + sirka), 2)
    return render(request, "ulohy/obdlznik.html", {"obsah": obsah, "obvod": obvod})

def vek(request):
    vek = None
    if request.method == "POST":
        rok_narodenia = int(request.POST["rok_narodenia"])

        dnes = datetime.date.today()
        vek = dnes.year - rok_narodenia
    return render(request, "ulohy/vek.html", {"vek": vek})

def index(request):
    return render(request, "ulohy/index.html")

def bmi(request):
    bmi = None
    if request.method == "POST":
        vyska = float(request.POST["vyska"])
        hmotnost = float(request.POST["hmotnost"])
        bmi = round(hmotnost / ((vyska / 100) ** 2), 2)   
        return render(request, "ulohy/bmi.html", {"bmi": bmi})

def respin(request):
    import random

    JOKER = "🃏"
    SYMBOLY = ["🍒", "🍋", "🍊", "🍑", "🍇", "🍉", "🔔"]
    VAHY = [22, 22, 20, 16, 12, 9, 6]   # čím vyššie číslo, tým častejšie symbol padá
    VAHA_JOKERA = 6
    STAVKY = [1, 2, 5, 10, 20]
    START_KREDIT = 1000

    # výplata (násobok stávky za jeden "spôsob") pre 3, 4 a 5 bubnov
    VYPLATY = {
        "🍒": {3: 0.05, 4: 0.125, 5: 0.25},
        "🍋": {3: 0.05, 4: 0.125, 5: 0.25},
        "🍊": {3: 0.075, 4: 0.2, 5: 0.4},
        "🍑": {3: 0.075, 4: 0.2, 5: 0.4},
        "🍇": {3: 0.125, 4: 0.3, 5: 0.75},
        "🍉": {3: 0.125, 4: 0.3, 5: 0.75},
        "🔔": {3: 0.25, 4: 0.75, 5: 2.5},
    }

    # kredit sa posiela medzi kolami v skrytom poli formulára (bez databázy)
    try:
        kredit = float(str(request.POST.get("kredit", START_KREDIT)).replace(",", "."))
    except ValueError:
        kredit = START_KREDIT
    if not (0 <= kredit < 1000000000):      # ochrana pred nezmyselnými hodnotami
        kredit = START_KREDIT
    stavka = STAVKY[0]
    sprava = None
    vyhry = []
    celkova_vyhra = None
    respiny = 0
    nasobic = 1         # 1. zatočenie = x1, každý respin pridá +1 (x2, x3, ...)
    zamknute = set()

    # úvodná mriežka (kým hráč netočil)
    mriezka = [
        ["🍒", "🍋", "🍊", "🍑", "🍇"],
        ["🍉", "🔔", "🃏", "🍒", "🍋"],
        ["🍊", "🍑", "🍇", "🍉", "🔔"],
    ]
    start_mriezka = [riadok[:] for riadok in mriezka]
    animacia = None     # údaje pre JavaScript animáciu (len po zatočení)

    if request.method == "POST":
        if "reset" in request.POST:
            kredit = START_KREDIT
            sprava = "Kredit bol obnovený."
        else:
            try:
                stavka = int(request.POST.get("stavka", STAVKY[0]))
            except ValueError:
                stavka = STAVKY[0]
            if stavka not in STAVKY:
                stavka = STAVKY[0]

            if stavka > kredit:
                sprava = "Nemáš dosť kreditov. Zníž stávku alebo obnov kredit."
            else:
                kredit -= stavka
                kredit_po_stavke = round(kredit, 2)
                mriezka = [[None] * 5 for _ in range(3)]
                kroky = []      # každé zatočenie (prvé + respiny) pre animáciu

                while True:
                    # 1. roztoč všetky políčka, ktoré nie sú zamknuté
                    for r in range(3):
                        for c in range(5):
                            if (r, c) not in zamknute:
                                symboly = SYMBOLY[:]
                                vahy = VAHY[:]
                                if c in (1, 2, 3):      # Joker padá len na bubnoch 2, 3, 4
                                    symboly.append(JOKER)
                                    vahy.append(VAHA_JOKERA)
                                mriezka[r][c] = random.choices(symboly, weights=vahy)[0]

                    # zapamätaj si tento krok (mriežka + čo bolo pri točení zamknuté)
                    kroky.append({
                        "mriezka": [riadok[:] for riadok in mriezka],
                        "zamknute": [list(b) for b in sorted(zamknute)],
                    })

                    # 2. vyhodnoť 243 spôsobov (symbol musí byť na bubnoch za sebou od ľavého)
                    vyhry = []
                    for s in SYMBOLY:
                        pocty = []
                        for c in range(5):
                            pocet = sum(1 for r in range(3) if mriezka[r][c] in (s, JOKER))
                            if pocet == 0:
                                break
                            pocty.append(pocet)

                        dlzka = len(pocty)
                        if dlzka >= 3:
                            sposoby = 1
                            for p in pocty:
                                sposoby *= p
                            bunky = {(r, c) for c in range(dlzka) for r in range(3)
                                     if mriezka[r][c] in (s, JOKER)}
                            vyhry.append({
                                "symbol": s,
                                "dlzka": dlzka,
                                "sposoby": sposoby,
                                "vyhra": round(sposoby * VYPLATY[s][dlzka] * stavka, 2),
                                "bunky": bunky,
                            })

                    # 3. bunky výherných kombinácií, v ktorých je Joker
                    nove = set()
                    for v in vyhry:
                        if any(mriezka[r][c] == JOKER for r, c in v["bunky"]):
                            nove |= v["bunky"]

                    # respin sa opakuje, len ak pribudol nový Joker vo výhre
                    novy_joker = any(mriezka[r][c] == JOKER for r, c in nove - zamknute)
                    if not novy_joker or respiny >= 10:
                        break

                    zamknute |= nove
                    respiny += 1
                    if len(zamknute) == 15:
                        break

                # počet skutočných zatočení = násobič (x1 bez respinu, x2 po 1. respine, ...)
                nasobic = len(kroky)
                respiny = nasobic - 1

                # výhra z poslednej mriežky sa vynásobí násobičom
                for v in vyhry:
                    v["vyhra"] = round(v["vyhra"] * nasobic, 2)

                celkova_vyhra = round(sum(v["vyhra"] for v in vyhry), 2)
                kredit = round(kredit + celkova_vyhra, 2)

                vyherne = set()
                for v in vyhry:
                    vyherne |= v["bunky"]

                animacia = {
                    "kroky": kroky,
                    "zamknute_koniec": [list(b) for b in sorted(zamknute)],
                    "vyherne": [list(b) for b in sorted(vyherne)],
                    "kredit_po_stavke": kredit_po_stavke,
                    "kredit": kredit,
                    "vyhra": celkova_vyhra,
                    "stavka": stavka,
                    "nasobic": nasobic,
                    "start": start_mriezka,
                    "symboly": SYMBOLY + [JOKER],
                    "joker": JOKER,
                }

    # bubny pre šablónu: zoznam 5 stĺpcov, každý má 3 bunky (symbol + info o zamknutí)
    bubny = [
        [{"symbol": mriezka[r][c], "zamknute": (r, c) in zamknute} for r in range(3)]
        for c in range(5)
    ]

    return render(request, "ulohy/respin.html", {
        "bubny": bubny,
        "kredit": kredit,
        "stavka": stavka,
        "stavky": STAVKY,
        "vyhry": vyhry,
        "celkova_vyhra": celkova_vyhra,
        "respiny": respiny,
        "nasobic": nasobic,
        "sprava": sprava,
        "joker": JOKER,
        "animacia": animacia,
    })