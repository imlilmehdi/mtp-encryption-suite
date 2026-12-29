# 🔐 MTP Encryption & Steganography Suite

A hands-on cryptography project by **Mehdi Torkaman Pari (MTP)** — file encryption
with modern algorithms, plus hiding the keys themselves inside ordinary-looking
cover files (image, text, PDF).

> **Caption:** 🔐 Encrypt the file. Hide the key. Three layers deep.
> RSA-4096 + AES-GCM hybrid encryption, ChaCha20-Poly1305 and AES-CBC in one
> terminal tool — with an "onion" mode that wraps a file in all three, and
> steganography that hides keys inside images, text files and PDFs.

## ✨ Features

- **RSA + AES-GCM hybrid encryption** — RSA-4096 key pair; a random AES-256 key
  encrypts the file (AES-GCM), RSA-OAEP wraps the AES key.
- **Password-protected private keys** — the RSA private key is itself encrypted
  with AES-GCM using a key derived from your password (PBKDF2-HMAC-SHA256,
  200,000 iterations).
- **ChaCha20-Poly1305** — fast authenticated stream encryption with its own key file.
- **AES-CBC** — classic block-cipher mode with PKCS#7 padding.
- **🧅 Onion encryption (3 layers)** — RSA hybrid core → ChaCha20-Poly1305 middle
  → AES-CBC outer skin. Decryption peels the layers in reverse.
- **Steganography (hide the key, not just the data)**
  - LSB embedding of key bytes inside PNG images (with capacity checks)
  - Key appended to plain-text cover files
  - Key embedded into PDF cover files
  - Matching extraction for all three cover types
- **Interactive terminal UI** (`mini_terminal.py`) — menu-driven, color output,
  Finglish prompts, auto-installs missing packages; plus a full CLI
  (`steg_crypto.py`) for scripting.
- **Cover generator** (`make_cover.py`) — creates blank image/text/PDF covers.

## 🧠 How it works

| Mode | Algorithm | Key handling |
|---|---|---|
| Hybrid | RSA-4096 (OAEP) + AES-256-GCM | Random per-file AES key, wrapped by RSA public key |
| ChaCha | ChaCha20-Poly1305 | 32-byte key file |
| AES-CBC | AES-256-CBC + PKCS#7 | 32-byte key file |
| Onion | RSA hybrid → ChaCha20 → AES-CBC | All three keys, generated together |

Private keys are never stored in plain text: they are encrypted with a
password-derived AES-GCM key before touching disk (`.privenc`).

## 🚀 Usage

```bash
pip install -r requirements.txt

# Interactive terminal (menu UI)
python mini_terminal.py
# …or on Windows: run_terminal.bat

# CLI examples
python steg_crypto.py genkeys --pub-out pubkey.pubpem --priv-out privkey.privenc --password "strong-password"
python steg_crypto.py encrypt-file --in-file secret.txt --out-file secret.encf --pub pubkey.pubpem
python steg_crypto.py decrypt-file --in-file secret.encf --out-file secret.txt --enc-priv privkey.privenc --password "strong-password"
python steg_crypto.py gen-onion-keys --rsa-pub-out onion_pub.pem --rsa-priv-out onion_priv.privenc --chacha-out onion_chacha.key --aes-out onion_aes.key --password "strong-password"
python steg_crypto.py onion --help
python steg_crypto.py embed-image --help   # hide a key inside a PNG
python steg_crypto.py extract-image --help # get it back
```

## 📁 Project structure

```
steg_crypto.py    Crypto core + CLI (RSA/AES-GCM/ChaCha/AES-CBC/onion/stego)
mini_terminal.py  Interactive menu terminal
make_cover.py     Blank cover-file generator (image/text/PDF)
run_terminal.bat  Windows launcher
```

## ⚠️ Notes

- Educational / portfolio project. Review before protecting truly sensitive data.
- Keep your `.privenc` file and its password safe — without them, decryption is impossible by design.
- Never commit real keys; `.gitignore` already excludes key material.

## 👤 Author

**Mehdi Torkaman Pari** — Network & Systems Engineer
🌐 [mahditorkamanpari.ir](https://mahditorkamanpari.ir) ·
💼 [LinkedIn](https://www.linkedin.com/in/mehdi-torkaman-pari-059478417/) ·
✈️ [@Imlilmehdi](https://t.me/Imlilmehdi)

## © Copyright

© 2026 Mehdi Torkaman Pari. All rights reserved.
See [LICENSE](LICENSE) — no use, copying, modification or distribution without
the author's written permission.
