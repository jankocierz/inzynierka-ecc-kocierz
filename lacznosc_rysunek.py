"""Rysunek do szkicu dowodu łączności dodawania punktów na krzywej eliptycznej nad R.

Rysuje krzywą E: y^2 = x^3 + ax + b, punkty P, Q, R oraz dwie rozkładalne
krzywe stopnia trzeciego:
    gamma  = l1  ∪ l2  ∪ l3    (l1 = PQ,  l2 = R(P+Q),  l3 = O(-(Q+R)))
    gamma' = l1' ∪ l2' ∪ l3'   (l1' = O(-(P+Q)),  l2' = QR,  l3' = P(Q+R))
Proste przez O to proste pionowe.
"""
import numpy as np
import matplotlib.pyplot as plt
from cialo import CialoR
from krzywa import Krzywa


# =====================================================================
# 1. PARAMETRY: krzywa i współrzędne x punktów P, Q, R (+ znak y)
# =====================================================================
a, b = -4.0, 4.0                       # krzywa y^2 = x^3 - 4x + 4
x_P, znak_P = 0.125, +1                # P: x = 0.125,  górna gałąź
x_Q, znak_Q = -2.375, +1               # Q: x = -2.375, górna gałąź
x_R, znak_R = 0.75, -1                 # R: x = 0.75,   dolna gałąź

PLIK = "lacznosc_konstrukcja"          # zapisze .png i .pdf
POKAZ_OSIE = False                     # True: siatka i osie (do testowania)


def punkt_z_x(x, a, b, znak):
    """Punkt (x, ±sqrt(x^3+ax+b)) albo None, gdy nad x nie ma punktu."""
    f = x**3 + a*x + b
    if f < 0:
        return None
    return (x, float(znak * np.sqrt(f)))


# =====================================================================
# 2. OBLICZENIA: wszystkie punkty z dowodu liczy klasa Krzywa
# =====================================================================
E = Krzywa(a, b, CialoR())             # ValueError, gdy krzywa osobliwa

P = punkt_z_x(x_P, a, b, znak_P)
Q = punkt_z_x(x_Q, a, b, znak_Q)
R = punkt_z_x(x_R, a, b, znak_R)

PQ = E.dodaj(P, Q)                     # P + Q
QR = E.dodaj(Q, R)                     # Q + R
minus_PQ = E.przeciwny(PQ)             # -(P + Q)
minus_QR = E.przeciwny(QR)             # -(Q + R)
lewa = E.dodaj(PQ, R)                  # (P + Q) + R
prawa = E.dodaj(P, QR)                 # P + (Q + R)
dziewiaty = E.przeciwny(lewa)          # -((P + Q) + R)  -- dziewiąty punkt

print("(P+Q)+R =", lewa)
print("P+(Q+R) =", prawa)
print("Równe?  ", E.rowne_punkty(lewa, prawa))

# Założenia dowodu: punkty istnieją, są afiniczne (≠ O) i parami różne.
nazwane = {
    r"$P$": P, r"$Q$": Q, r"$R$": R,
    r"$P+Q$": PQ, r"$-(P+Q)$": minus_PQ,
    r"$Q+R$": QR, r"$-(Q+R)$": minus_QR,
    r"$-((P+Q)+R)$": dziewiaty,
}
for nazwa, X in nazwane.items():
    if X is None:
        raise ValueError(f"Punkt {nazwa} nie istnieje albo jest równy O - zmień parametry")
lista = list(nazwane.items())
for i in range(len(lista)):
    for j in range(i + 1, len(lista)):
        if E.rowne_punkty(lista[i][1], lista[j][1]):
            raise ValueError(f"{lista[i][0]} = {lista[j][0]} - założenia dowodu niespełnione")


# =====================================================================
# 3. RYSOWANIE
# =====================================================================
# zakres okna dobierany do punktów, z marginesem
xs_pkt = [X[0] for X in nazwane.values()]
ys_pkt = [X[1] for X in nazwane.values()]
x_min, x_max = min(xs_pkt) - 0.8, max(xs_pkt) + 1.0
y_min, y_max = min(ys_pkt) - 0.8, max(ys_pkt) + 0.8

fig, ax = plt.subplots(figsize=(6, 8))


def rysuj_prosta(X, Y, kolor, styl, etykieta):
    """Prosta przez punkty X i Y. Y = None oznacza O, więc prosta jest pionowa."""
    if Y is None:
        m = None                                   # prosta przez O: pionowa
    else:
        m = E.nachylenie(X, Y)                     # None, gdy X, Y na jednym pionie
    if m is None:
        ax.axvline(X[0], color=kolor, linestyle=styl, linewidth=2, label=etykieta)
    else:
        xs = np.linspace(x_min, x_max, 2)          # prosta: wystarczą 2 punkty
        ys = m * (xs - X[0]) + X[1]
        ax.plot(xs, ys, color=kolor, linestyle=styl, linewidth=2, label=etykieta)


# --- krzywa E: poziomica F(x, y) = 0, jak w app_R.py ---
X_siatka, Y_siatka = np.meshgrid(np.linspace(x_min, x_max, 1200),
                                 np.linspace(y_min, y_max, 1200))
F = Y_siatka**2 - X_siatka**3 - a*X_siatka - b
ax.contour(X_siatka, Y_siatka, F, levels=[0], colors="red", linewidths=3, zorder=4)

# --- gamma (magenta, linia ciągła) ---
MAG, ZIEL = "magenta", "green"
rysuj_prosta(P, Q, MAG, "-", r"$\ell_1$: $P,\ Q$")
rysuj_prosta(R, PQ, MAG, "-", r"$\ell_2$: $R,\ P+Q$")
rysuj_prosta(minus_QR, None, MAG, "-", r"$\ell_3$: $\mathcal{O},\ -(Q+R)$")

# --- gamma' (zielony, linia przerywana - czytelne także w druku cz-b) ---
rysuj_prosta(minus_PQ, None, ZIEL, "--", r"$\ell_1'$: $\mathcal{O},\ -(P+Q)$")
rysuj_prosta(Q, R, ZIEL, "--", r"$\ell_2'$: $Q,\ R$")
rysuj_prosta(P, QR, ZIEL, "--", r"$\ell_3'$: $P,\ Q+R$")

# --- punkty i podpisy ---
# Warstwy (zorder): proste 2 < podpisy 3 < krzywa 4 < punkty 5,
# więc białe tło podpisu przykrywa proste, ale nigdy krzywej ani punktów.
# przesunięcia podpisów w punktach typograficznych (dx, dy); zmień, jeśli coś nachodzi
przesuniecia = {
    r"$P$": (-4, 10), r"$Q$": (-24, -6), r"$R$": (-6, -22),
    r"$P+Q$": (10, -4), r"$-(P+Q)$": (10, -4),
    r"$Q+R$": (6, -20), r"$-(Q+R)$": (10, -4),
    r"$-((P+Q)+R)$": (4, -30),
}
for nazwa, X in nazwane.items():
    ax.plot(X[0], X[1], "o", color="navy", markersize=10, zorder=5)
    ax.annotate(nazwa, xy=X, xytext=przesuniecia.get(nazwa, (8, 8)),
                textcoords="offset points", fontsize=14, zorder=3,
                bbox=dict(boxstyle="round,pad=0.1", facecolor="white", edgecolor="none"))

ax.set_xlim(x_min, x_max)
ax.set_ylim(y_min, y_max)
ax.set_aspect("equal")
# legenda pod rysunkiem: lewa kolumna to gamma, prawa to gamma'
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2, fontsize=11,
          frameon=False)
if POKAZ_OSIE:
    ax.grid(True)
else:
    ax.axis("off")

fig.savefig(PLIK + ".png", dpi=300, bbox_inches="tight")
fig.savefig(PLIK + ".pdf", bbox_inches="tight")   # wektorowo - lepsze do LaTeX-a
plt.show()
