# -*- coding: utf-8 -*-
"""Правки раунда 4 в doc/Курсач-3.docx (без текстовых вставок [n]).

  1. Замена восьми перерисованных схем (2.2, 2.3, 2.5, 2.6, 2.10, 3.3, 3.4, 3.6)
     с пересчётом размеров под новую пропорцию картинки.
  2. Подписи рисунков — полужирный 12 пт по центру без отступа.
  3. «РЕФЕРАТ» и «ОГЛАВЛЕНИЕ» — 16 пт; подразделы (Heading 2–4) — 14 пт.
  4. Таблицы: повтор строки заголовка на новой странице, запрет разрыва строк.
  5. Список источников — абзацный отступ.
  6. Вводка главы 1 переносится в «Выводы по главе 1».
  7. Приложения — по ГОСТ 7.32: «ПРИЛОЖЕНИЕ А» + название строкой ниже,
     каждое приложение с новой страницы.
"""
import copy
import os
import re
import sys

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt

DOC = 'doc/Курсач-3.docx'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, 'docs', 'pz', 'img')

FIGURES = {
    '2.2': '02-actors.png',
    '2.3': '03-activity-delivery.png',
    '2.5': '05-usecase-pto.png',
    '2.6': '06-usecase-store.png',
    '2.10': '2-19-akt.png',
    '3.3': '13-algo-delete.png',
    '3.4': '14-algo-auth.png',
    '3.6': '16-algo-estimate.png',
}

CAP_RE = re.compile(r'^\s*Рисунок\s+([0-9А-ЯA-Z]+\.[0-9]+)')
APX_RE = re.compile(r'^\s*Приложение\s+([А-ЯA-Z])\.\s*(.+)$')


def png_size(path):
    with open(path, 'rb') as f:
        head = f.read(33)
    return int.from_bytes(head[16:20], 'big'), int.from_bytes(head[20:24], 'big')


def set_extent(drawing, cx, cy):
    for el in drawing.findall('.//' + qn('wp:extent')):
        el.set('cx', str(int(cx)))
        el.set('cy', str(int(cy)))
    for ext in drawing.findall('.//' + qn('a:ext')):
        ext.set('cx', str(int(cx)))
        ext.set('cy', str(int(cy)))


def replace_figures(d):
    body = d.element.body
    kids = list(body)
    done = {}
    for i, el in enumerate(kids):
        if el.tag != qn('w:p'):
            continue
        drawings = el.findall('.//' + qn('w:drawing'))
        if not drawings:
            continue
        num = None
        for j in range(i + 1, min(i + 4, len(kids))):
            text = ''.join(n.text or '' for n in kids[j].iter(qn('w:t')))
            m = CAP_RE.match(text)
            if m:
                num = m.group(1)
                break
        if num not in FIGURES:
            continue
        path = os.path.join(IMG, FIGURES[num])
        blob = open(path, 'rb').read()
        w, h = png_size(path)
        for dr in drawings:
            blips = list(dr.iter(qn('a:blip')))
            if not blips:
                continue
            rId = blips[0].get(qn('r:embed'))
            part = d.part.related_parts[rId]
            ext = dr.find('.//' + qn('wp:extent'))
            cx = int(ext.get('cx'))
            cy = int(round(cx * h / w))
            if cy > 7100000:                       # не выше листа А4 с полями
                cy = 7100000
                cx = int(round(cy * w / h))
            set_extent(dr, cx, cy)
            part._blob = blob
            part._image = None
            done[num] = (rId, part.partname, (w, h), (cx, cy))
    return done


def bold_captions(d):
    n = 0
    for p in d.paragraphs:
        if not CAP_RE.match(p.text or ''):
            continue
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf = p.paragraph_format
        pf.first_line_indent = Pt(0)
        pf.left_indent = Pt(0)
        pf.space_before = Pt(6)
        pf.space_after = Pt(6)
        for r in p.runs:
            r.font.bold = True
            r.font.size = Pt(12)
        if not p.runs:
            continue
        n += 1
    return n


def heading_sizes(d):
    changed = []
    for p in d.paragraphs:
        t = (p.text or '').strip()
        if p.style.name == 'Normal' and t in ('РЕФЕРАТ', 'ОГЛАВЛЕНИЕ'):
            for r in p.runs:
                r.font.size = Pt(16)
                r.font.bold = True
            changed.append(t)
    for name in ('Heading 2', 'Heading 3', 'Heading 4'):
        st = d.styles[name]
        st.font.size = Pt(14)
        st.font.bold = True
    # на всякий случай явные 16 пт в подразделах не оставляем
    for p in d.paragraphs:
        if p.style.name in ('Heading 2', 'Heading 3', 'Heading 4'):
            for r in p.runs:
                if r.font.size and r.font.size.pt != 14:
                    r.font.size = Pt(14)
    return changed


def repeat_table_headers(d):
    n = 0
    for tbl in d.tables:
        rows = tbl.rows
        if not rows:
            continue
        trPr = rows[0]._tr.get_or_add_trPr()
        if trPr.find(qn('w:tblHeader')) is None:
            trPr.append(trPr.makeelement(qn('w:tblHeader'), {}))
        for row in rows:
            tr = row._tr
            pr = tr.get_or_add_trPr()
            if pr.find(qn('w:cantSplit')) is None:
                pr.append(pr.makeelement(qn('w:cantSplit'), {}))
        n += 1
    return n


def sources_indent(d):
    ps = d.paragraphs
    start = end = None
    for i, p in enumerate(ps):
        t = (p.text or '').strip()
        if t == 'СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ':
            start = i
        elif start is not None and t == 'ПРИЛОЖЕНИЯ':
            end = i
            break
    if start is None or end is None:
        return 0
    n = 0
    for p in ps[start + 1:end]:
        if not (p.text or '').strip():
            continue
        pf = p.paragraph_format
        pf.first_line_indent = Pt(17.75)      # 709 twips
        pf.left_indent = Pt(0)
        n += 1
    return n


def move_intro(d):
    ps = d.paragraphs
    src = dst = None
    for i, p in enumerate(ps):
        t = (p.text or '').strip()
        if t.startswith('В главе описана деятельность строительной организации'):
            src = i
        if t == '1.5 Выводы по главе 1':
            dst = i
    if src is None or dst is None:
        return False
    src_p = ps[src]._p
    # последний абзац раздела 1.5 — перед следующим Heading 1
    anchor = None
    for p in ps[dst + 1:]:
        if p.style.name == 'Heading 1':
            anchor = p._p
            break
    if anchor is None:
        return False
    anchor.addprevious(copy.deepcopy(src_p))
    src_p.getparent().remove(src_p)
    return True


def redo_appendices(d):
    ps = d.paragraphs
    out = []
    for p in list(ps):
        if not p.style.name.startswith('Heading'):
            continue                      # записи оглавления не трогаем
        m = APX_RE.match((p.text or '').strip())
        if not m:
            continue
        letter, title = m.group(1), m.group(2).strip()
        title = re.sub(r'\s*(\t\s*\d+|\d+)$', '', title).strip()
        p.paragraph_format.page_break_before = True
        for r in p.runs:
            r.font.size = Pt(16)
            r.font.bold = True
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        # текст «ПРИЛОЖЕНИЕ А» вместо «Приложение А. Название»
        for r in p.runs[1:]:
            r._r.getparent().remove(r._r)
        head = p.runs[0]
        head.text = 'ПРИЛОЖЕНИЕ ' + letter
        # строка с названием — отдельным абзацем
        newp = copy.deepcopy(p._p)
        for tr in newp.findall('.//' + qn('w:pageBreakBefore')):
            tr.getparent().remove(tr)
        p._p.addnext(newp)
        np = docx.text.paragraph.Paragraph(newp, p._parent)
        np.paragraph_format.page_break_before = False
        for r in np.runs[1:]:
            r._r.getparent().remove(r._r)
        np.runs[0].text = title
        for r in np.runs:
            r.font.size = Pt(14)
            r.font.bold = True
        np.alignment = WD_ALIGN_PARAGRAPH.CENTER
        out.append((letter, title))
    return out


def main():
    d = docx.Document(DOC)
    print('картинки:', replace_figures(d))
    print('подписей рисунков:', bold_captions(d))
    print('заголовки:', heading_sizes(d))
    print('таблиц с повтором заголовка:', repeat_table_headers(d))
    print('источников с отступом:', sources_indent(d))
    print('вводка гл. 1 перенесена:', move_intro(d))
    print('приложения:', redo_appendices(d))
    d.save(DOC)
    print('сохранено')


if __name__ == '__main__':
    main()
