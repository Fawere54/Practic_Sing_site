# -*- coding: utf-8 -*-
from flask import Blueprint, flash, redirect, render_template, request, session, url_for

import config
from db import questions, users
from dicts.texts import HINTS, MESSAGES
from services import quiz

bp = Blueprint('test', __name__)


def _subject():
    key = session.get('subject', 'biology')
    return key if key in config.SUBJECTS else 'biology'


@bp.post('/start')
def start():
    key = request.form.get('subject', '')
    if key not in config.SUBJECTS:
        return redirect(url_for('home.index'))
    try:
        ids = questions.pick_test(key)
    except (FileNotFoundError, ValueError):
        flash(MESSAGES['no_questions'])
        return redirect(url_for('home.index'))
    session['subject'] = key
    session['test'] = ids
    return redirect(url_for('test.show'))


@bp.get('/test')
def show():
    ids = session.get('test')
    if not ids:
        return redirect(url_for('home.index'))
    key = _subject()
    view = quiz.make_view(questions.get_questions(key, ids))
    return render_template('test.html', questions=view, hints=HINTS,
                           subject_title=config.SUBJECTS[key]['title'])


@bp.post('/finish')
def finish():
    ids = session.pop('test', None)
    key = _subject()
    session.pop('subject', None)
    if not ids:
        return redirect(url_for('home.index'))
    title = config.SUBJECTS[key]['title']
    qs = questions.get_questions(key, ids)
    review, rows, score = [], [], 0.0
    for i, q in enumerate(qs):
        share, user_answer, right = quiz.check(q, request.form, i)
        points = round(share * config.POINTS_PER_TASK, 1)   # например 1/3 * 5 = 1.7
        score += points
        rows.append([q['id'], user_answer, points])
        review.append({'text': q['text'], 'share': share, 'points': config.fmt_points(points),
                       'user': user_answer, 'right': right})
    saved = None
    uid = session.get('user_id')
    if uid:
        saved = users.save_attempt(uid, title, rows)
    return render_template('result.html', score=config.fmt_points(score),
                           max_score=config.fmt_points(len(qs) * config.POINTS_PER_TASK),
                           max_task=config.fmt_points(config.POINTS_PER_TASK), review=review,
                           saved=saved, subject_title=title)
