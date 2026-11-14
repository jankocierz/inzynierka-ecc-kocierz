import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
from cialo import CialoR
from krzywa import Krzywa

def punkt_z_x(x,a,b,znak):
    f=x**3+a*x+b # prawa strona
    if f < 0: # dla takich nie istnieje rzeczywiste y
        return None 
    y = znak * np.sqrt(f) # obliczenie y wspolrzednej
    return (x,float(y))

def opis_punktu(P):
    if P is None:
        return "O"
    else:
        x, y = P
        return f"({x:.2f},{y:.2f})"

cialo_R = CialoR()

def utworz_krzywa(a, b):
    """Krzywa y^2 = x^3 + ax + b nad R albo None, gdy jest osobliwa."""
    try:
        return Krzywa(a, b, cialo_R)
    except ValueError:
        return None

x=np.linspace(-3, 3, 850)
y=np.linspace(-3,3, 850)
X,Y = np.meshgrid(x,y)
punkty=[]
fig, ax = plt.subplots()
plt.subplots_adjust(bottom=0.25)

def podpisz(P, tekst, kolor):
    ax.annotate(tekst, xy=P, xytext=(6, 6), textcoords="offset points", color=kolor)

def draw(a,b):
    ax.clear()
    E = utworz_krzywa(a,b)
    F = Y**2 - X**3 - a*X - b
    ax.contour(X, Y, F, levels=[0])
    ax.set_aspect("equal")
    ax.set_xlim(-3, 3)
    ax.set_ylim(-3, 3)
    ax.grid(True)
    if E is None:
        ax.set_title(f"a = {a:.2f}, b = {b:.2f}, $4a^3 + 27b^2$ = 0")
        ax.text(0.5,0.97,"Krzywa osobliwa, wyróżnik zerowy!", color="red", transform=ax.transAxes,ha="center", va="top" )
        return
    delta = E.wyroznik()
    ax.set_title(f"a = {a:.2f}, b = {b:.2f}, $4a^3 + 27b^2$ = {delta:.2f}")
    for P in punkty:
        ax.plot(P[0], P[1], "o", color="red")
    opis = ""                                    # budowanie tekstu
    if len(punkty) >= 1:
        opis += "P = " + opis_punktu(punkty[0])

    if len(punkty) == 1:
        podpisz(punkty[0], "P", "red")

    if len(punkty) == 2:
        P, Q = punkty
        S = E.dodaj(P, Q)
        opis += "\nQ = " + opis_punktu(Q)
        opis += "\nP + Q = " + opis_punktu(S)

        if E.rowne_punkty(P, Q):
            podpisz(P,"P=Q","red")
        else:
            podpisz(P,"P","red")
            podpisz(Q,"Q","red")

        m=E.nachylenie(P,Q)
        if m is None:
            ax.axvline(P[0], linestyle="--", color="gray")
        else: 
            xs = np.linspace(-3, 3, 200)
            ys = m*(xs-P[0]) + P[1]
            ax.plot(xs, ys, "--", color="gray")

        if S is not None:
            if abs(S[0]) > 3 or abs(S[1]) > 3:
                opis += "  (poza oknem)"
            else:
                R = (S[0],-S[1])
                ax.plot(R[0], R[1], "o", color="orange")
                ax.plot([R[0],S[0]],[R[1],S[1]], ":", color="green")
                ax.plot(S[0], S[1], "o", color="green")
                podpisz(R, "R", "orange")
                podpisz(S,"P+Q","green")

    if opis:                                     # pusty napis traktowany jest jak False
        ax.text(0.02, 0.02, opis, transform=ax.transAxes,
                va="bottom", fontsize=9,
                bbox=dict(facecolor="white", alpha=0.8))
  



# pozycje
ax_a = plt.axes([0.15, 0.12, 0.7, 0.03])
ax_b = plt.axes([0.15, 0.06, 0.7, 0.03])
s_a = Slider(ax_a, "a", -3, 3, valinit=-1, valstep=0.1)
s_b = Slider(ax_b, "b", -3, 3, valinit=-1, valstep=0.1 )

def update(val):
    punkty.clear()
    draw(s_a.val, s_b.val)
    fig.canvas.draw_idle()

s_a.on_changed(update)
s_b.on_changed(update)

draw(s_a.val, s_b.val)


def klik(event):
    if event.inaxes != ax:
        return
    a = s_a.val
    b = s_b.val
    E = utworz_krzywa(a,b)
    if E is None:
        return
    znak = 1 if event.ydata >= 0 else -1
    P = punkt_z_x(event.xdata, a, b, znak)
    if P is None:
        return
    if len(punkty)==2:
        punkty.clear()
    punkty.append(P)
    draw(a,b)
    fig.canvas.draw_idle()
    print("Wybrane punkty: ", punkty)
fig.canvas.mpl_connect("button_press_event",klik)
    
plt.show()