# -*- coding: utf-8 -*-
"""Надпись «Продолжение таблицы N.N» над каждой частью таблицы.

Пользователь: «нужно именно строка "Продолжение таблицы 2.6" над каждой частью».

Word не умеет печатать разный текст на первой странице таблицы и на страницах-
продолжениях (повторяющиеся строки-заголовки одинаковы на всех страницах),
поэтому таблицы, которые в PDF «Исправленная курсовая.pdf» рвутся между
страницами, делятся на части ровно по месту разрыва:
  * часть 1 — название «Таблица N.N – ...», шапка и строки до разрыва;
  * часть 2 — строка «Продолжение таблицы N.N», шапка столбцов и остаток строк.

Места разрывов определены по PDF: для каждой таблицы найдено, какая строка
первой попадает на следующую страницу (BREAKS ниже — номер этой строки,
считая строки данных с единицы).

Запуск:  python3 tools/table_split_continuation.py "Исправленная курсовая.docx"
"""
import copy
import re
import sys

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

# таблица -> номер первой строки данных, попавшей на страницу-продолжение
BREAKS = {
    '2.3': 3,    # стр. 23/24
    '2.6': 7,    # стр. 29/30
    '3.2': 5,    # стр. 45/46
    '3.4': 3,    # стр. 55/56
    '3.7': 3,    # стр. 60/61
    '3.9': 2,    # стр. 63/64
    '3.13': 2,   # стр. 77/78
}


def rows_of(tbl):
    return tbl.findall(qn('w:tr'))


def caption_text(tr):
    text = []
    for tc in tr.findall(qn('w:tc')):
        for p in tc.findall(qn('w:p')):
            text.append(''.join(t.text or '' for t in p.iter(qn('w:t'))))
    return ' '.join(text).strip()


def set_caption(tr, text):
    """Заменяет текст в объединённой строке-подписи, сохраняя оформление."""
    for tc in tr.findall(qn('w:tc')):
        ps = tc.findall(qn('w:p'))
        for i, p in enumerate(ps):
            runs = p.findall(qn('w:r'))
            if i == 0:
                if runs:
                    first = runs[0]
                    for t in first.findall(qn('w:t')):
                        first.remove(t)
                    t = OxmlElement('w:t')
                    t.text = text
                    t.set(qn('xml:space'), 'preserve')
                    first.append(t)
                    for extra in runs[1:]:
                        p.remove(extra)
                else:
                    r = OxmlElement('w:r')
                    t = OxmlElement('w:t')
                    t.text = text
                    r.append(t)
                    p.append(r)
            else:
                tc.remove(p)
        break


def drop_tbl_header(tr):
    trPr = tr.find(qn('w:trPr'))
    if trPr is not None:
        el = trPr.find(qn('w:tblHeader'))
        if el is not None:
            trPr.remove(el)


def add_keep_next(tr):
    for tc in tr.findall(qn('w:tc')):
        for p in tc.findall(qn('w:p')):
            pPr = p.find(qn('w:pPr'))
            if pPr is None:
                pPr = OxmlElement('w:pPr')
                p.insert(0, pPr)
            if pPr.find(qn('w:keepNext')) is None:
                keep = OxmlElement('w:keepNext')
                style = pPr.find(qn('w:pStyle'))
                if style is not None:
                    style.addnext(keep)
                else:
                    pPr.insert(0, keep)


def spacer_paragraph():
    """Практически невидимый абзац-разделитель между двумя таблицами."""
    p = OxmlElement('w:p')
    pPr = OxmlElement('w:pPr')
    spacing = OxmlElement('w:spacing')
    spacing.set(qn('w:before'), '0')
    spacing.set(qn('w:after'), '0')
    spacing.set(qn('w:line'), '20')
    spacing.set(qn('w:lineRule'), 'exact')
    pPr.append(spacing)
    rPr = OxmlElement('w:rPr')
    sz = OxmlElement('w:sz')
    sz.set(qn('w:val'), '2')
    rPr.append(sz)
    pPr.append(rPr)
    p.append(pPr)
    return p


def split_table(tbl, num, break_row):
    """Делит таблицу: часть 1 — до строки break_row, часть 2 — с неё."""
    rows = rows_of(tbl)
    # rows[0] — название, rows[1] — шапка, rows[2+i] — строка данных i (с нуля)
    first_data = 2
    cut = first_data + (break_row - 1)      # индекс первой строки второй части
    if cut <= first_data or cut >= len(rows):
        return False

    tail = copy.deepcopy(tbl)               # будущая вторая часть
    for tr in rows_of(tail)[first_data:cut]:
        tail.remove(tr)
    for tr in rows[cut:]:
        tbl.remove(tr)

    trows = rows_of(tail)
    set_caption(trows[0], f'Продолжение таблицы {num}')
    drop_tbl_header(trows[0])
    add_keep_next(trows[0])
    # шапку тоже «приклеиваем» к первой строке данных: иначе при нехватке места
    # подпись «Продолжение таблицы N.N» может остаться внизу предыдущей страницы
    add_keep_next(trows[1])

    spacer = spacer_paragraph()
    tbl.addnext(spacer)
    spacer.addnext(tail)
    return True


def main(path):
    doc = docx.Document(path)
    done = []
    for t in doc.tables:
        cap = caption_text(t.rows[0]._tr)
        m = re.search(r'Таблица\s+(\d+\.\d+)', cap)
        if not m:
            continue
        num = m.group(1)
        if num in BREAKS and num not in done:
            if split_table(t._tbl, num, BREAKS[num]):
                done.append(num)
                print(f'таблица {num}: разрыв после строки {BREAKS[num] - 1}, '
                      f'добавлена строка «Продолжение таблицы {num}»')
    doc.save(path)
    print(f'разделено таблиц: {len(done)}; всего таблиц в файле: {len(docx.Document(path).tables)}')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'Исправленная курсовая.docx')
