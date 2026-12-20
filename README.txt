Implementacja od podstaw: arytmetyka modularna i ciała, krzywe eliptyczne,
protokoły Diffiego-Hellmana, ElGamala, Masseya-Omury oraz podpisy DSA/ECDSA
(klasycznie i na krzywych), wybrane ataki na małych parametrach
i dwie aplikacje graficzne.

Algorytmy są napisane od zera według literatury (głównie HAC: Menezes,
van Oorschot, Vanstone, "Handbook of Applied Cryptography"); numery
algorytmów są podane w docstringach. Wbudowane funkcje Pythona (pow, gcd)
służą tylko do sprawdzania wyników w testach.

Wymagania: Python 3.8+, numpy i matplotlib (tylko aplikacje graficzne).

Pliki
-----
arytmetyka_modulo.py  - teoria liczb: szybkie potęgowanie modulo,
                        rozszerzony algorytm Euklidesa, odwrotność modulo,
                        test pierwszości i rozkład na czynniki (dzielenie
                        próbne), chińskie twierdzenie o resztach (alg. Gaussa).
cialo.py              - klasy ciał: CialoFp (F_p, w tym kryterium Eulera
                        i pierwiastek Tonelli-Shanks) oraz CialoR (liczby
                        rzeczywiste z tolerancją porównań).
krzywa.py             - klasa Krzywa (jedna dla R i F_p): dodawanie punktów,
                        mnożenie skalarne, rząd punktu, walidacja klucza
                        publicznego, ECDH, EC-ElGamal, Massey-Omura,
                        kodowanie liczby na punkt metodą Koblitza, ECDSA
                        (wymaga pierwszego rzędu n).
dh.py                 - klasa GrupaFp: podgrupa rzędu q (pierwszego) w F_p*,
                        klasyczny Diffie-Hellman, ElGamal, Massey-Omura, DSA.
skrot.py              - skrót wiadomości (SHA-256 z biblioteki hashlib) jako
                        liczba mod q, do podpisów.
ataki.py              - ataki na małych parametrach: odzyskanie klucza z dwóch
                        podpisów (EC)DSA z tym samym k, logarytm dyskretny
                        przez przeszukanie i algorytmem Pohliga-Hellmana
                        (krzywa i F_p*), demonstracja ataku przez małą podgrupę
                        (implementacja bez walidacji klucza a z walidacją).
pokaz.py              - skrypt demonstracyjny: uruchamia protokoły i ataki
                        na małych przykładach i wypisuje kolejne kroki.
app_R.py              - aplikacja graficzna: krzywa nad R; parametry a, b
                        z suwaków lub pól tekstowych, panel z równaniem,
                        4a^3 + 27b^2, j-niezmiennikiem i liczbą składowych;
                        kliknięcie dwóch punktów pokazuje geometrię P + Q.

Wizualizacja krok po kroku i porównanie z F_p*
----------------------------------------------
krzywe_demo.py        - trzy krzywe demonstracyjne nad tym samym ciałem F_41:
                        A (rząd 47, pierwszy), B (#E = 42, małe podgrupy,
                        kofaktor 6), C (rząd 32 = 2^5, łatwy Pohlig-Hellman);
                        tekst panelu z 4a^3 + 27b^2 i j-niezmiennikiem.
grupy_demo.py         - odpowiedniki krzywych w F_p* o tym samym rzędzie:
                        A* (podgrupa rzędu 47 w F_283*), B* (F_43*,
                        p - 1 = 42), C* (podgrupa rzędu 32 w F_97*, tylko do
                        Pohliga-Hellmana).
slad.py               - nagrywanie obliczeń: podklasy KrzywaZeSladem
                        i GrupaFpZeSladem zapisują każde dodawanie punktów
                        oraz notatki (etap protokołu, wylosowane klucze,
                        wynik walidacji); protokoły działają na nich bez zmian.
scenariusze.py        - scenariusze na krzywej: ECDH, ElGamal, Massey-Omura,
                        ECDSA oraz ataki (przeszukanie, mała podgrupa,
                        Pohlig-Hellman); każdy zwraca ślad, nazwane punkty
                        i podsumowanie, z losowymi kluczami.
scenariusze_fp.py     - te same scenariusze w F_p* (DH, ElGamal, Massey-Omura,
                        DSA i ataki), z etapami podsłuchu pokazującymi
                        przecieki informacji przy złożonym rzędzie grupy.
rysowanie.py          - funkcje rysujące (zwracają fig, ax): punkty krzywej
                        nad F_p, pojedynczy krok śladu (P, Q, P + Q i rachunek
                        lambda), podsumowanie protokołu z nazwanymi punktami,
                        wielokrotności kG.
app_kroki.py          - przeglądarka: wybór scenariusza, krzywej i widoku
                        ("Protokół" - wynik na tle krzywej, "Krok po kroku" -
                        suwak po kolejnych dodawaniach), przycisk "Nowe klucze".
porownanie.py         - ten sam protokół lub atak na krzywej i w jej
                        odpowiedniku w F_p*, wypisany w dwóch kolumnach
                        etap po etapie.

Uruchamianie
------------
python app_R.py           aplikacja nad R
python app_kroki.py       przeglądarka protokołów i ataków nad F_p
python porownanie.py      porównanie krzywa / F_p* w terminalu
python pokaz.py           demonstracja tekstowa

