import sqlite3
from hashlib import md5


def create_database():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute(
        """CREATE TABLE IF NOT EXISTS users (
            id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        );"""
    )

    conn.commit()
    conn.close()


def register_user(username: str, password: str, email: str) -> str | None:
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    try:
        cur.execute(
            "INSERT INTO users (username, password, email) VALUES (?, ?, ?)",
            (username, md5(password.encode()).hexdigest(), email),
        )
    except sqlite3.IntegrityError:
        conn.close()
        return "Пользователь уже существует в системе"

    conn.commit()
    conn.close()
    return None


def auth_user(username: str, password: str) -> dict:
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    o = cur.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if o is None:
        return {"success": False, "message": "Пользователь с таким именем не найден"}

    if md5(password.encode()).hexdigest() != o[2]:
        return {"success": False, "message": "Введенный пароль не верен"}

    return {"success": True, "message": ""}


if __name__ == "__main__":
    print(auth_user("ы", ""))
