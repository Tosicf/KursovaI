# -*- coding: utf-8 -*-
"""Переработка списка использованных источников в «Исправленная курсовая.docx».

Пользователь: «Можешь переделать источники, там должны быть в основном
электронные ресурсы и методички … добавь своих».

Что делает скрипт:
  * заменяет 12 прежних источников (5 книг, 3 ГОСТа, 4 ссылки) на 16:
    методичка ПолесГУ (взята из «Курсовая работа Пась Антон 24ИТ-3.docx»),
    три ГОСТа и 12 электронных ресурсов (документация Microsoft Learn,
    xUnit, metanit, сайты «Гранд-Смета» и Procore);
  * перенумеровывает ссылки [n] в тексте под новый список;
  * добавляет недостающие ссылки там, где источник упоминается по смыслу
    (ГОСТ 7.32, ГОСТ 19.701, WPF, xUnit, SSMS, metanit);
  * в реферате меняет «12 источников» на «16 источников».

Запуск:  python3 tools/_sources.py "Исправленная курсовая.docx"
"""
import sys

import docx
from docx.oxml.ns import qn

SOURCES = [
    'Объектно-ориентированное проектирование и программирование : методические рекомендации '
    'и требования по выполнению курсовых проектов для студентов общего высшего образования '
    'специальности 6-05-0611-01 «Информационные системы и технологии». - Пинск : ПолесГУ, 2024. - 23 с.',
    'ГОСТ 7.32–2017. Система стандартов по информации, библиотечному и издательскому делу. '
    'Отчёт о научно-исследовательской работе. Структура и правила оформления. - М. : '
    'Стандартинформ, 2017. - 27 с.',
    'ГОСТ 19.701–90. Единая система программной документации. Схемы алгоритмов, программ, '
    'данных и систем. Обозначения условные и правила выполнения. - М. : Стандартинформ, 2010. - 27 с.',
    'ГОСТ 34.601–90. Информационная технология. Комплекс стандартов на автоматизированные '
    'системы. Автоматизированные системы. Стадии создания. - М. : Стандартинформ, 2009. - 6 с.',
    'Entity Framework Core : документация [Электронный ресурс] // Microsoft Learn. - Режим '
    'доступа: https://learn.microsoft.com/ru-ru/ef/core/. - Дата доступа: 05.11.2026.',
    'Metanit.com : руководство по языку программирования C# и платформе .NET [Электронный '
    'ресурс]. - Режим доступа: https://metanit.com/sharp/. - Дата доступа: 05.11.2026.',
    'xUnit.net : документация по библиотеке модульного тестирования [Электронный ресурс]. - '
    'Режим доступа: https://xunit.net/. - Дата доступа: 05.11.2026.',
    '«Гранд-Смета» : официальный сайт программного комплекса [Электронный ресурс]. - Режим '
    'доступа: https://www.grandsmeta.ru/. - Дата доступа: 05.11.2026.',
    'Procore : официальный сайт платформы управления строительством [Электронный ресурс]. - '
    'Режим доступа: https://www.procore.com/. - Дата доступа: 05.11.2026.',
    'Документация .NET 8 [Электронный ресурс] // Microsoft Learn. - Режим доступа: '
    'https://learn.microsoft.com/ru-ru/dotnet/. - Дата доступа: 05.11.2026.',
    'Документация по языку C# [Электронный ресурс] // Microsoft Learn. - Режим доступа: '
    'https://learn.microsoft.com/ru-ru/dotnet/csharp/. - Дата доступа: 05.11.2026.',
    'Документация Microsoft SQL Server [Электронный ресурс] // Microsoft Learn. - Режим '
    'доступа: https://learn.microsoft.com/ru-ru/sql/sql-server/. - Дата доступа: 05.11.2026.',
    'Класс Rfc2898DeriveBytes (PBKDF2) : документация .NET [Электронный ресурс] // Microsoft '
    'Learn. - Режим доступа: https://learn.microsoft.com/ru-ru/dotnet/api/'
    'system.security.cryptography.rfc2898derivebytes. - Дата доступа: 05.11.2026.',
    'Модульное тестирование в .NET [Электронный ресурс] // Microsoft Learn. - Режим доступа: '
    'https://learn.microsoft.com/ru-ru/dotnet/core/testing/. - Дата доступа: 05.11.2026.',
    'Руководство по WPF [Электронный ресурс] // Microsoft Learn. - Режим доступа: '
    'https://learn.microsoft.com/ru-ru/dotnet/desktop/wpf/. - Дата доступа: 05.11.2026.',
    'SQL Server Management Studio : документация [Электронный ресурс] // Microsoft Learn. - '
    'Режим доступа: https://learn.microsoft.com/ru-ru/sql/ssms/. - Дата доступа: 05.11.2026.',
]

# замена «фрагмент -> фрагмент» (в фрагмент входит и сама ссылка [n])
REPLACEMENTS = [
    # перенумерация под новый список
    ('до анализа фактических затрат по завершённым работам [3]',
     'до анализа фактических затрат по завершённым работам [8]'),
    ('«Гранд-Смета», «1С:Смета» и Procore [6]',
     '«Гранд-Смета», «1С:Смета» и Procore [8, 9]'),
    ('в таблице 1.1 [6]', 'в таблице 1.1 [8, 9]'),
    ('PBKDF2 с индивидуальной солью [8, 10]', 'PBKDF2 с индивидуальной солью [11, 13]'),
    ('исключительных ситуаций и сериализации [7]', 'исключительных ситуаций и сериализации [11]'),
    ('инструкции по развёртыванию [3, 11]', 'инструкции по развёртыванию [4, 10]'),
    ('физическом уровнях [4]', 'физическом уровнях [5]'),
    ('анализ отклонений от сметы [2]', 'анализ отклонений от сметы [3]'),
    ('основой для сценариев тестирования [5]', 'основой для сценариев тестирования [1]'),
    ('переиспользовать код между слоями приложения [8, 9]',
     'переиспользовать код между слоями приложения [5, 6, 10]'),
    ('Фрагмент файла приведён в листинге 3.1 [9]', 'Фрагмент файла приведён в листинге 3.1 [10]'),
    ('позволяет покрыть их модульными тестами [2]', 'позволяет покрыть их модульными тестами [14]'),
    # ссылки, которых не хватало
    ('списка использованных источников и приложений.',
     'списка использованных источников и приложений [2].'),
    ('повторяется шапка столбцов', 'повторяется шапка столбцов'),  # заглушка (нет такой фразы — пропустится)
    ('тёмной темы.', 'тёмной темы [15].'),
    ('Модульное тестирование расчётной логики и бизнес-правил выполнено на xUnit',
     'Модульное тестирование расчётной логики и бизнес-правил выполнено на xUnit [7]'),
    ('В SQL Server Management Studio создать пустую базу',
     'В SQL Server Management Studio [16] создать пустую базу'),
    ('по ГОСТ 19.701–90; блоки', 'по ГОСТ 19.701–90 [3]; блоки'),
]


def set_text(p, text):
    runs = p.runs
    if not runs:
        p.add_run(text)
        return
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def replace_in(p, old, new):
    if old not in p.text:
        return False
    for r in p.runs:
        if old in r.text:
            r.text = r.text.replace(old, new)
            return True
    set_text(p, p.text.replace(old, new))
    return True


def rewrite_sources(doc):
    ps = doc.paragraphs
    start = next(i for i, p in enumerate(ps)
                 if p.style.name == 'Heading 1' and p.text.strip().upper().startswith('СПИСОК ИСПОЛЬЗОВАННЫХ'))
    first = next(i for i in range(start + 1, len(ps))
                 if ps[i].text.strip().startswith('1.'))
    old_idx = []
    for i in range(first, len(ps)):
        if ps[i].text.strip() and ps[i].text.strip()[0].isdigit() and '. ' in ps[i].text[:4]:
            old_idx.append(i)
        elif ps[i].text.strip():
            break
    template = ps[first]._p
    # дописать столько абзацев, сколько нужно
    anchor = ps[old_idx[-1]]._p
    for _ in range(len(SOURCES) - len(old_idx)):
        new_p = __import__('copy').deepcopy(template)
        anchor.addnext(new_p)
        anchor = new_p
    ps = doc.paragraphs
    first = next(i for i in range(start + 1, len(ps)) if ps[i].text.strip().startswith('1.'))
    for k, text in enumerate(SOURCES):
        p = ps[first + k]
        set_text(p, f'{k + 1}. {text}')
    return len(old_idx), len(SOURCES)


def main(path):
    doc = docx.Document(path)
    old_n, new_n = rewrite_sources(doc)
    print(f'список источников: было {old_n}, стало {new_n}')

    for old, new in REPLACEMENTS:
        if old == new:
            continue
        targets = [p for p in doc.paragraphs if old in p.text]
        if not targets:
            print('  !! не найдено:', old[:60])
            continue
        for p in targets:
            replace_in(p, old, new)
    # реферат
    for p in doc.paragraphs[:10]:
        if 'источников' in p.text and p.text.strip().startswith('Курсовой проект'):
            replace_in(p, '12 источников', f'{new_n} источников')
            print('реферат:', p.text.strip())
    doc.save(path)
    print('сохранено:', path)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'Исправленная курсовая.docx')
