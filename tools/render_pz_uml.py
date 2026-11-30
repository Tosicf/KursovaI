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


def _loop(cx, cy, rx, ry, side, steps=22):
    """Полуэллипс-самопереход: оба конца лежат на грани блока."""
    pts = []
    for k in range(steps + 1):
        t = math.pi * k / steps
        if side == 'up':
            pts.append((cx + rx * math.cos(t), cy - ry * math.sin(t)))
        else:                     # 'right'
            pts.append((cx + rx * math.sin(t), cy - ry * math.cos(t)))
    return pts


def _label(p, q, t, off):
    """Точка для подписи перехода: доля t по линии и отступ по нормали."""
    x = p[0] + (q[0] - p[0]) * t
    y = p[1] + (q[1] - p[1]) * t
    dx, dy = q[0] - p[0], q[1] - p[1]
    length = math.hypot(dx, dy) or 1.0
    return x - dy / length * off, y + dx / length * off


# ============================================================  состояния сметы
def fig_18():
    """Диаграмма состояний сметы: пять состояний и девять переходов.

    Все переходы ортогональные, каждый идёт по свободному коридору, поэтому
    линии не пересекаются ни между собой, ни с блоками состояний.
    """
    c = Canvas(500, 480)
    c._owner_ctx('states')

    W, H = 120, 38
    pos = {
        'Черновик': (70, 80),
        'На проверке': (300, 80),
        'Утверждена': (300, 200),
        'В работе': (300, 330),
        'Архив': (70, 330),
    }
    right = {'Черновик': 130, 'На проверке': 360, 'Утверждена': 360,
             'В работе': 360, 'Архив': 130}
    left = {k: right[k] - W for k in pos}
    top = {k: pos[k][1] - H / 2 for k in pos}
    bottom = {k: pos[k][1] + H / 2 for k in pos}

    # начальное состояние
    c.circle(70, 40, 8)
    c.line((70, 48), (70, top['Черновик']), width=1.2)

    def trans(points, label, at, anchor='mm'):
        c.path(points, arrow=True, head='open', width=1.2)
        c.text(at[0], at[1], label, size=7.6, anchor=anchor)

    # Черновик → На проверке и обратно: две параллельные линии в коридоре
    trans([(right['Черновик'], 72), (left['На проверке'], 72)],
          'передать на проверку', (185, 60))
    trans([(left['На проверке'], 88), (right['Черновик'], 88)],
          'вернуть на доработку', (185, 103))

    # Черновик → Утверждена: вниз и вправо, вход в верхнюю грань
    trans([(70, bottom['Черновик']), (70, 160), (270, 160), (270, top['Утверждена'])],
          'подтвердить [позиции]', (165, 152))
    # На проверке → Утверждена: по вертикали
    trans([(300, bottom['На проверке']), (300, top['Утверждена'])],
          'подтвердить [позиции]', (306, 140), 'lm')
    # Утверждена → В работе
    trans([(300, bottom['Утверждена']), (300, top['В работе'])],
          'в работу', (306, 265), 'lm')
    # Утверждена → Архив: влево и вниз
    trans([(left['Утверждена'], 210), (180, 210), (180, 330),
           (right['Архив'], 330)],
          'в архив', (208, 202))
    # В работе → Архив: по горизонтали
    trans([(left['В работе'], 345), (right['Архив'], 345)],
          'в архив', (185, 361))

    # самопереход «акт работ» у состояния «В работе» — дуга справа
    c.path(_loop(right['В работе'], pos['В работе'][1], 26, 22, 'right'),
           arrow=True, head='open', width=1.2)
    c.text(right['В работе'] + 32, pos['В работе'][1] - 8, 'акт работ:', size=7.6, anchor='lm')
    c.text(right['В работе'] + 32, pos['В работе'][1] + 4, 'факт по позициям', size=7.6,
           anchor='lm')

    # самопереход «просмотр и отчёты» у состояния «Архив» — дуга сверху
    c.path(_loop(pos['Архив'][0], top['Архив'], 26, 20, 'up'),
           arrow=True, head='open', width=1.2)
    c.text(pos['Архив'][0] + 32, top['Архив'] - 26, 'просмотр', size=7.6, anchor='lm')
    c.text(pos['Архив'][0] + 32, top['Архив'] - 15, 'и отчёты', size=7.6, anchor='lm')

    for state, (x, y) in pos.items():
        c.shape('round', x, y, W, H, state, size=9)

    # конечное состояние
    c.line((70, bottom['Архив']), (70, 432), width=1.2)
    c.circle(70, 440, 9)
    c.circle(70, 440, 5)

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


def fig_19():
    """Диаграмма деятельности «Оформление акта выполненных работ».

    Действия идут «змейкой»: два нижних шага возвращаются в левую колонку,
    решение — ромб слева, обратная связь «предупредить о нехватке → добавить
    материалы» идёт по внешнему коридору слева. Пересечений нет.
    """
    c = Canvas(470, 640)
    c._owner_ctx('act-doc')

    BW, BH = 180, 42
    xa, xb = 120, 350

    a = {
        'open': (xa, 70),
        'choose': (xb, 70),
        'volumes': (xb, 134),
        'materials': (xa, 134),
        'check': (xa, 204),
        'warn': (xa, 366),
        'calc': (xb, 282),
        'save': (xb, 348),
        'stock': (xb, 414),
        'journal': (xb, 480),
        'print': (xa, 480),
        'sign': (xa, 546),
    }
    top = lambda k: a[k][1] - BH / 2
    bot = lambda k: a[k][1] + BH / 2

    def arrow(points, label='', at=None, anchor='mm'):
        c.path(points, arrow=True, head='open', width=1.2)
        if label:
            c.text(at[0], at[1], label, size=7.6, anchor=anchor)

    # начало
    c.circle(xa, 34, 8)
    c.line((xa, 42), (xa, top('open')), width=1.2)

    # «змейка» по колонкам
    arrow([(xa + BW / 2, 70), (xb - BW / 2, 70)])
    arrow([(xb, bot('choose')), (xb, top('volumes'))])
    arrow([(xb - BW / 2, 134), (xa + BW / 2, 134)])
    arrow([(xa, bot('materials')), (xa, top('check'))])

    # решение: ромб под шагом «Проверить остаток и цены»
    dw, dh = 176, 56
    dcy = 282
    arrow([(xa, bot('check')), (xa, dcy - dh / 2)])
    c.shape('diamond', xa, dcy, dw, dh, 'остаток\nдостаточен?', size=8.4)

    # «нет» → предупреждение → возврат к вводу материалов (левый коридор)
    arrow([(xa, dcy + dh / 2), (xa, top('warn'))], 'нет', (xa + 9, 324), 'lm')
    arrow([(xa - BW / 2, 366), (20, 366), (20, 170), (xa - 30, 170),
           (xa - 30, bot('materials'))])

    # «да» → расчёт итогов и далее вниз по правой колонке
    arrow([(xa + dw / 2, dcy), (xb - BW / 2, 282)], 'да', (241, 273), 'mm')
    for prev, nxt in (('calc', 'save'), ('save', 'stock'), ('stock', 'journal')):
        arrow([(xb, bot(prev)), (xb, top(nxt))])

    # хвост процесса возвращается в левую колонку — там свободно
    arrow([(xb - BW / 2, 480), (xa + BW / 2, 480)])
    arrow([(xa, bot('print')), (xa, top('sign'))])

    c.circle(xa, 612, 9)
    c.circle(xa, 612, 5)
    c.line((xa, bot('sign')), (xa, 603), width=1.2)

    labels = {
        'open': 'Открыть акт работ',
        'choose': 'Выбрать смету\n«В работе»',
        'volumes': 'Внести объёмы работ',
        'materials': 'Добавить материалы\nпо смете',
        'check': 'Проверить остаток\nи цены',
        'warn': 'Предупредить\nо нехватке',
        'calc': 'Рассчитать итоги\nакта',
        'save': 'Сохранить акт\nи списания',
        'stock': 'Уменьшить остаток\nсклада',
        'journal': 'Записать движение\nв журнал',
        'print': 'Сформировать\nпечатную форму',
        'sign': 'Подписать и передать\nакт',
    }
    for key, (x, y) in a.items():
        c.shape('round', x, y, BW, BH, labels[key], size=8.2)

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
