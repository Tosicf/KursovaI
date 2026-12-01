"""Диаграмма бизнес-актёров «СтройКонтроль»: актёры по сторонам, линии без пересечений.

Актёры стоят вокруг рамки системы (сверху, слева, справа), модули — внутри рамки.
Каждый актёр соединён линиями с теми модулями, с которыми работает; порядок
актёров и модулей подобран так, чтобы линии не пересекались и не проходили через блоки.

Запуск: python3 tools/render_pz_actors.py
Результат: docs/pz/img/02-actors.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pzcanvas import Canvas, INK  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'pz', 'img')

CW, CH = 640, 580
BOX_X, BOX_Y, BOX_W, BOX_H = 195, 100, 260, 420
MOD_X, MOD_W, MOD_H = 210, 230, 46

# порядок модулей сверху вниз подобран под актёров (интервалы не пересекаются)
MODULES = [
    ('Склад и закупки', 160),
    ('Акты работ и списания', 238),
    ('Отклонения и отчёты', 316),
    ('Сметы и план работ', 394),
    ('Администрирование', 472),
]
Y = {name: y for name, y in MODULES}

LEFT = MOD_X                      # левая граница блоков модулей
RIGHT = MOD_X + MOD_W             # правая граница блоков модулей
HAND_L = 18                       # смещение руки от центра головы


def connector(c, start, end, width=1.3):
    """Линия со стрелкой; короткий вынос от фигуры рисуется без регистрации."""
    sx, sy = start
    ex, ey = end
    dx, dy = ex - sx, ey - sy
    ln = (dx * dx + dy * dy) ** 0.5
    stub = 12.0
    mx, my = sx + dx / ln * stub, sy + dy / ln * stub
    c.d.line([sx * c.s, sy * c.s, mx * c.s, my * c.s],
             fill=INK, width=max(1, int(round(width * c.s))))
    c.line((mx, my), end, width=width)
    c.head((mx, my), end)


def actor_left(c, cx, cy, name):
    """Актёр слева от рамки; подпись — под фигурой."""
    c.actor(cx, cy, '', label_side='none')
    c.text(cx, cy + 70, name, size=9.6, bold=True)
    return (cx + 16, cy + HAND_L)


def actor_right(c, cx, cy, name):
    c.actor(cx, cy, '', label_side='none')
    c.text(cx, cy + 70, name, size=9.6, bold=True)
    return (cx - 16, cy + HAND_L)


def build():
    c = Canvas(CW, CH)
    c._owner_ctx('actors')

    # рамка системы (не узел: линии актёров входят в неё) и модули
    c.rect(BOX_X, BOX_Y, BOX_W, BOX_H, radius=8, width=1.5, node=False)
    c.text(BOX_X + BOX_W / 2, BOX_Y + 22, 'Система «СтройКонтроль»', size=10.5, bold=True)
    for name, cy in MODULES:
        c.rect(MOD_X, cy - MOD_H / 2, MOD_W, MOD_H, radius=6, width=1.1)
        c.block(MOD_X + MOD_W / 2, cy, name, MOD_W - 20, size=9.2)

    # администратор — сверху, ко всей системе
    c.actor(BOX_X + BOX_W / 2, 12, '', label_side='none')
    c.text(BOX_X + BOX_W / 2 + 24, 32, 'Администратор', size=9.6, bold=True, anchor='lm')
    c.line((BOX_X + BOX_W / 2, 66), (BOX_X + BOX_W / 2, BOX_Y), width=1.4)
    c.head((BOX_X + BOX_W / 2, 66), (BOX_X + BOX_W / 2, BOX_Y))
    c.text(BOX_X + BOX_W / 2 + 8, 86, 'полный доступ', size=7.8, anchor='lm')

    # левая сторона
    #   снабженец → склад; прораб → склад + акты; бухгалтер → акты + отклонения
    hs = actor_left(c, 58, 130, 'Снабженец')
    hp = actor_left(c, 58, 225, 'Прораб')
    hb = actor_left(c, 58, 320, 'Бухгалтер')

    connector(c, hs, (LEFT, Y['Склад и закупки'] - 7))
    connector(c, hp, (LEFT, Y['Склад и закупки'] + 7))
    connector(c, hp, (LEFT, Y['Акты работ и списания'] - 7))
    connector(c, hb, (LEFT, Y['Акты работ и списания'] + 7))
    connector(c, hb, (LEFT, Y['Отклонения и отчёты']))

    # правая сторона: инженер ПТО → сметы, акты, отклонения
    hi = actor_right(c, 582, 298, 'Инженер ПТО')
    for t in ('Сметы и план работ', 'Акты работ и списания', 'Отклонения и отчёты'):
        connector(c, hi, (RIGHT, Y[t]))

    c.save(os.path.join(OUT, '02-actors.png'))
    issues = c.check()
    print('02-actors: замечаний', len(issues))
    for i in issues[:8]:
        print('   !', i)
    return c


if __name__ == '__main__':
    build()
