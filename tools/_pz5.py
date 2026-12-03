# -*- coding: utf-8 -*-
"""Правки раунда 5 в файле Курсач-3-2.docx.

  1. Рисунок 2.9 «Диаграмма состояний сметы» перерисован как обычная блок-схема
     (файл docs/pz/img/2-18-sostoyaniya.png), размер пересчитан по пропорции.
  2. Подпись таблицы вынесена в первую строку таблицы без рамки и помечена как
     повторяющаяся: при переносе таблицы на другую страницу название
     («Таблица 2.6 – Методы класса Estimate») повторяется над таблицей.
  3. Восстановлен заголовок «ПРИЛОЖЕНИЯ» и названия приложений Г и Д.
  4. Текст 2.1.9 приведён в соответствие с блок-схемой (убрано состояние
     «На проверке», которого нет в коде).
"""
import copy
import os
import re

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Pt

DOC = 'Курсач-3-2.docx'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, 'docs', 'pz', 'img')

CAP_RE = re.compile(r'^\s*Рисунок\s+([0-9А-ЯA-Z]+\.[0-9]+)')
TAB_RE = re.compile(r'^\s*Таблица\s+[0-9]+\.[0-9]+\s*[–-]')

STATE_TEXT = (
    'Диаграмма состояний сметы (рисунок 2.9) отражает правила, реализованные '
    'в EstimateRepository, и оформлена блок-схемой — теми же обозначениями, что '
    'и остальные схемы: смета создаётся в состоянии «Черновик», где разрешено '
    'изменять состав и суммы и удалять документ; подтверждение выполняется только '
    'из состояния «Черновик» и только при наличии хотя бы одной позиции, после '
    'чего правка блокируется (EnsureDraft); перевод в работу возможен только из '
    'состояния «Утверждена»; в архив смета отправляется из состояний «Утверждена» '
    'или «В работе», после чего доступны только просмотр и отчёты. Удалить можно '
    'только черновик. Каждый переход помечен командой, которая его вызывает, '
    'а начало и завершение работы со сметой показаны узлами «Начало» и «Конец».'
)


# --------------------------------------------------------------------- картинка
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


def replace_state_figure(d):
    kids = list(d.element.body)
    path = os.path.join(IMG, '2-18-sostoyaniya.png')
    blob = open(path, 'rb').read()
    w, h = png_size(path)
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
        if num != '2.9':
            continue
        for dr in drawings:
            blips = list(dr.iter(qn('a:blip')))
            if not blips:
                continue
            part = d.part.related_parts[blips[0].get(qn('r:embed'))]
            ext = dr.find('.//' + qn('wp:extent'))
            cx = int(ext.get('cx'))
            set_extent(dr, cx, int(round(cx * h / w)))
            part._blob = blob
            part._image = None
        return True
    return False


# --------------------------------------------------------------------- таблицы
def caption_row(table, text):
    """Строка с названием таблицы: во всю ширину, без рамки, повторяющаяся."""
    ncols = len(table.columns)
    tr = OxmlElement('w:tr')

    trPr = OxmlElement('w:trPr')
    trPr.append(OxmlElement('w:cantSplit'))
    trPr.append(OxmlElement('w:tblHeader'))
    tr.append(trPr)

    tc = OxmlElement('w:tc')
    tcPr = OxmlElement('w:tcPr')
    width = 0
    grid = table._tbl.find(qn('w:tblGrid'))
    if grid is not None:
        for col in grid.findall(qn('w:gridCol')):
            try:
                width += int(col.get(qn('w:w')) or 0)
            except (TypeError, ValueError):
                pass
    if width:
        tcW = OxmlElement('w:tcW')
        tcW.set(qn('w:w'), str(width))
        tcW.set(qn('w:type'), 'dxa')
        tcPr.append(tcW)
    span = OxmlElement('w:gridSpan')
    span.set(qn('w:val'), str(ncols))
    tcPr.append(span)
    borders = OxmlElement('w:tcBorders')
    for side in ('top', 'left', 'bottom', 'right'):
        b = OxmlElement('w:' + side)
        b.set(qn('w:val'), 'nil')
        borders.append(b)
    tcPr.append(borders)
    tc.append(tcPr)

    p = OxmlElement('w:p')
    pPr = OxmlElement('w:pPr')
    spacing = OxmlElement('w:spacing')
    spacing.set(qn('w:before'), '0')
    spacing.set(qn('w:after'), '80')
    spacing.set(qn('w:line'), '360')
    spacing.set(qn('w:lineRule'), 'exact')
    pPr.append(spacing)
    ind = OxmlElement('w:ind')
    ind.set(qn('w:firstLine'), '0')
    ind.set(qn('w:left'), '0')
    pPr.append(ind)
    jc = OxmlElement('w:jc')
    jc.set(qn('w:val'), 'left')
    pPr.append(jc)
    p.append(pPr)

    r = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    fonts = OxmlElement('w:rFonts')
    for attr in ('w:ascii', 'w:hAnsi', 'w:cs'):
        fonts.set(qn(attr), 'Times New Roman')
    rPr.append(fonts)
    for tag in ('w:sz', 'w:szCs'):
        sz = OxmlElement(tag)
        sz.set(qn('w:val'), '28')      # 14 пт
        rPr.append(sz)
    r.append(rPr)
    t = OxmlElement('w:t')
    t.text = text
    t.set(qn('xml:space'), 'preserve')
    r.append(t)
    p.append(r)
    tc.append(p)

    tr.append(tc)
    return tr


def captions_into_tables(d):
    body = d.element.body
    done = []
    for tbl in list(body.iterchildren(qn('w:tbl'))):
        prev = tbl.getprevious()
        if prev is None or prev.tag != qn('w:p'):
            continue
        p = docx.text.paragraph.Paragraph(prev, d)
        text = (p.text or '').strip()
        if not TAB_RE.match(text):
            continue
        table = docx.table.Table(tbl, d)
        tr = caption_row(table, text)
        grid = tbl.find(qn('w:tblGrid'))
        if grid is not None:
            grid.addnext(tr)
        else:
            tbl.insert(0, tr)
        body.remove(prev)
        done.append(text[:60])
    return done


# --------------------------------------------------------------------- приложения
def fix_appendices(d):
    fixed = []
    for p in d.paragraphs:
        if (p.text or '').strip() == '' and p.style.name == 'Normal':
            nxt = p._p.getnext()
            if nxt is not None and ''.join(n.text or '' for n in nxt.iter(qn('w:t'))).strip() == 'ПРИЛОЖЕНИЕ А':
                p.style = d.styles['Heading 1']
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.first_line_indent = Pt(0)
                p.paragraph_format.page_break_before = True
                run = p.add_run('ПРИЛОЖЕНИЯ')
                run.font.size = Pt(16)
                run.font.bold = True
                fixed.append('ПРИЛОЖЕНИЯ')
                break
    titles = {'ПРИЛОЖЕНИЕ Г': 'Логическая модель базы данных',
              'ПРИЛОЖЕНИЕ Д': 'Физическая модель базы данных'}
    for p in list(d.paragraphs):
        key = (p.text or '').strip()
        if key not in titles:
            continue
        nxt = p._p.getnext()
        nxt_text = ''.join(n.text or '' for n in nxt.iter(qn('w:t'))).strip() if nxt is not None else ''
        if nxt_text == titles[key]:
            continue
        new_p = copy.deepcopy(p._p)
        for tr in new_p.findall('.//' + qn('w:pageBreakBefore')):
            tr.getparent().remove(tr)
        p._p.addnext(new_p)
        np = docx.text.paragraph.Paragraph(new_p, p._parent)
        np.style = d.styles['Normal']
        np.alignment = WD_ALIGN_PARAGRAPH.CENTER
        np.paragraph_format.page_break_before = False
        np.paragraph_format.first_line_indent = Pt(0)
        np.paragraph_format.space_before = Pt(6)
        np.paragraph_format.space_after = Pt(12)
        for r in np.runs[1:]:
            r._r.getparent().remove(r._r)
        r = np.runs[0]
        r.text = titles[key]
        r.font.bold = True
        r.font.size = Pt(14)
        fixed.append(key + ' — ' + titles[key])
    return fixed


# --------------------------------------------------------------------- текст
def fix_state_text(d):
    for p in d.paragraphs:
        if (p.text or '').startswith('Диаграмма состояний сметы (рисунок 2.9)'):
            for r in p.runs[1:]:
                r._r.getparent().remove(r._r)
            p.runs[0].text = STATE_TEXT
            return True
    return False


TR_ORDER = ['cnfStyle', 'divId', 'gridBefore', 'gridAfter', 'wBefore', 'wAfter',
            'cantSplit', 'trHeight', 'tblHeader', 'tblCellSpacing', 'jc', 'hidden',
            'ins', 'del', 'trId', 'trPrChange']


def normalize_trpr(d):
    """Порядок элементов в w:trPr по схеме OOXML (иначе Word ругается)."""
    order = {qn('w:' + name): i for i, name in enumerate(TR_ORDER)}
    n = 0
    for trPr in d.element.body.iter(qn('w:trPr')):
        kids = list(trPr)
        pos = {id(el): order.get(el.tag, 99) for el in kids}
        ordered = sorted(kids, key=lambda el: pos[id(el)])
        if [id(x) for x in kids] != [id(x) for x in ordered]:
            for el in kids:
                trPr.remove(el)
            for el in ordered:
                trPr.append(el)
            n += 1
    return n


def main():
    d = docx.Document(DOC)
    print('рисунок 2.9:', replace_state_figure(d))
    print('подписи в таблицах:', len(captions_into_tables(d)))
    print('приложения:', fix_appendices(d))
    print('текст 2.1.9:', fix_state_text(d))
    print('trPr упорядочено:', normalize_trpr(d))
    d.save(DOC)
    print('сохранено')


if __name__ == '__main__':
    main()
