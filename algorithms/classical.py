"""
Classical ciphers from the course, written from scratch (no libraries).

Substitution:  Monoalphabetic (keyword alphabet), Affine, Vigenère, Playfair, Hill (2x2)
Transposition: Rail Fence, Row Transposition
Stream:        Vernam (one-time pad, XOR on bytes)

Monoalphabetic / Affine / Vigenère work on letters and leave spaces and punctuation as they are.
Playfair and Hill work on letters only (that is how they are defined).
"""
from math import gcd

A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def letters_only(text):
    return "".join(c for c in text.upper() if c in A)


# ---------------- Monoalphabetic (keyword alphabet) ----------------
def mono_alphabet(keyword):
    """Keyword letters (no duplicates) followed by the rest of the alphabet."""
    out = ""
    for c in letters_only(keyword) + A:
        if c not in out:
            out += c
    return out


def mono_encrypt(text, keyword):
    alpha = mono_alphabet(keyword)
    return "".join(alpha[A.index(c)] if c in A else c for c in text.upper())


def mono_decrypt(ct, keyword):
    alpha = mono_alphabet(keyword)
    return "".join(A[alpha.index(c)] if c in A else c for c in ct)


# ---------------- Affine: E(x) = (a·x + b) mod 26 ----------------
VALID_A = [a for a in range(1, 26) if gcd(a, 26) == 1]


def affine_encrypt(text, a, b):
    return "".join(A[(a * A.index(c) + b) % 26] if c in A else c for c in text.upper())


def affine_decrypt(ct, a, b):
    a_inv = pow(a, -1, 26)  # exists because gcd(a, 26) = 1
    return "".join(A[(a_inv * (A.index(c) - b)) % 26] if c in A else c for c in ct)


# ---------------- Vigenère ----------------
def vigenere_stream(text, keyword):
    """The key letter used under every character ('' under non-letters)."""
    k = letters_only(keyword) or "A"
    out, j = [], 0
    for c in text.upper():
        if c in A:
            out.append(k[j % len(k)])
            j += 1
        else:
            out.append("")
    return out


def vigenere(text, keyword, decrypt=False):
    out = ""
    for c, k in zip(text.upper(), vigenere_stream(text, keyword)):
        if k:
            shift = -A.index(k) if decrypt else A.index(k)
            out += A[(A.index(c) + shift) % 26]
        else:
            out += c
    return out


# ---------------- Vernam (one-time pad) ----------------
def vernam(data: bytes, key: bytes) -> bytes:
    """XOR every byte with the key byte at the same position. Encrypt and decrypt are the same."""
    return bytes(x ^ y for x, y in zip(data, key))


# ---------------- Rail Fence ----------------
def rail_pattern(n, depth):
    """The rail (row) each character goes on, in zigzag order: 0,1,2,1,0,1,2,…"""
    rows, r, step = [], 0, 1
    for _ in range(n):
        rows.append(r)
        if depth > 1:
            if r == 0:
                step = 1
            elif r == depth - 1:
                step = -1
            r += step
    return rows


def rail_encrypt(text, depth):
    pat = rail_pattern(len(text), depth)
    return "".join(text[i] for r in range(depth) for i in range(len(text)) if pat[i] == r)


def rail_decrypt(ct, depth):
    pat = rail_pattern(len(ct), depth)
    order = [i for r in range(depth) for i in range(len(ct)) if pat[i] == r]
    out = [""] * len(ct)
    for ch, i in zip(ct, order):
        out[i] = ch
    return "".join(out)


# ---------------- Row (columnar) Transposition ----------------
def row_key_ok(key):
    return key.isdigit() and sorted(key) == [str(i) for i in range(1, len(key) + 1)]


def row_order(key):
    """Column indexes in the order they are read: column with '1' first, then '2', …"""
    return [key.index(str(i)) for i in range(1, len(key) + 1)]


def row_grid(text, key):
    cols = len(key)
    text += "X" * (-len(text) % cols)  # fill the last row with X
    return [text[i:i + cols] for i in range(0, len(text), cols)]


def row_encrypt(text, key):
    rows = row_grid(text, key)
    return "".join("".join(r[c] for r in rows) for c in row_order(key))


def row_decrypt(ct, key):
    cols = len(key)
    n_rows = len(ct) // cols
    columns, pos = {}, 0
    for c in row_order(key):
        columns[c] = ct[pos:pos + n_rows]
        pos += n_rows
    return "".join(columns[c][r] for r in range(n_rows) for c in range(cols))


# ---------------- Playfair ----------------
def playfair_square(keyword):
    """25 letters (I and J share a cell), read row by row."""
    out = ""
    for c in (letters_only(keyword) + A).replace("J", "I"):
        if c not in out:
            out += c
    return out


def playfair_prepare(text):
    """Split into pairs: J→I, a repeated letter in a pair gets an X between, odd length gets an X at the end.
    Returns [(pair, has_filler)]."""
    t = letters_only(text).replace("J", "I")
    pairs, i = [], 0
    while i < len(t):
        a = t[i]
        b = t[i + 1] if i + 1 < len(t) else None
        filler = "Q" if a == "X" else "X"
        if b is None or a == b:
            pairs.append((a + filler, True))
            i += 1
        else:
            pairs.append((a + b, False))
            i += 2
    return pairs


def playfair_pairs(text):
    return [p for p, _ in playfair_prepare(text)]


def playfair_pair(square, pair, decrypt=False):
    """Returns (result pair, rule name)."""
    a, b = pair
    ra, ca = divmod(square.index(a), 5)
    rb, cb = divmod(square.index(b), 5)
    d = -1 if decrypt else 1
    if ra == rb:
        return square[ra * 5 + (ca + d) % 5] + square[rb * 5 + (cb + d) % 5], "row"
    if ca == cb:
        return square[((ra + d) % 5) * 5 + ca] + square[((rb + d) % 5) * 5 + cb], "column"
    return square[ra * 5 + cb] + square[rb * 5 + ca], "rectangle"


def playfair_encrypt(text, keyword):
    sq = playfair_square(keyword)
    return "".join(playfair_pair(sq, p)[0] for p in playfair_pairs(text))


def playfair_decrypt(ct, keyword):
    sq = playfair_square(keyword)
    return "".join(playfair_pair(sq, ct[i:i + 2], decrypt=True)[0] for i in range(0, len(ct), 2))


# ---------------- Hill (2x2) ----------------
def hill_det(K):
    return (K[0][0] * K[1][1] - K[0][1] * K[1][0]) % 26


def hill_key_ok(K):
    return gcd(hill_det(K), 26) == 1


def hill_inverse(K):
    """K⁻¹ = det⁻¹ · adj(K)  (mod 26)"""
    di = pow(hill_det(K), -1, 26)
    return [[K[1][1] * di % 26, -K[0][1] * di % 26],
            [-K[1][0] * di % 26, K[0][0] * di % 26]]


def hill_pairs(text):
    t = letters_only(text)
    if len(t) % 2:
        t += "X"
    return [t[i:i + 2] for i in range(0, len(t), 2)]


def hill_apply(K, pair):
    p = [A.index(pair[0]), A.index(pair[1])]
    return A[(K[0][0] * p[0] + K[0][1] * p[1]) % 26] + A[(K[1][0] * p[0] + K[1][1] * p[1]) % 26]


def hill_encrypt(text, K):
    return "".join(hill_apply(K, p) for p in hill_pairs(text))


def hill_decrypt(ct, K):
    inv = hill_inverse(K)
    return "".join(hill_apply(inv, ct[i:i + 2]) for i in range(0, len(ct), 2))
