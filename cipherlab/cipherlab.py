import base64
import hashlib
import os
from getpass import getpass

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.exceptions import InvalidTag



def caesar(text, shift):
    shift = shift % 26
    result = ""
    for ch in text:
        if "A" <= ch <= "Z":
            result += chr((ord(ch) - 65 + shift) % 26 + 65)
        elif "a" <= ch <= "z":
            result += chr((ord(ch) - 97 + shift) % 26 + 97)
        else:
            result += ch

    return result


def b64_encode(text):
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def b64_decode(text):
    return base64.b64decode(text, validate=True).decode("utf-8")

def caesar_brute_force(text):
    for key in range(1, 26):
        print(f"Key {key:2}: {caesar(text, -key)}")


def sha256_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def derive_key(password, salt):
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,              # 32 bytes = 256 bits → AES-256
        salt=salt,
        iterations=600_000,
    )
    return kdf.derive(password.encode("utf-8"))


def aes_encrypt(text, password):
    salt = os.urandom(16)
    nonce = os.urandom(12)
    key = derive_key(password, salt)
    ciphertext = AESGCM(key).encrypt(nonce, text.encode("utf-8"), None)
    return base64.b64encode(salt + nonce + ciphertext).decode("ascii")


def aes_decrypt(token, password):
    data = base64.b64decode(token, validate=True)
    salt, nonce, ciphertext = data[:16], data[16:28], data[28:]
    key = derive_key(password, salt)
    return AESGCM(key).decrypt(nonce, ciphertext, None).decode("utf-8")      


def menu():
    while True:
        print("\n=== CipherLab ===")
        print("1. Caesar encrypt")
        print("2. Caesar decrypt")
        print("3. Base64 encode")
        print("4. Base64 decode")
        print("5. Caesar brute-force attack")
        print("6. SHA-256 hash")
        print("7. Verify text against a hash")
        print("8. AES-256 encrypt")
        print("9. AES-256 decrypt")
        print("0. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "0":
            print("Bye!")
            break
        elif choice in ("1", "2"):
            text = input("Text: ")
            try:
                shift = int(input("Key (number): "))
            except ValueError:
                print("Key must be a number, e.g. 3")
                continue
            if choice == "2":
                shift = -shift
            print("Result:", caesar(text, shift))
        elif choice == "3":
            text = input("Text: ")
            print("Result:", b64_encode(text))
        elif choice == "4":
            text = input("Base64 text: ")
            try:
                print("Result:", b64_decode(text))
            except ValueError:
                print("That is not valid Base64 text")
        elif choice == "5":
            text = input("Encrypted text: ")
            caesar_brute_force(text)
        elif choice == "6":
            text = input("Text: ")
            print("SHA-256:", sha256_hash(text))
        elif choice == "7":
            text = input("Text: ")
            given_hash = input("Hash to compare: ").strip().lower()
            if sha256_hash(text) == given_hash:
                print("✅ Match! The text is unchanged.")
            else:
                print("❌ No match. The text is different or was modified.")
        elif choice == "8":
            text = input("Text: ")
            password = getpass("Password (hidden): ")
            if len(password) < 8:
                print("Use a password with at least 8 characters")
                continue
            print("Encrypted:", aes_encrypt(text, password))
        elif choice == "9":
            token = input("Encrypted text: ").strip()
            password = getpass("Password (hidden): ")
            try:
                print("Decrypted:", aes_decrypt(token, password))
            except (InvalidTag, ValueError):
                print("❌ Wrong password, or the encrypted text was changed")        
        else:
            print("Invalid option, try again")


if __name__ == "__main__":
    menu()