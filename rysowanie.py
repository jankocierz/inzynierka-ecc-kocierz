import matplotlib.pyplot as plt
from slad import opis_punktu
#Pomocniczo (porządki później)

def podpisz(ax, P, tekst, kolor):
    ax.annotate(tekst, xy=P, xytext=(6,6), textcoords="offset points", color=kolor)

def zaznacz(ax, P, tekst, kolor, rozmiar=70, warstwa=3):
    """Punkt P w danym kolorze z podpisem; warstwa (zorder) decyduje, co jest rysowane na wierzchu."""
    ax.scatter(P[0], P[1], color=kolor, s=rozmiar, zorder=warstwa)
    podpisz(ax, P, tekst, kolor)

def opis_pod(ax, tekst):
    """Ramka z tekstem pod wykresem."""
    ax.text(0.0, -0.08, tekst, transform=ax.transAxes, va="top", fontsize=9,
            bbox=dict(facecolor="white", alpha=0.85))


def rysuj_krzywa(E, ax=None):
    """Punkty krzywej E nad F_p na siatce. Rysuje na ax albo na nowym rysunku; zwraca (fig, ax)."""
    p = E.K.p
    if ax is None:
        fig, ax = plt.subplots(figsize=(7, 7))
    else:
        fig = ax.figure
    punkty = E.punkty()
    ax.scatter([P[0] for P in punkty], [P[1] for P in punkty], color="blue", s=30, zorder=2)
    krok = 1 if p <= 25 else 5
    ax.set_xticks(range(0, p, krok))
    ax.set_yticks(range(0, p, krok))
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.4)
    ax.axhline(p / 2, linestyle=":", color="gray")
    ax.set_title(f"{E}, #E = {len(punkty) + 1}")
    return fig, ax    

def rysuj_wielokrotnosci(E, k, ax=None):
    """Krzywa z wielokrotnościami G, 2G, ..., kG (podpisy) i wyróżnionym kG. Zwraca (fig, ax)."""
    fig, ax = rysuj_krzywa(E, ax)

    Q = None
    for i in range(1, k + 1):
        Q = E.dodaj(Q, E.G)
        if Q is not None:
            podpisz(ax, Q, f"{i}G", "orange")

    zaznacz(ax, E.G, "G", "red", rozmiar=50)
    if Q is not None:
        zaznacz(ax, Q, "", "green", rozmiar=80, warstwa=4)
    opis_pod(ax, f"{k}G = {opis_punktu(Q)}")
    return fig, ax


def rysuj_krok(E, krok, ax=None, pokaz_prosta=False):
    """Jeden krok śladu na tle krzywej: P, Q i P+Q, przy pokaz_prosta=True także prosta mod p i R = -(P+Q).
    Notatki pokazuje jako tekst. Rysuje na ax albo na nowym rysunku; zwraca (fig, ax)."""
    fig, ax = rysuj_krzywa(E, ax)
    p = E.K.p

    if krok["rodzaj"] == "notatka":
        opis_pod(ax, f"{krok['etap']}\n{krok['tekst']}")
        return fig, ax

    P, Q, lam, W = krok["P"], krok["Q"], krok["lambda"], krok["wynik"]

    # 1. prosta mod p (opcjonalnie)
    if pokaz_prosta:
        if lam is None:
            ax.axvline(P[0], linestyle="--", color="gray")
        else:
            c = (P[1] - lam * P[0]) % p
            ax.scatter(range(p), [(lam * x + c) % p for x in range(p)], s=12, color="gray", zorder=1)

    # 2. P i Q
    if P == Q:
        zaznacz(ax, P, "P = Q", "red")
    else:
        zaznacz(ax, P, "P", "red")
        zaznacz(ax, Q, "Q", "orange")

    # 3. wynik P + Q i (opcjonalnie) R
    if W is not None:
        zaznacz(ax, W, "P+Q", "green", rozmiar=110, warstwa=4)
        if pokaz_prosta:
            R = (W[0], (-W[1]) % p)
            zaznacz(ax, R, "R", "purple")
            ax.plot([R[0], W[0]], [R[1], W[1]], ":", color="green")

    # 4. opis pod wykresem
    opis = f"{krok['etap']}\n{opis_punktu(P)} + {opis_punktu(Q)} = {opis_punktu(W)}"
    if lam is None:
        opis += "\nprosta pionowa: P + Q = O"
    elif P == Q:
        opis += f"\nstyczna: λ = (3x₁² + a)/(2y₁) = {lam}"
    else:
        opis += f"\nsieczna: λ = (y₂ − y₁)/(x₂ − x₁) = {lam}"
    opis_pod(ax, opis)
    return fig, ax

def rysuj_podsumowanie(E, punkty, podsumowanie, ax=None):
    """Krzywa z nazwanymi punktami scenariusza (np. G, Q_A, Q_B, S) i podsumowaniem pod wykresem.
    Punkty pokrywające się podpisuje wspólnie (np. 'G = S'); O pomija. Zwraca (fig, ax)."""
    fig, ax = rysuj_krzywa(E, ax)

    grupy = {}                                     # {(18, 5): ["G", "S"], ...}
    for nazwa, P in punkty.items():
        if P is not None:
            grupy[P] = grupy.get(P, []) + [nazwa]

    kolory = ["red", "orange", "purple", "green", "brown", "magenta"]
    for i, (P, nazwy) in enumerate(grupy.items()):
        zaznacz(ax, P, " = ".join(nazwy), kolory[i % len(kolory)], rozmiar=90)

    opis_pod(ax, podsumowanie)
    return fig, ax