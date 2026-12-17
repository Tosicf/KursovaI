# -*- coding: utf-8 -*-
"""Приведение рисунков к ширине полосы набора (запас по объёму записки).

Ширина полосы набора — 5,5 млн EMU (≈ 6,0 дюйма при поляx 3 см / 1,5 см).
Рисунки шире полосы уменьшаются с сохранением пропорций; приложения
(рисунки Г.1 и Д.1 в альбомных секциях) не затрагиваются.
"""
import re

import docx
from docx.oxml.ns import qn
from docx.shared import Pt

DOC = 'doc/Курсач-3.docx'
CAP = 5_000_000
CAP_RE = re.compile(r'^\s*Рисунок\s+[0-9А-ЯA-Z]+\.[0-9]+')
FIG_RE = re.compile(r'^\s*Рисунок\s+([0-9]+)\.[0-9]+')


def set_extent(drawing, cx, cy):
    for el in drawing.findall('.//' + qn('wp:extent')):
        el.set('cx', str(int(cx)))
        el.set('cy', str(int(cy)))
    for ext in drawing.findall('.//' + qn('a:ext')):
        ext.set('cx', str(int(cx)))
        ext.set('cy', str(int(cy)))


def main():
    d = docx.Document(DOC)
    kids = list(d.element.body)
    changed = 0
    for i, el in enumerate(kids):
        if el.tag != qn('w:p'):
            continue
        drawings = el.findall('.//' + qn('w:drawing'))
        if not drawings:
            continue
        num = None
        for j in range(i + 1, min(i + 4, len(kids))):
            text = ''.join(n.text or '' for n in kids[j].iter(qn('w:t')))
            m = FIG_RE.match(text)
            if m:
                num = m.group(1)
                break
        if num is None:
            continue                     # приложения и титул — без изменений
        for dr in drawings:
            ext = dr.find('.//' + qn('wp:extent'))
            cx, cy = int(ext.get('cx')), int(ext.get('cy'))
            if cx <= CAP:
                continue
            k = CAP / cx
            set_extent(dr, CAP, int(round(cy * k)))
            changed += 1
    # поля подписи рисунка — минимальные, чтобы не «раздувать» страницы
    for p in d.paragraphs:
        if CAP_RE.match(p.text or ''):        # подпись любого рисунка
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(4)
    d.save(DOC)
    print('уменьшено рисунков:', changed)


if __name__ == '__main__':
    main()
