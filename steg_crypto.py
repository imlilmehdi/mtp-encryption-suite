# ================================================================
#   CRYPTO CORE MODULE - MTP 
#   Includes: RSA + AES-GCM (Hybrid), ChaCha20, AES-CBC, Onion
#   Author: Mehdi Torkaman Pari (MTP)
# ================================================================
import os
import struct
import secrets
import argparse
import base64
from PIL import Image
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding as asym_padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

# Attempt to import PyPDF2
try:
    from PyPDF2 import PdfWriter, PdfReader
except ImportError:
    PdfWriter = None
    PdfReader = None

RSA_KEY_SIZE = 4096
AES_KEY_SIZE = 32
PBKDF2_ITER = 200_000
SALT_SIZE = 16
NONCE_SIZE = 12
IV_SIZE = 16
PDF_MAGIC = b"MTP_PDF_STEGO_v1"

def ensure_extension(filename, default_ext):
    if not os.path.splitext(filename)[1]:
        filename += default_ext
    return filename

def ensure_input_extension(filename, default_ext):
    if os.path.isfile(filename):
        return filename
    temp = filename + default_ext
    if os.path.isfile(temp):
        return temp
    return filename

def ensure_output_extension(filename, default_ext):
    return ensure_extension(filename, default_ext)

# ---------------------
# KDF
# ---------------------
def derive_key(password: bytes, salt: bytes, length=32, iterations=PBKDF2_ITER):
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=length,
        salt=salt,
        iterations=iterations,
        backend=default_backend()
    )
    return kdf.derive(password)

# ---------------------
# RSA keygen/export
# ---------------------
def gen_rsa_keypair():
    priv = rsa.generate_private_key(
        public_exponent=65537,
        key_size=RSA_KEY_SIZE,
        backend=default_backend()
    )
    return priv, priv.public_key()

def export_public_key_pem(public_key):
    return public_key.public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo
    )

def export_private_key_bytes(private_key):
    return private_key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption()
    )

# ---------------------
# Encrypt / Decrypt private key (AES-GCM)
# ---------------------
def encrypt_private_key_with_password(priv_bytes, password):
    salt = secrets.token_bytes(SALT_SIZE)
    key = derive_key(password.encode(), salt)
    nonce = secrets.token_bytes(NONCE_SIZE)
    aes = AESGCM(key)
    ct = aes.encrypt(nonce, priv_bytes, None)
    return salt + nonce + ct

def decrypt_private_key_with_password(enc_priv_path, password):
    if not os.path.isfile(enc_priv_path):
        raise FileNotFoundError(f"Private key file not found: {enc_priv_path}")
    data = open(enc_priv_path, "rb").read()
    if len(data) < SALT_SIZE + NONCE_SIZE:
        raise ValueError(f"Private key file too small ({len(data)} bytes)! corrupted?")
    salt = data[:SALT_SIZE]
    nonce = data[SALT_SIZE:SALT_SIZE + NONCE_SIZE]
    ct = data[SALT_SIZE + NONCE_SIZE:]
    key = derive_key(password.encode(), salt)
    aes = AESGCM(key)
    try:
        priv_bytes = aes.decrypt(nonce, ct, None)
        print("[OK] Private key successfully decrypted.")
        return priv_bytes
    except Exception as e:
        raise ValueError(f"Error decrypting private key: {e}")

# ---------------------
# LSB image stego (PNG)
# ---------------------
def embed_bytes_in_image(in_image_path, out_image_path, data: bytes):
    out_image_path = ensure_output_extension(out_image_path, ".png")
    img = Image.open(in_image_path)
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGBA")
    has_alpha = img.mode == "RGBA"
    if has_alpha:
        img = img.convert("RGBA")
    else:
        img = img.convert("RGB")
    width, height = img.size
    pixels = img.load()
    data_b64 = base64.b64encode(data)
    header = struct.pack(">I", len(data_b64))
    all_data = header + data_b64
    total_bits = len(all_data) * 8
    capacity_bits = width * height * 3
    if total_bits > capacity_bits:
        raise ValueError(f"Image capacity insufficient: need {total_bits} bits, have {capacity_bits} bits.")
    bits = []
    for byte in all_data:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    bit_idx = 0
    for y in range(height):
        for x in range(width):
            px = list(pixels[x, y])
            while len(px) < 3:
                px.append(0)
            for c in range(3):
                if bit_idx < total_bits:
                    px[c] = (px[c] & ~1) | bits[bit_idx]
                    bit_idx += 1
                else:
                    break
            pixels[x, y] = tuple(px)
            if bit_idx >= total_bits:
                img.save(out_image_path, "PNG")
                return
    img.save(out_image_path, "PNG")

def extract_bytes_from_image(in_image_path):
    in_image_path = ensure_input_extension(in_image_path, ".png")
    img = Image.open(in_image_path)
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGBA")
    width, height = img.size
    pixels = img.load()
    bits = []
    for y in range(height):
        for x in range(width):
            px = pixels[x, y]
            bits.append(px[0] & 1)
            bits.append(px[1] & 1)
            bits.append(px[2] & 1)
    if len(bits) < 32:
        raise ValueError("Image does not contain enough data for header.")
    header_bits = bits[:32]
    header_val = 0
    for b in header_bits:
        header_val = (header_val << 1) | b
    data_len_bytes = header_val
    needed_bits = 32 + data_len_bytes * 8
    if needed_bits > len(bits):
        raise ValueError(f"Declared length ({data_len_bytes}) exceeds image capacity.")
    data_bits = bits[32:32 + data_len_bytes * 8]
    out = bytearray()
    for i in range(0, len(data_bits), 8):
        byte = 0
        for j in range(8):
            byte = (byte << 1) | data_bits[i + j]
        out.append(byte)
    try:
        decoded = base64.b64decode(bytes(out), validate=True)
    except Exception as e:
        raise ValueError(f"Error base64-decoding extracted data: {e}")
    return decoded

# ---------------------
# PDF stego
# ---------------------
def embed_key_in_pdf(input_pdf, output_pdf, key_bytes):
    input_pdf = ensure_input_extension(input_pdf, ".pdf")
    output_pdf = ensure_output_extension(output_pdf, ".pdf")
    if not os.path.isfile(input_pdf):
        if PdfWriter is None:
             raise RuntimeError("PyPDF2 not installed and input PDF not found.")
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        with open("cover.pdf", "wb") as f:
            writer.write(f)
        input_pdf = "cover.pdf"
        print("[OK] Created temporary cover.pdf")

    with open(input_pdf, "rb") as f:
        pdf_data = f.read()
    payload = PDF_MAGIC + struct.pack(">I", len(key_bytes)) + key_bytes
    with open(output_pdf, "wb") as f:
        f.write(pdf_data)
        f.write(payload)
    print(f"[+] Key embedded safely in PDF: {output_pdf}")

def extract_key_from_pdf(input_pdf):
    input_pdf = ensure_input_extension(input_pdf, ".pdf")
    if not os.path.isfile(input_pdf):
        raise FileNotFoundError(f"PDF not found: {input_pdf}")
    data = open(input_pdf, "rb").read()
    idx = data.rfind(PDF_MAGIC)
    if idx == -1:
        raise ValueError("No embedded key found in this PDF (magic header missing).")
    size_offset = idx + len(PDF_MAGIC)
    if size_offset + 4 > len(data):
        raise ValueError("Corrupted PDF stego payload (missing length field).")
    key_len = struct.unpack(">I", data[size_offset:size_offset+4])[0]
    key_start = size_offset + 4
    key_end = key_start + key_len
    if key_end > len(data):
        raise ValueError("Corrupted PDF stego payload (declared length exceeds file size).")
    key_data = data[key_start:key_end]
    return key_data

# ---------------------
# Hybrid RSA + AES-GCM encryption
# ---------------------
def encrypt_file_hybrid(in_path, out_path, public_key_pem):
    pt = open(in_path, "rb").read()
    aes_key = secrets.token_bytes(AES_KEY_SIZE)
    nonce = secrets.token_bytes(NONCE_SIZE)
    aes = AESGCM(aes_key)
    ct = aes.encrypt(nonce, pt, None)
    pub = serialization.load_pem_public_key(public_key_pem, backend=default_backend())
    enc_key = pub.encrypt(
        aes_key,
        asym_padding.OAEP(
            mgf=asym_padding.MGF1(hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    with open(out_path, "wb") as f:
        f.write(struct.pack(">I", len(enc_key)))
        f.write(enc_key)
        f.write(nonce)
        f.write(ct)

def decrypt_file_hybrid(in_path, out_path, private_key_pem):
    blob = open(in_path, "rb").read()
    L = struct.unpack(">I", blob[:4])[0]
    enc_key = blob[4:4+L]
    nonce = blob[4+L:4+L+NONCE_SIZE]
    ct = blob[4+L+NONCE_SIZE:]
    priv = serialization.load_pem_private_key(private_key_pem, password=None, backend=default_backend())
    aes_key = priv.decrypt(
        enc_key,
        asym_padding.OAEP(
            mgf=asym_padding.MGF1(hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    aes = AESGCM(aes_key)
    pt = aes.decrypt(nonce, ct, None)
    open(out_path, "wb").write(pt)

# ---------------------
# ChaCha20-Poly1305
# ---------------------
def chacha20_encrypt(in_path, out_path, key):
    nonce = secrets.token_bytes(NONCE_SIZE)
    pt = open(in_path, "rb").read()
    ct = ChaCha20Poly1305(key).encrypt(nonce, pt, None)
    open(out_path, "wb").write(nonce + ct)

def chacha20_decrypt(in_path, out_path, key):
    blob = open(in_path, "rb").read()
    nonce = blob[:NONCE_SIZE]
    ct = blob[NONCE_SIZE:]
    pt = ChaCha20Poly1305(key).decrypt(nonce, ct, None)
    open(out_path, "wb").write(pt)

# ---------------------
# AES-CBC (PKCS7)
# ---------------------
def pkcs7_pad(data):
    pad_len = 16 - (len(data) % 16)
    return data + bytes([pad_len] * pad_len)

def pkcs7_unpad(data):
    if not data:
        raise ValueError("Empty data for unpad")
    pad = data[-1]
    if pad < 1 or pad > 16:
        raise ValueError("Invalid padding")
    if data[-pad:] != bytes([pad]) * pad:
        raise ValueError("Invalid padding or corrupted data")
    return data[:-pad]

def aes_cbc_encrypt(in_path, out_path, key):
    iv = secrets.token_bytes(IV_SIZE)
    data = pkcs7_pad(open(in_path, "rb").read())
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    enc = encryptor.update(data) + encryptor.finalize()
    open(out_path, "wb").write(iv + enc)

def aes_cbc_decrypt(in_path, out_path, key):
    blob = open(in_path, "rb").read()
    iv = blob[:IV_SIZE]
    ct = blob[IV_SIZE:]
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    dec = decryptor.update(ct) + decryptor.finalize()
    open(out_path, "wb").write(pkcs7_unpad(dec))

# ---------------------
# ONION ENCRYPTION (3-Layer)
# Order: Input -> [RSA-Hybrid] -> [ChaCha20] -> [AES-CBC] -> Output
# ---------------------
def onion_encrypt_3layer(in_file, out_file, pub_key_pem, chacha_key, aes_key):
    temp_1 = "temp_onion_layer_1.tmp"
    temp_2 = "temp_onion_layer_2.tmp"
    
    print("[*] Layer 1: Applying RSA Hybrid Encryption (Core)...")
    encrypt_file_hybrid(in_file, temp_1, pub_key_pem)
    
    print("[*] Layer 2: Applying ChaCha20 Poly1305 (Middle)...")
    chacha20_encrypt(temp_1, temp_2, chacha_key)
    
    print("[*] Layer 3: Applying AES-CBC (Skin)...")
    aes_cbc_encrypt(temp_2, out_file, aes_key)
    
    # Cleanup temp files
    if os.path.exists(temp_1): os.remove(temp_1)
    if os.path.exists(temp_2): os.remove(temp_2)
    print(f"[SUCCESS] Onion Encryption Complete! Output: {out_file}")

def onion_decrypt_3layer(in_file, out_file, priv_key_pem, chacha_key, aes_key):
    # Reverse Order: Input -> [AES-CBC] -> [ChaCha20] -> [RSA-Hybrid] -> Output
    temp_1 = "temp_onion_delayer_1.tmp"
    temp_2 = "temp_onion_delayer_2.tmp"
    
    print("[*] Layer 1 (Outer): Peeling AES-CBC...")
    aes_cbc_decrypt(in_file, temp_1, aes_key)
    
    print("[*] Layer 2 (Middle): Peeling ChaCha20...")
    chacha20_decrypt(temp_1, temp_2, chacha_key)
    
    print("[*] Layer 3 (Core): Peeling RSA Hybrid...")
    decrypt_file_hybrid(temp_2, out_file, priv_key_pem)
    
    # Cleanup
    if os.path.exists(temp_1): os.remove(temp_1)
    if os.path.exists(temp_2): os.remove(temp_2)
    print(f"[SUCCESS] Onion Decryption Complete! Recovered: {out_file}")

# ---------------------
# CLI helpers
# ---------------------
def cli_embed_image(a):
    inp = a.in_file
    out = a.out_file or "cover.png"
    priv = a.priv
    if not os.path.isfile(inp):
        raise FileNotFoundError(f"Image not found: {inp}")
    data = open(priv, "rb").read()
    embed_bytes_in_image(inp, out, data)
    print(f"[+] Embedded {priv} into image {out}")

def cli_embed_text(a):
    inp = a.in_file
    priv = a.priv
    if not os.path.isfile(inp):
        raise FileNotFoundError(f"Text not found: {inp}")
    data = open(priv, "rb").read()
    with open(inp, "ab") as f:
        f.write(b"\n" + b"MTP_TXT_TRAILER_v1\n" + struct.pack(">I", len(data)) + data)
    print(f"[+] Appended {priv} to text file {inp}")

def cli_embed_pdf(a):
    inp = a.in_file
    out = a.out_file or "out.pdf"
    priv = a.priv
    data = open(priv, "rb").read()
    embed_key_in_pdf(inp, out, data)

def cli_extract_image(a):
    inp = a.in_file
    out = a.out_file or "extracted.privenc"
    data = extract_bytes_from_image(inp)
    open(out, "wb").write(data)
    print(f"[+] Extracted data to {out}")

def cli_extract_text(a):
    inp = a.in_file
    out = a.out_file or "extracted.privenc"
    data = open(inp, "rb").read()
    marker = b"MTP_TXT_TRAILER_v1\n"
    idx = data.rfind(marker)
    if idx == -1:
        raise ValueError("No MTP text trailer found in file")
    size_offset = idx + len(marker)
    if size_offset + 4 > len(data):
        raise ValueError("Corrupted text trailer (missing length)")
    key_len = struct.unpack(">I", data[size_offset:size_offset+4])[0]
    key_start = size_offset + 4
    key_end = key_start + key_len
    if key_end > len(data):
        raise ValueError("Corrupted text trailer (length exceeds file size)")
    key_data = data[key_start:key_end]
    open(out, "wb").write(key_data)
    print(f"[+] Extracted data to {out}")

def cli_extract_pdf(a):
    inp = a.in_file
    out = a.out_file or "extracted.privenc"
    key_data = extract_key_from_pdf(inp)
    open(out, "wb").write(key_data)
    print(f"[+] Extracted data to {out}")

def cli_onion(a):
    mode = a.mode # 'enc' or 'dec'
    in_file = a.in_file
    out_file = a.out_file
    
    # Check keys exist
    if not os.path.isfile(a.rsa_key):
        raise FileNotFoundError(f"RSA Key file missing: {a.rsa_key}")
    if not os.path.isfile(a.chacha_key):
        raise FileNotFoundError(f"ChaCha Key file missing: {a.chacha_key}")
    if not os.path.isfile(a.aes_key):
        raise FileNotFoundError(f"AES Key file missing: {a.aes_key}")
        
    chacha_k_bytes = open(a.chacha_key, "rb").read()
    aes_k_bytes = open(a.aes_key, "rb").read()
    
    if mode == 'enc':
        # RSA Key is Public Key
        pub_pem = open(a.rsa_key, "rb").read()
        onion_encrypt_3layer(in_file, out_file, pub_pem, chacha_k_bytes, aes_k_bytes)
    else:
        # RSA Key is Encrypted Private Key
        if not a.password:
            raise ValueError("Password required for RSA private key decryption")
        priv_bytes = decrypt_private_key_with_password(a.rsa_key, a.password)
        onion_decrypt_3layer(in_file, out_file, priv_bytes, chacha_k_bytes, aes_k_bytes)

# NEW: Generate ALL keys for Onion
def cli_gen_onion_keys(a):
    print("--- Generating ALL Keys for Onion Encryption ---")
    
    # 1. RSA
    print(f"[*] Generating RSA Keypair ({RSA_KEY_SIZE} bits)...")
    priv, pub = gen_rsa_keypair()
    pub_path = ensure_output_extension(a.rsa_pub_out, ".pem")
    priv_path = ensure_output_extension(a.rsa_priv_out, ".privenc")
    
    open(pub_path, "wb").write(export_public_key_pem(pub))
    enc_priv = encrypt_private_key_with_password(export_private_key_bytes(priv), a.password)
    open(priv_path, "wb").write(enc_priv)
    print(f"    [+] RSA Public:  {pub_path}")
    print(f"    [+] RSA Private: {priv_path}")
    
    # 2. ChaCha
    print("[*] Generating ChaCha20 Key (32 bytes)...")
    cha_path = ensure_output_extension(a.chacha_out, ".key")
    cha_key = secrets.token_bytes(32)
    open(cha_path, "wb").write(cha_key)
    print(f"    [+] ChaCha Key:  {cha_path}")
    
    # 3. AES
    print("[*] Generating AES-CBC Key (32 bytes)...")
    aes_path = ensure_output_extension(a.aes_out, ".key")
    aes_key = secrets.token_bytes(32)
    open(aes_path, "wb").write(aes_key)
    print(f"    [+] AES Key:     {aes_path}")
    
    print("\n[SUCCESS] All keys generated successfully! You are ready for Onion Encryption.")

# ---------------------
# Command Functions
# ---------------------
def cli_genkeys(a):
    priv, pub = gen_rsa_keypair()
    a.pub_out = ensure_output_extension(a.pub_out, ".pem")
    a.priv_out = ensure_output_extension(a.priv_out, ".privenc")
    print("[*] Note: private key encrypted and saved with .privenc extension.")
    open(a.pub_out, "wb").write(export_public_key_pem(pub))
    enc_priv = encrypt_private_key_with_password(export_private_key_bytes(priv), a.password)
    open(a.priv_out, "wb").write(enc_priv)
    print(f"[+] RSA keys generated:\n    Public Key -> {a.pub_out}\n    Encrypted Private Key -> {a.priv_out}")

def cli_encrypt(a):
    a.in_file = ensure_input_extension(a.in_file, ".File")
    a.out_file = ensure_output_extension(a.out_file, ".encf")
    pub = open(a.pub, "rb").read()
    encrypt_file_hybrid(a.in_file, a.out_file, pub)
    print("[+] File encrypted:", a.out_file)

def cli_decrypt(a):
    a.in_file = ensure_input_extension(a.in_file, ".encf")
    a.out_file = ensure_output_extension(a.out_file, ".decf")
    a.enc_priv = ensure_input_extension(a.enc_priv, ".privenc")
    print(f"[*] Using encrypted private key: {a.enc_priv}")
    priv_bytes = decrypt_private_key_with_password(a.enc_priv, a.password)
    decrypt_file_hybrid(a.in_file, a.out_file, priv_bytes)
    print("[+] File decrypted successfully:", a.out_file)

def cli_chacha(a):
    c = a.choice
    if c == "1":
        key = secrets.token_bytes(32)
        open("chacha.key", "wb").write(key)
        print("[+] ChaCha key generated: chacha.key")
    elif c == "2":
        key_path = a.key_file or "chacha.key"
        if not os.path.isfile(key_path):
             print(f"[!] Error: Key file '{key_path}' not found.")
             return
        key = open(key_path, "rb").read()
        chacha20_encrypt(a.in_file or "input.txt", a.out_file or "encrypted.chacha", key)
        print("[+] File encrypted.")
    elif c == "3":
        key_path = a.key_file or "chacha.key"
        if not os.path.isfile(key_path):
             print(f"[!] Error: Key file '{key_path}' not found.")
             return
        key = open(key_path, "rb").read()
        chacha20_decrypt(a.in_file or "encrypted.chacha", a.out_file or "decrypted.txt", key)
        print("[+] File decrypted.")
    elif c == "4":
        key_path = a.key_file or "chacha.key"
        if not os.path.isfile(key_path):
             print(f"[!] Error: Key file '{key_path}' not found.")
             return
        key = open(key_path, "rb").read()
        embed_bytes_in_image(a.in_file or "cover.png", a.out_file or "chacha_hidden.png", key)
        print("[+] Key hidden in image.")
    elif c == "5":
        key = extract_bytes_from_image(a.in_file or "chacha_hidden.png")
        open(a.out_file or "chacha_extracted.key", "wb").write(key)
        print("[+] Key extracted from image.")
    else:
        print("Invalid choice")

def cli_aescbc(a):
    c = a.choice
    if c == "1":
        key = secrets.token_bytes(32)
        open("aes.key", "wb").write(key)
        print("[+] AES key generated: aes.key")
    elif c == "2":
        key_path = a.key_file or "aes.key"
        if not os.path.isfile(key_path):
             print(f"[!] Error: Key file {key_path} not found.")
             return
        key = open(key_path, "rb").read()
        aes_cbc_encrypt(a.in_file or "input.txt", a.out_file or "encrypted.aes", key)
        print("[+] File encrypted.")
    elif c == "3":
        key_path = a.key_file or "aes.key"
        if not os.path.isfile(key_path):
             print(f"[!] Error: Key file {key_path} not found.")
             return
        key = open(key_path, "rb").read()
        aes_cbc_decrypt(a.in_file or "encrypted.aes", a.out_file or "decrypted.txt", key)
        print("[+] File decrypted.")
    elif c == "4":
        key_path = a.key_file or "aes.key"
        if not os.path.isfile(key_path):
             print(f"[!] Error: Key file {key_path} not found.")
             return
        key = open(key_path, "rb").read()
        embed_bytes_in_image(a.in_file or "cover.png", a.out_file or "aes_hidden.png", key)
        print("[+] Key hidden in image.")
    elif c == "5":
        key = extract_bytes_from_image(a.in_file or "aes_hidden.png")
        open(a.out_file or "aes_extracted.key", "wb").write(key)
        print("[+] Key extracted from image.")
    else:
        print("Invalid choice")

# ---------------------
# Main CLI wiring
# ---------------------
def main():
    p = argparse.ArgumentParser(description="MTP Crypto CLI")
    sub = p.add_subparsers()

    s = sub.add_parser("genkeys")
    s.add_argument("--pub-out", required=True)
    s.add_argument("--priv-out", required=True)
    s.add_argument("--password", required=True)
    s.set_defaults(func=cli_genkeys)

    s = sub.add_parser("encrypt-file")
    s.add_argument("--in-file", required=True)
    s.add_argument("--out-file", required=True)
    s.add_argument("--pub", required=True)
    s.set_defaults(func=cli_encrypt)

    s = sub.add_parser("decrypt-file")
    s.add_argument("--in-file", required=True)
    s.add_argument("--out-file", required=True)
    s.add_argument("--enc-priv", required=True)
    s.add_argument("--password", required=True)
    s.set_defaults(func=cli_decrypt)

    # embedding/extract subcommands
    s = sub.add_parser("embed-image")
    s.add_argument("--in", dest="in_file", required=True)
    s.add_argument("--out", dest="out_file", required=False)
    s.add_argument("--priv", dest="priv", required=True)
    s.set_defaults(func=cli_embed_image)

    s = sub.add_parser("embed-text")
    s.add_argument("--in", dest="in_file", required=True)
    s.add_argument("--priv", dest="priv", required=True)
    s.set_defaults(func=cli_embed_text)

    s = sub.add_parser("embed-pdf")
    s.add_argument("--in", dest="in_file", required=True)
    s.add_argument("--out", dest="out_file", required=False)
    s.add_argument("--priv", dest="priv", required=True)
    s.set_defaults(func=cli_embed_pdf)

    s = sub.add_parser("extract-image")
    s.add_argument("--in", dest="in_file", required=True)
    s.add_argument("--out", dest="out_file", required=False)
    s.set_defaults(func=cli_extract_image)

    s = sub.add_parser("extract-text")
    s.add_argument("--in", dest="in_file", required=True)
    s.add_argument("--out", dest="out_file", required=False)
    s.set_defaults(func=cli_extract_text)

    s = sub.add_parser("extract-pdf")
    s.add_argument("--in", dest="in_file", required=True)
    s.add_argument("--out", dest="out_file", required=False)
    s.set_defaults(func=cli_extract_pdf)

    s = sub.add_parser("chacha")
    s.add_argument("--choice", required=True)
    s.add_argument("--in-file", required=False)
    s.add_argument("--out-file", required=False)
    s.add_argument("--key", dest="key_file", required=False)
    s.set_defaults(func=cli_chacha)

    s = sub.add_parser("aescbc")
    s.add_argument("--choice", required=True)
    s.add_argument("--in-file", required=False)
    s.add_argument("--out-file", required=False)
    s.add_argument("--key", dest="key_file", required=False) 
    s.set_defaults(func=cli_aescbc)
    
    # Onion Encryption Parser
    s = sub.add_parser("onion")
    s.add_argument("--mode", required=True, choices=['enc', 'dec'])
    s.add_argument("--in-file", required=True)
    s.add_argument("--out-file", required=True)
    s.add_argument("--rsa-key", required=True)
    s.add_argument("--chacha-key", required=True)
    s.add_argument("--aes-key", required=True)
    s.add_argument("--password", required=False)
    s.set_defaults(func=cli_onion)

    # NEW: Multi-Key Generation Parser
    s = sub.add_parser("gen-onion-keys")
    s.add_argument("--rsa-pub-out", required=True)
    s.add_argument("--rsa-priv-out", required=True)
    s.add_argument("--chacha-out", required=True)
    s.add_argument("--aes-out", required=True)
    s.add_argument("--password", required=True)
    s.set_defaults(func=cli_gen_onion_keys)

    args = p.parse_args()
    if hasattr(args, "func"):
        args.func(args)
    else:
        print("No command provided. Use -h for help.")

if __name__ == "__main__":
    main()