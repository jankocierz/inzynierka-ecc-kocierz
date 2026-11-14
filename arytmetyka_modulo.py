def rzad_mod(g,p):
    if g % p == 0:
        raise ValueError("g nie może być podzielne przez p")
    k=1
    x= g % p
    while x != 1:
        x = (x*g) % p
        k += 1
    return k

def potega_mod(g, e, p):
    """g^e mod p, algorytm binarny od prawej do lewej (HAC, Alg. 14.76)."""
    A=1
    S = g % p
    while e!= 0:
        if e % 2 == 1:
            A=(A*S) % p
        e = e // 2
        if e!= 0:
            S = S*S % p
    return A

def euklides_rozszerzony(a, b):
    """Zwraca (d, x, y): d = NWD(a, b) oraz a*x + b*y = d. Wymaga a >= b >= 0 (HAC, Alg. 2.107)."""
    if b == 0:
        return a, 1, 0
    x2, x1, y2, y1 = 1, 0, 0, 1
    while b > 0:
        q = a // b
        r = a - q*b
        x = x2 - q*x1
        y = y2 - q*y1
        a, b = b, r
        x2, x1 = x1, x
        y2, y1 = y1, y
    return a, x2, y2


def odwrotnosc_mod(a, p):
    """a^{-1} mod p z rozszerzonego algorytmu Euklidesa."""
    d, x, y = euklides_rozszerzony(p, a % p)
    if d != 1:
        raise ValueError("a nie ma odwrotności modulo p")
    return y % p