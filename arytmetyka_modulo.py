from math import isqrt, prod
import secrets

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


def odwrotnosc_mod(a, m):
    """a^{-1} mod p z rozszerzonego algorytmu Euklidesa."""
    d, x, y = euklides_rozszerzony(m, a % m)
    if d != 1:
        raise ValueError("a nie ma odwrotności modulo p")
    return y % m


def czy_pierwsza(n):
    """True, jeśli n jest liczbą pierwszą. Dzielenie próbne przez 2 i nieparzyste d <= sqrt(n)
    (Stinson, Paterson, §6.6). Tylko dla małych n."""
    if n<2:
        return False
    if n==2:
        return True
    if n % 2 == 0:
        return False
    for d in range(3, isqrt(n)+1, 2):
        if n % d == 0:
            return False
    return True 


def crt(reszty, moduly):
    """Jedyne x z 0..N-1, N = iloczyn modułów, takie że x = reszty[i] mod moduly[i]
    dla każdego i. Moduły muszą być parami względnie pierwsze (HAC, Alg. 2.121, Gauss)."""
    if len(reszty) != len(moduly):
        raise ValueError("Długości list reszt i modułów się różnią")
    for i in range(len(moduly)):
        for j in range(i + 1, len(moduly)):
            a, b = max(moduly[i], moduly[j]), min(moduly[i], moduly[j])
            if euklides_rozszerzony(a, b)[0] != 1:
                raise ValueError(f"Moduły {moduly[i]} i {moduly[j]} nie są względnie pierwsze")    
    N = prod(moduly)
    x = 0
    for a_i, n_i in zip(reszty, moduly):
        N_i = N // n_i
        M_i = odwrotnosc_mod(N_i, n_i)
        x = (x + a_i * N_i * M_i) % N
    return x

def rozklad(n):
    """Rozkład n >= 2 na czynniki pierwsze jako słownik {p: wykładnik}.
    Dzielenie próbne (Stinson, Paterson, §6.6); tylko dla małych n."""
    czynniki = {}
    d = 2
    while d * d <=n:
        while n % d == 0:
            n = n // d
            czynniki[d] = czynniki.get(d, 0) + 1
        d = d + 1 
    if n > 1:
        czynniki[n]=1
    return czynniki



