from arytmetyka_modulo import odwrotnosc_mod, czy_pierwsza

class CialoFp:
    """Ciało F_p = Z/pZ, p pierwsze. Elementy to liczby całkowite 0, ..., p-1.
    Struktura wzorowana na PrimeField (ECC-from-scratch), odwrotność według HAC, Alg. 2.107."""

    skonczone = True

    def __init__(self, p):
        if p<=3 or not czy_pierwsza(p):
            raise ValueError("p nie jest liczbą pierwszą")
        self.p = p

    def __repr__(self):
        return f"F_{self.p}"

    def element(self, x):
        return x % self.p

    def dodaj(self, a, b):
        return (a+b) % self.p
    
    def odejmij(self, a, b):
        return (a-b) % self.p

    def mnoz(self, a, b):
         return (a*b) % self.p

    def przeciwny(self, a):
        return -a% self.p

    def odwrotnosc(self, a):
        return odwrotnosc_mod(a, self.p)

    def dziel(self, a, b):
        return self.mnoz(a, self.odwrotnosc(b))

    def rowne(self, a, b):
        return  a % self.p == b % self.p 

    def elementy(self):
        """Wszystkie elementy ciała (do przeszukiwania małych krzywych)."""
        return range(self.p)
    
    def potega(self, a, e):
        """a^e w F_p dla e >= 0, algorytm binarny od prawej do lewej (HAC, Alg. 14.76)."""
        A = 1
        S = self.element(a)
        while e != 0:
            if e % 2 == 1:
                A = self.mnoz(A, S)
            e = e // 2
            if e != 0:
                S = self.mnoz(S, S)
        return A
    
    # następne 2 metody potrzebne do kodowania wiadomosci Koblitza

    def czy_kwadrat(self, a):
        """True, jeśli a jest kwadratem w F_p (0 też). Kryterium Eulera: a^((p-1)/2) = 1 (HAC §2.4.5)."""
        a = self.element(a)
        if a==0:
            return True
        return self.potega(a, (self.p-1) // 2) == 1


    def pierwiastek(self, a):
        """Pewne y z F_p takie, że y^2 = a (Tonelli-Shanks; Blake, Seroussi, Smart, Alg. II.8."""
        a = self.element(a)
        if a == 0:
            return 0
        if not self.czy_kwadrat(a):
            raise ValueError("a nie jest kwadratem")
        n = 2
        while self.czy_kwadrat(n):
            n+=1
        e = 0
        q = self.p - 1
        while q % 2 == 0:
            q = q //2
            e+=1
        y = self.potega(n, q)
        r = e
        x = self.potega(a, (q-1)//2)
        b = self.mnoz(a, self.potega(x,2))
        x = self.mnoz(a,x)
        while b != 1:                          
            m = 0                              
            c = b                              
            while c != 1:
                c = self.mnoz(c, c)            
                m += 1
            t = self.potega(y, 2 ** (r - m - 1))   #
            y = self.mnoz(t, t)
            r = m
            x = self.mnoz(x, t)                
            b = self.mnoz(b, y)                
        return x                               



class CialoR:
    """Ciało liczb rzeczywistych w arytmetyce zmiennoprzecinkowej; równość z tolerancją eps."""

    skonczone = False

    def __init__(self, eps=1e-9):
        self.eps = eps

    def __repr__(self):
        return "R"

    def element(self, x):
        return float(x)

    def dodaj(self, a, b):
        return a+b
    
    def odejmij(self, a, b):
        return a-b

    def mnoz(self, a, b):
         return a*b

    def przeciwny(self, a):
        return -a

    def odwrotnosc(self, a):
        if self.rowne(a,0):
            raise ZeroDivisionError()
        return 1/a

    def dziel(self, a, b):
        return self.mnoz(a, self.odwrotnosc(b))

    def rowne(self, a, b):
        return  abs(a-b) <= self.eps * max(1, abs(a), abs(b)) 
