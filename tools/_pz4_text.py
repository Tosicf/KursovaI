# -*- coding: utf-8 -*-
"""Точечные правки текста записки (раунд 4).

  * вводка раздела 3.3 сообщает, что исходные тексты алгоритмов вынесены
    в отдельные файлы решения (папка code);
  * в реферате — фактические количества рисунков и таблиц.
"""
import re

import docx

DOC = 'doc/Курсач-3.docx'


def fix_33_intro(d):
    for p in d.paragraphs:
        if not (p.text or '').startswith('В разделе описаны пять алгоритмов'):
            continue
        for r in p.runs:
            if 'фрагментом программного кода' in (r.text or ''):
                r.text = r.text.replace('фрагментом программного кода',
                                        'листингом программного кода')
            if (r.text or '').startswith('#. Расчётные алгоритмы'):
                r.text = ('#; исходные тексты алгоритмов вынесены в отдельные файлы '
                          'решения (папка code), поэтому алгоритм можно править '
                          'независимо от пояснительной записки. '
                          + r.text[2:])
        return True
    return False


def fix_referat(d):
    figs = sum(1 for p in d.paragraphs if re.match(r'^Рисунок ', p.text.strip()))
    tabs = len(d.tables)
    done = []
    for p in d.paragraphs:
        if not (p.text or '').startswith('Курсовой проект:'):
            continue
        for r in p.runs:
            t = r.text or ''
            new = re.sub(r'\d+\s+с\.', '70 с.', t)
            new = re.sub(r'\d+\s+рис\.', f'{figs} рис.', new)
            new = re.sub(r'\d+\s+табл\.', f'{tabs} табл.', new)
            if new != t:
                r.text = new
                done.append(new)
    return done


def main():
    d = docx.Document(DOC)
    print('раздел 3.3:', fix_33_intro(d))
    print('реферат:', fix_referat(d))
    d.save(DOC)


if __name__ == '__main__':
    main()
