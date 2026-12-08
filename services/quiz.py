# -*- coding: utf-8 -*-
# Подготовка вопросов к показу и проверка ответов.
import random
import re

YES, NO = 'Верно', 'Неверно'
_NUM = re.compile(r'^\s*\d+[.)]\s*')


def shuffled(options):
    opts = list(options)
    if set(opts) == {YES, NO}:   # пару «Верно/Неверно» не перемешиваем
        return [YES, NO]
    random.shuffle(opts)
    return opts


def tf_parts(q):
    """Вопрос «верно/неверно по каждому утверждению» (тип 3 в базах химии, географии, физики, русского).
    Текст: первая строка - вступление, дальше пронумерованные утверждения; answers - «Верно»/«Неверно» по порядку.
    Возвращает (вступление, [утверждения]) или None, если вопрос другого вида."""
    if q['type'] != 3 or set(q['options']) != {YES, NO}:
        return None
    if not q['answers'] or any(a not in (YES, NO) for a in q['answers']):
        return None
    lines = [ln for ln in q['text'].split('\n') if ln.strip()]
    if len(lines) != len(q['answers']) + 1:
        return None
    return lines[0], [_NUM.sub('', ln) for ln in lines[1:]]


def make_view(questions):
    """Данные для шаблона: варианты ответа перемешаны, текст с «...» разбит на части."""
    views = []
    for i, q in enumerate(questions):
        tf = tf_parts(q)
        kind = 'tf' if tf else q['type']
        parts = q['text'].split('...') if q['type'] in (3, 5) and not tf else [q['text']]
        views.append({'i': i, 'type': q['type'], 'kind': kind, 'text': q['text'], 'parts': parts,
                      'intro': tf[0] if tf else '', 'statements': tf[1] if tf else [],
                      'options': shuffled(q['options']), 'n': len(q['answers'])})
    return views


def _norm(s):
    return ' '.join(s.lower().replace('ё', 'е').split()).strip(' .')


def _numbered(items):
    return '; '.join('%d) %s' % (j + 1, x or '—') for j, x in enumerate(items))


def _share(good, total):
    return good / total if total else 0.0


def check(q, form, i):
    """Возвращает (доля верного от 0 до 1, ответ пользователя, правильный ответ).
    Баллы за задание = доля * POINTS_PER_TASK: каждый верный пункт даёт часть баллов.
    - несколько пунктов (верно/неверно, пропуски, соответствие, порядок): верные пункты / все пункты;
    - «выбери все правильные»: (верно выбранные - лишние) / число правильных, не меньше 0;
    - один ответ (радио, список, текст): всё или ничего."""
    t, ans = q['type'], q['answers']
    if tf_parts(q):
        got = [form.get('q%d_%d' % (i, j), '') for j in range(len(ans))]
        return _share(sum(g == a for g, a in zip(got, ans)), len(ans)), _numbered(got), _numbered(ans)
    if t in (1, 3):
        got = form.get('q%d' % i, '')
        return float(got == ans[0]), got or '—', ans[0]
    if t == 2:
        got = form.getlist('q%d' % i)
        right, chosen = set(ans), set(got)
        share = _share(max(0, len(chosen & right) - len(chosen - right)), len(right))
        return share, ', '.join(got) or '—', ', '.join(ans)
    if t == 4:
        got = form.get('q%d' % i, '')
        return float(_norm(got) in {_norm(a) for a in ans}), got or '—', ans[0]
    got = [form.get('q%d_%d' % (i, j), '') for j in range(len(ans))]
    sep = ' → ' if t == 6 else '; '
    return _share(sum(g == a for g, a in zip(got, ans)), len(ans)), sep.join(g or '—' for g in got), sep.join(ans)
