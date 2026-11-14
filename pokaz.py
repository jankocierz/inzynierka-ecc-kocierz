"""
Zobrazowanie napisanych dotychczas elementów.
"""

from cialo import CialoFp
from krzywa import Krzywa
from dh import GrupaDH


def opis(P):
    """Punkt jako tekst: O dla punktu w nieskończoności."""
    return "O" if P is None else f"({P[0]}, {P[1]})"

# Krzywe do testów. Lepsza n = 19 pierwsze, słabsza n = 28 oraz podgrupa rzędu 11 w F_23*
print("\nDwie krzywe: lepsza E17 i słaba E23\n")
E17 = Krzywa(2, 2, CialoFp(17), G=(5, 1), n=19)      
E23 = Krzywa(1, 1, CialoFp(23), G=(0, 1), n=28)      
Gr = GrupaDH(23, 11, 2)                              


for nazwa, E in [("E17", E17), ("E23", E23)]:
    punkty = E.punkty()
    p = E.K.p
    print(f"\n{nazwa}: {E}")
    print(f"  4a^3 + 27b^2 = {E.wyroznik()},  j = {E.j_niezmiennik()}")
    print(f"  #E = {len(punkty) + 1}")
    print(f"  G = {opis(E.G)}, rząd n = {E.n}")


# Wielokrotności G na E23: G, 2G, ..., 28G
Q = None
for k in range(1, E23.n + 1):
    Q = E23.dodaj(Q, E23.G)
    print(f"{k:2d}G = {opis(Q):9s}")



# Klasyczny Diffie-Hellman w podgrupie rzędu 11 w F_23*
print("\nKlasyczny DH w F_23*\n")
print(Gr)
a, A = Gr.generuj_klucze()
b, B = Gr.generuj_klucze()
print(f"Alicja: klucz prywatny a = {a}, wysyła A = g^a = {A}")
print(f"Bob:    klucz prywatny b = {b}, wysyła B = g^b = {B}")
print(f"Alicja liczy B^a = {Gr.wspolny_sekret(a, B)}")
print(f"Bob    liczy A^b = {Gr.wspolny_sekret(b, A)}")




# ECDH na lepszej i na słabej krzywej
print("\nECDH na lepszej E17 i słabszej E23 krzywej\n")
dA, QA = E17.generuj_klucze()
dB, QB = E17.generuj_klucze()
print(f"E17, Alicja: dA = {dA}, QA = dA*G = {opis(QA)}")
print(f"E17, Bob:    dB = {dB}, QB = dB*G = {opis(QB)}")
print(f"Wspólny sekret (współrzędna x punktu dA*dB*G): "f"{E17.wspolny_sekret(dA, QB)} = {E17.wspolny_sekret(dB, QA)}")

print("\nE23, losowe klucze:")
dA, QA = E23.generuj_klucze()
dB, QB = E23.generuj_klucze()
print(f"E23, Alicja: dA = {dA}, QA = dA*G = {opis(QA)}")
print(f"E23, Bob:    dB = {dB}, QB = dB*G = {opis(QB)}")
try:
    print(f"Wspólny sekret: {E23.wspolny_sekret(dA, QB)} = {E23.wspolny_sekret(dB, QA)}")
except ValueError as blad:
    print(f"Trafiła się zła para kluczy: {blad}")

print("\nE23, klucze dA = 4 i dB = 7: dA*dB = 28 = n, więc wspólny punkt to O.")
QA = E23.mnozenie_skalarne(4, E23.G)
QB = E23.mnozenie_skalarne(7, E23.G)
print(f"QA = 4G = {opis(QA)} (rząd {E23.rzad(QA)}),  QB = 7G = {opis(QB)} (rząd {E23.rzad(QB)})")
try:
    E23.wspolny_sekret(4, QB)
except ValueError as blad:
    print(f"wspolny_sekret: {blad}")

przerwane = 0
for _ in range(1000):
    dA, QA = E23.generuj_klucze()
    dB, QB = E23.generuj_klucze()
    try:
        E23.wspolny_sekret(dA, QB)
    except ValueError:
        przerwane += 1
print(f"Na 1000 losowych wymian na E23 przerwano {przerwane} (teoria: ok. 6.7%, czyli ok. 67 ± 16).")



# ElGamal klasyczny w F_23*
print("\nElGamal klasyczny w F_23*\n")
a, A = Gr.generuj_klucze()
m = 7
print(f"Klucz odbiorcy: a = {a}, A = {A}.  Wiadomość m = {m}")
c1, c2 = Gr.szyfruj(m, A)
print(f"  szyfrogram (c1, c2) = ({c1:2d}, {c2:2d})  ->  deszyfrowanie: {Gr.deszyfruj(a, c1, c2)}")

c1, c2 = Gr.szyfruj(m, A)
c2_zmienione = Gr.K.mnoz(c2, 2)
print(f"\nSzyfrowanie ElGamalem nie daje integralności, mnożenie 2*c2: ({c1}, {c2}) -> ({c1}, {c2_zmienione})")
print(f"Odbiorca odszyfrowuje {Gr.deszyfruj(a, c1, c2_zmienione)} = 2 * {m} mod 23")


# EC-ElGamal na E17: liczba -> punkt -> szyfrogram -> punkt -> liczba
print("\nElgamal z kodowaniem liczby na punkt\n")
d, Q = E17.generuj_klucze()
m = 3
M = E17.koduj(m, 3)
C1, C2 = E17.szyfruj(M, Q)
M2 = E17.deszyfruj(d, C1, C2)
print(f"Klucz odbiorcy: d = {d}, Q = {opis(Q)}")
print(f"m = {m}  ->  M = {opis(M)}")
print(f"szyfrogram: C1 = kG = {opis(C1)},  C2 = M + kQ = {opis(C2)}")
print(f"odbiorca: C2 - d*C1 = {opis(M2)}  ->  m = {E17.dekoduj(M2, 3)}")


# Massey-Omura na E17: przesłanie punktu bez klucza publicznego
print("\nMassey-Omura na E17\n")
M = E17.koduj(2, 3)
eA, dA = E17.klucze_mo()
eB, dB = E17.klucze_mo()
print(f"Alicja: eA = {eA}, dA = {dA}  (eA*dA = {eA * dA} = 1 mod {E17.n})")
print(f"Bob:    eB = {eB}, dB = {dB}  (eB*dB = {eB * dB} = 1 mod {E17.n})")
X1 = E17.krok_mo(eA, M)
X2 = E17.krok_mo(eB, X1)
X3 = E17.krok_mo(dA, X2)
print(f"M = {opis(M)}")
print(f"  Alicja -> Bob:    X1 = eA*M    = {opis(X1)}")
print(f"  Bob -> Alicja:    X2 = eB*X1   = {opis(X2)}")
print(f"  Alicja -> Bob:    X3 = dA*X2   = {opis(X3)}   (= eB*M)")
print(f"  Bob odczytuje:    dB*X3        = {opis(E17.krok_mo(dB, X3))}")

