import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, RadioButtons, Button
from krzywe_demo import KRZYWE, opis_krzywej
from scenariusze import SCENARIUSZE
from rysowanie import rysuj_krok, rysuj_podsumowanie

stan = {"krzywa": list(KRZYWE)[0], "widok": "Protokół", "wynik": None, "scenariusz": list(SCENARIUSZE)[0]}

fig = plt.figure(figsize=(12, 8))
ax = fig.add_axes([0.05, 0.22, 0.6, 0.72])
r_scen = RadioButtons(fig.add_axes([0.70, 0.76, 0.25, 0.20]), list(SCENARIUSZE))
r_krzywa = RadioButtons(fig.add_axes([0.70, 0.54, 0.25, 0.18]), list(KRZYWE))
r_widok = RadioButtons(fig.add_axes([0.70, 0.38, 0.25, 0.12]), ["Protokół", "Krok po kroku"])
b_nowe = Button(fig.add_axes([0.70, 0.29, 0.25, 0.06]), "Nowe klucze")
s_krok = Slider(fig.add_axes([0.08, 0.06, 0.55, 0.03]), "krok", 0, 1, valinit=0, valstep=1)


def rysuj():
    """Rysuje bieżący widok bieżącego scenariusza."""
    ax.clear()
    w = stan["wynik"]
    if stan["widok"] == "Protokół":
        rysuj_podsumowanie(w["krzywa"], w["punkty"], w["podsumowanie"], ax)
    else:
        rysuj_krok(w["krzywa"], w["slad"][int(s_krok.val)], ax)
    fig.canvas.draw_idle()


def nowy_scenariusz():
    """Nowe losowe klucze na wybranej krzywej; suwak dopasowany do długości śladu."""
    panel.set_text(opis_krzywej(stan["krzywa"]))
    scenariusz = SCENARIUSZE[stan["scenariusz"]]
    stan["wynik"] = scenariusz(KRZYWE[stan["krzywa"]]["krzywa"])
    ostatni = len(stan["wynik"]["slad"]) - 1
    s_krok.valmax = ostatni                          # nowy zakres suwaka
    s_krok.ax.set_xlim(s_krok.valmin, ostatni)       # i jego rysunku
    s_krok.eventson = False                          # bez wywołania rysuj() dwa razy
    s_krok.set_val(0)
    s_krok.eventson = True
    rysuj()


def wybor_krzywej(nazwa):
    stan["krzywa"] = nazwa
    nowy_scenariusz()

def wybor_widoku(nazwa):
    stan["widok"] = nazwa
    rysuj()

def wybor_scenariusza(nazwa):
    stan["scenariusz"] = nazwa
    nowy_scenariusz()

ax_panel = fig.add_axes([0.70, 0.02, 0.27, 0.24])
ax_panel.axis("off")
panel = ax_panel.text(0.0, 1.0, "", va="top", fontsize=9, family="monospace",
                      bbox=dict(boxstyle="round,pad=0.5", facecolor="whitesmoke", edgecolor="lightgray"))

r_scen.on_clicked(wybor_scenariusza)
r_krzywa.on_clicked(wybor_krzywej)
r_widok.on_clicked(wybor_widoku)
b_nowe.on_clicked(lambda event: nowy_scenariusz())
s_krok.on_changed(lambda val: rysuj())

nowy_scenariusz()
plt.show()