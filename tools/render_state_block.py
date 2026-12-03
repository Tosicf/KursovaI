# -*- coding: utf-8 -*-
"""Диаграмма состояний сметы в виде обычной блок-схемы (рисунок 2.9).

Замечание: «сделай как обычную блок-схему, раз уж они везде» — поэтому вместо
нотации UML берутся те же фигуры, что на рисунках 2.3, 2.10 и в главе 3:
«Начало»/«Конец», прямоугольники состояний и подписи команд на стрелках.
Петли-самопереходы не используются, конечный узел один.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pzcanvas import Canvas  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'pz', 'img')
FS = 14
SM = 12


def ylab(c, x, y, s):
    c.text(x + 15, y, s, size=SM, anchor='lm')


def main():
    c = Canvas(760, 540)
    c._owner_ctx('state-estimate')
    X = 300
    c.shape('term', X, 44, 160, 40, 'Начало', size=FS)

    c.arrow((X, 64), (X, 86))
    c.shape('rect', X, 120, 344, 66,
            'Статус «Черновик»\nправка состава и сумм, удаление', size=11.5)
    c.arrow((X, 153), (X, 181))
    ylab(c, X, 168, 'подтвердить')

    c.shape('rect', X, 216, 344, 66,
            'Статус «Утверждена»\nсостав и суммы зафиксированы', size=11.5)
    c.arrow((X, 249), (X, 277))
    ylab(c, X, 264, 'в работу')

    c.shape('rect', X, 312, 344, 66,
            'Статус «В работе»\nфакт собирается по актам', size=11.5)
    c.arrow((X, 345), (X, 373))
    ylab(c, X, 360, 'в архив')

    c.shape('rect', X, 408, 344, 66,
            'Статус «Архив»\nтолько просмотр и отчёты', size=11.5)
    c.arrow((X, 441), (X, 475))
    c.shape('term', X, 496, 160, 40, 'Конец', size=FS)

    # «Утверждена» → «Архив»: утверждённую смету можно архивировать сразу
    c.path([(X - 172, 216), (90, 216), (90, 408), (X - 174, 408)])
    c.text(74, 312, 'в архив', size=SM, anchor='rm')

    # удаление возможно только для черновика
    c.arrow((X + 172, 120), (548, 120))
    c.text(510, 106, 'удалить', size=SM)
    c.shape('rect', 630, 120, 156, 66, 'Удаление сметы\nтолько черновик', size=11)
    c.path([(630, 153), (630, 496), (X + 84, 496)])

    # блоки нумеруются сверху вниз и слева направо, «Начало»/«Конец» — без номера
    c.number_blocks()
    path = c.save(os.path.join(OUT, '2-18-sostoyaniya.png'))
    issues = c.check()
    print('2-18-sostoyaniya.png —', len(issues), 'замечаний')
    for i in issues[:8]:
        print('   !', i)
    return path


if __name__ == '__main__':
    main()
