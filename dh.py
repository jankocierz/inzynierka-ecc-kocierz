import secrets
from cialo import CialoFp
from arytmetyka_modulo import euklides_rozszerzony, odwrotnosc_mod

class GrupaDH:
    """Podgrupa rzędu q w F_p* generowana przez g (parametry dziedziny DH, jak w NIST SP 800-56A). Źródła: NIST800-56a sekcje: 5.5.1, 5.5.2,..."""
    
    def __init__(self, p, q, g):
        self.K = CialoFp(p)
        g = self.K.element(g)
        if (p-1) % q!= 0:
            raise ValueError("q nie dzieli p-1")
        if  g == 1:
           raise ValueError(" g = 1")
        if self.K.potega(g, q) != 1:
           raise ValueError("g nie ma rzędu q")
        self.p = p
        self.q = q
        self.g = g 
        

    def __repr__(self):
       return f"Podgrupa rzędu {self.q} w F_{self.p}*, generator g = {self.g}"
    
    def rzad(self, x):
        """Najmniejsze k >= 1 takie, że x^k = 1. Przeszukiwanie, tylko dla małych p."""
        x=self.K.element(x)
        if x == 0:
            raise ValueError("0 nie należy do F_p*")
        k = 1
        y = x
        while y != 1:
            y = self.K.mnoz(y, x)
            k += 1
        return k
   
    def generuj_klucze(self):
        """Para (a, A = g^a mod p), a z zakresu 1, ..., q-1."""
        a = secrets.randbelow(self.q-1) +1
        A = self.K.potega(self.g, a)
        return a, A

    def poprawny_klucz_publiczny(self, B):
        """Walidacja: 2 <= B <= p-2 i B^q = 1 mod p."""
        return 2<= B <= self.p-2 and self.K.potega(B, self.q) == 1

    def wspolny_sekret(self,a, B):
        """Sekret DH: B^a mod p. Przerywa przy niepoprawnym kluczu publicznym."""
        if not self.poprawny_klucz_publiczny(B):
            raise ValueError("Niepoprawny klucz publiczny")
        S = self.K.potega(B, a)
        return S

    def szyfruj(self, m, B):
        """Szyfrogram ElGamala (c1, c2) wiadomości m z 1..p-1 dla klucza publicznego B (HAC, Alg. 8.18)."""
        if not self.poprawny_klucz_publiczny(B):
            raise ValueError("Niepoprawny klucz publiczny")
        if not 1 <= m <= self.p-1:
            raise ValueError("Niepoprawny zakres wiadomości")
        k = secrets.randbelow(self.q-1) +1
        c1 = self.K.potega(self.g,k)
        c2 = self.K.mnoz(m, self.K.potega(B,k))
        return c1, c2

    def deszyfruj(self, a, c1, c2):
        """Odszyfrowanie: m = c2 * (c1^a)^(-1)."""
        if not self.poprawny_klucz_publiczny(c1):
            raise ValueError("c1 spoza podgrupy")
        s = self.K.potega(c1, a)
        m = self.K.dziel(c2, s)
        return m

    def klucze_mo(self):
        """Para (e, d) do protokołu Masseya-Omury: NWD(e, N) = 1, d = e^(-1) mod N."""
        N = self.p - 1 
        while True:
            e = secrets.randbelow(N-2) + 2
            if euklides_rozszerzony(N, e)[0]==1:
                break
        d = odwrotnosc_mod(e,N)
        return e, d


    def krok_mo(self, e, X):
        if not (1 <= X <= self.p - 1):
            raise ValueError("Niepoprawne X")
        return self.K.potega(X,e)

  



