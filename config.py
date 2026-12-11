import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.join(BASE_DIR, 'db')
THEORY_DIR = os.path.join(BASE_DIR, 'theory')            # сюда можно класть файлы теории (teoriya_*.txt)

USERS_DB = os.path.join(DB_DIR, 'users.db')              # база пользователей (создаётся сама)
SECRET_KEY_FILE = os.path.join(BASE_DIR, 'secret.key')   # ключ для сессий (создаётся сам)

# Порядок показа вопросов: цифры - значения 3-го столбца (type) в базе вопросов
PATTERN = '11111111112224436655'
RECENT_LIMIT = 5                                         # сколько последних тестов показывать по каждому предмету

# Предметы. title - название на сайте и ключ в истории пользователя (history в users.db).
# files - возможные имена файла базы вопросов (ищется в db/, в папке проекта и в uploads).
# theory - возможные имена файла теории (ищется в theory/, в папке проекта и в uploads).
# Чтобы у предмета был свой порядок вопросов, добавьте ключ 'pattern': '...'.
SUBJECTS = {
    'biology':   {'title': 'Биология',        'files': ('db/biology_questions.db', 'db/biology.db'),
                  'theory': ('theory/teoriya_biologiya.txt',)},
    'chemistry': {'title': 'Химия',           'files': ('db/chemistry_questions.db', 'db/chemistry.db'),
                  'theory': ('theory/teoriya_himiya.txt',)},
    'geography': {'title': 'География',       'files': ('db/geography.db', 'db/geography_questions.db'),
                  'theory': ('theory/teoriya_geografiya.txt',)},
    'physics':   {'title': 'Физика',          'files': ('db/physics.db', 'db/physics_questions.db'),
                  'theory': ('theory/teoriya_fizika.txt',)},
    'russian':   {'title': 'Русский язык',    'files': ('db/russian.db', 'db/russian_questions.db'),
                  'theory': ('theory/teoriya_russkiy_yazyk.txt',)},
}


POINTS_PER_TASK = 5                                      # максимум баллов за одно задание


def fmt_points(x):
    """Баллы для показа: 5.0 -> '5', 1.6667 -> '1.7'."""
    return '%g' % round(float(x), 1)


def pattern_of(key):
    return SUBJECTS[key].get('pattern', PATTERN)


def find_questions_db(key):
    """Путь к базе вопросов предмета или None. Ищет: переменная QUESTIONS_DB_<КЛЮЧ>, db/, папка проекта, uploads."""
    env = os.environ.get('QUESTIONS_DB_' + key.upper())
    if key == 'biology':
        env = env or os.environ.get('QUESTIONS_DB')
    if env and os.path.exists(env):
        return os.path.abspath(env)
    folders = (DB_DIR, BASE_DIR, os.path.join(BASE_DIR, '..', '..', 'uploads'))
    for folder in folders:
        for name in SUBJECTS[key]['files']:
            path = os.path.join(folder, name)
            if os.path.exists(path):
                return os.path.abspath(path)
    return None


def find_theory_file(key):
    """Путь к txt-файлу теории предмета или None. Ищет: theory/, папка проекта, db/, uploads."""
    folders = (THEORY_DIR, BASE_DIR, DB_DIR, os.path.join(BASE_DIR, '..', '..', 'uploads'))
    for folder in folders:
        for name in SUBJECTS[key].get('theory', ()):
            path = os.path.join(folder, name)
            if os.path.exists(path):
                return os.path.abspath(path)
    return None


def get_secret_key():
    if not os.path.exists(SECRET_KEY_FILE):
        with open(SECRET_KEY_FILE, 'wb') as f:
            f.write(os.urandom(32))
    with open(SECRET_KEY_FILE, 'rb') as f:
        return f.read()
