"""Диаграмма размещения (архитектура системы) «СтройКонтроль».

Три узла развёртывания: рабочая станция пользователя с клиентским приложением,
сервер базы данных Microsoft SQL Server и рабочее место администратора БД.

Запуск: python3 tools/render_pz_deploy.py
Результат: docs/pz/img/2-12-deploy.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pzcanvas import Canvas, INK  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'pz', 'img')

CW, CH = 640, 400
NODE_H = 120


def node(c, x, y, w, title, subtitle, artifacts):
    """Узел развёртывания: коробка с заголовком и артефактами внутри."""
    h = NODE_H
    c.rect(x, y, w, h, radius=6, width=1.6)
    c.text(x + w / 2, y + 18, title, size=9.6, bold=True)
    c.text(x + w / 2, y + 33, subtitle, size=7.6, italic=True)
    c.d.line([(x + 8) * c.s, (y + 44) * c.s, (x + w - 8) * c.s, (y + 44) * c.s],
             fill=INK, width=max(1, int(round(0.9 * c.s))))
    ay = y + 60
    for a in artifacts:
        c.rect(x + 12, ay - 13, w - 24, 26, radius=4, width=1.0)
        c.text(x + w / 2, ay, a, size=7.8)
        ay += 34


def build():
    c = Canvas(CW, CH)
    c._owner_ctx('deploy')

    # узел 1 — рабочая станция пользователя
    node(c, 24, 40, 214, 'Рабочая станция', 'Windows 10/11, .NET 8 Desktop Runtime',
         ['Клиентское приложение StroyControl.App', 'Библиотеки Core и Data (.NET 8)'])

    # узел 2 — сервер базы данных
    node(c, 402, 40, 214, 'Сервер базы данных', 'Microsoft SQL Server Express',
         ['База данных StroyControl', 'таблицы, представления, ограничения'])

    # узел 3 — рабочее место администратора БД
    node(c, 213, 262, 214, 'Рабочее место администратора БД', 'Windows 10/11',
         ['SQL Server Management Studio (SSMS)', 'Резервная копия StroyControl.bak'])

    # связь клиента с сервером БД
    c.line((238, 118), (402, 118), width=1.4)
    c.head((238, 118), (402, 118))
    c.head((402, 118), (238, 118))
    c.text(320, 108, 'TDS, TCP-порт 1433', size=7.8)

    # связь администратора с сервером БД
    c.path([(427, 262), (427, 220), (509, 220), (509, 160)], arrow=True, head='open', width=1.4)
    c.text(516, 232, 'резервное копирование', size=7.4, anchor='lm')

    c.save(os.path.join(OUT, '2-12-deploy.png'))
    issues = c.check()
    print('2-12-deploy: замечаний', len(issues))
    for i in issues[:8]:
        print('   !', i)
    return c


if __name__ == '__main__':
    build()
