# -*- coding: utf-8 -*-
import re

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from db import users
from dicts.texts import MESSAGES

bp = Blueprint('auth', __name__)


def _login(user_id, email):
    session['user_id'] = user_id
    session['email'] = email


EMAIL_RE = re.compile(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$')


@bp.get('/auth')
def page():
    if session.get('user_id'):
        return redirect(url_for('home.index'))
    mode = 'login' if request.args.get('mode') == 'login' else 'register'
    return render_template('auth.html', mode=mode)


@bp.post('/register')
def register():
    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '')
    if not EMAIL_RE.match(email) or len(email) > 100:
        flash(MESSAGES['bad_email'])
    elif len(password) < 4:
        flash(MESSAGES['short_password'])
    else:
        uid = users.add_user(email, generate_password_hash(password))
        if uid is None:
            flash(MESSAGES['email_taken'])
        else:
            _login(uid, email)
            return redirect(url_for('home.index'))
    return redirect(url_for('auth.page', mode='register'))   # ошибка - остаёмся на регистрации


@bp.post('/login')
def login():
    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '')
    row = users.get_user(email)
    if row and check_password_hash(row['password'], password):
        _login(row['id'], row['email'])
        return redirect(url_for('home.index'))
    flash(MESSAGES['bad_login'])
    return redirect(url_for('auth.page', mode='login'))


@bp.post('/logout')
def logout():
    session.clear()
    return redirect(url_for('home.index'))
