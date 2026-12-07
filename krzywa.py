import secrets
from math import isqrt
from arytmetyka_modulo import euklides_rozszerzony, odwrotnosc_mod



class Krzywa:
    """Krzywa eliptyczna y^2 = x^3 + ax + b nad ciałem K (char K > 3): CialoR albo CialoFp.
    Opcjonalnie punkt bazowy G rzędu n. Punkty to krotki (x, y), punkt w nieskończoności O to None."""

    def __init__(self, a, b, K, G=None, n=None):
        self.K = K
        self.a = K.element(a)
        self.b = K.element(b)
        if K.rowne(self.wyroznik(), K.element(0)):
            raise ValueError("Krzywa osobliwa: 4a^3 + 27b^2 = 0")
        if G is not None:
            if not self.na_krzywej(G):
                raise ValueError("G nie leży na krzywej")
            if n is not None and self.mnozenie_skalarne(n, G) is not None:
                raise ValueError("nG != O, więc n nie jest rzędem G")
        self.G = G
        self.n = n
      
    def __repr__(self):
        return f"y^2 = x^3 + {self.a}x + {self.b} nad {self.K}"

    def wyroznik(self):
        """4a^3 + 27b^2 (krzywa nieosobliwa wtedy i tylko wtedy, gdy jest różne od 0)."""
        K = self.K
        a3 = K.mnoz(K.mnoz(self.a, self.a), self.a)
        b2= K.mnoz(self.b, self.b)
        D = K.dodaj(K.mnoz(K.element(4), a3), K.mnoz(K.element(27), b2))
        return D

    def j_niezmiennik(self):
        """j = 1728 * 4a^3 / (4a^3 + 27b^2)."""
        K=self.K
        licznik = K.mnoz(K.element(1728),(K.mnoz(K.element(4),K.mnoz(K.mnoz(self.a, self.a), self.a))))
        j = K.dziel(licznik, self.wyroznik())
        return j
        
    def na_krzywej(self, P):
        """True, jeśli P spełnia równanie krzywej (O też)."""
        K=self.K
        if P is None:
            return True
        x, y = P
        x3 = K.mnoz(K.mnoz(x, x), x)
        ax = K.mnoz(self.a, x)
        y2=K.mnoz(y,y)
        prawa= K.dodaj(K.dodaj(x3,ax),self.b)
        return K.rowne(y2, prawa)     

    def przeciwny(self, P):
        """-P = (x, -y); -O = O."""
        K=self.K
        if P is None:
            return None
        x, y =P
        miny=K.przeciwny(y)
        return (x, miny)

    def rowne_punkty(self, P, Q):
        """Równość punktów z użyciem równości w ciele (ważne nad R)."""
        if P is None or Q is None:
            return P is None and Q is None
        return self.K.rowne(P[0], Q[0]) and self.K.rowne(P[1], Q[1])

    def nachylenie(self, P, Q):
        """Nachylenie prostej przez P i Q (styczna, gdy P = Q). None, gdy prosta pionowa."""
        K = self.K
        x1, y1 = P
        x2, y2 = Q
        if K.rowne(x1, x2):
            if K.rowne(K.dodaj(y1, y2), K.element(0)):      
                return None
            licznik = K.dodaj(K.mnoz(K.element(3),K.mnoz(x1,x1)), self.a)          
            mianownik = K.mnoz(K.element(2),y1)
        else:
            licznik = K.odejmij(y2,y1)          
            mianownik = K.odejmij(x2,x1)        
        return K.dziel(licznik, mianownik)

    def dodaj(self, P, Q):
        """P + Q (wzory jak w części teoretycznej, działania w ciele K)."""
        if P is None:
            return Q
        if Q is None:
            return P
        m = self.nachylenie(P, Q)
        if m is None:
            return None
        K = self.K
        x1, y1 = P
        x2, y2 = Q
        x3 = K.odejmij(K.odejmij(K.mnoz(m,m),x1),x2)                 
        y3 = K.odejmij(K.mnoz(m,K.odejmij(x1,x3)),y1)                  
        return (x3, y3)

    def mnozenie_skalarne(self, k, P):
        """kP na krzywej, algorytm binarny od prawej do lewej (HAC, Alg. 14.76, zapis addytywny)."""
        Q = None
        S = P
        while k != 0:
            if k % 2 == 1:
                Q = self.dodaj(Q, S)
            k = k // 2
            if k != 0:
                S = self.dodaj(S, S)
        return Q

    def _wymaga_skonczonego(self):
        if not self.K.skonczone:
            raise ValueError("Ta operacja ma sens tylko nad ciałem skończonym")

    def _wymaga_bazy(self):
        self._wymaga_skonczonego()
        if self.G is None or self.n is None:
            raise ValueError("Potrzebny punkt bazowy G i jego rząd n")

    # tylko nad ciałem skończonym 

    def punkty(self):
        """Lista wszystkich punktów afinicznych (bez O)."""
        self._wymaga_skonczonego()
        K=self.K
        punkty=[]
        for x in K.elementy():
            for y in K.elementy():
                if self.na_krzywej((x,y)):
                    punkty.append((x,y))
        return punkty


    def rzad(self, P):
        """Najmniejsze n >= 1 takie, że nP = O. Przeszukiwanie, tylko dla małych p."""
        self._wymaga_skonczonego()
        if P is None:
            return 1
        granica = self.K.p + 1 + 2 * isqrt(self.K.p)      
        k = 1
        Q = P
        while Q is not None:
            Q = self.dodaj(Q, P)                                        
            k += 1
            if k > granica:
                raise ValueError("Przekroczono granicę Hassego: P nie leży na krzywej?")
        return k



    def generuj_klucze(self):
        """Para (d, Q = dG), d losowe z zakresu 1, ..., n-1."""
        self._wymaga_bazy()
        d = secrets.randbelow(self.n -1) + 1
        Q = self.mnozenie_skalarne(d, self.G)
        return d, Q
        

    def poprawny_klucz_publiczny(self, Q):
        """Walidacja: Q != O, współrzędne w zakresie 0..p-1, Q na krzywej, nQ = O."""
        self._wymaga_bazy()
        if Q is None:
            return False
        x, y = Q
        if not (0 <= x < self.K.p and 0 <= y < self.K.p):
            return False
        return self.na_krzywej(Q) and self.mnozenie_skalarne(self.n, Q) is None

    def wspolny_sekret(self, d, Q_obcy):
        """Sekret ECDH: współrzędna x punktu d * Q_obcy. Przerywa przy niepoprawnym kluczu lub wyniku O."""
        self._wymaga_bazy()
        if not self.poprawny_klucz_publiczny(Q_obcy):
            raise ValueError("Niepoprawny klucz publiczny")
        S = self.mnozenie_skalarne(d, Q_obcy)                                   
        if S is None:
            raise ValueError("Wspólny punkt to O, przerwanie protokołu")
        return S[0]

    def szyfruj(self, M, Q):
        """Szyfrogram EC-ElGamala (C1, C2) punktu M dla klucza publicznego Q (Koblitz 1987)."""
        self._wymaga_bazy()
        if not self.poprawny_klucz_publiczny(Q):
            raise ValueError("Niepoprawny klucz publiczny")
        if M is None:
            raise ValueError("M nie może być punktem w nieskończoności")
        if not self.na_krzywej(M):
            raise ValueError("M nie leży na krzywej")
        while True:
            k = secrets.randbelow(self.n-1) +1
            S = self.mnozenie_skalarne(k, Q)
            if S is not None:
                break   #specjalnie dla słabych krzywych na których można wylosować kQ = O
        C1 = self.mnozenie_skalarne(k, self.G)
        C2 = self.dodaj(M, S)
        return C1, C2


    def deszyfruj(self, d, C1, C2):
        """Odszyfrowanie: M = C2 - d*C1."""
        self._wymaga_bazy()
        if not self.poprawny_klucz_publiczny(C1):
            raise ValueError("C1 spoza podgrupy")
        S = self.mnozenie_skalarne(d, C1)
        M = self.dodaj(C2, self.przeciwny(S))
        return M

    def klucze_mo(self):
        """Para (e, d) do protokołu Masseya-Omury: NWD(e, N) = 1, d = e^(-1) mod N."""
        self._wymaga_bazy()
        N = self.n
        while True:
            e = secrets.randbelow(N-2)+2
            if euklides_rozszerzony(N,e)[0]==1:
                break
        d = odwrotnosc_mod(e, N)
        return e, d


    def krok_mo(self, e, X):
        """Jeden krok protokołu: e*X z walidacją X."""
        if not self.poprawny_klucz_publiczny(X):
            raise ValueError("Niepoprawny punkt X")
        return self.mnozenie_skalarne(e, X)

    def koduj(self, m, kroki):
        """Punkt kodujący liczbę m metodą Koblitza: x = m*kroki + j, j = 0..kroki-1 (Koblitz 1987)."""
        self._wymaga_skonczonego()
        K = self.K
        if not 0 <= m <= self.K.p//kroki - 1:
            raise ValueError("Wiadomość spoza marginesu")
        for j in range(0, kroki):
            x = m * kroki + j
            x3 = K.mnoz(K.mnoz(x, x), x)
            ax = K.mnoz(self.a, x)
            f = K.dodaj(K.dodaj(x3,ax),self.b)
            if K.czy_kwadrat(f):
                return (x, K.pierwiastek(f))
        raise ValueError("Nie udało się zakodować wiadomości na punkt")

    def dekoduj(self, P, kroki):
        """Liczba m zakodowana w punkcie P = (x, y): m = x // kroki."""
        if P is None:
            raise ValueError("Punkt jest punktem w nieskończoności")
        x = P[0]
        return x // kroki


    def podpisz(self, d, e, k=None):
        """Podpis ECDSA (r, s) skrótu e kluczem prywatnym d (SEC 1, §4.1.3; Stinson-Paterson, Cryptosystem 8.5). k do podawania tylko w testach; w prawdziwym użyciu musi być losowe."""
        self._wymaga_bazy()
        k_podane = k is not None
        while True:
            if not k_podane:
                k = secrets.randbelow(self.n-1) + 1
            R = self.mnozenie_skalarne(k, self.G)
            r = R[0] % self.n
            s = (odwrotnosc_mod(k, self.n) * (e +d*r)) % self.n
            if r!=0 and s!=0:
                return r, s
            if k_podane:
                raise ValueError("Dla podanego k wyszło r = 0 albo s = 0")
    
    def weryfikuj(self, Q, e, r, s):
        """True, jeśli (r, s) jest poprawnym podpisem ECDSA skrótu e dla klucza publicznego Q (SEC 1, §4.1.4; Stinson-Paterson, Cryptosystem 8.5)."""
        if not self.poprawny_klucz_publiczny(Q):
            return False
        if not (1 <= r <= self.n-1 and 1 <= s <= self.n -1):
            return False
        w = odwrotnosc_mod(s, self.n)
        u1 = e * w % self.n
        u2 = r * w % self.n
        V = self.dodaj(self.mnozenie_skalarne(u1, self.G), self.mnozenie_skalarne(u2, Q))
        if V is None:
            return False
        return V[0] % self.n == r


