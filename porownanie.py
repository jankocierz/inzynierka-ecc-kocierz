import textwrap
from itertools import zip_longest
from krzywe_demo import KRZYWE
from grupy_demo import GRUPY
from scenariusze import (scenariusz_ecdh, scenariusz_elgamal, scenariusz_mo, scenariusz_ecdsa,
                         scenariusz_przeszukanie, scenariusz_mala_podgrupa, scenariusz_ph)
from scenariusze_fp import (scenariusz_dh, scenariusz_elgamal_fp, scenariusz_mo_fp, scenariusz_dsa_fp,
                            scenariusz_przeszukanie_fp, scenariusz_mala_podgrupa_fp,
                            scenariusz_ph_fp, scenariusz_ph_fp_grupa)

PARY = {
    "DH / ECDH":      (scenariusz_ecdh,          scenariusz_dh),
    "ElGamal":        (scenariusz_elgamal,       scenariusz_elgamal_fp),
    "Massey-Omura":   (scenariusz_mo,            scenariusz_mo_fp),
    "DSA / ECDSA":    (scenariusz_ecdsa,         scenariusz_dsa_fp),
    "Przeszukanie":   (scenariusz_przeszukanie,  scenariusz_przeszukanie_fp),
    "Mała podgrupa":  (scenariusz_mala_podgrupa, scenariusz_mala_podgrupa_fp),
    "Pohlig-Hellman": (scenariusz_ph,            scenariusz_ph_fp_grupa),
}


# ---------- 1. uruchomienie pary ----------

def odpowiednik(nazwa_krzywej):
    """Nazwa i dane grupy z GRUPY, której pole "odpowiednik" wskazuje na daną krzywą."""
    for nazwa_g, dane in GRUPY.items():
        if dane["odpowiednik"] == nazwa_krzywej:
            return nazwa_g, dane
    raise ValueError(f"brak odpowiednika dla krzywej {nazwa_krzywej}")


def porownaj(nazwa_pary, nazwa_krzywej):
    """Uruchamia parę scenariuszy na krzywej i jej odpowiedniku w F_p*. Zwraca (wynik_krzywa, wynik_grupa, nazwa_grupy);
    wynik_grupa = None, gdy odpowiednik nie jest obiektem GrupaFp (C*), a scenariusz go wymaga."""
    scen_E, scen_G = PARY[nazwa_pary]
    wE = scen_E(KRZYWE[nazwa_krzywej]["krzywa"])
    nazwa_g, dane = odpowiednik(nazwa_krzywej)
    if dane["grupa"] is not None:
        wG = scen_G(dane["grupa"])
    elif nazwa_pary == "Pohlig-Hellman":
        wG = scenariusz_ph_fp(dane["K"], dane["g"], dane["n"])
    else:
        wG = None
    return wE, wG, nazwa_g


# ---------- 2. ślad zgrupowany po etapach ----------

def streszczenie(wynik):
    """Ślad zgrupowany po etapach: lista [etap, linie]; dodawania punktów zliczone w jedną linię."""
    etapy = []
    for krok in wynik["slad"]:
        if not etapy or etapy[-1][0] != krok["etap"]:
            etapy.append([krok["etap"], [], 0])      # [etap, notatki, liczba dodawań]
        if krok["rodzaj"] == "dodawanie":
            etapy[-1][2] += 1
        else:
            etapy[-1][1].append(krok["tekst"])
    wynik_etapy = []
    for etap, notatki, dodawania in etapy:
        linie = ([f"(dodawań punktów: {dodawania})"] if dodawania else []) + notatki
        wynik_etapy.append([etap, linie])
    return wynik_etapy


# ---------- 3. wypisanie w dwóch kolumnach ----------

def wypisz_obok(wE, wG, naglowek_E, naglowek_G, szer=60):
    """Dwie kolumny: etapy scenariusza na krzywej i w F_p*, w kolejności występowania."""
    lewe = streszczenie(wE)
    prawe = streszczenie(wG) if wG else [["brak odpowiednika", ["ten scenariusz wymaga GrupaFp (q pierwsze)"]]]

    def blok(etap):                      # etap -> lista linii o szerokości najwyżej szer
        if etap is None:
            return []
        linie = textwrap.wrap(f"[{etap[0]}]", szer)
        for tekst in etap[1]:
            linie += textwrap.wrap(tekst, szer, initial_indent="  ", subsequent_indent="    ")
        return linie

    print(f"{naglowek_E:<{szer}} | {naglowek_G}")
    print("=" * szer + "=+=" + "=" * szer)
    for L, P in zip_longest(lewe, prawe):
        for a, b in zip_longest(blok(L), blok(P), fillvalue=""):
            print(f"{a:<{szer}} | {b}")
        print("-" * szer + "-+-" + "-" * szer)
    pE = textwrap.wrap(wE["podsumowanie"], szer)
    pG = textwrap.wrap(wG["podsumowanie"], szer) if wG else []
    for a, b in zip_longest(pE, pG, fillvalue=""):
        print(f"{a:<{szer}} | {b}")


if __name__ == "__main__":
    for nazwa_pary in PARY:
        for nazwa_k in KRZYWE:
            wE, wG, nazwa_g = porownaj(nazwa_pary, nazwa_k)
            print(f"\n\n##### {nazwa_pary}: {nazwa_k}  vs  {nazwa_g} #####\n")
            wypisz_obok(wE, wG, f"krzywa {nazwa_k}", f"grupa {nazwa_g}")