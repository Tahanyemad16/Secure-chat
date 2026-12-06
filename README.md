# Secure chat with Eng. Hind

An interactive React chat that visualizes real message encryption using the original
Python implementations. Choose an algorithm, send a message, follow its computations,
and receive the exact saved ciphertext as a reply from Eng. Hind. Switch to Decrypt to
recover plaintext and inspect the actual inverse computations for every algorithm.

## Start the React app

Requires Python 3.10+ and Node.js 22.12+.

```bash
pip install -r requirements.txt
npm ci
npm run build
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000**. The API and built React interface use the same origin.

For development with hot reload:

```bash
python dev.py
```

Open **http://127.0.0.1:5173**. Vite proxies `/api` and `/assets` to the Python server.
Ctrl+C stops both servers. To run them separately, use `npm run dev` and
`python -m uvicorn api:app --reload --host 127.0.0.1 --port 8000`.

## Interface

- Chat fills the workspace before selection. Sending a message opens equal chat and
  journey columns. The header and composer stay in place; each panel scrolls independently.
- On mobile, the journey opens in an accessible bottom sheet, with Escape/close support.
- All ten ciphers are grouped in the algorithm dropdown. Key settings are saved per
  selected algorithm, and sent messages retain their own immutable configuration.
- Play/Pause, Next, Previous, Replay, speed, block/chunk selection and always-visible original computation diagrams
  read deterministic traces from the same saved result. No replay creates a new IV or pad.
- Eng. Hind's reply contains the actual ciphertext, with copy and Show encryption steps.
  Original-message bubbles have no duplicate steps button.
- The sun/moon button switches Light and Dark directly and keeps the preference in local
  storage. On first use the system preference is followed. Reduced-motion changes are respected.
- Eavesdropper view hides originals, keys, composer inputs and internal traces. The API
  itself redacts message fields and refuses trace/send requests in observer mode.
- Empty drafts are disabled. Invalid keys and request errors keep the draft available.
  Retried sends with the same request ID return the original result.

## Decryption

Choose **Decrypt** above the composer, select the cipher, enter ciphertext and configure
its original key under Key settings. **Decrypt this result** on an encrypted reply uses
that message's saved configuration automatically, even if the current algorithm or key
settings have changed. Hind returns the recovered plaintext, with Copy plaintext and
Show decryption steps actions. Sending, replay and viewing history never re-encrypt data.

- DES: reverse subkeys K16…K1, actual Feistel rounds, FP, CBC XOR, strict PKCS#7
  validation/removal, then UTF-8. Manual input needs the original IV and an optional
  custom 8-byte key; blank key uses the current session's shared key.
- RSA: actual square-and-multiply over the private exponent d, then UTF-8. Manual
  ciphertext must have been encrypted for this session's Hind public key. Hex chunks
  are separated by spaces.
- Vernam: XOR with the exact original pad. Manual input needs the original pad in hex;
  no new pad is generated during decryption.
- Hill: compute K inverse modulo 26, then multiply each ciphertext pair by the inverse.
- Playfair: same square, left for equal rows, up for equal columns, other corners for
  rectangles. Ciphertext must consist of complete pairs and uses I rather than J.
- Affine: a inverse × (y − b) modulo 26. Vigenère: subtract keyword shifts.
- Monoalphabetic: invert the saved substitution alphabet.
- Rail Fence: reconstruct the rail counts, refill positions, then read the zigzag.
- Row Transposition: split columns, restore original key order, then read rows.

Padding letters in Hill, Playfair and Row Transposition are preserved; decryption cannot
infer which letters were padding or restore removed spaces, case, or I/J distinctions.
Observer mode never returns decrypted results or inverse traces. Decryption inputs may
contain up to 20,000 ciphertext characters to accommodate hexadecimal expansion.

## Encryption

DES (CBC), RSA, Monoalphabetic, Affine, Playfair, Hill (2×2), Vigenère, Vernam,
Rail Fence and Row Transposition. RSA establishes a shared DES session key at connection.
The welcome screen shows all four explained stages. Each step makes a separate API call
that generates key pairs, generates the DES key, encrypts it or decrypts and verifies it.
The walkthrough can play automatically or advance manually; chat opens after verification.
The algorithms are written from scratch. This is an educational demonstration of
textbook and classical cryptography, not a production secure messaging protocol.

Playfair and Hill normalize English letters and may insert padding. Other classical
ciphers may uppercase the message; Row Transposition fills incomplete rows with X.
The recipient's actual decrypted result is shown when it differs from the original.

Conversations and private keys live in server memory, isolated by an HttpOnly,
SameSite session cookie. Reloads restore the active conversation; New session clears it.
Server restart or eight hours of inactivity expires the session. The local demo supports
100 messages per session and 2,000 characters per message. Run one API worker; a shared
session store would be needed for multiple workers.

## Checks

```bash
pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
npm test
npm run build
```

API tests exercise every cipher and computation frame, randomized-result retry behavior,
DES's standard vector, validation, session isolation and server-side observer redaction.
React interaction tests cover sending, playback, history, switching algorithms and themes,
privacy, errors, diagram sanitization, reset, restore and mobile dialog semantics.
Browser screenshots and physical viewport layout still need visual verification when a
browser connection is available.

## Files

| File | Purpose |
|---|---|
| `frontend/src/main.jsx` | React conversation, composer, settings and journey playback |
| `frontend/src/style.css` | Responsive app shell, cards and semantic light/dark tokens |
| `frontend/src/trace.css` | Scoped styles for the original computation diagrams |
| `api.py` | FastAPI sessions, validation, messages, trace endpoints and built UI hosting |
| `encryption_service.py` | Pure Python encryption extracted from the original app |
| `trace_summary.py` | Real Input → Operation → Output summaries |
| `des.py`, `rsa.py`, `classical.py` | Original cryptographic implementations |
| `views.py` | Original deterministic step calculations and advanced diagrams |
| `assets/` | Original Eng. Hind character images |
| `dev.py` | Runs the API and Vite together |

The previous Streamlit interface is preserved in `app.py` and `ui_theme.py`:

```bash
streamlit run app.py
```

Spacing and visual restraint were guided by **unslop**, by Damir Sokolovsky,
[heydamir/unslop](https://github.com/heydamir/unslop), licensed CC BY 4.0.
