import sqlite3

DB_NAME = "users.db"

def get_conn():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()

def create_user(username, password_hash):
    try:
        conn = get_conn()
        c = conn.cursor()
        c.execute("INSERT INTO users(username,password) VALUES(?,?)",
                  (username, password_hash))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

def get_user(username):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT id,username,password FROM users WHERE username=?",(username,))
    user = c.fetchone()
    conn.close()
    return user
