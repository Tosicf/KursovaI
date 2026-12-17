# -*- coding: utf-8 -*-
"""Раунд 8: содержание и нумерация страниц в «Курсач-3-2-1.docx».

Пользователь: «Рисунок 2.9 – Диаграмма состояний сметы сделай как было, но
ничего больше не трогай. И нумерацию подправь» — уточнено: «поправить номера
страниц в СОДЕРЖАНИИ и колонтитулах», а описание 2.9 привести к UML.

Скрипт:
  1) текст 2.1.9 и строку таблицы 2.7 про рисунок 2.9 возвращает к описанию
     UML-диаграммы состояний (рисунок снова UML);
  2) восстанавливает заголовок «ПРИЛОЖЕНИЯ» (Heading 1) и закладки, на которые
     ссылается СОДЕРЖАНИЕ: без них после обновления поля в оглавлении
     стояло бы «Ошибка! Источник ссылки не найден»;
  3) скрывает номер страницы на титульном листе (w:titlePg), нумерация
     остаётся сквозной и начинается с 1 на титуле;
  4) помечает СОДЕРЖАНИЕ и все PAGEREF как «грязные» и включает
     w:updateFields, чтобы Word при открытии сам проставил актуальные
     номера страниц (без этого в оглавлении остаются номера прошлой вёрстки).

Запуск:  python3 tools/_pz8.py
"""
import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

DOCX = 'Курсач-3-2-1.docx'

SENT_29 = ('Диаграмма состояний сметы (рисунок 2.9) отражает правила, реализованные '
           'в EstimateRepository, и оформлена в нотации UML: смета создаётся в состоянии '
           '«Черновик», где разрешено изменять состав и суммы; передать документ на проверку '
           'можно только из состояния «Черновик», а вернуть на доработку — из состояния '
           '«На проверке»; подтверждение выполняется из состояний «Черновик» и «На проверке» '
           'и только при наличии хотя бы одной позиции, после чего правка блокируется '
           '(EnsureDraft); перевод в работу возможен только из состояния «Утверждена»; в архив '
           'смета отправляется из состояний «Утверждена» или «В работе», после чего доступны '
           'только просмотр и отчёты. Действия, не меняющие состояние документа, показаны '
           'внутренними действиями (do): в состоянии «В работе» — «акт работ», в состоянии '
           '«Архив» — «просмотр и отчёты». Все переходы ведут от состояния к состоянию '
           'и помечены событием, которое их вызывает; вход и выход показаны начальным '
           'и конечным состояниями.')


def set_text(p, text):
    """Заменяет текст абзаца, сохраняя форматирование первого прогона."""
    runs = p.runs
    if not runs:
        p.add_run(text)
        return
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def replace_in_paragraph(p, old, new):
    for r in p.runs:
        if old in r.text:
            r.text = r.text.replace(old, new)
            return True
    if old in p.text:
        set_text(p, p.text.replace(old, new))
        return True
    return False


def fix_text(doc):
    done = []
    for p in doc.paragraphs:
        t = p.text
        if t.startswith('Поведение системы описано') and 'оформленной блок-схемой' in t:
            replace_in_paragraph(p, ', оформленной блок-схемой,', ',')
            done.append('2.1.9: убрано «оформленной блок-схемой»')
        elif t.startswith('Диаграмма состояний сметы (рисунок 2.9)') and 'блок-схемой' in t:
            set_text(p, SENT_29)
            done.append('2.1.9: описание рисунка 2.9 приведено к UML')
    return done


def fix_table(doc):
    for t in doc.tables:
        rows = t.rows
        first = ' '.join(c.text for c in rows[0].cells)
        if not first.strip().startswith('Таблица 2.7'):
            continue
        for row in rows[1:]:
            cells = []
            seen = set()
            for c in row.cells:
                if id(c._tc) in seen:
                    continue
                seen.add(id(c._tc))
                cells.append(c)
            if len(cells) < 4 or cells[-1].text.strip() != '2.9':
                continue
            if cells[1].text.strip() == 'Диаграмма состояний':
                return []
            cells[1].text = 'Диаграмма состояний'
            cells[2].text = ('5 состояний, 7 переходов с событиями и охраняющими условиями, '
                             'внутренние действия (do)')
            return ['таблица 2.7: строка рисунка 2.9 приведена к UML']
    return []


def add_bookmark(p, name, bid):
    pPr = p._p.find(qn('w:pPr'))
    start = OxmlElement('w:bookmarkStart')
    start.set(qn('w:id'), str(bid))
    start.set(qn('w:name'), name)
    end = OxmlElement('w:bookmarkEnd')
    end.set(qn('w:id'), str(bid))
    if pPr is not None:
        pPr.addnext(start)
    else:
        p._p.insert(0, start)
    p._p.append(end)
    return start


def rename_bookmark(doc, old, new):
    for el in doc.element.body.iter(qn('w:bookmarkStart')):
        if el.get(qn('w:name')) == old:
            el.set(qn('w:name'), new)
            return True
    return False


def tidy_heading(p):
    """Порядок элементов w:pPr по схеме и выравнивание по центру."""
    pPr = p._p.find(qn('w:pPr'))
    jc = pPr.find(qn('w:jc'))
    if jc is None:
        jc = OxmlElement('w:jc')
        pPr.append(jc)
    jc.set(qn('w:val'), 'center')
    pb = pPr.find(qn('w:pageBreakBefore'))
    if pb is not None:
        pPr.remove(pb)
        style = pPr.find(qn('w:pStyle'))
        if style is not None:
            style.addnext(pb)
        else:
            pPr.insert(0, pb)
    return p


def fix_appendices(doc):
    """Заголовок ПРИЛОЖЕНИЯ и закладки приложений А, Г, Д для оглавления."""
    out = []
    ps = doc.paragraphs
    # 1. абзац перед «ПРИЛОЖЕНИЕ А» — это потерявший оформление заголовок
    for i, p in enumerate(ps):
        if p.text.strip() == 'ПРИЛОЖЕНИЕ А' and i > 0:
            head = ps[i - 1]
            if not head.text.strip():
                rename_bookmark(doc, '_Toc247209548', '_Toc247209547')
                head.style = doc.styles['Heading 1']
                pPr = head._p.get_or_add_pPr()
                for tag in ('w:pageBreakBefore',):
                    if pPr.find(qn(tag)) is None:
                        el = OxmlElement(tag)
                        pPr.insert(0, el)
                if not head.runs:
                    run = head.add_run('ПРИЛОЖЕНИЯ')
                else:
                    head.runs[0].text = 'ПРИЛОЖЕНИЯ'
                    run = head.runs[0]
                run.font.size = Pt(16)
                run.font.bold = True
                tidy_heading(head)
                out.append('восстановлен заголовок ПРИЛОЖЕНИЯ (Heading 1, 16 пт)')
            if not any(b.get(qn('w:name')) == '_Toc247209548'
                       for b in p._p.iter(qn('w:bookmarkStart'))):
                add_bookmark(p, '_Toc247209548', 99)
                out.append('закладка _Toc247209548 на ПРИЛОЖЕНИЕ А')
            break
    # 2. приложения Г и Д — закладки для PAGEREF
    for name, bname, bid in (('ПРИЛОЖЕНИЕ Г', '_Toc247209551', 100),
                             ('ПРИЛОЖЕНИЕ Д', '_Toc247209552', 101)):
        for p in doc.paragraphs:
            if p.text.strip() == name:
                if not any(b.get(qn('w:name')) == bname for b in p._p.iter(qn('w:bookmarkStart'))):
                    add_bookmark(p, bname, bid)
                    out.append(f'закладка {bname} на {name}')
                break
    return out


def normalize_title_pages(doc):
    """Номер страницы не печатается только на титульном листе.

    В исходном файле w:titlePg («особый колонтитул первой страницы») стоял
    почти во всех секциях, поэтому номер пропадал на первых страницах разделов
    (реферат, содержание, приложения). Оставляем titlePg только в секции 0 —
    это титульный лист, который входит в нумерацию, но не нумеруется.
    """
    done = []
    for i, s in enumerate(doc.sections):
        sp = s._sectPr
        tp = sp.find(qn('w:titlePg'))
        if i == 0:
            if tp is None:
                el = OxmlElement('w:titlePg')
                order = ('w:textDirection', 'w:bidi', 'w:rtlGutter', 'w:docGrid',
                         'w:printerSettings', 'w:sectPrChange')
                for tag in order:
                    nxt = sp.find(qn(tag))
                    if nxt is not None:
                        nxt.addprevious(el)
                        break
                else:
                    sp.append(el)
                done.append('титульный лист: номер не печатается (w:titlePg включён)')
        elif tp is not None:
            sp.remove(tp)
            done.append(f'секция {i}: номер страницы печатается и на первой странице')
    return done


def refresh_toc(doc):
    """Помечает оглавление и PAGEREF как требующие пересчёта."""
    marked = 0
    for p in doc.paragraphs:
        if not p.style.name.startswith('toc'):
            continue
        for el in p._p.iter(qn('w:fldChar')):
            if el.get(qn('w:fldCharType')) == 'begin' and el.get(qn('w:dirty')) is None:
                el.set(qn('w:dirty'), 'true')
                marked += 1
    settings = doc.settings.element
    if settings.find(qn('w:updateFields')) is None:
        upd = OxmlElement('w:updateFields')
        upd.set(qn('w:val'), 'true')
        anchor = None
        for tag in ('w:hdrShapeDefaults', 'w:footnotePr', 'w:endnotePr', 'w:compat'):
            anchor = settings.find(qn(tag))
            if anchor is not None:
                break
        if anchor is not None:
            anchor.addprevious(upd)
        else:
            settings.append(upd)
    return [f'СОДЕРЖАНИЕ: помечено полей на пересчёт — {marked}, включено обновление полей при открытии']


def tidy_appendices(doc):
    out = []
    for p in doc.paragraphs:
        if p.text.strip() == 'ПРИЛОЖЕНИЯ' and p.style.name == 'Heading 1':
            pPr = p._p.find(qn('w:pPr'))
            if pPr.find(qn('w:jc')) is None or pPr.find(qn('w:jc')).get(qn('w:val')) != 'center' \
                    or (pPr.find(qn('w:pageBreakBefore')) is not None
                        and list(pPr).index(pPr.find(qn('w:pageBreakBefore'))) == 0):
                tidy_heading(p)
                out.append('заголовок ПРИЛОЖЕНИЯ: по центру, с новой страницы')
            break
    return out


def main():
    doc = docx.Document(DOCX)
    changes = fix_text(doc) + fix_table(doc) + fix_appendices(doc) + tidy_appendices(doc) \
        + normalize_title_pages(doc) + refresh_toc(doc)
    for c in changes:
        print('-', c)
    doc.save(DOCX)
    print('сохранено:', DOCX)


if __name__ == '__main__':
    main()
