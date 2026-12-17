# -*- coding: utf-8 -*-
"""Раунд 7: вернуть рисунок 2.9 к прежнему виду (UML-диаграмма состояний).

Пользователь: «Рисунок 2.9 – Диаграмма состояний сметы сделай как было, но
ничего больше не трогай».

Скрипт подменяет в «Курсач-3-2-1.docx» изображение рисунка 2.9 на прежнюю
UML-диаграмму состояний (docs/pz/img/2-18-sostoyaniya.png из коммита 4568501)
и возвращает исходные размеры 5 000 000 x 4 482 757 EMU (пропорция 1,1154).
Остальное содержимое файла не изменяется.

Запуск:  python3 tools/_pz7.py
"""
import os
import subprocess

import docx
from docx.oxml.ns import qn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCX = os.path.join(ROOT, 'Курсач-3-2-1.docx')
CAPTION = 'Рисунок 2.9'
CX, CY = 5000000, 4482757
OLD_REV = '4568501:docs/pz/img/2-18-sostoyaniya.png'


def figure_drawing(doc, caption_prefix):
    """Возвращает (w:drawing, rId) рисунка перед подписью caption_prefix."""
    body = list(doc.element.body.iterchildren())
    last = None
    for el in body:
        if el.tag.endswith('}p'):
            for dr in el.findall('.//' + qn('w:drawing')):
                blips = dr.findall('.//' + qn('a:blip'))
                if blips:
                    last = (dr, blips[0].get(qn('r:embed')))
            p = docx.text.paragraph.Paragraph(el, doc)
            if p.text.strip().startswith(caption_prefix):
                return last
    return None


def main():
    old = subprocess.run(['git', 'show', OLD_REV], cwd=ROOT,
                         capture_output=True, check=True).stdout
    doc = docx.Document(DOCX)

    dr, rId = figure_drawing(doc, CAPTION)
    part = doc.part.related_parts[rId]
    if part.blob == old:
        print('рисунок 2.9 уже в прежнем виде')
    else:
        part._blob = old
        print('рисунок 2.9: изображение заменено на UML-диаграмму,', part.partname)

    # размеры: экстент рисунка и xfrm картинки
    for tag in ('wp:extent', 'a:ext'):
        for el in dr.iter(qn(tag)):
            el.set('cx', str(CX))
            el.set('cy', str(CY))

    doc.save(DOCX)
    print('сохранено:', os.path.basename(DOCX))


if __name__ == '__main__':
    main()
