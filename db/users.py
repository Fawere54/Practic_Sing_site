import json
import os
import sqlite3

import config


def connect():
    con = sqlite3.connect(config.USERS_DB)
    con.row_factory = sqlite3.Row
    return con


def create_users_db():
    os.makedirs(config.DB_DIR, exist_ok=True)
    path = config.USERS_DB
    if os.path.exists(path):
        con = sqlite3.connect(path)
        cols = [r[1] for r in con.execute('PRAGMA table_info(users)')]
        con.close()
        if cols and 'email' not in cols:
            os.replace(path, path + '.old')
    con = connect()
    con.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            email    TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            history  TEXT NOT NULL DEFAULT '{}'
        )''')
    con.commit()
    con.close()


def add_user(email, password_hash):
    """Возвращает id нового пользователя или None, если почта уже занята."""
    con = connect()
    try:
        cur = con.execute('INSERT INTO users (email, password, history) VALUES (?, ?, ?)',
                          (email, password_hash, '{}'))
        con.commit()
        return cur.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        con.close()


def get_user(email):
    con = connect()
    row = con.execute('SELECT id, email, password FROM users WHERE email = ?', (email,)).fetchone()
    con.close()
    return row


def load_history(uid):
    con = connect()
    row = con.execute('SELECT history FROM users WHERE id = ?', (uid,)).fetchone()
    con.close()
    return json.loads(row['history']) if row else {}


def save_attempt(uid, subject, rows):
    """Дописывает попытку в history; rows = [[id вопроса, "ответ", баллы], ...]. Возвращает номер теста."""
    con = connect()
    hist = json.loads(con.execute('SELECT history FROM users WHERE id = ?', (uid,)).fetchone()['history'])
    tests = hist.setdefault(subject, {})
    num = max((int(k) for k in tests), default=0) + 1
    tests[str(num)] = rows
    con.execute('UPDATE users SET history = ? WHERE id = ?', (json.dumps(hist, ensure_ascii=False), uid))
    con.commit()
    con.close()
    return num


def recent_results(uid, subject, limit):
    """Последние тесты: [{'num': '3', 'score': '72.5', 'max': '100'}, ...], новые сверху.
    Новые попытки хранят баллы дробными числами (5.0, 1.7), старые - целыми 1/0 (по баллу за задание):
    старые приводятся к той же шкале умножением на POINTS_PER_TASK."""
    tests = load_history(uid).get(subject, {})
    out = []
    for k in sorted(tests, key=int, reverse=True)[:limit]:
        rows = tests[k]
        pts = [r[2] * config.POINTS_PER_TASK if isinstance(r[2], int) else r[2] for r in rows]
        out.append({'num': k, 'score': config.fmt_points(sum(pts)),
                    'max': config.fmt_points(len(rows) * config.POINTS_PER_TASK)})
    return out


if __name__ == '__main__':
    create_users_db()
    print('Готово:', config.USERS_DB)
