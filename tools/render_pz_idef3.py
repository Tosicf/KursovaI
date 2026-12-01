"""IDEF3 (process flow) для ПЗ «СтройКонтроль».

Рисует три диаграммы потоков работ в стиле методических примеров из doc/:
блоки UOB с номером шага в правом нижнем углу, перекрёстки (J) с типом
«&», «X», «O», стрелки предшествования с подписями потоков.

Запуск: python3 tools/render_pz_idef3.py
Результат: docs/pz/img/2-18-idef3-postuplenie.png, 2-19-idef3-akt.png,
           2-20-idef3-otkloneniya.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pzcanvas import Canvas, INK  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'pz', 'img')

W_BOX, H_BOX = 176, 56
COL = (12, 244, 476)
ROW = (34, 148, 262)
CW, CH = 680, 400


def uob(c, x, y, num, text, w=W_BOX, h=H_BOX, size=8.4):
    """Блок поведения (UOB): рамка, нижняя полоса с номером узла и шага."""
    c.rect(x, y, w, h, width=1.3)
    c.d.line([x * c.s, (y + h - 13) * c.s, (x + w) * c.s, (y + h - 13) * c.s],
             fill=INK, width=max(1, int(round(1.1 * c.s))))
    c.text(x + 6, y + h - 7, '0 ?', size=7.2, anchor='lm')
    c.text(x + w - 7, y + h - 7, str(num), size=8.6, bold=True, anchor='rm')
    c.block(x + w / 2, y + (h - 13) / 2 + 1, text, w - 16, size=size, gap=3)


def junction(c, cx, cy, kind='&', label='', size=18):
    c.rect(cx - size / 2, cy - size / 2, size, size, width=1.3, fill='#f0f0f0', node=False)
    c.text(cx, cy, kind, size=8.0, bold=True)
    if label:
        c.text(cx, cy + size / 2 + 8, label, size=7.2, bold=True)


def link(c, pts, label='', lx=0, ly=-8, size=6.9):
    c.path(pts, arrow=True, width=1.15)
    if label:
        mx = (pts[0][0] + pts[-1][0]) / 2 + lx
        my = (pts[0][1] + pts[-1][1]) / 2 + ly
        c.label(mx, my, label, size=size)


def frame(name, title_lines, draw):
    c = Canvas(CW, CH)
    c._owner_ctx(name)
    draw(c)
    c.text(CW / 2, CH - 14, title_lines, size=7.4)
    c.save(os.path.join(OUT, name + '.png'))
    issues = c.check()
    print(f'{name}: пересечений {len(issues)}')
    for i in issues[:6]:
        print('   !', i)
    return c


def p(x, y):
    return (x, y)


def top_center(i):
    return COL[i] + W_BOX / 2


# ---------------------------------------------------------------------
# 1. Оформление поступления материалов
# ---------------------------------------------------------------------
def postuplenie():
    def draw(c):
        b = {}
        b[1] = uob(c, COL[0], ROW[0], 1, 'Открыть раздел «Поступления»')
        b[2] = uob(c, COL[1], ROW[0], 2, 'Выбрать поставщика, объект и дату')
        b[3] = uob(c, COL[2], ROW[0], 3, 'Добавить строки: материал,\nколичество, цена')
        b[4] = uob(c, COL[2], ROW[1], 4, 'Рассчитать сумму и НДС документа')
        b[5] = uob(c, COL[1], ROW[1], 5, 'Проверить номер и остаток')
        b[6] = uob(c, COL[0], ROW[1], 6, 'Провести документ')
        b[7] = uob(c, COL[0], ROW[2], 7, 'Пересчитать остаток и запас')
        b[8] = uob(c, COL[1], ROW[2], 8, 'Записать документ в журнал')

        link(c, [(COL[0] + W_BOX, ROW[0] + 24), p(COL[1], ROW[0] + 24)],
             'Форма')
        link(c, [(COL[1] + W_BOX, ROW[0] + 24), p(COL[2], ROW[0] + 24)],
             'Выбор')
        link(c, [(top_center(2), ROW[0] + H_BOX), p(top_center(2), ROW[1])],
             '', 0, 0)
        c.text(top_center(2) + 8, ROW[0] + H_BOX + 16, 'Строки добавлены', size=7.0, anchor='lm')
        link(c, [(COL[2], ROW[1] + 24), p(COL[1] + W_BOX, ROW[1] + 24)],
             'Суммы')
        link(c, [(COL[1], ROW[1] + 24), p(COL[0] + W_BOX, ROW[1] + 24)],
             'Номер')
        link(c, [(top_center(0), ROW[1] + H_BOX), p(top_center(0), ROW[2])],
             '', 0, 0)
        c.text(top_center(0) + 8, ROW[1] + H_BOX + 16, 'Проведён', size=7.0, anchor='lm')
        link(c, [(COL[0] + W_BOX, ROW[2] + 24), p(COL[1], ROW[2] + 24)],
             'Остатки')

        # XOR-перекрёсток: дубликат номера — возврат к вводу строк
        junction(c, COL[1] + W_BOX / 2, ROW[1] + H_BOX + 30, 'X', 'J1')
        link(c, [(top_center(1), ROW[1] + H_BOX), p(top_center(1), ROW[1] + H_BOX + 22)])
        c.path([(top_center(1) + 7, ROW[1] + H_BOX + 30), (COL[2] + W_BOX + 18, ROW[1] + H_BOX + 30),
                (COL[2] + W_BOX + 18, ROW[0] + 48), (COL[2] + W_BOX, ROW[0] + 48)], arrow=True, width=1.15)
        c.text(COL[2] + W_BOX / 2 - 10, ROW[1] - 24, 'Номер занят — исправить', size=6.9)

    return frame('2-18-idef3-postuplenie',
                 'Обозначения: 1–8 — блоки поведения (UOB),  J — перекрёсток, '
                 'стрелки — связи предшествования', draw)


# ---------------------------------------------------------------------
# 2. Оформление акта выполненных работ
# ---------------------------------------------------------------------
def akt():
    def draw(c):
        uob(c, COL[0], ROW[0], 1, 'Открыть смету и нажать «Акт работ»')
        uob(c, COL[1], ROW[0], 2, 'Создать акт: номер АВР-гг-NNNN')
        uob(c, COL[2], ROW[0], 3, 'Добавить строки работ\nс фактическим объёмом')
        uob(c, COL[2], ROW[1], 4, 'Указать материалы к списанию')
        uob(c, COL[1], ROW[1], 5, 'Проверить остаток материала')
        uob(c, COL[0], ROW[1], 6, 'Провести акт')
        uob(c, COL[0], ROW[2], 7, 'Списать материалы со склада')
        uob(c, COL[1], ROW[2], 8, 'Пересчитать факт по смете')

        link(c, [(COL[0] + W_BOX, ROW[0] + 24), p(COL[1], ROW[0] + 24)], 'Смета')
        link(c, [(COL[1] + W_BOX, ROW[0] + 24), p(COL[2], ROW[0] + 24)], 'Номер')
        link(c, [(top_center(2), ROW[0] + H_BOX), p(top_center(2), ROW[1])], '', 0, 0)
        c.text(top_center(2) - 8, ROW[0] + H_BOX + 16, 'Работы внесены', size=7.0, anchor='rm')
        link(c, [(COL[2], ROW[1] + 24), p(COL[1] + W_BOX, ROW[1] + 24)], '', 0, 0)
        link(c, [(COL[1], ROW[1] + 24), p(COL[0] + W_BOX, ROW[1] + 24)], '', 0, 0)
        link(c, [(top_center(0), ROW[1] + H_BOX), p(top_center(0), ROW[2])], '', 0, 0)
        c.text(top_center(0) + 8, ROW[1] + H_BOX + 16, 'Акт проведён', size=7.0, anchor='lm')
        link(c, [(COL[0] + W_BOX, ROW[2] + 24), p(COL[1], ROW[2] + 24)], 'Факт')

        # XOR-перекрёсток на связи «материалы → проверка остатка»:
        # если остатка не хватает, поток возвращается к выбору материалов
        jx = COL[1] + W_BOX + (COL[2] - COL[1] - W_BOX) / 2
        junction(c, jx, ROW[1] + 24, 'X', 'J1')
        c.text(jx - 4, ROW[1] - 8, 'Материалы', size=6.9)
        c.path([(jx, ROW[1] + 31), (jx, ROW[1] + H_BOX + 14),
                (top_center(2), ROW[1] + H_BOX + 14), (top_center(2), ROW[1] + H_BOX)], arrow=True, width=1.15)
        c.text(top_center(2) + 8, ROW[1] + H_BOX + 8, 'Недостаточно', size=6.9, anchor='lm')

    return frame('2-19-idef3-akt',
                 'Обозначения: 1–8 — блоки поведения (UOB),  J1 — перекрёсток «исключающее или» (X), '
                 'стрелки — связи предшествования', draw)


# ---------------------------------------------------------------------
# 3. Анализ отклонений и отчёт
# ---------------------------------------------------------------------
def otkloneniya():
    def draw(c):
        b = {}
        b[1] = uob(c, COL[0], ROW[0], 1, 'Выбрать объект и период')
        b[2] = uob(c, COL[2], ROW[0], 2, 'Собрать план по сметам')
        b[3] = uob(c, COL[2], ROW[1], 3, 'Собрать факт по актам работ')
        b[4] = uob(c, COL[1], ROW[1], 4, 'Рассчитать отклонения количества,\nцены и стоимости')
        b[5] = uob(c, COL[0], ROW[1], 5, 'Сравнить с порогами 5 % и 10 %')
        b[6] = uob(c, COL[0], ROW[2], 6, 'Выделить позиции «внимание»\nи «критично»')
        b[7] = uob(c, COL[1], ROW[2], 7, 'Сформировать отчёт по объекту')
        b[8] = uob(c, COL[2], ROW[2], 8, 'Выгрузить XLSX, CSV или PDF')

        # план собирается по выбранному периоду
        c.path([(COL[0] + W_BOX, ROW[0] + 28), (COL[1] + W_BOX, ROW[0] + 28),
                (COL[1] + W_BOX, ROW[0] - 12), (COL[2] + W_BOX / 2, ROW[0] - 12),
                (COL[2] + W_BOX / 2, ROW[0])], arrow=True, width=1.15)
        c.label((COL[1] + W_BOX + COL[2] + W_BOX / 2) / 2, ROW[0] - 20, 'Период и объект', size=6.9)
        link(c, [(top_center(2), ROW[0] + H_BOX), p(top_center(2), ROW[1])], '', 0, 0)
        c.text(top_center(2) + 6, ROW[0] + H_BOX + 16, 'План', size=7.2, anchor='lm')
        link(c, [(COL[2], ROW[1] + 24), p(COL[1] + W_BOX, ROW[1] + 24)], 'Факт')
        link(c, [(COL[1], ROW[1] + 24), p(COL[0] + W_BOX, ROW[1] + 24)], 'Отклонения')
        link(c, [(top_center(0), ROW[1] + H_BOX), p(top_center(0), ROW[2])], '', 0, 0)
        c.text(top_center(0) + 8, ROW[1] + H_BOX + 16, 'Порог превышен', size=7.0, anchor='lm')
        link(c, [(COL[0] + W_BOX, ROW[2] + 24), p(COL[1], ROW[2] + 24)], 'Позиции')
        link(c, [(COL[1] + W_BOX, ROW[2] + 24), p(COL[2], ROW[2] + 24)], 'Отчёт')

    return frame('2-20-idef3-otkloneniya',
                 'Обозначения: 1–8 — блоки поведения (UOB),  стрелки — связи предшествования', draw)


if __name__ == '__main__':
    postuplenie()
    akt()
    otkloneniya()
