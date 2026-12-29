# -------------------------------------------------------------
# -----------------------   M T P   ---------------------------
# -------------------------------------------------------------
#   © 2025 MTP - All Rights Reserved
#   Developer: Mehdi Torkman Pari
# -------------------------------------------------------------

import os
import subprocess
import sys

required_packages = [
    "cryptography",
    "Pillow",
    "reportlab",
    "fpdf",
    "pycryptodome",
    "PyPDF2",
    "colorama" 
]

for pkg in required_packages:
    try:
        if pkg == "Pillow":
            import PIL
        elif pkg == "pycryptodome":
            import Crypto
        else:
            __import__(pkg)
    except ImportError:
        print(f"[!] Package '{pkg}' peida nashod. Dar hale nasb...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])

# -------------------------------------------------------------
#   COLOR SETUP
# -------------------------------------------------------------
try:
    from colorama import init, Fore, Style
    init(autoreset=True)
    RED = Fore.RED
    GREEN = Fore.GREEN
    CYAN = Fore.CYAN
    RESET = Style.RESET_ALL
except ImportError:
    RED = ""; GREEN = ""; CYAN = ""; RESET = ""

# -------------------------------------------------------------
#   LOCAL IMPORTS
# -------------------------------------------------------------
try:
    from make_cover import (
        create_cover_image,
        create_text_cover,
        create_pdf_cover
    )
except ImportError:
    print(f"{RED}[!] Error: 'make_cover.py' not found! Please ensure it is in the same folder.{RESET}")
    sys.exit(1)

# -------------------------------------------------------------
#   RUN CRYPTO COMMANDS
# -------------------------------------------------------------
def run_crypto(args):
    python = sys.executable
    cmd = [python, "steg_crypto.py"] + args
    return subprocess.call(cmd)

# -------------------------------------------------------------
#   CLEAR SCREEN
# -------------------------------------------------------------
def clear():
    os.system("cls" if os.name == "nt" else "clear")

def wait():
    input(f"\n{CYAN}Press ENTER ...{RESET}")

# -------------------------------------------------------------
#   MAIN MENU (COLORIZED)
# -------------------------------------------------------------
def menu_main():
    raw_logo = """
███╗   ███╗████████╗██████╗
████╗ ████║╚══██╔══╝██╔══██╗
██╔████╔██║   ██║   ██████╔╝   M T P
██║╚██╔╝██║   ██║   ██╔═══╝
██║ ╚═╝ ██║   ██║   ██║
╚═╝     ╚═╝   ╚═╝   ╚═╝
"""
    colored_logo = raw_logo.replace("█", f"{GREEN}█{RESET}")
    

    borders = ["╗", "╔", "╝", "╚", "║", "═"]
    for char in borders:
        colored_logo = colored_logo.replace(char, f"{RED}{char}{RESET}")

    print(colored_logo)
    print("-" * 60)
    print(f"1) {GREEN}RSA + AES-GCM Hybrid Crypto{RESET}    -> Ramznegarie Hybrid (Amniat bala)")
    print(f"2) {GREEN}ChaCha20-Poly1305{RESET}              -> Ramznegarie sorat bala (Google Std)")
    print(f"3) {GREEN}AES-CBC{RESET}                        -> Ramznegarie Classic (Block Cipher)")
    print(f"4) {GREEN}Onion Encryption (3-Layers){RESET}    -> Ramznegarie 3 laye (RSA->ChaCha->AES)")
    print(f"0) {RED}Exit{RESET}")
    print("-" * 60)

# -------------------------------------------------------------
#   RSA MENU
# -------------------------------------------------------------
def menu_rsa():
    print(f"""
{CYAN}=== RSA + AES-GCM Hybrid Crypto ==={RESET}
1) Generate RSA Keypair           -> Sakhtane kelid haye Public va Private
2) Encrypt File (Hybrid)          -> Ghofl kardane file ba Public Key
3) Decrypt File                   -> Baz kardane file ba Private Key
4) Hide Encrypted Private Key     -> Makhfi kardane Private Key
5) Extract Encrypted Private Key  -> Biron keshidane Private Key
0) Back
""")

# -------------------------------------------------------------
#   ChaCha MENU
# -------------------------------------------------------------
def menu_chacha():
    print(f"""
{CYAN}=== ChaCha20-Poly1305 ==={RESET}
1) Generate Key                 -> Sakhtane yek kelid e 32-byte jadid
2) Encrypt File                 -> Ghofl kardane file ba kelid e ChaCha
3) Decrypt File                 -> Baz kardane file ba hamon kelid
4) Hide Symmetric Key           -> Ghayam kardane kelid ChaCha
5) Extract Symmetric Key        -> Peyda kardane kelid
0) Back
""")

# -------------------------------------------------------------
#   AES-CBC MENU
# -------------------------------------------------------------
def menu_aescbc():
    print(f"""
{CYAN}=== AES-CBC ==={RESET}
1) Generate Key                 -> Sakhtane yek kelid e 32-byte jadid
2) Encrypt File                 -> Ghofl kardane file ba estandard e AES-CBC
3) Decrypt File                 -> Baz kardane file ba hamon kelid
4) Hide Symmetric Key           -> Ghayam kardane kelid AES
5) Extract Symmetric Key        -> Peyda kardane kelid
0) Back
""")

# -------------------------------------------------------------
#   ONION MENU (UPDATED)
# -------------------------------------------------------------
def menu_onion():
    print(f"""
{RED}=== ONION SUPER ENCRYPTION SUITE ==={RESET}
Structure: [File] -> {GREEN}RSA{RESET} -> {GREEN}ChaCha20{RESET} -> {GREEN}AES-CBC{RESET} -> [OnionFile]

1) GENERATE ALL KEYS              -> Sakhtane har 3 kelid ba yek click
2) Encrypt File (Create Onion)    -> Ghofl kardane 3 laye
3) Decrypt File (Peel Onion)      -> Baz kardane file 3 laye
4) Hide Keys (Steganography)      -> Makhfi kardane kelid ha
5) Extract Keys (Steganography)   -> Biron keshidane kelid ha
0) Back
""")

# -------------------------------------------------------------
#   HIDE KEY MENU (Shared Logic)
# -------------------------------------------------------------
def hide_key(key_label="key"):
    while True:
        clear()
        print(f"""
{CYAN}=== Hide {key_label} ==={RESET}
1) Hide in Image (.png/.jpg)   -> LSB Steganography inside Pixels
2) Hide in TXT (.txt)          -> Append to Text File
3) Hide in PDF (.pdf)          -> Append to PDF File
0) Back
""")
        choice = input("Select (0-3): ").strip()
        if choice == "0":
            break

        if choice == "1":
            print("""
1) Use existing image          -> Az ye aks ke dari estefade kon
2) Create blank 500x500 white  -> Ye aks e sefid e khali besaz
""")
            c = input("Select (1-2): ").strip()
            if c == "1":
                img = input("Cover image file: ").strip()
                if not os.path.isfile(img):
                    print(f"{RED}[!] Image peida nashod.{RESET}")
                    wait()
                    continue
            else:
                img = "blank_cover.png"
                print("[*] Sakht image sefid 500x500 ...")
                create_cover_image(None, img, None)

            out_file = input("Output image name (e.g. cover.png): ").strip() or "cover.png"
            key_file = input(f"Select {key_label} file to hide: ").strip()
            if not os.path.isfile(key_file):
                 print(f"{RED}[!] Key file not found.{RESET}"); wait(); continue
            run_crypto(["embed-image", "--in", img, "--out", out_file, "--priv", key_file])
            wait()

        elif choice == "2":
            print("""
1) Use existing TXT              -> Az ye file matni ke dari estefade kon
2) Create blank TXT              -> Ye file matni e alaki (Filler) besaz
""")
            c = input("Select (1-2): ").strip()
            if c == "1":
                txt = input("TXT file: ").strip()
                if not os.path.isfile(txt):
                    print(f"{RED}[!] TXT peida nashod.{RESET}")
                    wait()
                    continue
            else:
                txt = "cover.txt"
                create_text_cover(txt, None)

            key_file = input(f"Select {key_label} file to hide: ").strip()
            if not os.path.isfile(key_file):
                 print(f"{RED}[!] Key file not found.{RESET}"); wait(); continue
            run_crypto(["embed-text", "--in", txt, "--priv", key_file])
            wait()

        elif choice == "3":
            print("""
1) Use existing PDF              -> Az ye PDF ke dari estefade kon
2) Create blank PDF              -> Ye PDF e alaki (Filler) besaz
""")
            c = input("Select (1-2): ").strip()
            if c == "1":
                pdf = input("PDF file: ").strip()
                if not os.path.isfile(pdf):
                    print(f"{RED}[!] PDF peida nashod.{RESET}")
                    wait()
                    continue
            else:
                pdf = "cover.pdf"
                create_pdf_cover(pdf, None)

            out_file = input("Output PDF name (e.g. out.pdf): ").strip() or "out.pdf"
            key_file = input(f"Select {key_label} file to hide: ").strip()
            if not os.path.isfile(key_file):
                 print(f"{RED}[!] Key file not found.{RESET}"); wait(); continue
            run_crypto(["embed-pdf", "--in", pdf, "--out", out_file, "--priv", key_file])
            wait()

# -------------------------------------------------------------
#   EXTRACT KEY MENU (Shared Logic)
# -------------------------------------------------------------
def extract_key_ui(default_out_name="extracted.key"):
    print(f"""
{CYAN}From which file type?{RESET}
1) Image (.png)
2) Text (.txt)
3) PDF (.pdf)
""")
    t = input("Select: ").strip()
    cover = input("Input Cover file (File havi e kelid): ").strip()
    if not os.path.isfile(cover):
        print(f"{RED}[!] File peida nashod.{RESET}"); return

    out = input(f"Output Key filename [{default_out_name}]: ").strip() or default_out_name
    
    if t == "1": run_crypto(["extract-image", "--in", cover, "--out", out])
    elif t == "2": run_crypto(["extract-text", "--in", cover, "--out", out])
    elif t == "3": run_crypto(["extract-pdf", "--in", cover, "--out", out])
    else: print("Invalid selection.")

# -------------------------------------------------------------
#   MAIN LOOP
# -------------------------------------------------------------
def run():
    while True:
        clear()
        menu_main()
        sel = input(f"{CYAN}Select (0-4): {RESET}").strip()

# -------------------------------------------------------------
#   RSA
# -------------------------------------------------------------
        if sel == "1":
            while True:
                clear()
                menu_rsa()
                r = input("Select: ").strip()
                if r == "0": break
                elif r == "1":
                    pub = input("Public key name (.pubpem): ") or "pubkey.pubpem"
                    priv = input("Private key name (.privenc): ") or "privkey.privenc"
                    pwd = input("Set Password for Private Key: ")
                    run_crypto(["genkeys", "--pub-out", pub, "--priv-out", priv, "--password", pwd])
                    wait()
                elif r == "2":
                    inf = input("File baraye encrypt: ").strip()
                    if not inf or not os.path.isfile(inf):
                        print(f"{RED}[!] File peida nashod.{RESET}"); wait(); continue
                    outf = input("Output encrypted file: ").strip() or (os.path.splitext(inf)[0]+".encf")
                    pub = input("Public key (.pubpem): ") or "pubkey.pubpem"
                    run_crypto(["encrypt-file", "--in-file", inf, "--out-file", outf, "--pub", pub])
                    wait()
                elif r == "3":
                    encf = input("File encrypt shode: ").strip()
                    if not encf or not os.path.isfile(encf):
                        print(f"{RED}[!] File peida nashod.{RESET}"); wait(); continue
                    base_name = os.path.splitext(encf)[0]
                    out = input("Decrypted output file: ").strip() or (base_name+"_decrypted"+os.path.splitext(encf)[1])
                    priv = input("Private key (.privenc): ") or "privkey.privenc"
                    pwd = input("Password e Private Key: ")
                    run_crypto(["decrypt-file", "--in-file", encf, "--out-file", out, "--enc-priv", priv, "--password", pwd])
                    wait()
                elif r == "4":
                    hide_key("private key")
                elif r == "5":
                    extract_key_ui("privkey.privenc")
                    wait()

# -------------------------------------------------------------
#   ChaCha
# -------------------------------------------------------------
        elif sel == "2":
            while True:
                clear()
                menu_chacha()
                x = input("Select: ").strip()
                if x == "0": break
                if x == "1": # Gen
                    run_crypto(["chacha", "--choice", "1"])
                    wait()
                elif x == "4": hide_key("ChaCha20 key")
                elif x == "5": 
                    extract_key_ui("chacha.key")
                    wait()
                else:
                    if x in ["2", "3"]:
                        infile = input("File vorudi: ").strip()
                        if not infile or not os.path.isfile(infile):
                            print(f"{RED}[!] File peida nashod.{RESET}"); wait(); continue
                        if x == "2": outfile = input("Output file: ").strip() or (os.path.splitext(infile)[0]+".chacha")
                        else: outfile = input("Output file: ").strip() or (os.path.splitext(infile)[0]+"_decrypted"+os.path.splitext(infile)[1])
                        key_file = input("Key file (.key): ").strip() or "chacha.key"
                        run_crypto(["chacha", "--choice", x, "--in-file", infile, "--out-file", outfile, "--key", key_file])
                    else:
                        run_crypto(["chacha", "--choice", x])
                    wait()

# -------------------------------------------------------------
#   AES-CBC
# -------------------------------------------------------------
        elif sel == "3": # AES-CBC
            while True:
                clear()
                menu_aescbc()
                x = input("Select: ").strip()
                if x == "0": break
                if x == "1": # Gen
                    run_crypto(["aescbc", "--choice", "1"])
                    wait()
                elif x == "4": hide_key("AES-CBC key")
                elif x == "5": 
                    extract_key_ui("aes.key")
                    wait()
                else:
                    if x in ["2", "3"]:
                        infile = input("File vorudi: ").strip()
                        if not infile or not os.path.isfile(infile):
                            print(f"{RED}[!] File peida nashod.{RESET}"); wait(); continue
                        if x == "2": outfile = input("Output file: ").strip() or (os.path.splitext(infile)[0]+".aes")
                        else: outfile = input("Output file: ").strip() or (os.path.splitext(infile)[0]+"_decrypted"+os.path.splitext(infile)[1])
                        key_file = input("Key file (.key): ").strip() or "aes.key"
                        run_crypto(["aescbc", "--choice", x, "--in-file", infile, "--out-file", outfile, "--key", key_file])
                    else:
                        run_crypto(["aescbc", "--choice", x])
                    wait()

# -------------------------------------------------------------
#   ONION
# -------------------------------------------------------------
        elif sel == "4":
            while True:
                clear()
                menu_onion()
                o = input("Select: ").strip()
                if o == "0": break
                
                if o == "1": # GENERATE ALL KEYS
                    print(f"{CYAN}--- Generator e hameye kelid ha ---{RESET}")
                    print("Inja ma 3 ta kelid misazim: RSA (.pubpem/.privenc), ChaCha (.key), AES (.key)")
                    pwd = input("Ye password ghavi baraye Private Key RSA bezan: ").strip()
                    if not pwd:
                        print(f"{RED}Password nemitone khali bashe!{RESET}"); wait(); continue
                    
                    # Defaults
                    rsa_pub = "onion_pub.pem"
                    rsa_priv = "onion_priv.privenc"
                    cha = "onion_chacha.key"
                    aes = "onion_aes.key"
                    
                    run_crypto(["gen-onion-keys", 
                                "--rsa-pub-out", rsa_pub, 
                                "--rsa-priv-out", rsa_priv,
                                "--chacha-out", cha,
                                "--aes-out", aes,
                                "--password", pwd])
                    wait()

                elif o == "2": # ENCRYPT (Updated Logic)
                    inf = input("File baraye encrypt (Har formati): ").strip()
                    if not os.path.isfile(inf):
                        print(f"{RED}File peida nashod!{RESET}"); wait(); continue
                    
                    # --- AUTO EXTENSION LOGIC ---
                    default_out = inf + ".onion"
                    print(f"[*] Pishnahad: Behtar ast khoroji ba pasvand .onion bashad.")
                    outf = input(f"Esme file khoroji [Default: {default_out}]: ").strip()
                    
                    if not outf:
                        outf = default_out
                    
                    if not os.path.splitext(outf)[1]:
                        outf += ".onion"
                        print(f"[*] Pasvand .onion be surate khodkar ezafe shod -> {outf}")
                    # -----------------------------
                    
                    print(f"\n{CYAN}--- Setup e Kelid ha (Enter bezan ta pishfarz entekhab beshe) ---{RESET}")
                    pub = input("RSA Public Key [onion_pub.pem]: ").strip() or "onion_pub.pem"
                    cha = input("ChaCha Key [onion_chacha.key]: ").strip() or "onion_chacha.key"
                    aes = input("AES Key [onion_aes.key]: ").strip() or "onion_aes.key"
                    
                    if not (os.path.isfile(pub) and os.path.isfile(cha) and os.path.isfile(aes)):
                        print(f"{RED}[!] Kelid ha nistand! Aval gozine 1 (GENERATE ALL KEYS) ro bezan.{RESET}"); wait(); continue
                    
                    run_crypto(["onion", "--mode", "enc", "--in-file", inf, "--out-file", outf, 
                                "--rsa-key", pub, "--chacha-key", cha, "--aes-key", aes])
                    wait()
                    
                elif o == "3": # DECRYPT (Updated Logic)
                    print(f"\n{CYAN}--- Entekhab File Ramz Shode ---{RESET}")
                    inf = input("Esme file ramz shode (Har pasvandi, masalan data.onion): ").strip()
                    
                    # Smart check
                    if not os.path.isfile(inf):
                        if os.path.isfile(inf + ".onion"):
                            inf += ".onion"
                            print(f"[*] File '{inf}' peida shod.")
                        else:
                            print(f"{RED}[!] File '{inf}' peida nashod!{RESET}"); wait(); continue
                        
                    outf = input("Esme file khoroji (ba pasvand e asli): ").strip()
                    if not outf: outf = "recovered_file.bin"
                    
                    print(f"\n{CYAN}--- Setup e Kelid ha (Enter bezan ta pishfarz entekhab beshe) ---{RESET}")
                    priv = input("RSA Encrypted Private Key [onion_priv.privenc]: ").strip() or "onion_priv.privenc"
                    pwd  = input("Password e RSA: ").strip()
                    cha  = input("ChaCha Key [onion_chacha.key]: ").strip() or "onion_chacha.key"
                    aes  = input("AES Key [onion_aes.key]: ").strip() or "onion_aes.key"
                    
                    if not (os.path.isfile(priv) and os.path.isfile(cha) and os.path.isfile(aes)):
                         print(f"{RED}[!] Kelid ha peida nashodand.{RESET}"); wait(); continue

                    run_crypto(["onion", "--mode", "dec", "--in-file", inf, "--out-file", outf,
                                "--rsa-key", priv, "--password", pwd, "--chacha-key", cha, "--aes-key", aes])
                    wait()

                elif o == "4": # HIDE KEYS
                    hide_key("Onion Key")
                
                elif o == "5": # EXTRACT KEYS
                    print(f"""
{CYAN}=== Extract Onion Keys ==={RESET}
Kodom kelid ro mikhay estakhraj koni?
1) RSA Private Key (.privenc)
2) ChaCha Key (.key)
3) AES Key (.key)
""")
                    k = input("Select: ").strip()
                    if k == "1":
                        extract_key_ui("onion_priv.privenc")
                    elif k == "2":
                        extract_key_ui("onion_chacha.key")
                    elif k == "3":
                        extract_key_ui("onion_aes.key")
                    else:
                        print(f"{RED}Entekhab eshtebah bod.{RESET}")
                    wait()

        elif sel == "0":
            print(f"{GREEN}Goodbye!{RESET}")
            break

if __name__ == "__main__":
    run()