# -*- coding: utf-8 -*-
"""Создаёт папку code/ — отдельные файлы с исходным кодом пяти алгоритмов.

Файлы нужны, чтобы правки в алгоритмах можно было делать напрямую и чтобы
в пояснительной записке оставались только ссылки на листинги.
Источник — рабочее решение src/; фрагменты репозитория смет вырезаются
из одного файла, потому что в записке им соответствуют разные листинги.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src')
OUT = os.path.join(ROOT, 'code')

EST_REPO = 'src/StroyControl.Data/Repositories/EstimateRepository.cs'


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    print('  +', os.path.relpath(path, ROOT), f'({text.count(chr(10)) + 1} стр.)')


def method_block(text, name):
    """Вырезает метод вместе с xml-комментарием перед ним."""
    lines = text.split('\n')
    start = None
    for i, line in enumerate(lines):
        if re.search(r'\b(Task|void|async Task)[^(]*\b' + name + r'\s*\(', line) and '(' in line:
            start = i
            break
    if start is None:
        raise SystemExit('не найден метод ' + name)
    head = start
    while head > 0 and lines[head - 1].strip().startswith('///'):
        head -= 1
    depth = 0
    opened = False
    end = start
    for i in range(start, len(lines)):
        depth += lines[i].count('{') - lines[i].count('}')
        if '{' in lines[i]:
            opened = True
        if opened and depth <= 0:
            end = i
            break
    return '\n'.join(lines[head:end + 1])


def head_of_file(rel, listing):
    return (f'// {rel}\n'
            f'// Листинг {listing} пояснительной записки «СтройКонтроль».\n'
            f'// Файл можно править напрямую: он повторяет код рабочего решения.\n'
            f'// ------------------------------------------------------------------\n')


def main():
    print('code/:')
    # 1. расчёт отклонений -------------------------------------------------
    for rel in ('src/StroyControl.Core/Dtos/DeviationCalculator.cs',
                'src/StroyControl.Core/Dtos/DeviationRow.cs',
                'src/StroyControl.Core/Enums/DeviationSeverity.cs'):
        body = read(rel)
        write(os.path.join('01-raschet-otkloneniy', os.path.basename(rel)),
              head_of_file(rel, '3.3, таблица 3.2') + body)

    # 2. удаление записи ---------------------------------------------------
    repo = read(EST_REPO)
    gost = ('\n// ============================================================================\n'
            '// Фрагмент класса EstimateRepository: удаление записи сметы.\n'
            '// Полный текст класса — в src/StroyControl.Data/Repositories/EstimateRepository.cs\n'
            '// ============================================================================\n')
    header = ('using StroyControl.Core.Enums;\n'
              'using StroyControl.Core.Exceptions;\n'
              'using StroyControl.Core.Interfaces;\n'
              'using Microsoft.EntityFrameworkCore;\n\n'
              'namespace StroyControl.Data.Repositories;\n\n'
              'public sealed partial class EstimateRepository : RepositoryBase<Estimate>, IEstimateRepository\n{\n')
    body = '\n\n'.join([method_block(repo, 'DeleteItemAsync'),
                        method_block(repo, 'DeleteAsync'),
                        method_block(repo, 'EnsureDraft')])
    write(os.path.join('02-udalenie-zapisi', 'EstimateRepository.Delete.cs'),
          head_of_file(EST_REPO, '3.4') + gost + header + body + '\n}\n')

    # 3. авторизация -------------------------------------------------------
    for rel in ('src/StroyControl.Core/Services/AuthService.cs',
                'src/StroyControl.Core/Security/PasswordHasher.cs'):
        body = read(rel)
        write(os.path.join('03-avtorizaciya', os.path.basename(rel)),
              head_of_file(rel, '3.5') + body)

    # 4. добавление пользователя -------------------------------------------
    rel = 'src/StroyControl.Core/Services/UserService.cs'
    write(os.path.join('04-dobavlenie-polzovatelya', 'UserService.cs'),
          head_of_file(rel, '3.6') + read(rel))

    # 5. фиксация и архивация сметы ----------------------------------------
    gost = ('\n// ============================================================================\n'
            '// Фрагмент класса EstimateRepository: подтверждение, работа и архив сметы.\n'
            '// Полный текст класса — в src/StroyControl.Data/Repositories/EstimateRepository.cs\n'
            '// ============================================================================\n')
    body = '\n\n'.join([method_block(repo, 'ConfirmAsync'),
                        method_block(repo, 'StartWorkAsync'),
                        method_block(repo, 'ArchiveAsync')])
    write(os.path.join('05-fiksaciya-i-arhivaciya', 'EstimateRepository.Fix.cs'),
          head_of_file(EST_REPO, 'Б.1') + gost + header + body + '\n}\n')

    readme = '''# Исходный код пяти алгоритмов

Файлы вынесены из рабочего решения `src/` отдельно, чтобы алгоритмы можно было
править и проверять независимо от пояснительной записки. В самой записке
остались только ссылки на листинги.

| № | Алгоритм | Файлы | Листинг в ПЗ | Рисунок |
|---|----------|-------|--------------|---------|
| 1 | Расчёт отклонений по позиции сметы | `01-raschet-otkloneniy/DeviationCalculator.cs`, `DeviationRow.cs`, `DeviationSeverity.cs` | 3.3, таблица 3.2 | 3.2 |
| 2 | Удаление записи | `02-udalenie-zapisi/EstimateRepository.Delete.cs` | 3.4 | 3.3 |
| 3 | Авторизация пользователя | `03-avtorizaciya/AuthService.cs`, `PasswordHasher.cs` | 3.5 | 3.4 |
| 4 | Добавление нового пользователя | `04-dobavlenie-polzovatelya/UserService.cs` | 3.6 | 3.5 |
| 5 | Фиксация и архивация сметы | `05-fiksaciya-i-arhivaciya/EstimateRepository.Fix.cs` | Б.1 | 3.6 |

## Как править

* `01`–`04` — полные файлы решения: их можно копировать обратно в `src/`
  по указанному в первой строке пути и собирать проект.
* `02` и `05` — фрагменты одного класса `EstimateRepository`, разделённые по
  листингам: в них объявлены только нужные методы, поэтому целиком в проект
  они не вставляются. Правку переносите в
  `src/StroyControl.Data/Repositories/EstimateRepository.cs`.

## Проверка

```
dotnet build KursovaI.sln
dotnet test
```

Расчётные алгоритмы (`DeviationCalculator`, `MinStockCalculator`) покрыты
модульными тестами в `tests/`, поэтому ошибку после правки видно сразу.
'''
    write('README.md', readme)


if __name__ == '__main__':
    main()
