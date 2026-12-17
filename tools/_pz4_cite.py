# -*- coding: utf-8 -*-
"""Ссылки на источники [n] по тексту записки (замечание «где ссылки?»).

Ссылка добавляется в конце абзаца, найденного по началу текста: так номера
не «съезжают» при последующих правках. Больше всего ссылок — в главе 1.
"""
import copy

import docx

DOC = 'doc/Курсач-3.docx'

CITES = [
    # глава 1 и введение
    ('Пояснительная записка состоит из введения', '[1]'),
    ('Деятельность строительной организации охватывает', '[3]'),
    ('Анализ рынка программного обеспечения для строительной отрасли', '[6]'),
    ('Для определения места разрабатываемого программного средства', '[6]'),
    ('Нефункциональные требования к программе предъявляются следующие', '[8, 10]'),
    ('К программной реализации предъявляются дополнительные требования', '[7]'),
    ('Разработка программного средства включает следующие этапы', '[3, 11]'),
    # глава 2
    ('В главе приведены модели и проектные решения', '[4]'),
    ('Для моделирования алгоритмической и логической реализации операций', '[2]'),
    ('Каждое пожелание заказчика фиксируется', '[5]'),
    ('Для реализации выбрана СУБД Microsoft SQL Server', '[12]'),
    # глава 3
    ('Разработка выполнена на платформе .NET 8', '[8, 9]'),
    ('Все параметры, которые могут отличаться на разных рабочих местах', '[9]'),
    ('В разделе описаны пять алгоритмов', '[2]'),
]


def add_cite(p, marker):
    runs = p.runs
    if not runs:
        return False
    last = runs[-1]
    text = last.text or ''
    tail = f' {marker}.'
    if text.rstrip().endswith('.'):
        keep = text.rstrip()[:-1]
        trail = text[len(text.rstrip()):]
        last.text = keep
        new = copy.deepcopy(last._r)
        last._r.addnext(new)
        r = docx.text.run.Run(new, p)
        r.text = tail + trail
        if r.font.size is None:
            r.font.size = last.font.size
        return True
    last.text = text + tail
    return True


def main():
    d = docx.Document(DOC)
    hit = []
    for prefix, marker in CITES:
        found = None
        for p in d.paragraphs:
            if (p.text or '').strip().startswith(prefix):
                found = p
                break
        if found is None:
            print('  ! не найден абзац:', prefix)
            continue
        if add_cite(found, marker):
            hit.append((prefix[:45], marker))
    for h in hit:
        print('  +', h[1], '→', h[0])
    print('всего ссылок:', len(hit))
    d.save(DOC)


if __name__ == '__main__':
    main()
