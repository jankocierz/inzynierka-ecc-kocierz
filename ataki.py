from arytmetyka_modulo import odwrotnosc_mod, rozklad, crt, czy_pierwsza
import krzywa 
import cialo

def atak_powtorzone_k(n, e1, podpis1, e2, podpis2):
    """Odzyskuje (k, d) z dwóch podpisów DSA/ECDSA złożonych tym samym k.
    n: rząd grupy (q w DSA, n w ECDSA). Wzory: Stinson-Paterson, ćwiczenia do rozdz. 8."""
    r1, s1 = podpis1
    r2, s2 = podpis2
    if r1 != r2: 
        raise ValueError ("podpisy nie mają wspólnego k")
    if s1 % n == s2 % n:
        raise ValueError ("nie da się odwrócić s1 - s2")
    k = ((e1 - e2) * odwrotnosc_mod((s1 - s2) % n, n)) % n
    d = ((s1*k - e1) * odwrotnosc_mod(r1, n)) % n
    return k, d

def log_brute_krzywa(E, P, Q, r):
    """x z 0..r-1 takie, że x*P = Q, przez przeszukanie wyczerpujące (HAC §3.6.1).
    P ma rząd r; ValueError, gdy Q nie leży w podgrupie <P>."""
    R = None
    for x in range(r):
        if R == Q:
            return x
        R = E.dodaj(R,P)
    raise ValueError("Q nie należy do podgrupy generowanej przez P")

def ph_krzywa(E, G, Q, n):
    """Logarytm dyskretny d (Q = dG, G rzędu n) algorytmem Pohliga-Hellmana (HAC, Alg. 3.63),
    w zapisie addytywnym; logarytmy w podgrupach rzędu q przez przeszukanie wyczerpujące."""
    reszty = []
    moduly = []
    for q, e in rozklad(n).items():           
        alfa_kreska = E.mnozenie_skalarne((n/q), G)
        gamma = None
        l_poprz = 0
        x_i = 0
        for j in range(e):
            if j > 0:
                gamma = E.dodaj(gamma, E.mnozenie_skalarne(l_poprz * q**(j-1), G))
            beta_kreska = E.mnozenie_skalarne(n // q**(j+1), E.dodaj(Q, E.przeciwny(gamma)))
            l = log_brute_krzywa(E, alfa_kreska, beta_kreska, q)
            x_i = x_i + l * q**j
            l_poprz = l
        reszty.append(x_i)
        moduly.append(q**e)
    d = crt(reszty, moduly)
    return d

def log_brute_grupa(K, h, y, r):
    """x z 0..r-1 takie, że h^x = y w F_p*, przez przeszukanie wyczerpujące (HAC §3.6.1).
    h ma rząd r; ValueError, gdy y nie leży w podgrupie <h>."""
    # ta sama budowa co log_brute_krzywa, z tabelki wyżej
    z = 1
    for x in range(r):
        if z == y:
            return x
        z = K.mnoz(z,h)
    raise ValueError("y nie należy do podgrupy generowanej przez h")


def ph_grupa(K, g, y, n):
    """Logarytm dyskretny d (y = g^d, g rzędu n w F_p*) algorytmem Pohliga–Hellmana (HAC, Alg. 3.63);
      logarytmy w podgrupach rzędu q przez przeszukanie wyczerpujące.”"""
    reszty = []
    moduly = []
    for q, e in rozklad(n).items():           
        alfa_kreska = K.potega(g, n // q)
        gamma = 1
        l_poprz = 0
        x_i = 0
        for j in range(e):
            if j > 0:
                gamma = K.mnoz(gamma, K.potega(g, l_poprz * q**(j-1)))
            beta_kreska = 	K.potega(K.dziel(y, gamma), n // q**(j+1))
            l = log_brute_grupa(K, alfa_kreska, beta_kreska, q)
            x_i = x_i + l * q**j
            l_poprz = l
        reszty.append(x_i)
        moduly.append(q**e)
    d = crt(reszty, moduly)
    return d

def element_rzedu(K, r):
    """Element rzędu r w F_p* (r pierwsze, r | p-1): h = x^((p-1)/r) dla pierwszego x z h != 1."""
    if not czy_pierwsza(r):
        raise ValueError("r musi być liczbą pierwszą")    
    p = K.p
    h = 1
    if (p-1) % r != 0: 
        raise ValueError ("takiej podgrupy nie ma")
    for x in range(2, p):
        h = K.potega(x, (p - 1) // r)
        if h != 1:
            return h


def sekret_bez_walidacji(Gr, a, B):
    """DH bez walidacji klucza publicznego: B^a mod p. Tylko do demonstracji, czemu walidacja jest konieczna."""
    return Gr.K.potega(B, a)


def punkt_rzedu(E, N, r):
    """Punkt rzędu r (r pierwsze, r | N) na krzywej o N punktach: T = (N/r)*P dla pierwszego P z T != O."""
    if not czy_pierwsza(r):
        raise ValueError("r musi być liczbą pierwszą")
    if N % r != 0:
        raise ValueError("r nie dzieli liczby punktów N, więc takiej podgrupy nie ma")
    for P in E.punkty():
        T = E.mnozenie_skalarne((N//r), P)
        if T is not None:
            return T
    raise ValueError("nie znaleziono punktu rzędu r")


def sekret_bez_walidacji_krzywa(E, d, T):
    """ECDH bez walidacji klucza publicznego: punkt d*T. Tylko do demonstracji."""
    return E.mnozenie_skalarne(d, T)