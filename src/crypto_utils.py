"""
Модуль для шифрования (Fernet) и хеширования (SHA-256) паролей.
"""

import os
import hashlib
from cryptography.fernet import Fernet

KEY_FILE = ".key"


def generate_key() -> bytes:
    """Генерирует новый ключ Fernet и сохраняет его в файл .key."""
    key = Fernet.generate_key()
    with open(KEY_FILE, "wb") as f:
        f.write(key)
    return key


def load_key() -> bytes:
    """Загружает ключ Fernet из файла .key. Если файла нет — генерирует новый."""
    if not os.path.exists(KEY_FILE):
        return generate_key()
    with open(KEY_FILE, "rb") as f:
        return f.read()


def get_cipher() -> Fernet:
    """Возвращает объект Fernet для шифрования/расшифровки."""
    key = load_key()
    return Fernet(key)


def encrypt_password(password: str) -> str:
    """Шифрует пароль с помощью Fernet и возвращает строку (base64)."""
    cipher = get_cipher()
    return cipher.encrypt(password.encode()).decode()


def decrypt_password(encrypted_password: str) -> str:
    """Расшифровывает пароль из строки (base64) с помощью Fernet."""
    cipher = get_cipher()
    return cipher.decrypt(encrypted_password.encode()).decode()


def hash_master_password(password: str) -> str:
    """Возвращает SHA-256 хеш мастер-пароля."""
    return hashlib.sha256(password.encode()).hexdigest()