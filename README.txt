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
                        kodowanie liczby na punkt metodą Koblitza, ECDSA.
dh.py                 - klasa GrupaDH: podgrupa rzędu q (pierwszego) w F_p*,
                        klasyczny Diffie-Hellman, ElGamal, Massey-Omura, DSA.
skrot.py              - skrót wiadomości (SHA-256 z biblioteki hashlib) jako
                        liczba mod q, do podpisów.
ataki.py              - ataki na małych parametrach: odzyskanie klucza z dwóch
                        podpisów (EC)DSA z tym samym k, logarytm dyskretny
                        przez przeszukanie i algorytmem Pohliga-Hellmana
                        (krzywa i F_p*), demonstracja ataku przez małą podgrupę
                        (implementacja bez walidacji klucza a z walidacją).
test_wszystko.py      - testy wszystkich modułów (15 sekcji), m.in. na
                        przykładach liczbowych z literatury (Paar-Pelzl,
                        Stinson-Paterson).
pokaz.py              - skrypt demonstracyjny: uruchamia protokoły i ataki
                        na małych przykładach i wypisuje kolejne kroki.
app_R.py              - aplikacja graficzna: krzywa nad R; parametry a, b
                        z suwaków lub pól tekstowych, panel z równaniem,
                        4a^3 + 27b^2, j-niezmiennikiem i liczbą składowych;
                        kliknięcie dwóch punktów pokazuje geometrię P + Q.
app_Fp.py             - aplikacja graficzna: punkty krzywej nad F_23
                        i kolejne wielokrotności kG (suwak k). Wersja robocza:
                        planowany jest wybór krzywej i ciała oraz uniwersalna
                        wizualizacja kroków protokołów nad F_p.
lacznosc_rysunek.py   - rysunek do szkicu dowodu łączności dodawania punktów
                        (do pracy, zapis do .png i .pdf).
 
Krzywe i grupy używane w przykładach
------------------------------------
E17:   y^2 = x^3 + 2x + 2 nad F_17, G = (5, 1), #E = 19 (pierwsze) - "dobra"
E23:   y^2 = x^3 + x + 1 nad F_23, G = (0, 1), #E = 28 = 4*7 - "słaba"
E11:   y^2 = x^3 + x + 6 nad F_11, G = (2, 7), n = 13 (Stinson-Paterson, przykł. 8.5)
E373:  y^2 = x^3 + 2x + 3 nad F_373, #E = 390 = 2*3*5*13, G = (301, 43) rzędu 13
F_23*:   podgrupa rzędu 11, g = 2
F_7879*: podgrupa rzędu 101, g = 170 (Stinson-Paterson, przykł. 8.4)
F_2311*: podgrupa rzędu 11, g = 409; p - 1 = 2*3*5*7*11
 
Uruchomienie
------------
python test_wszystko.py    - testy (każda sekcja kończy się napisem "... OK")
python pokaz.py            - demonstracja protokołów i ataków
python app_R.py            - aplikacja nad R
python app_Fp.py           - aplikacja nad F_p
 
W planach
---------
- uniwersalna wizualizacja kolejnych kroków protokołów i ataków nad F_p,
- atak przez nieprawidłową krzywą (do uzgodnienia),
- skala standardowa (krzywa P-256) i porównanie z gotową biblioteką.
