from slad import ze_sladem_fp
import secrets
from skrot import skrot
from arytmetyka_modulo import odwrotnosc_mod, rozklad
from ataki import element_rzedu, sekret_bez_walidacji, log_brute_grupa, ph_grupa



def scenariusz_dh(Gr0):
    """DH krok po kroku w podgrupie rzędu q grupy F_p*, z losowymi kluczami (GrupaFp.generuj_klucze).
    Zwraca słownik: grupa (z zapisem), ślad, nazwane wartości, podsumowanie."""
    Gr = ze_sladem_fp(Gr0)

    Gr.etap("Alicja: losuje a i liczy A = g^a mod p")
    a, A = Gr.generuj_klucze()
    Gr.notatka(f"Alicja wylosowała a = {a}, A = {Gr.g}^{a} mod {Gr.p} = {A}")

    Gr.etap("Bob: losuje b i liczy B = g^b mod p")
    b, B = Gr.generuj_klucze()
    Gr.notatka(f"Bob wylosował b = {b}, B = {Gr.g}^{b} mod {Gr.p} = {B}")

    try:
        Gr.etap("Alicja: S = B^a mod p")
        sA = Gr.wspolny_sekret(a, B)
        Gr.notatka(f"S = {B}^{a} mod {Gr.p} = {sA}")
        Gr.etap("Bob: S = A^b mod p")
        sB = Gr.wspolny_sekret(b, A)
        Gr.notatka(f"S = {A}^{b} mod {Gr.p} = {sB}")
        podsumowanie = f"a = {a}, b = {b}; wspólny sekret: S = {sA} = {sB}"
    except ValueError as blad:
        Gr.notatka(f"przerwanie protokołu: {blad}")
        podsumowanie = f"a = {a}, b = {b}; protokół przerwany ({blad})"

    return {
            "grupa": Gr,
            "slad": Gr.slad,
            "wartosci": {"g": Gr.g, "A": A, "B": B, "S": Gr0.K.potega(Gr0.g, a * b)},
            "tajne": {"a": a, "b": b},
            "podsumowanie": podsumowanie,
    }

def scenariusz_elgamal_fp(Gr0):
    """ElGamal w F_p* krok po kroku (HAC, Alg. 8.18): wiadomość m jest od razu elementem grupy, bez kodowania."""
    Gr = ze_sladem_fp(Gr0)
    m = B = c1 = c2 = m2 = b = None

    try:
        Gr.etap("Alicja: wybiera wiadomość m z 1..p-1")
        m = secrets.randbelow(Gr.p - 1) + 1
        Gr.notatka(f"m = {m}  (element F_{Gr.p}*, kodowanie niepotrzebne)")

        Gr.etap("Bob: losuje b i liczy B = g^b mod p")
        b, B = Gr.generuj_klucze()
        Gr.notatka(f"Bob wylosował b = {b}, B = {Gr.g}^{b} mod {Gr.p} = {B}")

        Gr.etap("Alicja: szyfruje, c1 = g^k, c2 = m·B^k mod p")
        Gr.notatka("Alicja losuje k (zna je tylko ona; metoda szyfruj go nie zwraca)")
        c1, c2 = Gr.szyfruj(m, B)
        Gr.notatka(f"szyfrogram: c1 = {c1}, c2 = {c2}")
        Gr.etap("Ewa (podsłuch): co zdradza c2?")
        Gr.notatka(f"Ewa liczy c2^q = {Gr.K.potega(c2, Gr.q)}; dla porównania m^q = {Gr.K.potega(m, Gr.q)} – "
                   f"równe, więc m leży w tej samej warstwie m·⟨g⟩ co c2 "
                   f"({Gr.q} kandydatów zamiast {Gr.p - 1})")

        Gr.etap("Bob: deszyfruje, m = c2·(c1^b)^(-1) mod p")
        m2 = Gr.deszyfruj(b, c1, c2)
        Gr.notatka(f"m odebrane = {m2}")
        podsumowanie = f"b = {b}; m wysłane = {m}, m odebrane = {m2}"
    except ValueError as blad:
        Gr.notatka(f"przerwanie protokołu: {blad}")
        podsumowanie = f"protokół przerwany ({blad})"

    return {
        "grupa": Gr,
        "slad": Gr.slad,
        "wartosci": {"g": Gr.g, "B": B, "m": m, "c1": c1, "c2": c2, "m odebrane": m2},
        "tajne": {"b": b},
        "podsumowanie": podsumowanie,
    }

def scenariusz_mo_fp(Gr0):
    """Massey-Omura w F_p* krok po kroku: m z 1..p-1 bez kodowania, (e, d) z e·d = 1 mod (p-1)."""
    Gr = ze_sladem_fp(Gr0)

    Gr.etap("Alicja: wybiera wiadomość m z 1..p-1")
    m = secrets.randbelow(Gr.p - 1) + 1
    Gr.notatka(f"m = {m}  (element F_{Gr.p}*, kodowanie niepotrzebne)")

    Gr.etap("Alicja i Bob: losują klucze (e, d), e·d = 1 mod (p-1)")
    eA, dA = Gr.klucze_mo()
    eB, dB = Gr.klucze_mo()
    Gr.notatka(f"Alicja: e_A = {eA}, d_A = {dA};  Bob: e_B = {eB}, d_B = {dB}  (mod {Gr.p - 1})")

    X1 = X2 = X3 = m_odebrane = None
    try:
        Gr.etap("Alicja -> Bob: X1 = m^e_A mod p")
        X1 = Gr.krok_mo(eA, m)
        Gr.notatka(f"X1 = {m}^{eA} mod {Gr.p} = {X1}")
        Gr.etap("Ewa (podsłuch): co zdradza X1?")
        Gr.notatka(f"Ewa sprawdza: X1 kwadratem mod p? {Gr.K.czy_kwadrat(X1)}; "
                   f"dla porównania m kwadratem? {Gr.K.czy_kwadrat(m)} – zawsze równe, bo e_A jest nieparzyste")
        Gr.etap("Bob -> Alicja: X2 = X1^e_B mod p")
        X2 = Gr.krok_mo(eB, X1)
        Gr.notatka(f"X2 = {X1}^{eB} mod {Gr.p} = {X2}")
        Gr.etap("Alicja -> Bob: X3 = X2^d_A mod p")
        X3 = Gr.krok_mo(dA, X2)
        Gr.notatka(f"X3 = {X2}^{dA} mod {Gr.p} = {X3}")
        Gr.etap("Bob: m = X3^d_B mod p")
        m_odebrane = Gr.krok_mo(dB, X3)
        Gr.notatka(f"m = {X3}^{dB} mod {Gr.p} = {m_odebrane}")
        podsumowanie = f"m wysłane = {m}, m odebrane = {m_odebrane}"
    except ValueError as blad:
        Gr.notatka(f"przerwanie protokołu: {blad}")
        podsumowanie = f"m = {m}; protokół przerwany ({blad})"

    return {
        "grupa": Gr,
        "slad": Gr.slad,
        "wartosci": {"m": m, "X1": X1, "X2": X2, "X3": X3, "m odebrane": m_odebrane},
        "tajne": {"e_A": eA, "d_A": dA, "e_B": eB, "d_B": dB },
        "podsumowanie": podsumowanie,
    }


def scenariusz_dsa_fp(Gr0, wiadomosc="Przelew dla Boba"):
    """DSA krok po kroku (HAC, Alg. 11.56): klucze, skrót, podpis (R = g^k mod p), weryfikacja (V = g^u1·B^u2 mod p)."""
    Gr = ze_sladem_fp(Gr0)

    Gr.etap("Alicja: losuje a i liczy B = g^a mod p")
    a, B = Gr.generuj_klucze()
    Gr.notatka(f"Alicja wylosowała a = {a}, B = {Gr.g}^{a} mod {Gr.p} = {B}")
    Gr.etap("Alicja: skrót wiadomości")
    e = skrot(wiadomosc, Gr.q)
    Gr.notatka(f'„{wiadomosc}” -> e = SHA-256 mod q = {e}')

    R = V = k = None
    try:
        Gr.etap("Alicja: podpis, R = g^k mod p, r = R mod q, s = k⁻¹(e + a·r) mod q")
        while True:                                   # q jest pierwsze (sprawdza konstruktor GrupaFp)
            k = secrets.randbelow(Gr.q - 1) + 1
            try:
                r, s = Gr.podpisz(a, e, k=k)
                break
            except ValueError:
                Gr.notatka(f"k = {k} daje r = 0 albo s = 0, losujemy ponownie")

        R = Gr0.K.potega(Gr0.g, k)
        Gr.notatka(f"tajne k = {k}, R = {Gr.g}^{k} mod {Gr.p} = {R}, podpis (r, s) = ({r}, {s})")

        Gr.etap("Bob: weryfikacja, V = g^u1·B^u2 mod p, czy V mod q = r?")
        ok = Gr.weryfikuj(B, e, r, s)

        # te same wzory co w GrupaFp.weryfikuj, żeby mieć V przed redukcją mod q
        w = odwrotnosc_mod(s, Gr0.q)
        u1 = e * w % Gr0.q
        u2 = r * w % Gr0.q
        V = Gr0.K.mnoz(Gr0.K.potega(Gr0.g, u1), Gr0.K.potega(B, u2))

        werdykt = "podpis poprawny" if ok else "podpis odrzucony"
        Gr.notatka(f"w = s⁻¹ mod q = {w}, u1 = e·w = {u1}, u2 = r·w = {u2}, V = {V}: {werdykt}")
        podsumowanie = f"a = {a}, k = {k}; podpis (r, s) = ({r}, {s}); {werdykt}"
    except ValueError as blad:
        Gr.notatka(f"przerwanie protokołu: {blad}")
        podsumowanie = f"a = {a}; protokół przerwany ({blad})"

    return {
        "grupa": Gr,
        "slad": Gr.slad,
        "wartosci": {"g": Gr.g, "B": B, "R": R, "V": V},
        "tajne": {"a": a, "k": k},
        "podsumowanie": podsumowanie,
    }




def scenariusz_przeszukanie_fp(Gr0):
    """Atak: Ewa zna g i A = g^a i szuka a, licząc po kolei g, g^2, g^3, ... (HAC §3.6.1)."""
    Gr = ze_sladem_fp(Gr0)

    Gr.etap("Alicja: losuje a i liczy A = g^a mod p")
    a, A = Gr.generuj_klucze()
    Gr.notatka(f"Alicja wylosowała a = {a}, A = {Gr.g}^{a} mod {Gr.p} = {A}")

    Gr.etap("Ewa: przeszukanie, g, g^2, g^3, ... aż do A")
    znalezione = log_brute_grupa(Gr.K, Gr.g, A, Gr.q)
    mnozenia = znalezione - 1                  # pomijamy 1·g, jak O + G na krzywej
    Gr.notatka(f"Ewa znalazła a = {znalezione}, zgodne z a Alicji? {znalezione == a}, "
               f"liczba mnożeń: {mnozenia}")

    return {
        "grupa": Gr,
        "slad": Gr.slad,
        "wartosci": {"g": Gr.g, "A": A},
        "tajne": {"a": a},
        "podsumowanie": f"a = {a}, Ewa znalazła a = {znalezione}, liczba mnożeń: {mnozenia} (q = {Gr.q})",
    }



def scenariusz_mala_podgrupa_fp(Gr0):
    """Atak przez małą podgrupę na DH w F_p*: Ewa podaje Bobowi element h małego rzędu r zamiast
    klucza publicznego i z h^b odczytuje b mod r. Zakładamy, że Ewa widzi wynik h^b."""
    Gr = ze_sladem_fp(Gr0)
    N = Gr.p - 1                                      # rząd całej grupy F_p*

    Gr.etap("Bob: losuje b i liczy B = g^b mod p")
    b, B = Gr.generuj_klucze()
    Gr.notatka(f"Bob wylosował b = {b}, B = {Gr.g}^{b} mod {Gr.p} = {B}")

    male = [r for r in rozklad(N) if r < Gr.q]         # małe rzędy pierwsze
    Gr.notatka(f"p - 1 = {N}, q = {Gr.q}; małe rzędy pierwsze: {male if male else 'brak, atak niemożliwy'}")

    wartosci = {"g": Gr.g, "B": B}
    wyniki = []
    for r in male:
        Gr.etap(f"Ewa: wysyła Bobowi h rzędu {r}")
        h = element_rzedu(Gr.K, r)
        wartosci[f"h{r}"] = h
        Gr.notatka(f"h = {h}, rząd {r}: |⟨h⟩| = {r}")

        Gr.etap("Bob bez walidacji: h^b")
        W = sekret_bez_walidacji(Gr, b, h)
        Gr.notatka(f"Bob liczy h^b = {h}^{b} mod {Gr.p} = {W} i (zakładamy) Ewa widzi wynik")

        Gr.etap(f"Ewa: szuka x z h^x = h^b, czyli b mod {r}")
        reszta = log_brute_grupa(Gr.K, h, W, r)
        Gr.notatka(f"b mod {r} = {reszta}  (zgodne z b % {r} = {b % r}? {reszta == b % r})")

        Gr.etap("Bob z walidacją: czy h jest poprawnym kluczem?")
        przepuszcza = Gr.poprawny_klucz_publiczny(h)  # notatkę z werdyktem dopisze GrupaFpZeSladem
        wyniki.append(f"b mod {r} = {reszta} (walidacja {'przepuszcza' if przepuszcza else 'odrzuca'})")

    if wyniki:
        podsumowanie = f"b = {b}; " + "; ".join(wyniki)
    else:
        podsumowanie = f"b = {b}; atak niemożliwy: p - 1 = {N} nie ma dzielników pierwszych mniejszych od q"

    return {
        "grupa": Gr,
        "slad": Gr.slad,
        "wartosci": wartosci,
        "tajne": {"b": b},
        "podsumowanie": podsumowanie,
    }

def scenariusz_ph_fp(K, g, n):
    """Atak Pohliga–Hellmana w F_p* (HAC, Alg. 3.63): Ewa zna g rzędu n i A = g^a i szuka a
    przez podproblemy w podgrupach rzędu q | n i CRT. Przyjmuje ciało, generator i rząd zamiast GrupaFp,
    bo grupa C* ma rząd złożony (32), a GrupaFp dopuszcza tylko pierwszy."""
    slad = []

    def notatka(etap, tekst):
        slad.append({"rodzaj": "notatka", "etap": etap, "tekst": tekst})

    etap = "Alicja: losuje a i liczy A = g^a mod p"
    a = secrets.randbelow(n - 1) + 1
    A = K.potega(g, a)
    notatka(etap, f"Alicja wylosowała a = {a}, A = {g}^{a} mod {K.p} = {A}")

    etap = "Ewa: rozkłada rząd n"
    czynniki = rozklad(n)
    proby_ph = 0
    opisy = []
    for q, e in czynniki.items():
        proby_ph += e * (q - 1)
        opisy.append(f"{e} × przeszukanie podgrupy rzędu {q}")
    rozklad_tekst = "·".join(f"{q}^{e}" for q, e in czynniki.items())
    notatka(etap, f"n = {n} = {rozklad_tekst}: {', '.join(opisy)}; "
                  f"najwięcej prób: PH {proby_ph}, zwykłe przeszukanie {n - 1}")

    etap = "Ewa: Pohlig–Hellman (podproblemy w podgrupach rzędu q, potem CRT)"
    znalezione = ph_grupa(K, g, A, n)
    notatka(etap, f"Ewa znalazła a = {znalezione}, zgodne z a Alicji? {znalezione == a}")

    return {
        "grupa": None,
        "slad": slad,
        "wartosci": {"g": g, "A": A},
        "tajne": {"a": a},
        "podsumowanie": (f"a = {a}, Ewa znalazła a = {znalezione}; próby: PH ≤ {proby_ph}, "
                         f"przeszukanie ≤ {n - 1}"),
    }

def scenariusz_ph_fp_grupa(Gr0):
    """PH dla obiektu GrupaFp (A*, B*): ta sama sygnatura co pozostałe scenariusze."""
    return scenariusz_ph_fp(Gr0.K, Gr0.g, Gr0.q)

def wypisz_scenariusz_fp(wynik):
    """Ślad scenariusza w F_p* w postaci tekstu (same notatki, bez pojedynczych mnożeń)."""
    for i, krok in enumerate(wynik["slad"]):
        print(f"{i:3d}  [{krok['etap']}]  {krok['tekst']}")
    print("Nazwane wartości:", wynik["wartosci"])
    print(wynik["podsumowanie"])

SCENARIUSZE_FP = {
    "DH": scenariusz_dh,
    "ElGamal": scenariusz_elgamal_fp,
    "Massey-Omura": scenariusz_mo_fp,
    "DSA": scenariusz_dsa_fp,
    "Przeszukanie": scenariusz_przeszukanie_fp,
    "Mała podgrupa": scenariusz_mala_podgrupa_fp,
    "Pohlig-Hellman": scenariusz_ph_fp_grupa,
}


if __name__ == "__main__":
    from grupy_demo import GRUPY
    for nazwa_s, scenariusz in SCENARIUSZE_FP.items():
        for nazwa_g, dane in GRUPY.items():
            if dane["grupa"] is None:           # C* nie jest obiektem GrupaFp
                continue
            print(f"\n=== {nazwa_s}, {nazwa_g} ===")
            wypisz_scenariusz_fp(scenariusz(dane["grupa"]))

    C = GRUPY["C*: szybko łamana"]
    print("\n=== Pohlig-Hellman, C*: szybko łamana ===")
    wypisz_scenariusz_fp(scenariusz_ph_fp(C["K"], C["g"], C["n"]))


