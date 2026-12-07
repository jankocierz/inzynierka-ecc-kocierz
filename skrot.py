import hashlib

def skrot(wiadomosc, q):
    "Skrót SHA-256 wiadomości (tekstu) jako liczba mod q."
    h = hashlib.sha256(wiadomosc.encode()).digest()
    return int.from_bytes(h,"big") % q
