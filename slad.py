from krzywa import Krzywa
from dh import GrupaFp


class KrzywaZeSladem(Krzywa):
    """Krzywa, która zapisuje każde dodawanie punktów (do wizualizacji krok po kroku).
    Wszystkie protokoły z klasy Krzywa działają bez zmian, bo wołają self.dodaj."""

    def __init__(self, a, b, K, G=None, n=None):
        self.slad = []                 # lista kroków (słowników)
        self.biezacy_etap = ""         # podpis dla kolejnych kroków
        self.nagrywanie = False        # wyłączone na czas sprawdzania nG = O w konstruktorze
        super().__init__(a, b, K, G, n)
        self.nagrywanie = True

    def etap(self, opis):
        self.biezacy_etap = opis
       

    def dodaj(self, P, Q):
        """Dodawanie jak w Krzywa, z zapisem kroku do self.slad."""
        W = super().dodaj(P, Q)                      
        if self.nagrywanie and P is not None and Q is not None:
            self.slad.append({"rodzaj": "dodawanie",
                               "etap": self.biezacy_etap,
                                 "P": P,
                                "Q": Q, 
                                "lambda": self.nachylenie(P, Q), 
                                "wynik": W})
        return W

    def poprawny_klucz_publiczny(self, Q):
        """Walidacja jak w Krzywa, ale bez zapisu jej obliczeń (n*Q zaśmieciłoby ślad)."""
        stare = self.nagrywanie
        self.nagrywanie = False
        wynik = super().poprawny_klucz_publiczny(Q)
        self.nagrywanie = stare
        if self.nagrywanie:
            werdykt = "poprawny" if wynik else "odrzucony"
            self.slad.append({"rodzaj": "notatka",
                              "etap": self.biezacy_etap,
                                "tekst": f"walidacja {Q}: {werdykt}"})
        return wynik
    
    def notatka(self, tekst):
        """Dopisuje do śladu informację tekstową (np. wylosowany klucz)."""
        self.slad.append({"rodzaj": "notatka", "etap": self.biezacy_etap, "tekst": tekst})

def ze_sladem(E):
    """Kopia krzywej E jako KrzywaZeSladem (te same a, b, ciało, G, n)."""
    return KrzywaZeSladem(E.a, E.b, E.K, E.G, E.n)

def opis_punktu(P):
    if P is None:
        return "O"
    return f"({P[0]}, {P[1]})"

class GrupaFpZeSladem(GrupaFp):
    """GrupaDH z notatkami, ten sam interfejs co KrzywaZeSladem (bez zapisu pojedynczych mnożeń)."""
    def __init__(self, p, q, g):
        self.slad = []
        self.biezacy_etap = ""
        super().__init__(p, q, g)

    def etap(self, opis):
        self.biezacy_etap = opis

    def notatka(self, tekst):
        """Dopisuje do śladu informację tekstową (np. wylosowany klucz)."""
        self.slad.append({"rodzaj": "notatka", "etap": self.biezacy_etap, "tekst": tekst})

    def poprawny_klucz_publiczny(self, B):
        wynik = super().poprawny_klucz_publiczny(B)
        werdykt = "poprawny" if wynik else "odrzucony"
        self.notatka(f"walidacja {B}: {werdykt}")
        return wynik


def ze_sladem_fp(Gr):
    return GrupaFpZeSladem(Gr.p, Gr.q, Gr.g)

if __name__ == "__main__":
    Gr = ze_sladem_fp(GrupaFp(283, 47, 64))
    Gr.etap("test")
    a, A = Gr.generuj_klucze()
    b, B = Gr.generuj_klucze()
    print(Gr.wspolny_sekret(a, B) == Gr.wspolny_sekret(b, A))   # True
    print(Gr.slad)                                               # dwie notatki walidacji, obie "poprawny"