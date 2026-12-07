import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, TextBox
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

def opis_krzywej(a, b, E):
    """Tekst do panelu: równanie, 4a^3 + 27b^2, j-niezmiennik, liczba składowych."""
    linie = []                                         
    linie.append(f"y² = x³ {a:+g}x {b:+g}")             

    if E is None:                                     
        linie.append("4a³ + 27b² = 0")
        linie.append("krzywa osobliwa")
        linie.append("j: nieokreślone")
    else:                                              
        delta = E.wyroznik()
        linie.append(f"4a³ + 27b² = {delta:.3g}")
        linie.append(f"j = {E.j_niezmiennik():.2f}")
        if delta < 0:
            linie.append("składowe: 2")
        else:
            linie.append("składowe: 1")    
        

    return "\n".join(linie)                            # sklej linijki, rozdzielając je znakiem nowej linii   

zakres = 5
x=np.linspace(-zakres, zakres, 850)
y=np.linspace(-zakres, zakres, 850)
X,Y = np.meshgrid(x,y)
punkty=[]
fig = plt.figure(figsize=(11,7))
ax = fig.add_axes([0.05, 0.22, 0.58, 0.72])
ax_panel = fig.add_axes([0.68, 0.45, 0.29, 0.42])
ax_panel.axis("off")
ax_panel.set_title("Krzywa", loc="left", fontsize=12, fontweight="bold")
panel = ax_panel.text(0.0, 1.0, "", va="top", fontsize=11, family="monospace",
                      bbox=dict(boxstyle="round,pad=0.6", facecolor="whitesmoke", edgecolor="lightgray"))

def podpisz(P, tekst, kolor):
    ax.annotate(tekst, xy=P, xytext=(6, 6), textcoords="offset points", color=kolor)

def draw(a,b):
    ax.clear()
    E = utworz_krzywa(a,b)
    panel.set_text(opis_krzywej(a,b,E))
    F = Y**2 - X**3 - a*X - b
    ax.contour(X, Y, F, levels=[0])
    ax.set_aspect("equal")
    ax.set_xlim(-zakres, zakres)
    ax.set_ylim(-zakres, zakres)
    ax.grid(True)
    if E is None:
        ax.set_title("Dodawanie punktów na krzywej nad R")
        ax.text(0.5,0.97,"Krzywa osobliwa, wyróżnik zerowy!", color="red", transform=ax.transAxes,ha="center", va="top" )
        return
    ax.set_title("Dodawanie punktów na krzywej nad R")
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
            xs = np.linspace(-zakres, zakres, 200)
            ys = m*(xs-P[0]) + P[1]
            ax.plot(xs, ys, "--", color="gray")

        if S is not None:
            if abs(S[0]) > zakres or abs(S[1]) > zakres:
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
stan = {"a": -1.0, "b": 1.0}                         # aktualne parametry krzywej

# suwaki (krótsze, żeby zmieściły się pola) i pola tekstowe
ax_a = fig.add_axes([0.08, 0.10, 0.50, 0.03])
ax_b = fig.add_axes([0.08, 0.05, 0.50, 0.03])
s_a = Slider(ax_a, "a", -zakres, zakres, valinit=stan["a"], valstep=0.1)
s_b = Slider(ax_b, "b", -zakres, zakres, valinit=stan["b"], valstep=0.1)
fig.text(0.68, 0.40, "Wpisz parametry (Enter zatwierdza):", fontsize=10)
t_a = TextBox(fig.add_axes([0.72, 0.32, 0.15, 0.05]), "a = ", initial=f"{stan['a']:g}")
t_b = TextBox(fig.add_axes([0.72, 0.25, 0.15, 0.05]), "b = ", initial=f"{stan['b']:g}")

def bez_zdarzen(widzet, wartosc):
    """Ustawia wartość widżetu bez wywoływania jego funkcji obsługi (żeby nie było pętli)."""
    widzet.eventson = False
    widzet.set_val(wartosc)
    widzet.eventson = True

def ustaw(a, b):
    """Nowe parametry: zapamiętaj, uzgodnij suwaki i pola, wyczyść punkty, przerysuj."""
    stan["a"], stan["b"] = a, b
    bez_zdarzen(s_a, min(max(a, -zakres), zakres))             # suwak ma zakres -3..3, pole nie
    bez_zdarzen(s_b, min(max(b, -zakres), zakres))
    bez_zdarzen(t_a, f"{a:g}")
    bez_zdarzen(t_b, f"{b:g}")
    punkty.clear()
    draw(a, b)
    fig.canvas.draw_idle()

def z_suwaka(val):
    ustaw(round(s_a.val, 10), round(s_b.val, 10))   # round: 0.1 + 0.2 nie daje 0.30000000000000004

def z_pola(tekst):
    try:
        a = float(t_a.text.replace(",", "."))       # przecinek też zadziała
        b = float(t_b.text.replace(",", "."))
    except ValueError:
        return                                       # wpisano coś, co nie jest liczbą: ignoruj
    ustaw(a, b)

s_a.on_changed(z_suwaka)
s_b.on_changed(z_suwaka)
t_a.on_submit(z_pola)                                # on_submit: po naciśnięciu Enter
t_b.on_submit(z_pola)

draw(stan["a"], stan["b"])


def klik(event):
    if event.inaxes != ax:
        return
    a = stan["a"]
    b = stan["b"]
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

