"""Pure Python encryption service used by the React chat API."""
import os
from algorithms import des
from algorithms import rsa
from algorithms import classical as cl

def encrypt_message(session, text, algo, key):
    sender = "student"
    """Encrypts on the sender side and decrypts on the receiver side.
    Returns the message dict; m["received"] is what the receiver reads after decrypting."""
    m = {"sender": sender, "algo": algo, "text": text, "key": key}
    if algo == "DES":
        k_send, k_recv = (session.student_key, session.hind_key) if sender == "student" else (session.hind_key, session.student_key)
        iv, ct = des.encrypt_message(text, k_send)
        m.update(key={"k": k_send.hex()}, iv=iv.hex().upper(), ct=ct.hex().upper(),
                 received=des.decrypt_message(iv, ct, k_recv))
    elif algo == "RSA":
        (e, n), (d, _) = (session.pub, session.priv) if sender == "student" else (session.spub, session.spriv)  # RECEIVER's keys
        chunks = rsa.encrypt_text(text, (e, n))
        m.update(key={"e": e, "n": n, "d": d}, chunks=chunks, ct=" ".join(f"{c:X}" for c in chunks),
                 received=rsa.decrypt_text(chunks, (d, n)))
    elif algo == "Monoalphabetic":
        ct = cl.mono_encrypt(text, key["keyword"])
        m.update(ct=ct, received=cl.mono_decrypt(ct, key["keyword"]))
    elif algo == "Affine":
        ct = cl.affine_encrypt(text, key["a"], key["b"])
        m.update(ct=ct, received=cl.affine_decrypt(ct, key["a"], key["b"]))
    elif algo == "Vigenère":
        ct = cl.vigenere(text, key["keyword"])
        m.update(ct=ct, received=cl.vigenere(ct, key["keyword"], decrypt=True))
    elif algo == "Vernam":
        data = text.encode("utf-8")
        pad = os.urandom(len(data))  # a fresh random key for every message
        ct = cl.vernam(data, pad)
        m.update(key={"pad": pad.hex()}, ct=ct.hex(" ").upper(), received=cl.vernam(ct, pad).decode("utf-8"))
    elif algo == "Rail Fence":
        ct = cl.rail_encrypt(text, key["depth"])
        m.update(ct=ct, received=cl.rail_decrypt(ct, key["depth"]))
    elif algo == "Row Transposition":
        ct = cl.row_encrypt(text, key["key"])
        m.update(ct=ct, received=cl.row_decrypt(ct, key["key"]))
    elif algo == "Playfair":
        ct = cl.playfair_encrypt(text, key["keyword"])
        m.update(ct=ct, received=cl.playfair_decrypt(ct, key["keyword"]))
    elif algo == "Hill":
        ct = cl.hill_encrypt(text, key["K"])
        m.update(ct=ct, received=cl.hill_decrypt(ct, key["K"]))
    return m

