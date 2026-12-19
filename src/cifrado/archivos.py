import os
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

MAGIC_HEADER = b'SEG1'
SALT_SIZE = 16
NONCE_SIZE = 12

def _derive_key(password: str, salt: bytes) -> bytes:
    kdf = Scrypt(
        salt=salt,
        length=32,
        n=2**14,
        r=8,
        p=1,
    )
    return kdf.derive(password.encode('utf-8'))

def encrypt_file(input_path: str, output_path: str, password: str) -> None:
    with open(input_path, 'rb') as f:
        plaintext = f.read()

    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)
    key = _derive_key(password, salt)

    aesgcm = AESGCM(key)
    ciphertext = aesgcm.encrypt(nonce, plaintext, None)

    with open(output_path, 'wb') as f:
        f.write(MAGIC_HEADER + salt + nonce + ciphertext)

def decrypt_file(input_path: str, output_path: str, password: str) -> None:
    with open(input_path, 'rb') as f:
        data = f.read()

    header_len = len(MAGIC_HEADER)
    if len(data) < header_len + SALT_SIZE + NONCE_SIZE or data[:header_len] != MAGIC_HEADER:
        raise ValueError("El archivo no tiene un formato cifrado válido (cabecera SEG1 ausente).")

    offset = header_len
    salt = data[offset:offset + SALT_SIZE]
    offset += SALT_SIZE
    nonce = data[offset:offset + NONCE_SIZE]
    offset += NONCE_SIZE
    ciphertext = data[offset:]

    key = _derive_key(password, salt)
    aesgcm = AESGCM(key)

    try:
        # Descifrar en memoria primero: si la contraseña es incorrecta, falla antes de tocar el disco
        plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    except InvalidTag:
        raise ValueError("Contraseña incorrecta o archivo alterado.")

    with open(output_path, 'wb') as f:
        f.write(plaintext)