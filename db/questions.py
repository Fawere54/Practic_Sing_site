import json
import random
import sqlite3
from collections import Counter

import config


def _connect(key):
    path = config.find_questions_db(key)
    if not path:
        raise FileNotFoundError('Не найдена база вопросов: ' + key)
    return sqlite3.connect(path)


def pick_test(key):
    """Случайно выбирает id вопросов предмета; порядок типов задан паттерном (config.PATTERN)."""
    pattern = config.pattern_of(key)
    need = Counter(int(c) for c in pattern)
    con = _connect(key)
    pools = {}
    try:
        for qtype, count in need.items():
            ids = [r[0] for r in con.execute('SELECT id FROM questions WHERE type = ?', (qtype,))]
            pools[qtype] = random.sample(ids, count)
    finally:
        con.close()
    return [pools[int(c)].pop() for c in pattern]


def get_questions(key, ids):
    """Возвращает вопросы (словари) в том же порядке, что и ids."""
    con = _connect(key)
    result = []
    for qid in ids:
        r = con.execute('SELECT id, question, type, options, answers FROM questions WHERE id = ?',
                        (qid,)).fetchone()
        result.append({'id': r[0], 'text': r[1], 'type': r[2],
                       'options': json.loads(r[3]), 'answers': json.loads(r[4])})
    con.close()
    return result
