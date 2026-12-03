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

CW, CH = 800, 566
BOX_X, BOX_Y, BOX_W, BOX_H = 280, 86, 250, 420
MOD_X, MOD_W, MOD_H = 296, 218, 50
BUS = 258                     # вертикаль администратора слева
LANE = 660                    # колонка актёров справа

# модули сверху вниз: подпись модуля и роли, которые в нём работают
MODULES = [
    ('Сметы и план работ', 'инженер ПТО', 156),
    ('Склад и закупки', 'снабженец, прораб', 234),
    ('Акты работ и списания', 'прораб, инженер ПТО', 312),
    ('Отклонения и отчёты', 'бухгалтер, инженер ПТО', 390),
    ('Администрирование', 'администратор', 468),
]

RIGHT_ACTORS = [
    ('Инженер ПТО', 156, 'Сметы и план работ'),
    ('Снабженец', 234, 'Склад и закупки'),
    ('Прораб', 312, 'Акты работ и списания'),
    ('Бухгалтер', 390, 'Отклонения и отчёты'),
]


def arrow(c, start, end, width=1.3):
    c.line(start, end, width=width)
    c.head(start, end)


def build():
    c = Canvas(CW, CH)
    c._owner_ctx('actors')

    # рамка системы и модули
    c.rect(BOX_X, BOX_Y, BOX_W, BOX_H, radius=8, width=1.5, node=False)
    c.text(BOX_X + BOX_W / 2, BOX_Y + 22, 'Система «СтройКонтроль»', size=11, bold=True)
    for name, roles, cy in MODULES:
        c.rect(MOD_X, cy - MOD_H / 2, MOD_W, MOD_H, radius=6, width=1.1)
        c.text(MOD_X + MOD_W / 2, cy - 9, name, size=10, bold=True)
        c.text(MOD_X + MOD_W / 2, cy + 11, roles, size=8.6)

    # администратор — слева, связан со всеми модулями
    c.actor(90, 268, '', label_side='none')
    c.text(90, 344, 'Администратор', size=10, bold=True)
    c.line((104, 286), (BUS, 286))
    c.line((BUS, MODULES[0][2]), (BUS, MODULES[-1][2]))
    for name, roles, cy in MODULES:
        arrow(c, (BUS, cy), (MOD_X - 2, cy))

    # остальные роли — справа, каждая к своему модулю
    for name, cy, target in RIGHT_ACTORS:
        c.actor(LANE, cy - 18, '', label_side='none')
        c.text(LANE + 26, cy, name, size=10, bold=True, anchor='lm')
        arrow(c, (LANE - 16, cy), (MOD_X + MOD_W + 2, cy))

    c.save(os.path.join(OUT, '02-actors.png'))
    issues = c.check()
    print('02-actors: замечаний', len(issues))
    for i in issues[:8]:
        print('   !', i)
    return c


if __name__ == '__main__':
    build()
