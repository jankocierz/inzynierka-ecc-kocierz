Implementacja od podstaw: arytmetyka ciała, krzywe eliptyczne, protokoły
Diffiego-Hellmana, ElGamala i Masseya-Omury (klasycznie i na krzywych),
plus dwie aplikacje graficzne.
 
Pliki
-----
arytmetyka_modulo.py  - podstawy: rząd elementu, szybkie potęgowanie modulo,
                        rozszerzony algorytm Euklidesa, odwrotność modulo.
cialo.py              - klasy ciał: CialoFp (F_p, w tym kryterium Eulera
                        i pierwiastek Tonelli-Shanks) oraz CialoR (liczby
                        rzeczywiste z tolerancją porównań).
krzywa.py             - klasa Krzywa: dodawanie punktów, mnożenie skalarne,
                        rząd punktu, ECDH, EC-ElGamal, Massey-Omura,
                        kodowanie liczby na punkt metodą Koblitza.
dh.py                 - klasa GrupaDH: podgrupa rzędu q w F_p*, klasyczny
                        Diffie-Hellman, ElGamal i Massey-Omura.
pokaz.py              - skrypt demonstracyjny: uruchamia wszystkie protokoły
                        na małych przykładach (E17, E23, F_23*) i wypisuje wyniki.
app_R.py              - aplikacja graficzna: krzywa nad R z suwakami a, b;
                        kliknięcie dwóch punktów pokazuje geometrię P + Q.
app_Fp.py             - aplikacja graficzna: punkty krzywej nad F_23
                        i kolejne wielokrotności kG (suwak k). Jak na razie suwaki,
			dopracuję stronę wizualną łącznie z boxami do wpisywania, ale
			najpierw chciałem napisać trochę kryptografii.