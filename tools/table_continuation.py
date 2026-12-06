# -*- coding: utf-8 -*-
"""Перенос таблиц: продолжение оформляется без названия таблицы.

Пользователь: «перенос таблиц делается (Продолжение таблицы 2.6) без её названия».

Название таблицы («Таблица 2.6 – Методы класса Estimate») должно стоять только
над первой страницей таблицы, а на странице-продолжении повторяются только
строки-заголовки столбцов. В OOXML это делается так:
  * строка с названием таблицы (первая строка таблицы) исключается из
    повторяющихся заголовков — с неё снимается w:tblHeader;
  * строка заголовков столбцов остаётся помеченной w:tblHeader и печатается
    Word над каждой страницей, на которую таблица переносится;
  * абзацу с названием ставится «не отрывать от следующего» (w:keepNext),
    чтобы название не оставалось в конце страницы без строки заголовков.

Запуск:  python3 tools/table_continuation.py "Исправленная курсовая.docx"
"""
import sys

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

TRPR_ORDER = ('cnfStyle', 'divId', 'gridBefore', 'gridAfter', 'wBefore', 'wAfter',
              'cantSplit', 'trHeight', 'tblHeader', 'tblCellSpacing', 'jc', 'hidden')


def normalize_trpr(tr):
    trPr = tr.find(qn('w:trPr'))
    if trPr is None:
        return
    kids = list(trPr)
    rank = {qn('w:' + name): i for i, name in enumerate(TRPR_ORDER)}
    kids.sort(key=lambda el: rank.get(el.tag, 99))
    for el in kids:
        trPr.append(el)


def cell_paragraphs(tr):
    for tc in tr.findall(qn('w:tc')):
        for p in tc.findall(qn('w:p')):
            yield p


def fix_table(table):
    rows = table.rows
    if len(rows) < 2:
        return False, ''
    caption = rows[0]
    text = ' '.join(c.text for c in caption.cells).strip()
    if not text.startswith('Таблица'):
        return False, ''
    tr = caption._tr
    trPr = tr.find(qn('w:trPr'))
    changed = False
    if trPr is not None and trPr.find(qn('w:tblHeader')) is not None:
        trPr.remove(trPr.find(qn('w:tblHeader')))
        changed = True
    if trPr is not None and trPr.find(qn('w:cantSplit')) is None:
        el = OxmlElement('w:cantSplit')
        trPr.insert(0, el)
    normalize_trpr(tr)
    for p in cell_paragraphs(tr):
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
            changed = True
    # строка заголовков столбцов должна повторяться
    hdr = rows[1]._tr
    hdrPr = hdr.find(qn('w:trPr'))
    if hdrPr is None:
        hdrPr = OxmlElement('w:trPr')
        hdr.insert(0, hdrPr)
    if hdrPr.find(qn('w:tblHeader')) is None:
        hdrPr.append(OxmlElement('w:tblHeader'))
        changed = True
    if hdrPr.find(qn('w:cantSplit')) is None:
        hdrPr.insert(0, OxmlElement('w:cantSplit'))
    normalize_trpr(hdr)
    return changed, text[:50]


def main(path):
    doc = docx.Document(path)
    n = 0
    for i, t in enumerate(doc.tables, 1):
        changed, caption = fix_table(t)
        if changed:
            n += 1
            print(f'#{i:2d} {caption} — название больше не повторяется, заголовки столбцов повторяются')
    doc.save(path)
    print(f'обработано таблиц: {n} из {len(doc.tables)}; файл сохранён: {path}')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'Исправленная курсовая.docx')
