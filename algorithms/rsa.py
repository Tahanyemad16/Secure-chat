"""
RSA implemented from scratch (no crypto libraries).
Used here only to send the DES session key safely (key exchange).
"""
import random


def is_prime(n, rounds=40):
    """Miller-Rabin primality test."""
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29):
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for _ in range(rounds):
        a = random.randrange(2, n - 1)
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def generate_prime(bits):
    while True:
        candidate = random.getrandbits(bits) | (1 << (bits - 1)) | 1  # force size and odd
        if is_prime(candidate):
            return candidate


def egcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x, y = egcd(b, a % b)
    return g, y, x - (a // b) * y


def mod_inverse(e, phi):
    g, x, _ = egcd(e, phi)
    if g != 1:
        raise ValueError("no inverse")
    return x % phi


def generate_keys(bits=1024):
    """Returns (public, private, details). public=(e, n), private=(d, n)."""
    e = 65537
    while True:
        p = generate_prime(bits // 2)
        q = generate_prime(bits // 2)
        phi = (p - 1) * (q - 1)
        if p != q and phi % e != 0:
            break
    n = p * q
    d = mod_inverse(e, phi)
    return (e, n), (d, n), {"p": p, "q": q, "phi": phi}


def encrypt(m: int, public):
    e, n = public
    return pow(m, e, n)  # c = m^e mod n


def decrypt(c: int, private):
    d, n = private
    return pow(c, d, n)  # m = c^d mod n


def encrypt_text(text: str, public):
    """Textbook RSA on a text message: the bytes are read as big numbers (each smaller than n)
    and every chunk is encrypted with c = m^e mod n."""
    _, n = public
    size = (n.bit_length() - 1) // 8  # bytes per chunk, so that m < n
    data = text.encode("utf-8")
    return [encrypt(int.from_bytes(data[i:i + size], "big"), public) for i in range(0, len(data), size)]


def decrypt_text(chunks, private) -> str:
    out = b""
    for c in chunks:
        m = decrypt(c, private)
        out += m.to_bytes((m.bit_length() + 7) // 8, "big")
    return out.decode("utf-8")
