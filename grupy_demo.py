from cialo import CialoFp
from dh import GrupaFp

GRUPY = {
    "A*: odporna": {
        "grupa": GrupaFp(283, 47, 64),
        "odpowiednik": "A: odporna",
        "opis": "podgrupa rzędu 47 jak ⟨G⟩ na A, ale indeks 282/47 = 6 (przeciek warstwy w ElGamalu)",
    },
    "B*: małe podgrupy": {
        "grupa": GrupaFp(43, 7, 21),
        "odpowiednik": "B: małe podgrupy",
        "opis": "p - 1 = 42 = 2·3·7 jak #E na B; g rzędu 7, elementy rzędów 2 i 3 do ataku",
    },
    "C*: szybko łamana": {
        "grupa": None,                       # q = 32 nie jest pierwsze, więc GrupaFp nie powstanie
        "K": CialoFp(97), "g": 28, "n": 32,  # tylko do ph_grupa
        "odpowiednik": "C: szybko łamana",
        "opis": "⟨28⟩ w F_97*, rząd 32 = 2^5 jak n na C; Pohlig-Hellman jak na C",
    },
}