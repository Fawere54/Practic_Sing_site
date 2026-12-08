# -*- coding: utf-8 -*-
# Вкладка «Теория»: читает txt-файлы теории и показывает их на сайте.
import re

from flask import Blueprint, abort, render_template

import config

bp = Blueprint('theory', __name__)

SUB_RE = re.compile(r'^\d+\.\d+\.\s')      # подзаголовок вида «1.1. Общие понятия»


def _blocks(lines):
    """Строки раздела -> блоки: подзаголовок (h3), абзац (p), список (ul)."""
    blocks = []
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        if SUB_RE.match(line):
            blocks.append({'type': 'h3', 'text': line})
        elif line.startswith(('- ', '• ', '– ')):
            item = line[2:].strip()
            if blocks and blocks[-1]['type'] == 'ul':
                blocks[-1]['items'].append(item)
            else:
                blocks.append({'type': 'ul', 'items': [item]})
        else:
            blocks.append({'type': 'p', 'text': line})
    return blocks


def load_theory(key):
    """Разбирает файл теории. Разделы в файле оформлены так:
         ====
         1. НАЗВАНИЕ РАЗДЕЛА
         ====
    Возвращает {'title': ..., 'sections': [{'id', 'title', 'blocks'}]} или None."""
    path = config.find_theory_file(key)
    if not path:
        return None
    with open(path, encoding='utf-8-sig') as f:
        lines = f.read().splitlines()

    title = next((l.strip() for l in lines if l.strip()), config.SUBJECTS[key]['title'])

    def is_rule(s):
        s = s.strip()
        return len(s) >= 5 and set(s) == {'='}

    sections = []
    current = None
    i = 0
    while i < len(lines):
        if is_rule(lines[i]) and i + 2 < len(lines) and lines[i + 1].strip() and is_rule(lines[i + 2]):
            current = {'id': 's%d' % (len(sections) + 1), 'title': lines[i + 1].strip(), 'lines': []}
            sections.append(current)
            i += 3
            continue
        if current is not None:
            current['lines'].append(lines[i])
        i += 1

    for s in sections:
        s['blocks'] = _blocks(s.pop('lines'))
    return {'title': title, 'sections': sections}


@bp.get('/theory')
def index():
    subjects = [{'key': k, 'title': s['title'], 'available': config.find_theory_file(k) is not None}
                for k, s in config.SUBJECTS.items()]
    return render_template('theory_index.html', subjects=subjects)


@bp.get('/theory/<key>')
def subject(key):
    if key not in config.SUBJECTS:
        abort(404)
    data = load_theory(key)
    if data is None:
        abort(404)
    return render_template('theory_subject.html', key=key, subject_title=config.SUBJECTS[key]['title'], theory=data)
