from cialo import CialoFp
from krzywa import Krzywa


F41 = CialoFp(41)

def opis_krzywej(nazwa):
    """Tekst do panelu: 4a³ + 27b² i j-niezmiennik."""
    E = KRZYWE[nazwa]["krzywa"]
    return f"4a³ + 27b² = {E.wyroznik()}\nj = {E.j_niezmiennik()}"

KRZYWE = {
    "A: odporna": {
        "krzywa": Krzywa(1, 5, F41, G=(0, 13), n=47),
        "N": 47,
        "opis": "#E = 47 jest liczbą pierwszą: brak małych podgrup, Pohlig-Hellman nic nie daje.",
    },
    "B: małe podgrupy": {
        "krzywa": Krzywa(3, 2, F41, G = (18, 5), n=7),
        "N": 42,
        "opis": "#E = 42 = 2·3·7, G rzędu 7 (kofaktor 6): bez walidacji klucza możliwy atak przez podgrupy rzędów 2 i 3.",
    },
    "C: szybko łamana": {
        "krzywa": Krzywa(1, 4, F41, G = (0, 2), n=32),
        "N": 32,
        "opis": "#E = 32 = 2⁵, grupa cykliczna: Pohlig–Hellman łamie ECDLP pięcioma przeszukaniami po 2 elementy.",
    },
}

