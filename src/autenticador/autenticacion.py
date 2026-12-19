import os
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HASH_PATH = os.path.join(BASE_DIR, 'master_hash.key')

def existe_clave_maestra() -> bool:
    """Verifica si ya se registró una clave maestra."""
    if not os.path.exists(HASH_PATH):
        return False
    with open(HASH_PATH, 'r', encoding='utf-8') as f:
        return bool(f.read().strip())

def registrar_clave_maestra(password: str) -> None:
    """Genera el hash PBKDF2-SHA256 con salt y lo guarda en disco."""
    if len(password) < 6:
        raise ValueError("La clave maestra debe tener al menos 6 caracteres.")
    password_hash = generate_password_hash(password, method='pbkdf2:sha256', salt_length=16)
    with open(HASH_PATH, 'w', encoding='utf-8') as f:
        f.write(password_hash)

def verificar_clave_maestra(password: str) -> bool:
    """Compara la contraseña ingresada contra el hash almacenado."""
    if not existe_clave_maestra() or not password:
        return False
    with open(HASH_PATH, 'r', encoding='utf-8') as f:
        stored_hash = f.read().strip()
    return check_password_hash(stored_hash, password)