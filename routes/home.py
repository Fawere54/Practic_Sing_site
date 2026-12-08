# -*- coding: utf-8 -*-
from flask import Blueprint, render_template, session

import config
from db import users

bp = Blueprint('home', __name__)


@bp.get('/')
def index():
    uid = session.get('user_id')
    subjects = []
    for key, s in config.SUBJECTS.items():
        subjects.append({
            'key': key,
            'title': s['title'],
            'available': config.find_questions_db(key) is not None,
            'count': len(config.pattern_of(key)),
            'results': users.recent_results(uid, s['title'], config.RECENT_LIMIT) if uid else [],
        })
    return render_template('home.html', subjects=subjects)
