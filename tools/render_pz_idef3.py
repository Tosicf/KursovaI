"""IDEF3 (process flow) для ПЗ «СтройКонтроль» — одна диаграмма после IDEF0.

Дополняет контекстную диаграмму IDEF0 (рисунок 2.1): раскрывает последовательность
работ внутри блока A0 «Выполнить функционирование приложения».

Обозначения: UOB — блок поведения с номером шага, сплошные стрелки — связи
предшествования, штриховые — ссылки на объект (состояние объекта), J — перекрёсток
(«X» — исключающее или).

Запуск: python3 tools/render_pz_idef3.py
Результат: docs/pz/img/2-2-idef3-processes.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pzcanvas import Canvas, INK  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'pz', 'img')

CW, CH = 660, 400
W_BOX, H_BOX = 250, 58
COL = (24, 380)
ROW = (36, 158, 280)


def uob(c, x, y, num, text, w=W_BOX, h=H_BOX, size=8.6):
    """Блок поведения: рамка, нижняя полоса с номером узла и номером шага."""
    c.rect(x, y, w, h, width=1.3)
    c.d.line([x * c.s, (y + h - 14) * c.s, (x + w) * c.s, (y + h - 14) * c.s],
             fill=INK, width=max(1, int(round(1.1 * c.s))))
    c.text(x + 6, y + h - 7, '0 ?', size=7.2, anchor='lm')
    c.text(x + w - 8, y + h - 7, str(num), size=9.0, bold=True, anchor='rm')
    c.block(x + w / 2, y + (h - 14) / 2 + 1, text, w - 20, size=size, gap=3)


def junction(c, cx, cy, kind='X', label='', size=18):
    c.rect(cx - size / 2, cy - size / 2, size, size, width=1.3, fill='#f0f0f0', node=False)
    c.text(cx, cy, kind, size=8.2, bold=True)
    if label:
        c.text(cx + size / 2 + 4, cy, label, size=7.2, bold=True, anchor='lm')


def flow(c, pts, width=1.2, dash=False):
    c.path(pts, arrow=True, width=width, dash=dash)


def build():
    c = Canvas(CW, CH)
    c._owner_ctx('idef3')

    A, B = COL
    r1, r2, r3 = ROW
    cxA, cxB = A + W_BOX / 2, B + W_BOX / 2

    uob(c, A, r1, 1, 'Вести справочники объектов,\nматериалов и поставщиков')
    uob(c, B, r1, 2, 'Составить и утвердить смету\nобъекта')
    uob(c, B, r2, 3, 'Оформить поступление\nматериалов на склад')
    uob(c, A, r2, 4, 'Оформить акт работ и списать\nматериалы по смете')
    uob(c, A, r3, 5, 'Рассчитать отклонения\nплан — факт')
    uob(c, B, r3, 6, 'Сформировать отчёт\nи выгрузить в XLSX, CSV, PDF')

    # 1 → 2 (справочники)
    flow(c, [(A + W_BOX, r1 + 22), (B, r1 + 22)])
    c.label((A + W_BOX + B) / 2, r1 + 12, 'справочники', size=7.2)

    # 2 → 3 с перекрёстком «X»: смета утверждена / возврат на доработку
    jy = r1 + H_BOX + 27
    junction(c, cxB, jy, 'X', 'J1')
    flow(c, [(cxB, r1 + H_BOX), (cxB, jy - 9)])
    flow(c, [(cxB, jy + 9), (cxB, r2)])
    c.text(cxB + 16, r2 - 10, 'смета утверждена', size=7.0, anchor='lm')
    c.path([(cxB + 9, jy), (636, jy), (636, r1 + 22), (B + W_BOX, r1 + 22)], arrow=True, width=1.2)
    c.text(632, jy - 13, 'смета отклонена', size=7.0, anchor='rm')

    # 3 → 4 (поступление на склад)
    flow(c, [(B, r2 + 22), (A + W_BOX, r2 + 22)])
    c.label((A + W_BOX + B) / 2, r2 + 12, 'приход на склад', size=7.2)

    # 4 → 5 (факт по акту)
    flow(c, [(cxA, r2 + H_BOX), (cxA, r3)])
    c.text(cxA + 12, r3 - 12, 'факт по акту', size=7.0, anchor='lm')

    # 5 → 6 (отклонения)
    flow(c, [(A + W_BOX, r3 + 22), (B, r3 + 22)])
    c.label((A + W_BOX + B) / 2, r3 + 12, 'отклонения', size=7.2)

    # штриховая ссылка на объект: утверждённая смета нужна блоку 4
    c.path([(B + 60, r1 + H_BOX), (B + 60, r1 + H_BOX + 14), (A + 150, r1 + H_BOX + 14),
            (A + 150, r2)], arrow=True, dash=True, width=1.1)
    c.text(A + 158, r1 + H_BOX + 22, 'утверждённая смета', size=6.9, anchor='lm')

    # штриховая ссылка: после акта обновлены остатки и факт
    c.path([(A + 200, r2 + H_BOX), (A + 200, r2 + H_BOX + 20), (cxB, r2 + H_BOX + 20),
            (cxB, r3)], arrow=True, dash=True, width=1.1)
    c.text(A + 208, r2 + H_BOX + 28, 'остатки и факт обновлены', size=6.9, anchor='lm')

    c.text(CW / 2, CH - 16,
           'Обозначения: 1–6 — блоки поведения (UOB);  сплошные стрелки — связи предшествования;\n'
           'штриховые — ссылки на объект;  J1 — перекрёсток «исключающее или» (X)',
           size=7.4)
    c.save(os.path.join(OUT, '2-2-idef3-processes.png'))
    issues = c.check()
    print('2-2-idef3-processes: пересечений', len(issues))
    for i in issues[:8]:
        print('   !', i)
    return c


if __name__ == '__main__':
    build()
