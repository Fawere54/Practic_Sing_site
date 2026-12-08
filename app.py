from flask import Flask, session

import config
from db.users import create_users_db
from routes import auth, home, test, theory


def create_app():
    if not any(config.find_questions_db(k) for k in config.SUBJECTS):
        raise SystemExit('Не найдено ни одной базы вопросов: положите файлы *.db в папку db/')
    create_users_db()               # создаём users.db, если её ещё нет

    app = Flask(__name__)
    app.secret_key = config.get_secret_key()

    @app.context_processor
    def inject_user():
        return {'email': session.get('email')}

    app.register_blueprint(home.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(test.bp)
    app.register_blueprint(theory.bp)
    return app


if __name__ == '__main__':
    for key, s in config.SUBJECTS.items():
        print('%s: тесты - %s; теория - %s' % (
            s['title'],
            config.find_questions_db(key) or 'БАЗА НЕ НАЙДЕНА',
            config.find_theory_file(key) or 'ФАЙЛ НЕ НАЙДЕН'))
    print('Пользователи:', config.USERS_DB)
    create_app().run(host='127.0.0.1', port=5000)
