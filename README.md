# MTP Encryption & Steganography Suite

Python file-encryption and key-steganography tool by **Mehdi Torkaman Pari (MTP)**.

It combines RSA-4096 + AES-GCM hybrid encryption, ChaCha20-Poly1305, AES-CBC and a three-layer onion mode, with tools for hiding key material in PNG, text and PDF cover files.

> Educational and portfolio project. Review the implementation and test recovery before protecting truly sensitive data.

## Features

- **RSA + AES-GCM hybrid encryption** — a random AES-256 key encrypts the file with AES-GCM; RSA-4096 OAEP wraps the AES key.
- **Password-protected private keys** — private-key material is encrypted with AES-GCM using a PBKDF2-HMAC-SHA256-derived key (200,000 iterations in the current code).
- **ChaCha20-Poly1305** — authenticated encryption with a separate key file.
- **AES-CBC** — AES-256-CBC with PKCS#7 padding for compatibility and learning.
- **Onion mode** — RSA hybrid core, ChaCha20-Poly1305 middle layer and AES-CBC outer layer; decryption reverses the order.
- **Key steganography** — LSB embedding in PNG images with capacity checks, plus append-based embedding/extraction for text and PDF covers.
- **Interfaces** — full CLI in `steg_crypto.py`, interactive menu in `mini_terminal.py`, and blank-cover generation in `make_cover.py`.

## How it works

| Mode | Algorithm | Key handling |
|---|---|---|
| Hybrid | RSA-4096 OAEP + AES-256-GCM | Random per-file AES key wrapped by the RSA public key |
| ChaCha | ChaCha20-Poly1305 | 32-byte key file |
| AES-CBC | AES-256-CBC + PKCS#7 | 32-byte key file |
| Onion | RSA hybrid → ChaCha20-Poly1305 → AES-CBC | Three separately generated keys |

## Installation

```bash
python -m venv .venv
# Activate the virtual environment for your shell, then:
pip install -r requirements.txt
```

The interactive terminal can attempt to install missing Python packages automatically. Prefer installing `requirements.txt` yourself in a virtual environment so dependency changes are explicit and reviewable.

## Usage

```bash
# Interactive terminal
python mini_terminal.py
# Windows launcher
run_terminal.bat

# Generate an RSA key pair
python steg_crypto.py genkeys --pub-out pubkey.pubpem --priv-out privkey.privenc --password "use-a-strong-password"

# Encrypt and decrypt a file
python steg_crypto.py encrypt-file --in-file secret.txt --out-file secret.encf --pub pubkey.pubpem
python steg_crypto.py decrypt-file --in-file secret.encf --out-file secret.txt --enc-priv privkey.privenc --password "use-a-strong-password"

# Generate onion-mode keys
python steg_crypto.py gen-onion-keys --rsa-pub-out onion_pub.pem --rsa-priv-out onion_priv.privenc --chacha-out onion_chacha.key --aes-out onion_aes.key --password "use-a-strong-password"

# Inspect subcommand help
python steg_crypto.py onion --help
python steg_crypto.py embed-image --help
python steg_crypto.py extract-image --help
```

Do not put a real password in shell history on a shared machine. Use a private terminal session and a password manager.

## Project structure

```text
steg_crypto.py    Cryptography core and CLI
mini_terminal.py  Interactive menu interface
make_cover.py     Blank image/text/PDF cover generator
requirements.txt  Python dependencies
run_terminal.bat  Windows launcher
```

## Security considerations

- Prefer AES-GCM or ChaCha20-Poly1305 when authenticated encryption is required. AES-CBC alone does not authenticate ciphertext and is included for learning/compatibility and as the onion outer layer.
- Steganography is concealment, not encryption. Text/PDF append embedding is especially easy to detect by file inspection.
- Keep `.privenc` files, symmetric key files and passwords separate from encrypted data and cover files.
- Never commit real keys or passwords. The repository `.gitignore` excludes common key-material patterns, but it is not a substitute for checking `git status`.
- Test decryption and key extraction on copies before deleting originals.

## Author

**Mehdi Torkaman Pari** — Network Engineer & Infrastructure Specialist  
[mahditorkamanpari.ir](https://mahditorkamanpari.ir) · [LinkedIn](https://www.linkedin.com/in/mehdi-torkaman-pari-059478417/) · [Telegram](https://t.me/Imlilmehdi)

## License

Copyright © 2026 Mehdi Torkaman Pari. All rights reserved. See [`LICENSE`](LICENSE); no use, copying, modification or distribution without written permission.
