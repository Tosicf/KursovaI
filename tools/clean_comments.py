# -*- coding: utf-8 -*-
"""Удаление примечаний (комментариев) из docx.

Пользователь: «в этом файле можешь убрать это поля во всей курсовой» — на снимке
экранa виден примечание преподавателя в области исправлений.

Скрипт удаляет из документа все примечания, не меняя остальное содержимое:
  * элементы w:commentRangeStart / w:commentRangeEnd и прогоны с w:commentReference;
  * части пакета comments.xml, commentsExtended.xml, commentsIds.xml, people.xml;
  * связи этих частей в _rels/document.xml.rels и записи в [Content_Types].xml.

Остальные части пакета копируются байт в байт.

Запуск:  python3 tools/clean_comments.py "Исправленная курсовая.docx"
"""
import os
import re
import shutil
import sys
import zipfile

from lxml import etree

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
R = '{http://schemas.openxmlformats.org/package/2006/relationships}'
COMMENT_PARTS = ('word/comments.xml', 'word/commentsExtended.xml',
                 'word/commentsIds.xml', 'word/people.xml')
COMMENT_RELTYPES = ('comments', 'commentsExtended', 'commentsIds', 'people')


def strip_comments_in_part(xml_bytes):
    """Убирает разметку примечаний из части документа; возвращает (bytes, сколько)."""
    root = etree.fromstring(xml_bytes)
    count = 0
    refs = root.findall('.//' + W + 'commentReference')
    for ref in refs:
        run = ref.getparent()
        if run is not None and etree.QName(run).localname == 'r':
            run.getparent().remove(run)
        else:
            run.remove(ref)
        count += 1
    for local in ('commentRangeStart', 'commentRangeEnd'):
        for el in root.findall('.//' + W + local):
            el.getparent().remove(el)
    return etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True), count


def clean_rels(xml_bytes):
    root = etree.fromstring(xml_bytes)
    removed = []
    for rel in list(root):
        rel_type = (rel.get('Type') or '').rsplit('/', 1)[-1]
        target = (rel.get('Target') or '').replace('\\', '/').split('/')[-1]
        if rel_type in COMMENT_RELTYPES or target in [p.split('/')[-1] for p in COMMENT_PARTS]:
            root.remove(rel)
            removed.append(target)
    return etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True), removed


def clean_content_types(xml_bytes):
    root = etree.fromstring(xml_bytes)
    removed = []
    for el in list(root):
        part = (el.get('PartName') or '').lstrip('/')
        if part in COMMENT_PARTS:
            root.remove(el)
            removed.append(part)
    return etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True), removed


def main(path):
    tmp = path + '.tmp'
    total = 0
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            if item.filename in COMMENT_PARTS:
                print('удалена часть:', item.filename)
                continue
            data = src.read(item.filename)
            if item.filename == 'word/_rels/document.xml.rels':
                data, removed = clean_rels(data)
                print('убраны связи:', removed)
            elif item.filename == '[Content_Types].xml':
                data, removed = clean_content_types(data)
                if removed:
                    print('убраны записи типов:', removed)
            elif item.filename.endswith('.xml') and b'commentReference' in data:
                data, n = strip_comments_in_part(data)
                if n:
                    total += n
                    print(f'{item.filename}: удалено примечаний — {n}')
            dst.writestr(item, data)
    shutil.move(tmp, path)
    print('всего удалено примечаний:', total)

    # контроль: ни одной ссылки на примечания не осталось
    with zipfile.ZipFile(path) as z:
        left = [n for n in z.namelist()
                if b'commentReference' in z.read(n) or b'commentRangeStart' in z.read(n)]
    print('остались упоминания в:', left or 'нет')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'Исправленная курсовая.docx')
