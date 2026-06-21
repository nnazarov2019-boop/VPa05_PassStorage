"""
CLI-обработчик команд для приложения PasswordStorage.
"""

import sys
from getpass import getpass

from database import (
    init_db,
    is_master_password_set,
    get_master_password_hash,
    set_master_password,
    add_entry,
    get_entry,
    list_entries,
    delete_entry,
)
from crypto_utils import hash_master_password, encrypt_password, decrypt_password


def prompt_master_password() -> str:
    """Запрашивает мастер-пароль у пользователя (без эха)."""
    return getpass("Введите мастер-пароль: ")


def authenticate() -> bool:
    """Проверяет мастер-пароль. Возвращает True, если пароль верный."""
    stored_hash = get_master_password_hash()
    if stored_hash is None:
        return False

    password = prompt_master_password()
    return hash_master_password(password) == stored_hash


def cmd_init() -> None:
    """Обработчик: первый запуск — установка мастер-пароля."""
    if is_master_password_set():
        print("Мастер-пароль уже установлен. Используйте другие команды.")
        return

    print("=== Первый запуск ===")
    password = getpass("Придумайте мастер-пароль: ")
    confirm = getpass("Подтвердите мастер-пароль: ")

    if password != confirm:
        print("Ошибка: пароли не совпадают.")
        sys.exit(1)

    if not password:
        print("Ошибка: пароль не может быть пустым.")
        sys.exit(1)

    password_hash = hash_master_password(password)
    set_master_password(password_hash)
    print("Мастер-пароль успешно установлен!")


def cmd_add() -> None:
    """Обработчик: добавить новую запись."""
    if not authenticate():
        print("Ошибка: неверный мастер-пароль.")
        return

    title = input("Название (например, Google): ").strip()
    if not title:
        print("Ошибка: название не может быть пустым.")
        return

    login = input("Логин: ").strip()
    if not login:
        print("Ошибка: логин не может быть пустым.")
        return

    password = getpass("Пароль: ")
    if not password:
        print("Ошибка: пароль не может быть пустым.")
        return

    encrypted = encrypt_password(password)
    add_entry(title, login, encrypted)
    print(f"Запись '{title}' успешно добавлена!")


def cmd_get() -> None:
    """Обработчик: получить пароль по названию."""
    if not authenticate():
        print("Ошибка: неверный мастер-пароль.")
        return

    title = input("Введите название записи: ").strip()
    if not title:
        print("Ошибка: название не может быть пустым.")
        return

    entry = get_entry(title)
    if entry is None:
        print(f"Запись '{title}' не найдена.")
        return

    decrypted = decrypt_password(entry["password"])
    print(f"\nНазвание: {entry['title']}")
    print(f"Логин:    {entry['login']}")
    print(f"Пароль:   {decrypted}")


def cmd_list() -> None:
    """Обработчик: показать список всех записей."""
    if not authenticate():
        print("Ошибка: неверный мастер-пароль.")
        return

    entries = list_entries()
    if not entries:
        print("Нет сохранённых записей.")
        return

    print("\n=== Сохранённые записи ===")
    for i, entry in enumerate(entries, start=1):
        print(f"{i}. {entry['title']} — {entry['login']}")


def cmd_delete() -> None:
    """Обработчик: удалить запись по названию."""
    if not authenticate():
        print("Ошибка: неверный мастер-пароль.")
        return

    title = input("Введите название записи для удаления: ").strip()
    if not title:
        print("Ошибка: название не может быть пустым.")
        return

    if delete_entry(title):
        print(f"Запись '{title}' удалена.")
    else:
        print(f"Запись '{title}' не найдена.")


def cmd_new() -> None:
    """Обработчик: сгенерировать новый пароль (просто выводит сгенерированный пароль)."""
    import secrets
    import string

    length = 16
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    password = "".join(secrets.choice(alphabet) for _ in range(length))
    print(f"Сгенерированный пароль: {password}")


def print_usage() -> None:
    """Выводит справку по командам."""
    print(
        """Использование: python main.py <команда>

Команды:
  init     — первый запуск (установка мастер-пароля)
  add      — добавить новую запись
  get      — получить пароль по названию
  list     — показать список всех записей
  delete   — удалить запись по названию
  new      — сгенерировать новый пароль
  help     — показать эту справку
"""
    )


def main() -> None:
    """Главная функция CLI."""
    init_db()

    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)

    command = sys.argv[1].lower()

    # Если мастер-пароль ещё не установлен, разрешаем только init и help
    if not is_master_password_set() and command not in ("init", "help"):
        print("Мастер-пароль не установлен. Сначала выполните: python main.py init")
        sys.exit(1)

    commands = {
        "init": cmd_init,
        "add": cmd_add,
        "get": cmd_get,
        "list": cmd_list,
        "delete": cmd_delete,
        "new": cmd_new,
        "help": print_usage,
    }

    handler = commands.get(command)
    if handler is None:
        print(f"Неизвестная команда: {command}")
        print_usage()
        sys.exit(1)

    handler()


if __name__ == "__main__":
    main()