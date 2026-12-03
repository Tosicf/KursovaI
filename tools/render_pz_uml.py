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
from pzcanvas import Canvas, INK  # noqa: E402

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
    """Диаграмма состояний сметы: пять состояний и семь переходов.

    Все переходы ведут от блока к блоку по свободным коридорам: самопереходов и
    «висящих» дуг нет, повторяющиеся действия показаны внутренними действиями
    (do) внутри состояний. Вход — из начального состояния, выход — в конечное.
    """
    c = Canvas(580, 520)
    c._owner_ctx('states')

    W, H = 176, 52
    pos = {
        'Черновик': (100, 90),
        'На проверке': (400, 90),
        'Утверждена': (400, 225),
        'В работе': (400, 370),
        'Архив': (100, 370),
    }
    DO = {'В работе': 'do: акт работ — факт по позициям',
          'Архив': 'do: просмотр и отчёты'}
    box = {k: (x - W / 2, y - H / 2) for k, (x, y) in pos.items()}
    left = {k: box[k][0] for k in pos}
    right = {k: box[k][0] + W for k in pos}
    top = {k: box[k][1] for k in pos}
    bottom = {k: box[k][1] + H for k in pos}

    def trans(points, label, at, anchor='mm'):
        c.path(points, arrow=True, head='open', width=1.3)
        c.text(at[0], at[1], label, size=7.6, anchor=anchor)

    def state(cx, cy, name):
        x, y = cx - W / 2, cy - H / 2
        do = DO.get(name)
        c.rect(x, y, W, H, radius=10, width=1.3)
        if do:
            c.text(cx, cy - 10, name, size=9.2)
            c.d.line([(x + 10) * c.s, (cy + 2) * c.s, (x + W - 10) * c.s, (cy + 2) * c.s],
                     fill=INK, width=max(1, int(round(0.8 * c.s))))
            c.text(cx, cy + 14, do, size=7.2, italic=True)
        else:
            c.text(cx, cy, name, size=9.2)

    # начальное состояние → Черновик
    c.circle(pos['Черновик'][0], 36, 8)
    c.line((pos['Черновик'][0], 44), (pos['Черновик'][0], top['Черновик']), width=1.3)

    # Черновик ⇄ На проверке: две параллельные линии в коридоре сверху
    trans([(right['Черновик'], 80), (left['На проверке'], 80)],
          'передать на проверку', (250, 69))
    trans([(left['На проверке'], 102), (right['Черновик'], 102)],
          'вернуть на доработку', (250, 114))

    # Черновик → Утверждена: вниз, вправо, в верхнюю грань
    trans([(pos['Черновик'][0], bottom['Черновик']),
           (pos['Черновик'][0], 175), (360, 175), (360, top['Утверждена'])],
          'подтвердить [позиции]', (215, 167))
    # На проверке → Утверждена: по вертикали
    trans([(pos['На проверке'][0], bottom['На проверке']),
           (pos['На проверке'][0], top['Утверждена'])],
          'подтвердить [позиции]', (408, 150), 'lm')
    # Утверждена → В работе
    trans([(pos['Утверждена'][0], bottom['Утверждена']),
           (pos['Утверждена'][0], top['В работе'])],
          'в работу', (408, 290), 'lm')
    # В работе → Архив: по горизонтали
    trans([(left['В работе'], 382), (right['Архив'], 382)],
          'в архив', (250, 394))
    # Утверждена → Архив: влево, вниз, в правую грань
    trans([(left['Утверждена'], 225), (258, 225), (258, 365), (right['Архив'], 365)],
          'в архив', (266, 262), 'lm')

    for name, (x, y) in pos.items():
        state(x, y, name)

    # Архив → конечное состояние
    c.line((pos['Архив'][0], bottom['Архив']), (pos['Архив'][0], 470), width=1.3)
    c.circle(pos['Архив'][0], 480, 9)
    c.circle(pos['Архив'][0], 480, 5, filled=False)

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


# рисунок 2.19 перерисован (единые «Начало»/«Конец», один конечный узел)
from render_fixes import activity_akt as _rf_akt  # noqa: E402


def fig_19_new():
    return _rf_akt()


FIGURES = [('2-18-sostoyaniya.png', fig_18), ('2-19-akt.png', fig_19_new)]


if __name__ == '__main__':
    for filename, render in FIGURES:
        canvas = render()
        issues = canvas.check()
        print('готово:', filename)
        for issue in issues:
            print('  !', issue)
    for filename, _ in FIGURES:
        _trim(os.path.join(OUT, filename))
