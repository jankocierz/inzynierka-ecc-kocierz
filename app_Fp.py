import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
from cialo import CialoFp
from krzywa import Krzywa

E = Krzywa(1, 1, CialoFp(23), G=(0, 1), n=28)

fig, ax = plt.subplots()
plt.subplots_adjust(bottom=0.25)

def podpisz(P, tekst, kolor):
    ax.annotate(tekst, xy=P, xytext=(6,6), textcoords="offset points", color=kolor)

def opis_punktu(P):
    if P is None:
        return "O"
    return f"({P[0]}, {P[1]})"

def rysuj(E, k):
    p = E.K.p
    ax.clear()
    punkty = E.punkty()
    xs = [P[0] for P in punkty]
    ys = [P[1] for P in punkty]
    ax.scatter(xs, ys, color="blue", s=30, zorder=2)
    ax.set_xlim(-1, p)
    ax.set_ylim(-1, p)
    ax.set_xticks(range(p))
    ax.set_yticks(range(p))
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.4)
    ax.axhline(p / 2, linestyle=":", color="gray")
    ax.set_title(f"{E}, #E = {len(punkty) + 1}")

    wielokrotnosci = []
    Q = None
    for i in range(k):
        Q = E.dodaj(Q, E.G)
        wielokrotnosci.append(Q)

    for i, P in enumerate(wielokrotnosci):
        if P is not None:                                          
            podpisz(P, f"{i+1}G", "orange")                        

    if E.G is not None:
        ax.scatter(E.G[0], E.G[1], color="red", s=50, zorder=3)
        podpisz(E.G, "G", "red")

    if k >= 1 and Q is not None:
        ax.scatter(Q[0], Q[1], color="green", s=80, zorder=4)      

    ax.text(0.02, 0.02, f"{k}G = {opis_punktu(Q)}", transform=ax.transAxes,
            bbox=dict(facecolor="white", alpha=0.8))               

ax_k = plt.axes([0.15, 0.06, 0.7, 0.03])
s_k = Slider(ax_k, "k", 0, E.n, valinit=1, valstep=1)              

def update(val):
    rysuj(E, int(s_k.val))
    fig.canvas.draw_idle()

s_k.on_changed(update)                                             

rysuj(E, int(s_k.val))
plt.show()
