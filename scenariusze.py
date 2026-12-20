from slad import ze_sladem
import secrets
from skrot import skrot
from arytmetyka_modulo import odwrotnosc_mod, czy_pierwsza, rozklad
from slad import ze_sladem, opis_punktu
from ataki import punkt_rzedu, sekret_bez_walidacji_krzywa, log_brute_krzywa, ph_krzywa

def scenariusz_ecdh(E0):
    """ECDH krok po kroku na krzywej E0, z losowymi kluczami (Krzywa.generuj_klucze).
    Zwraca słownik: krzywa (z zapisem), ślad, nazwane punkty, podsumowanie."""
    E = ze_sladem(E0)

    E.etap("Alicja: losuje d_A i liczy Q_A = d_A·G")
    dA, QA = E.generuj_klucze()
    E.notatka(f"Alicja wylosowała d_A = {dA}, Q_A = {QA}")

    E.etap("Bob: losuje d_B i liczy Q_B = d_B·G")
    dB, QB = E.generuj_klucze()
    E.notatka(f"Bob wylosował d_B = {dB}, Q_B = {QB}")

    try:
        E.etap("Alicja: S = d_A·Q_B")
        sA = E.wspolny_sekret(dA, QB)
        E.etap("Bob: S = d_B·Q_A")
        sB = E.wspolny_sekret(dB, QA)
        podsumowanie = f"d_A = {dA}, d_B = {dB}; wspólny sekret: x(S) = {sA} = {sB}"
    except ValueError as blad:
        E.notatka(f"przerwanie protokołu: {blad}")
        podsumowanie = f"d_A = {dA}, d_B = {dB}; protokół przerwany ({blad})"

    return {
    "krzywa": E,
    "slad": E.slad,
    "punkty": {"G": E.G, "Q_A": QA, "Q_B": QB, "S": E0.mnozenie_skalarne(dA * dB, E0.G)},
    "tajne": {"d_A": dA, "d_B": dB},
    "podsumowanie": podsumowanie,
    }





def scenariusz_elgamal(E0, kroki=3):
    """ElGamal"""
    E = ze_sladem(E0)
    M = QB = C1 = C2 = M2 = dB = None

    try:
        E.etap("Alicja: koduje wiadomość m jako punkt M")
        m = secrets.randbelow(E.K.p // kroki)
        M = E.koduj(m, kroki)
        E.notatka(f"m = {m} -> M = {M}  (x = {kroki}·{m} + {M[0] - kroki * m})")

        E.etap("Bob losuje klucz tajny")
        dB, QB = E.generuj_klucze()
        E.notatka(f"Bob wylosował d_B = {dB}, Q_B = {QB}")


        E.etap("Alicja: szyfruje, C1 = k·G, C2 = M + k·Q_B")
        E.notatka("Alicja losuje k (zna je tylko ona; metoda szyfruj go nie zwraca)")
        C1, C2 = E.szyfruj(M,QB)
        E.notatka(f"szyfrogram: C1 = {C1}, C2 = {C2}")
        E.etap("Ewa (podsłuch): co zdradza C2?")
        E.notatka(f"Ewa liczy n·C2 = {opis_punktu(E0.mnozenie_skalarne(E0.n, C2))}; dla porównania n·M = {opis_punktu(E0.mnozenie_skalarne(E0.n, M))}")

        E.etap("Bob deszyfruje wiadomość, M = C2 - d_B·C1")
        M2 = E.deszyfruj(dB,C1,C2)
        m2 = E.dekoduj(M2, kroki)
        E.notatka(f"M = {M2} -> m = {M2[0]} // {kroki} = {m2}")
        podsumowanie = f"d_B = {dB}; m wysłane = {m}, m odebrane = {m2}"
    except ValueError as blad:
        E.notatka(f"przerwanie protokołu: {blad}")
        podsumowanie = f"protokół przerwany ({blad})"

    return {
        "krzywa": E,
        "slad": E.slad,
        "punkty": {"G": E.G, "Q_B": QB, "M": M, "C1": C1, "C2": C2, "M odebrany": M2},
        "tajne": {"d_B": dB},
        "podsumowanie": podsumowanie,
    }



def scenariusz_mo(E0, kroki=3):
    """Massey-Omura krok po kroku: losowa liczba m kodowana metodą Koblitza, losowe (e, d) obu stron."""
    E = ze_sladem(E0)

    E.etap("Alicja: koduje wiadomość m jako punkt M")
    m = secrets.randbelow(E.K.p // kroki)
    M = E.koduj(m, kroki)
    E.notatka(f"m = {m} -> M = {M}  (x = {kroki}·{m} + {M[0] - kroki * m})")

    E.etap("Alicja i Bob: losują klucze (e, d), e·d = 1 mod n")
    eA, dA = E.klucze_mo()
    eB, dB = E.klucze_mo()
    E.notatka(f"Alicja: e_A = {eA}, d_A = {dA};  Bob: e_B = {eB}, d_B = {dB}")

    X1 = X2 = X3 = M_odebrany = None
    try:
        E.etap("Alicja -> Bob: X1 = e_A·M")
        X1 = E.krok_mo(eA, M)
        E.etap("Ewa (podsłuch): co zdradza X1?")
        E.notatka(f"Ewa liczy rząd X1 = {E0.rzad(X1)}; dla porównania rząd M = {E0.rzad(M)} – "
                  f"zawsze równe, bo NWD(e_A, n) = 1")
        E.etap("Bob -> Alicja: X2 = e_B·X1")
        X2 = E.krok_mo(eB, X1)
        E.etap("Alicja -> Bob: X3 = d_A·X2")
        X3 = E.krok_mo(dA, X2)
        E.etap("Bob: M = d_B·X3")
        M_odebrany = E.krok_mo(dB, X3)
        E.etap("Bob: dekoduje")
        m_odebrane = E.dekoduj(M_odebrany, kroki)
        E.notatka(f"M = {M_odebrany} -> m = {M_odebrany[0]} // {kroki} = {m_odebrane}")
        podsumowanie = f"m wysłane = {m}, m odebrane = {m_odebrane}"
    except ValueError as blad:
        E.notatka(f"przerwanie protokołu: {blad}")
        podsumowanie = f"m = {m}; protokół przerwany ({blad})"

    return {
        "krzywa": E,
        "slad": E.slad,
        "punkty": {"M": M, "X1": X1, "X2": X2, "X3": X3},
        "tajne": {"e_A": eA, "d_A": dA, "e_B": eB, "d_B": dB },
        "podsumowanie": podsumowanie,
    }



def scenariusz_ecdsa(E0, wiadomosc="Przelew dla Boba"):
    """ECDSA krok po kroku: klucze, skrót, podpis (R = kG), weryfikacja (V = u1·G + u2·Q)."""
    E = ze_sladem(E0)

    E.etap("Alicja: losuje d i liczy Q = d·G")
    d, Q = E.generuj_klucze()
    E.notatka(f"Alicja wylosowała d = {d}, Q = {Q}")
    E.etap("Alicja: skrót wiadomości")
    e = skrot(wiadomosc, E.n)
    E.notatka(f'„{wiadomosc}” -> e = SHA-256 mod n = {e}')

    R = V = k = None
    try:
        E.etap("Alicja: podpis, R = k·G, r = x(R) mod n, s = k⁻¹(e + d·r) mod n")
        if not czy_pierwsza(E.n):                     # inaczej pętla niżej kręciłaby się bez końca
            raise ValueError(f"n = {E.n} nie jest pierwsze, ECDSA wymaga pierwszego n")

        while True:                                   # tylko: losuj k, aż podpis się uda
            k = secrets.randbelow(E.n - 1) + 1
            try:
                r, s = E.podpisz(d, e, k=k)
                break                                 # udało się – wychodzimy z pętli
            except ValueError:
                E.notatka(f"k = {k} daje r = 0 albo s = 0, losujemy ponownie")

        R = E0.mnozenie_skalarne(k, E0.G)
        E.notatka(f"tajne k = {k}, R = {R}, podpis (r, s) = ({r}, {s})")

        E.etap("Bob: weryfikacja, V = u1·G + u2·Q, czy x(V) mod n = r?")
        ok = E.weryfikuj(Q, e, r, s)
        w = odwrotnosc_mod(s, E0.n)
        u1 = e * w % E0.n
        u2 = r * w % E0.n
        V = E0.dodaj(E0.mnozenie_skalarne(u1, E0.G), E0.mnozenie_skalarne(u2, Q))

        werdykt = "podpis poprawny" if ok else "podpis odrzucony"
        E.notatka(f"w = s⁻¹ mod n = {w}, u1 = e·w = {u1}, u2 = r·w = {u2}, V = {V}: {werdykt}")
        podsumowanie = f"d = {d}, k = {k}; podpis (r, s) = ({r}, {s}); {werdykt}"
    except ValueError as blad:
        E.notatka(f"przerwanie protokołu: {blad}")
        podsumowanie = f"d = {d}; protokół przerwany ({blad})"
    return {
        "krzywa": E,
        "slad": E.slad,
        "punkty": {"G": E.G, "Q": Q, "R": R, "V": V},
        "tajne": {"d": d, "k": k},
        "podsumowanie": podsumowanie,   
    }




def scenariusz_przeszukanie(E0):
    """Atak: Ewa zna G i Q = d·G i szuka d, licząc po kolei G, 2G, 3G, ... (HAC §3.6.1)."""
    E = ze_sladem(E0)

    E.etap("Alicja: losuje d i liczy Q = d·G")
    d, Q = E.generuj_klucze()
    E.notatka(f"Alicja wylosowała d = {d}, Q = {Q}")


    E.etap("Ewa: przeszukanie, R = G, 2G, 3G, ... aż R = Q")
    przed = len(E.slad)
    znalezione = log_brute_krzywa(E, E.G, Q, E.n)
    dodawania = len(E.slad) - przed  
    E.notatka(f"Ewa znalazła d = {znalezione}, zgodne z d Alicji? {znalezione == d}, "f"liczba dodawań: {dodawania}")
    return {
        "krzywa": E,
        "slad": E.slad,
        "punkty": {"G": E.G, "Q": Q},
        "tajne": {"d": d},
        "podsumowanie": f"d ={d}, Ewa znalazła d po {dodawania} dodawaniach (n = {E.n})"
    }


def scenariusz_mala_podgrupa(E0):
    """Atak przez małą podgrupę na ECDH: Ewa podaje Bobowi punkt T małego rzędu r zamiast
    klucza publicznego i z d·T odczytuje d mod r. Zakładamy, że Ewa widzi wynik d·T."""
    E = ze_sladem(E0)
    N = len(E0.punkty()) + 1                          # #E (z punktem O)

    E.etap("Bob: losuje d i liczy Q = d·G")
    d, Q = E.generuj_klucze()
    E.notatka(f"Bob wylosował d = {d}, Q = {opis_punktu(Q)}")
    male = [r for r in rozklad(N) if r < E.n]          # małe rzędy pierwsze
    E.notatka(f"#E = {N}, n = {E.n}; małe rzędy pierwsze: {male if male else 'brak, atak niemożliwy'}")

    punkty = {"G": E.G, "Q": Q}
    wyniki = []                                       # teksty do podsumowania
    for r in male:
        E.etap(f"Ewa: wysyła Bobowi T rzędu {r}")
        T = punkt_rzedu(E0, N, r)   
        punkty[f"T{r}"] = T
        E.notatka(f"T = {opis_punktu(T)}, rząd {r}: |⟨T⟩| = {r}")

        E.etap(f"Bob bez walidacji: d·T")
        W = sekret_bez_walidacji_krzywa(E, d, T) 
        E.notatka(f"Bob liczy d·T = {opis_punktu(W)} i (zakładamy) Ewa widzi wynik") 
        

        E.etap(f"Ewa: szuka x z x·T = d·T, czyli d mod {r}")
        reszta = log_brute_krzywa(E, T, W, r)
        E.notatka(f"d mod {r} = {reszta}  (zgodne z d % {r} = {d % r}? {reszta == d % r})")
       

        E.etap(f"Bob z walidacją: czy T jest poprawnym kluczem?")
        przepuszcza = E.poprawny_klucz_publiczny(T)  
        wyniki.append(f"d mod {r} = {reszta} (walidacja: {'przepuszcza' if przepuszcza else 'odrzuca'})")

    if wyniki:
        podsumowanie = f"d = {d}; " + "; ".join(wyniki)
    else:
        podsumowanie = f"d = {d}; atak niemożliwy: #E = {N} nie ma dzielników pierwszych mniejszych od n"

    return {
        "krzywa": E,
        "slad": E.slad,
        "punkty": punkty,
        "tajne": {"d": d},
        "podsumowanie": podsumowanie   
    }

def scenariusz_ph(E0):
    """Atak Pohliga–Hellmana (HAC, Alg. 3.63): Ewa rozkłada n = Π q^e i szuka d mod q^e cyfra po cyfrze,
    przeszukując podgrupy rzędu q; wynik składa z CRT."""
    E = ze_sladem(E0)

    E.etap("Alicja: losuje d i liczy Q = d·G")
    d, Q = E.generuj_klucze()
    E.notatka(f"Alicja wylosowała d = {d}, Q = {opis_punktu(Q)}")

    E.etap("Ewa: rozkłada rząd n")
    czynniki = rozklad(E.n)
    proby_ph = 0                                      # najwięcej prób we wszystkich przeszukaniach
    opisy = []
    for q, e in czynniki.items():
        proby_ph += e * (q - 1)                       # e cyfr, każda: przeszukanie ≤ q - 1 kroków
        opisy.append(f"{e} × przeszukanie podgrupy rzędu {q}")
    rozklad_tekst = "·".join(f"{q}^{e}" for q, e in czynniki.items())
    E.notatka(f"n = {E.n} = {rozklad_tekst}: {', '.join(opisy)}; "
              f"najwięcej prób: PH {proby_ph}, zwykłe przeszukanie {E.n - 1}")

    E.etap("Ewa: Pohlig–Hellman (podproblemy w podgrupach rzędu q, potem CRT)")
    przed = len(E.slad)
    znalezione = ph_krzywa(E, E.G, Q, E.n)
    dodawania = len(E.slad) - przed
    E.notatka(f"Ewa znalazła d = {znalezione}, zgodne z d Alicji? {znalezione == d}; "
              f"liczba dodawań (z mnożeniami skalarnymi): {dodawania}")

    podsumowanie = (f"d = {d}, Ewa znalazła d = {znalezione}; próby: PH ≤ {proby_ph}, "
                    f"przeszukanie ≤ {E.n - 1}; dodawania PH: {dodawania}")

    return {
        "krzywa": E,
        "slad": E.slad,
        "punkty": {"G": E.G, "Q": Q},
        "tajne": {"d": d},
        "podsumowanie": podsumowanie,
    }

def wypisz_scenariusz(wynik):
    """Ślad scenariusza w postaci tekstu (sprawdzenie przed rysowaniem)."""
    for i, krok in enumerate(wynik["slad"]):
        if krok["rodzaj"] == "dodawanie":
            print(f"{i:3d}  [{krok['etap']}]  {krok['P']} + {krok['Q']} = {krok['wynik']}   λ = {krok['lambda']}")
        else:
            print(f"{i:3d}  [{krok['etap']}]  {krok['tekst']}")
    print("Nazwane punkty:", wynik["punkty"])
    print(wynik["podsumowanie"])




SCENARIUSZE = {
    "ECDH": scenariusz_ecdh,
    "ElGamal": scenariusz_elgamal,
    "Massey-Omura": scenariusz_mo,
    "ECDSA": scenariusz_ecdsa,
    "Przeszukanie": scenariusz_przeszukanie,
    "Mała podgrupa": scenariusz_mala_podgrupa,
    "Atak Pohliga-Hellmana": scenariusz_ph
}

if __name__ == "__main__":
    from krzywe_demo import KRZYWE
    for nazwa_s, scenariusz in SCENARIUSZE.items():
        for nazwa_k, dane in KRZYWE.items():
            print(f"\n=== {nazwa_s}, {nazwa_k} ===")
            wypisz_scenariusz(scenariusz(dane["krzywa"]))