#!/usr/bin/env python3
"""Две UML-схемы для пояснительной записки (рисунки 2.18 и 2.19).

Содержание совпадает со скриптом StarUML (tools/staruml/console-snippet.js):
те же состояния сметы с переходами и те же действия оформления акта работ.
Диаграммы вариантов использования и деятельности по поступлению материалов
в записке уже есть (рисунки 2.3–2.6), поэтому здесь они не повторяются.

Размеры подобраны под ширину страницы: схема печатается шириной 10–14 см,
подписи остаются читаемыми.

Запуск:  python3 tools/render_pz_uml.py
Результат: docs/pz/img/2-18-sostoyaniya.png, docs/pz/img/2-19-akt.png
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from render_pz_db import _trim  # noqa: E402
from pzcanvas import Canvas  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'pz', 'img')
os.makedirs(OUT, exist_ok=True)


def _clip(cx, cy, w, h, tx, ty):
    """Точка на границе прямоугольника по направлению к (tx, ty)."""
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    sx = (w / 2.0) / abs(dx) if dx else float('inf')
    sy = (h / 2.0) / abs(dy) if dy else float('inf')
    k = min(sx, sy)
    return cx + dx * k, cy + dy * k


def _label(p, q, t, off):
    """Точка для подписи перехода: доля t по линии и отступ по нормали."""
    x = p[0] + (q[0] - p[0]) * t
    y = p[1] + (q[1] - p[1]) * t
    dx, dy = q[0] - p[0], q[1] - p[1]
    length = math.hypot(dx, dy) or 1.0
    return x - dy / length * off, y + dx / length * off


# ============================================================  состояния сметы
def fig_18():
    """Диаграмма состояний сметы: пять состояний и девять переходов."""
    c = Canvas(520, 540)
    c._owner_ctx('states')

    W, H = 110, 36
    pos = {
        'Черновик': (95, 95),
        'На проверке': (330, 160),
        'Утверждена': (300, 270),
        'В работе': (300, 380),
        'Архив': (95, 330),
    }

    c.circle(95, 36, 8)
    c.line((95, 44), (95, 77), width=1.2)

    straight = [
        ('Черновик', 'На проверке', 'передать на проверку', 0.34, 12, 0),
        ('На проверке', 'Черновик', 'вернуть на доработку', 0.66, -26, 0),
        ('Черновик', 'Утверждена', 'подтвердить [позиции]', 0.35, 14, 0),
        ('На проверке', 'Утверждена', 'подтвердить [позиции]', 0.62, 14, 0),
        ('Утверждена', 'В работе', 'в работу', 0.50, 14, 0),
        ('Утверждена', 'Архив', 'в архив', 0.48, 12, 0),
        ('В работе', 'Архив', 'в архив', 0.62, 12, 0),
    ]
    for a, b, label, t, off, shift in straight:
        ax, ay = pos[a]
        bx, by = pos[b]
        p = _clip(ax, ay, W, H, bx, by)
        q = _clip(bx, by, W, H, ax, ay)
        if shift:
            dx, dy = q[0] - p[0], q[1] - p[1]
            length = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / length * shift, dx / length * shift
            p = (p[0] + nx, p[1] + ny)
            q = (q[0] + nx, q[1] + ny)
        c.arrow(p, q)
        lx, ly = _label(p, q, t, off)
        c.text(lx, ly, label, size=7.4, anchor='mm')

    # самопереход «акт работ» — петля справа от состояния «В работе»
    ax, ay = pos['В работе']
    c.path([(ax + W / 2, ay - 8), (ax + W / 2 + 22, ay - 16),
            (ax + W / 2 + 22, ay + 14), (ax + W / 2, ay + 8)],
           arrow=True, head='open')
    c.text(ax + W / 2 + 28, ay - 16, 'акт работ:', size=7.4, anchor='lm')
    c.text(ax + W / 2 + 28, ay - 5, 'факт по позициям', size=7.4, anchor='lm')

    # самопереход «просмотр и отчёты» — петля под состоянием «Архив»
    ax, ay = pos['Архив']
    c.path([(ax - 16, ay + H / 2), (ax - 22, ay + H / 2 + 22),
            (ax + 16, ay + H / 2 + 22), (ax + 16, ay + H / 2)],
           arrow=True, head='open')
    c.text(ax - 4, ay + H / 2 + 34, 'просмотр и отчёты', size=7.4, anchor='mm')

    for state, (x, y) in pos.items():
        c.shape('round', x, y, W, H, state, size=8.6)

    c.circle(300, 460, 9)
    c.circle(300, 460, 5)
    c.line((300, 398), (300, 451), width=1.2)

    c.save(os.path.join(OUT, '2-18-sostoyaniya.png'))
    return c


# ========================================================  деятельность: акт
ACT_ACTIONS = [
    'Открыть акт работ',
    'Выбрать смету «В работе»',
    'Внести объёмы работ',
    'Добавить материалы по смете',
    'Проверить остаток и цены',
    'Предупредить о нехватке',
    'Рассчитать итоги акта',
    'Сохранить акт и списания',
    'Уменьшить остаток склада',
    'Записать движение в журнал',
    'Сформировать печатную форму',
    'Подписать и передать акт',
]

ACT_FLOWS = [
    ('Открыть акт работ', 'Выбрать смету «В работе»', ''),
    ('Выбрать смету «В работе»', 'Внести объёмы работ', ''),
    ('Внести объёмы работ', 'Добавить материалы по смете', ''),
    ('Добавить материалы по смете', 'Проверить остаток и цены', ''),
    ('Проверить остаток и цены', 'Предупредить о нехватке', 'нет'),
    ('Проверить остаток и цены', 'Рассчитать итоги акта', 'да'),
    ('Предупредить о нехватке', 'Добавить материалы по смете', ''),
    ('Рассчитать итоги акта', 'Сохранить акт и списания', ''),
    ('Сохранить акт и списания', 'Уменьшить остаток склада', ''),
    ('Уменьшить остаток склада', 'Записать движение в журнал', ''),
    ('Записать движение в журнал', 'Сформировать печатную форму', ''),
    ('Сформировать печатную форму', 'Подписать и передать акт', ''),
]


def fig_19():
    """Диаграмма деятельности «Оформление акта выполненных работ»."""
    c = Canvas(560, 580)
    c._owner_ctx('act-doc')

    BW, BH = 176, 44
    step_x, step_y = 196, 74
    pos = {}
    for i, act in enumerate(ACT_ACTIONS):
        row = i // 2
        col = i % 2 if row % 2 == 0 else 1 - (i % 2)
        pos[act] = (112 + col * step_x, 74 + row * step_y)

    c.circle(pos[ACT_ACTIONS[0]][0], 40, 8)
    first = pos[ACT_ACTIONS[0]]
    c.line((first[0], 48), (first[0], first[1] - BH / 2), width=1.2)

    for a, b, label in ACT_FLOWS:
        ax, ay = pos[a]
        bx, by = pos[b]
        if (a, b) in (('Предупредить о нехватке', 'Добавить материалы по смете'),):
            # обратная дуга под рядом: предупреждение возвращает к вводу материалов
            p = (ax, ay + BH / 2)
            q = (bx + 60, by + BH / 2)
            c.path([p, (p[0], p[1] + 24), (q[0], q[1] + 24), q], arrow=True, head='open')
            continue
        p = _clip(ax, ay, BW, BH, bx, by)
        q = _clip(bx, by, BW, BH, ax, ay)
        c.arrow(p, q)
        if label:
            lx, ly = _label(p, q, 0.5, 8)
            c.text(lx, ly, label, size=7.6, anchor='mm')

    for act in ACT_ACTIONS:
        x, y = pos[act]
        c.shape('round', x, y, BW, BH, act, size=8.4)

    last = pos[ACT_ACTIONS[-1]]
    c.line((last[0], last[1] + BH / 2), (last[0], last[1] + BH / 2 + 16), width=1.2)
    c.circle(last[0], last[1] + BH / 2 + 27, 9)
    c.circle(last[0], last[1] + BH / 2 + 27, 5)

    c.save(os.path.join(OUT, '2-19-akt.png'))
    return c


FIGURES = [('2-18-sostoyaniya.png', fig_18), ('2-19-akt.png', fig_19)]


if __name__ == '__main__':
    for filename, render in FIGURES:
        canvas = render()
        issues = canvas.check()
        print('готово:', filename)
        for issue in issues:
            print('  !', issue)
    for filename, _ in FIGURES:
        _trim(os.path.join(OUT, filename))
