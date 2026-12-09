# Secure Chat with Algorithm Visualization

A cryptography learning lab built around a conversation. Encrypt or decrypt a message,
then explore the **actual computations** behind it: matrices, letter pairs, bit grids,
permutations and rounds.

[Try the live demo](https://secure-chat-xi-one.vercel.app/) · [Run locally](#run-locally) · [Supported algorithms](#supported-algorithms)

## See it in action

![Playfair encryption in dark mode: the chat on the left and the live key-square visualization on the right](docs/media/playfair-dark.gif)

**Playfair, in dark mode.** A recording of the running application: follow the key square,
message pairs and letter transformations, then see the saved ciphertext in Hind’s reply.

[Watch the MP4 recording](docs/media/playfair-dark.mp4) · [View the full-size screenshot](docs/media/playfair-dark.png)

## What you can explore

- **Encryption and decryption:** choose a cipher and configure its key, or decrypt a saved
  result using its original settings.
- **Algorithm-specific journeys:** Playfair squares, Hill matrices, DES rounds, RSA modular
  arithmetic and more. Each diagram uses computation data, not scripted example values.
- **Playback you control:** play, pause, move between steps, replay, change speed and inspect
  individual blocks. Expand the visualization when you need more room.
- **A chat that remembers each operation:** messages retain their algorithm, configuration
  and result. Replaying a journey never creates a new IV, pad or ciphertext.
- **An explained connection:** walk through RSA key generation, DES key generation,
  encryption of that key and verification before entering the chat.
- **Light and dark themes:** system preference on first visit, a sun/moon toggle, and a
  saved preference. On mobile, steps open in a bottom sheet instead of narrow columns.
- **Eavesdropper view:** inspect network-visible ciphertext while plaintext, secret keys
  and internal traces are hidden by the API itself.

## How it works

1. Start a secure connection and follow the four key-exchange stages.
2. Choose **Encrypt** or **Decrypt**, select an algorithm and open **Key settings** if needed.
3. Send a message. The chat and visualization open side by side on desktop.
4. Explore the steps; Hind’s reply contains the exact saved result, ready to copy.
5. Open a previous reply to revisit its own journey, or choose **Decrypt this result**.

**RSA key exchange and message encryption have different roles.** The connection uses RSA
to share a DES session key. Afterwards, the algorithm dropdown chooses how each individual
message is processed, including RSA as a separate message-encryption option.

## Supported algorithms

| Family | Algorithms | What the journey makes visible |
| --- | --- | --- |
| Block cipher | AES-128 in CBC mode | 4×4 byte states, key expansion, SubBytes, ShiftRows, MixColumns and round-key XOR |
| Password hashing | PBKDF2-HMAC-SHA256 | Random salt, actual first three HMAC iterations, full 600,000-iteration digest and password verification |
| Block cipher | DES in CBC mode | 64-bit blocks, permutations, subkeys and 16 Feistel rounds |
| Public key | RSA | Modular exponentiation with actual square-and-multiply steps |
| Substitution | Monoalphabetic, Affine, Vigenère | Alphabets, modular arithmetic and keyword shifts |
| Paired and matrix ciphers | Playfair, Hill (2×2) | Key squares, letter pairs, matrix multiplication and inverses |
| One-time pad | Vernam | Byte-wise XOR with the original pad |
| Transposition | Rail Fence, Row Transposition | Zigzag positions, grids and column ordering |

<details>
<summary>Decryption inputs and normalization</summary>

- **AES:** encryption generates a random 128-bit key unless a custom 32-hex-character key is provided. Manual decryption needs that key and the original 32-hex-character IV; **Decrypt this result** supplies both.
- **Password Hashing:** choose **Hash** to generate a salted password hash. To check a candidate password, paste the saved hash into **Key settings → Stored password hash**, choose **Verify**, and send the candidate password. Hashing is one-way and has no decryption. The first three HMAC iterations are shown individually, followed by the complete derived digest. This teaching lab stores inputs in its session history; use sample passwords.
- **DES:** manual decryption needs the original IV. An optional custom 8-byte key can be
  supplied; a blank key uses the session’s shared key. The inverse journey shows reversed
  subkeys, Feistel rounds, CBC XOR and strict PKCS#7 removal.
- **RSA:** manual ciphertext must target the current session’s Hind public key. Separate
  hexadecimal chunks with spaces. Decryption shows exponentiation with the private exponent.
- **Vernam:** supply the exact original pad in hex. Decryption never generates a new pad.
- **Hill:** uses the inverse key matrix modulo 26.
- **Playfair:** reverses pair rules using the same square; ciphertext needs complete pairs
  and uses I instead of J.
- **Affine, Vigenère and Monoalphabetic:** apply inverse arithmetic or substitution.
- **Rail Fence and Row Transposition:** reconstruct the positions or original column order.

**Decrypt this result** supplies the saved configuration automatically, even if the
current controls have changed. Padding letters in Hill, Playfair and Row Transposition
are preserved. Ciphertext cannot identify filler letters or recover removed spaces,
letter case or I/J distinctions. Some classical ciphers normalize input to uppercase.
The chat shows the recipient’s actual recovered text when it differs from the original.

</details>

## Run locally

Use **Python 3.12+** (below 3.15) and **Node.js 22.12+**.

```bash
git clone https://github.com/Tahanyemad16/Secure-chat.git
cd Secure-chat
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
npm ci
python dev.py
```

Open **http://127.0.0.1:5173**. The development runner starts Vite and FastAPI;
Vite forwards API and character-asset requests to the Python server. Ctrl+C stops both.
On Windows, activate the environment with `.venv\Scripts\activate` instead.
The repository is private, so cloning requires access.

For a built interface served directly by FastAPI:

```bash
npm run build
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000**. To run the development servers separately, use
`npm run dev` and `python -m uvicorn api:app --reload --host 127.0.0.1 --port 8000`.

## Architecture

**React + Vite → FastAPI → Python cipher implementations.** The API saves each operation
and serves its computation frames to the journey player. DOMPurify sanitizes diagram HTML
before React displays it. Redis stores deployed sessions; local sessions use server memory.

| Location | Responsibility |
| --- | --- |
| `frontend/src/main.jsx` | Chat, composer, settings, connection walkthrough and journey player |
| `frontend/src/style.css` | Responsive layout and semantic light/dark theme tokens |
| `frontend/src/trace.css` | Algorithm diagrams and computation highlights |
| `api.py` | Session ownership, validation, message and trace endpoints, built UI hosting |
| `session_store.py` | Redis persistence and concurrent-update checks |
| `algorithms/` | DES, RSA and eight classical cipher implementations |
| `encryption_service.py` | Message encryption and saved results |
| `decryption.py` | Inverse computations and decryption journeys |
| `views.py`, `trace_summary.py` | Detailed diagrams and Input → Operation → Output summaries |
| `assets/` | Eng. Hind character images |
| `tests/`, `frontend/src/App.test.jsx` | API, storage, decryption and interface tests |
| `dev.py` | Local API and frontend runner |

## Sessions and privacy

Sessions use an HttpOnly, SameSite cookie. Locally, restarting the Python server clears
in-memory conversations. Deployed sessions use Redis and expire after eight hours of
inactivity; **New session** deletes the previous record. Stored JSON excludes derived trace
caches, and version checks prevent silent overwrites between workers. Storage errors are
reported explicitly; Vercel never silently falls back to temporary in-memory sessions.

Eavesdropper mode redacts sensitive fields on the server and blocks sending and trace
requests. Each session supports up to 100 messages, 2,000 plaintext characters per
encryption and 20,000 ciphertext characters per manual decryption. Validation errors keep
the draft available; retrying the same request ID returns the original saved result.

## Deploy on Vercel


The repository includes `vercel.json`, a Python 3.12 pin, and an explicit `api:app`
entrypoint in `pyproject.toml`. Vercel builds React using `npm ci && npm run build`
and hosts FastAPI and the static assets together under one domain.

1. Import this repository in Vercel. Keep the root directory as the repository root,
   and use the committed FastAPI framework and build configuration.
2. Connect an Upstash for Redis integration from the Vercel Marketplace. For a small
   demo choose the Free plan and disable automatic upgrades; review provider terms.
3. Configure `UPSTASH_REDIS_REST_URL` and `UPSTASH_REDIS_REST_TOKEN` in Vercel for
   Production and Preview. `KV_REST_API_URL` and `KV_REST_API_TOKEN` are also accepted
   when injected by the integration. Never use `VITE_` prefixes for these secrets.
4. Deploy or redeploy after connecting storage. The API checks for shared storage when
   running on Vercel and refuses session creation if it is not configured.
5. Verify `/api/health` reports `session_storage: "redis"`, then start a connection,
   encrypt and decrypt a message, reload the page, and confirm the saved result remains.

For CLI deployment: `npx vercel login`, `npx vercel link`, then `npx vercel --prod`.
`.vercel/`, real environment files, build output and dependencies are excluded from Git.
`.env.example` documents names only. Running locally without Redis retains the original
in-memory behavior; to test Redis locally, export the environment variables first.

Deployment references: [Vercel FastAPI](https://vercel.com/docs/frameworks/backend/fastapi),
[Vercel Python runtime](https://vercel.com/docs/functions/runtimes/python).

## Checks

```bash
pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
npm test
npm run build
```

Python tests cover all ciphers and computation frames, DES’s standard vector,
decryption, idempotent retries, session isolation, observer redaction and shared storage.
React tests cover sending, playback, history, algorithm/theme switching, error recovery,
diagram sanitization, connection steps and mobile dialog behavior.

The README media is captured from the actual application in dark mode using Playfair.

## Educational scope

This project demonstrates textbook and classical cryptography. **It is not a production
secure messenger or a browser-to-browser end-to-end encryption protocol.** Computation
runs on the Python server; DES and textbook RSA here are teaching implementations.

## Credits

Eng. Hind’s character artwork is included in `assets/`.
Spacing and visual restraint were guided by **unslop**, by Damir Sokolovsky,
[heydamir/unslop](https://github.com/heydamir/unslop), licensed CC BY 4.0.
