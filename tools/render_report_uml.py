#!/usr/bin/env python3
"""Диаграммы отчёта «СтройКонтроль» в стиле методички (Rational Rose, ч/б).

Стиль и правила взяты из «Методические рекомендации к л.р. UML и Rational Rose»
(Боггс, упражнения 1–8):

  * только чёрные линии и белая заливка, без цвета и градиентов;
  * актёр — «палка-фигурка» с подписью под ней; вариант использования — эллипс;
  * класс — прямоугольник из трёх секций (имя / атрибуты / операции);
  * линия жизни объекта — пунктир, сообщения — горизонтальные стрелки с номерами;
  * кооперация — объекты и связи с номерами сообщений;
  * блоки соединены линиями, которые не пересекаются и не «висят»:
    каждая линия начинается и заканчивается на границе фигуры.

После построения каждая схема проверяется методом Canvas.check(): скрипт
печатает пересечения линий, проход линий через блоки и выход за холст.

Запуск:  python3 tools/render_report_uml.py
Результат: docs/diagrams/img/*.png (13 рисунков отчёта).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pzcanvas import Canvas, INK  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, 'docs', 'diagrams', 'img')
os.makedirs(IMG, exist_ok=True)

OUT = sys.argv[1] if len(sys.argv) > 1 else IMG   # можно писать в /tmp для проверки

TITLE_SIZE = 15
FONT = 12


# ------------------------------------------------------------------ геометрия
def ellipse_pt(cx, cy, rx, ry, tx, ty):
    """Точка на границе эллипса по направлению к (tx, ty)."""
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    k = 1.0 / math.hypot(dx / rx, dy / ry)
    return cx + dx * k, cy + dy * k


def rect_pt(cx, cy, w, h, tx, ty):
    """Точка на границе прямоугольника по направлению к (tx, ty)."""
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    sx = (w / 2.0) / abs(dx) if dx else float('inf')
    sy = (h / 2.0) / abs(dy) if dy else float('inf')
    k = min(sx, sy)
    return cx + dx * k, cy + dy * k


def clip_between(box_from, box_to):
    """Соединение двух блоков: от границы первого до границы второго."""
    (cx1, cy1, w1, h1) = box_from
    (cx2, cy2, w2, h2) = box_to
    p1 = rect_pt(cx1, cy1, w1, h1, cx2, cy2)
    p2 = rect_pt(cx2, cy2, w2, h2, cx1, cy1)
    return p1, p2


def link(c, a, b, head='open', dash=False, width=1.3, label=None, at=0.5, off=13,
         size=FONT, anchor='mm'):
    """Линия от блока a к блоку b: (cx, cy, w, h) — рамка блока."""
    p, q = clip_between(a, b)
    c.path([p, q], arrow=bool(head), dash=dash, width=width, head=head or 'open')
    if label:
        x = p[0] + (q[0] - p[0]) * at
        y = p[1] + (q[1] - p[1]) * at - off
        c.text(x, y, label, size=size, anchor=anchor)
    return p, q


def dashed_link(c, a, b, label, at=0.5, off=-12, size=FONT):
    p, q = clip_between(a, b)
    c.path([p, q], arrow=True, dash=True, width=1.2, head='open')
    x = p[0] + (q[0] - p[0]) * at
    y = p[1] + (q[1] - p[1]) * at + off
    c.text(x, y, label, size=size, anchor='mm')


# ------------------------------------------------------------------ фигуры
def usecase(c, cx, cy, text, rx=112, ry=34, size=FONT):
    c.ellipse(cx, cy, rx, ry, text, size=size)
    return (cx, cy, rx * 2, ry * 2)


def actor(c, cx, cy, name, size=FONT):
    c.actor(cx, cy, name, size=size, label_side='below')
    return (cx, cy + 26, 40, 96)


def uml_class(c, x, y, w, name, attrs=(), ops=(), stereotype=None, size=FONT,
              min_h=0, bold_name=True):
    """Класс в стиле Rose: секции рисуются только при наличии содержимого."""
    head = 22 + (16 if stereotype else 0)
    ah = len(attrs) * 16 + 12 if attrs else 0
    oh = len(ops) * 16 + 12 if ops else 0
    h = max(head + ah + oh, 48, min_h)
    c.rect(x, y, w, h, node=True)
    cy = y + 12
    if stereotype:
        c.text(x + w / 2, cy, f'«{stereotype}»', size=size - 1)
        cy += 16
    c.text(x + w / 2, cy, name, size=size, bold=bold_name)

    def hline(yy):
        c.d.line([x * c.s, yy * c.s, (x + w) * c.s, yy * c.s], fill=INK,
                 width=max(1, int(round(1.0 * c.s))))

    y_sep = y + head
    if attrs or ops:
        hline(y_sep)
    yy = y_sep + 14
    for a in attrs:
        c.text(x + 8, yy, a, size=size - 1, anchor='lm')
        yy += 16
    if ops:
        y_sep2 = y_sep + ah
        if attrs:
            hline(y_sep2)
        yy = y_sep2 + 14
        for o in ops:
            c.text(x + 8, yy, o, size=size - 1, anchor='lm')
            yy += 16
    return (x + w / 2, y + h / 2, w, h)


def state_box(c, cx, cy, text, w=150, h=44, size=FONT, sub=None):
    c.rect(cx - w / 2, cy - h / 2, w, h, radius=11)
    if sub:
        c.text(cx, cy - 7, text, size=size)
        c.text(cx, cy + 11, sub, size=size - 2, italic=True)
    else:
        c.text(cx, cy, text, size=size)
    return (cx, cy, w, h)


def start_dot(c, cx, cy, r=6):
    c.circle(cx, cy, r)
    return (cx, cy, 2 * r, 2 * r)


def end_dot(c, cx, cy, r=8):
    c.circle(cx, cy, r)
    c.circle(cx, cy, r - 3.2, filled=False)
    return (cx, cy, 2 * r, 2 * r)


def component(c, cx, cy, w, h, name, size=FONT):
    x, y = cx - w / 2, cy - h / 2
    c.rect(x, y, w, h)
    # значок компонента на левом краю
    bx, by = x + 8, cy - 9
    c.rect(bx, by, 16, 18, node=False)
    c.rect(bx + 5, by, 16, 18, node=False)
    c.text(bx + 12, cy + 14, '', size=size)
    c.text(cx + 10, cy, name, size=size)
    return (cx, cy, w, h)


def node3d(c, cx, cy, w, h, name, stereotype='device', size=FONT, members=()):
    """Узел развёртывания: объёмная призма и подпись внизу."""
    x, y = cx - w / 2, cy - h / 2
    d = 12
    c.d.polygon([(x * c.s, (y + d) * c.s), ((x + d) * c.s, y * c.s),
                 ((x + w) * c.s, y * c.s), ((x + w - d) * c.s, (y + d) * c.s)],
                fill='white', outline=INK, width=max(1, int(round(1.4 * c.s))))
    c.d.polygon([((x + w - d) * c.s, (y + d) * c.s), ((x + w) * c.s, y * c.s),
                 ((x + w) * c.s, (y + h - d) * c.s), ((x + w - d) * c.s, (y + h) * c.s)],
                fill='white', outline=INK, width=max(1, int(round(1.4 * c.s))))
    c.rect(x, y + d, w - d, h - d, node=True)
    # перекрыть лишние линии внутри
    c.text(cx - d / 2, y + d + 16, f'«{stereotype}»', size=size - 2)
    c.text(cx - d / 2, y + d + 34, name, size=size, bold=True)
    yy = y + d + 56
    for m in members:
        c.text(cx - d / 2, yy, m, size=size - 2)
        yy += 18
    return (cx, cy, w, h)


def frame_label(c, x, y, text, size=FONT - 1):
    c.text(x, y, text, size=size, anchor='lm')


def check(c, name):
    c.check()
    if c.issues:
        print(f'  !! {name}: {len(c.issues)} замечаний')
        for msg in c.issues[:12]:
            print('     -', msg)
    return c


# =====================================================================
#  Оформление «как в Исправленной курсовой»: серые шапки классов,
#  иконки полей/свойств и методов, дерево наследования с полой стрелкой
# =====================================================================
IK_HDR = '#ededed'


def ik_icon(c, x, y, kind):
    """Иконка члена класса: □ — поле/свойство, ◇ — метод."""
    if kind == 'method':
        c.d.polygon([(x * c.s, y * c.s), ((x + 6) * c.s, (y - 4.5) * c.s),
                     ((x + 12) * c.s, y * c.s), ((x + 6) * c.s, (y + 4.5) * c.s)],
                    outline=INK, width=max(1, int(round(1.0 * c.s))))
    else:
        c.d.rectangle([x * c.s, (y - 4.5) * c.s, (x + 9) * c.s, (y + 4.5) * c.s],
                      outline=INK, width=max(1, int(round(1.0 * c.s))))


def ik_box(c, x, y, w, name, kind=None, sections=(), size=12, name_size=13):
    """Класс в стиле «Исправленной курсовой»: серая шапка, секции с иконками."""
    head = 16 + 20 + (18 if kind else 0)
    body = 0
    for title, items in sections:
        body += (20 if title else 6) + len(items) * 18
    h = head + body + 10

    c.rect(x, y, w, h, node=True, width=1.2)
    c.d.rectangle([(x + 1.5) * c.s, (y + 1.5) * c.s, (x + w - 1.5) * c.s, (y + head) * c.s],
                  fill=IK_HDR)

    def hline(yy, width=1.0):
        c.d.line([x * c.s, yy * c.s, (x + w) * c.s, yy * c.s], fill=INK,
                 width=max(1, int(round(width * c.s))))

    c.text(x + 12, y + 16, name, size=name_size, bold=True, anchor='lm')
    yy = y + 16
    if kind:
        c.text(x + 12, y + 36, kind, size=size - 1, anchor='lm')
        yy = y + 40
    hline(head)

    yy += 16
    for title, items in sections:
        if title:
            c.d.rectangle([(x + 1.5) * c.s, (yy - 12) * c.s, (x + w - 1.5) * c.s,
                           (yy + 4) * c.s], fill=IK_HDR)
            c.text(x + 12, yy - 4, title, size=size - 1, anchor='lm')
            hline(yy + 4)
            yy += 24
        else:
            yy += 2
        for item in items:
            ik_icon(c, x + 14, yy, 'method' if '(' in item else 'field')
            c.text(x + 32, yy, item, size=size - 1, anchor='lm')
            yy += 18
    # рамку повторяем поверх заливок, чтобы шапка не «съедала» границы
    c.d.rectangle([x * c.s, y * c.s, (x + w) * c.s, (y + h) * c.s],
                  outline=INK, width=max(1, int(round(1.2 * c.s))))
    return (x, y, w, h)


def ik_tree(c, parent, children):
    """Дерево наследования: полая стрелка у предка и общий ствол слева."""
    px, py, pw, ph = parent
    sx = px + 24
    c.hollow_head((sx, py + ph + 16), (sx, py + ph), size=11)
    last = children[-1]
    c.line((sx, py + ph), (sx, last[1] + 13), width=1.2)
    for ch in children:
        cy = ch[1] + 13
        c.line((sx, cy), (ch[0], cy), width=1.2)


# =====================================================================
#  Рисунок 1. Диаграмма вариантов использования
# =====================================================================
def fig_01():
    """Варианты использования: лучи-шины от актёров, нумерация ВИ-n."""
    c = Canvas(1440, 1260, scale=3)
    RX, RY = 240, 32
    XC, XR, RX_R = 720, 1220, 150
    TRUNK = 420

    rows = [
        ('ВИ-1. Войти в систему', 150),
        ('ВИ-2. Вести справочники', 235),
        ('ВИ-3. Управлять сотрудниками', 320),
        ('ВИ-4. Настроить подключение к БД', 405),
        ('ВИ-5. Вести смету и позиции', 490),
        ('ВИ-6. Утвердить смету', 575),
        ('ВИ-7. Анализировать отклонения', 660),
        ('ВИ-8. Оформить поступление', 745),
        ('ВИ-9. Смотреть остатки и дефицит', 830),
        ('ВИ-10. Оформить списание', 915),
        ('ВИ-11. Смотреть сметы и отклонения', 1050),
    ]
    Y = {t.split('.')[0]: y for t, y in rows}

    c.rect(360, 70, 1040, 1080, node=False, width=1.3)
    c.text(880, 92, 'СтройКонтроль', size=FONT + 2, bold=True)

    # --- обобщение актёров: «Сотрудник» и общий ствол
    c.actor(120, 60, '', size=FONT)
    c.text(144, 80, 'Сотрудник', size=FONT, bold=True, anchor='lm')
    c.hollow_head((120, 134), (120, 118), size=11)

    roles = [
        ('Администратор', 320, ['ВИ-2', 'ВИ-3', 'ВИ-4']),
        ('Инженер ПТО', 575, ['ВИ-5', 'ВИ-6', 'ВИ-7']),
        ('Снабженец', 787, ['ВИ-8', 'ВИ-9']),
        ('Прораб', 915, ['ВИ-10']),
        ('Бухгалтер', 1050, ['ВИ-11']),
    ]

    c.line((120, 134), (120, 1050), width=1.1)
    c.line((120, 150), (XC - RX, 150), width=1.2)          # Сотрудник → ВИ-1

    for name, yc, keys in roles:
        c.actor(290, yc - 18, '', size=FONT)
        c.text(290, yc + 76, name, size=FONT, bold=True)
        c.line((120, yc), (272, yc), width=1.1)             # обобщение
        c.line((306, yc), (TRUNK, yc), width=1.2)           # луч к шине
        ys = [Y[k] for k in keys]
        c.line((TRUNK, min(ys)), (TRUNK, max(ys)), width=1.2)
        for y in ys:
            c.path([(TRUNK, y), (XC - RX, y)], arrow=True, width=1.2)

    # --- включения и расширение (правый столбец)
    inc = [
        ('ВИ-1', 'Проверить права доступа'),
        ('ВИ-5', 'Рассчитать минимальный запас'),
        ('ВИ-10', 'Проверить остаток материала'),
    ]
    for key, text in inc:
        y = Y[key]
        c.path([(XC + RX, y), (XR - RX_R, y)], arrow=True, dash=True, width=1.2)
        c.text((XC + RX + XR - RX_R) / 2, y - 11, '«include»', size=FONT - 2)

    y_ext = Y['ВИ-11']
    c.path([(XR - RX_R, y_ext), (XC + RX, y_ext)], arrow=True, dash=True, width=1.2)
    c.text((XC + RX + XR - RX_R) / 2, y_ext - 11, '«extend»', size=FONT - 2)

    for text, y in rows:
        c.ellipse(XC, y, RX, RY, text, size=FONT)
    for key, text in inc:
        c.ellipse(XR, Y[key], RX_R, 30, text, size=FONT - 1)
    c.ellipse(XR, y_ext, RX_R, 30, 'ВИ-12. Экспортировать отчёт', size=FONT - 1)

    check(c, 'рис. 1')
    c.save(os.path.join(OUT, '01-use-case.png'))
    print('ok 1')


# =====================================================================
#  Вспомогательные примитивы для диаграмм последовательности и кооперации
# =====================================================================
def object_box(c, cx, cy, name, w=160, h=52):
    c.rect(cx - w / 2, cy - h / 2, w, h, node=True)
    lines = name.split('\n')
    if len(lines) == 1:
        c.text(cx, cy, name, size=FONT)
    else:
        c.text(cx, cy - 9, lines[0], size=FONT)
        c.text(cx, cy + 9, lines[1], size=FONT - 1, italic=True)
    return (cx, cy, w, h)


def seq_message(c, x1, x2, y, text, kind='call'):
    """Сообщение диаграммы последовательности."""
    if kind == 'self':
        c.line((x1, y), (x1 + 46, y), width=1.2)
        c.line((x1 + 46, y), (x1 + 46, y + 22), width=1.2)
        c.path([(x1 + 46, y + 22), (x1 + 6, y + 22)], arrow=True, width=1.2)
        c.text(x1 + 56, y + 6, text, size=FONT - 1, anchor='lm')
        return
    c.path([(x1, y), (x2, y)], arrow=True, dash=(kind == 'return'), width=1.2)
    c.text((x1 + x2) / 2, y - 12, text, size=FONT - 1)


def seq_top(c, lifelines, top, bottom):
    """Заголовки линий жизни диаграммы последовательности."""
    c.skip_crossings = True
    for x, title, kind in lifelines:
        if kind == 'actor':
            c.actor(x, top - 26, '', size=FONT)
            c.text(x, top + 48, title, size=FONT, bold=True)
            c._dashed((x, top + 64), (x, bottom), INK, 1.0, dash=6, gap=5)
        else:
            object_box(c, x, top, title, w=172, h=56)
            c._dashed((x, top + 28), (x, bottom), INK, 1.0, dash=6, gap=5)


# =====================================================================
#  Рисунок 2. Последовательность: вход в систему
# =====================================================================
def fig_02():
    c = Canvas(1400, 800, scale=3)
    top, bottom = 96, 690
    X = {'user': 70, 'win': 250, 'vm': 470, 'auth': 690,
         'repo': 900, 'sess': 1100, 'main': 1300}
    lifelines = [
        (X['user'], 'Пользователь', 'actor'),
        (X['win'], 'окно входа\n: LoginWindow', 'object'),
        (X['vm'], 'модель входа\n: LoginViewModel', 'object'),
        (X['auth'], 'сервис доступа\n: AuthService', 'object'),
        (X['repo'], 'репозиторий\n: UserRepository', 'object'),
        (X['sess'], 'сервис сессии\n: SessionService', 'object'),
        (X['main'], 'главное окно\n: MainWindow', 'object'),
    ]
    seq_top(c, lifelines, top, bottom)

    seq_message(c, X['user'], X['win'], 175, '1: ввести логин и пароль')
    seq_message(c, X['win'], X['vm'], 221, '2: LoginCommand')
    seq_message(c, X['vm'], X['auth'], 267, '3: SignInAsync(login, password)')
    seq_message(c, X['auth'], X['repo'], 313, '4: FindByLoginAsync(login)')
    seq_message(c, X['repo'], X['auth'], 359, '5: User', 'return')
    seq_message(c, X['auth'], X['auth'], 405, '6: Verify(password, hash)', 'self')
    seq_message(c, X['auth'], X['vm'], 470, '7: результат проверки', 'return')
    seq_message(c, X['vm'], X['sess'], 516, '8: SignIn(user)')
    seq_message(c, X['sess'], X['vm'], 562, '9: права роли', 'return')
    seq_message(c, X['vm'], X['win'], 608, '10: DialogResult = true', 'return')
    seq_message(c, X['win'], X['main'], 654, '11: открыть главное окно')

    c.text(700, 730, 'Сплошная стрелка — вызов, пунктирная — возврат значения; '
                     'номер — порядок сообщений', size=FONT - 1)
    check(c, 'рис. 2')
    c.save(os.path.join(OUT, '03-sequence-login.png'))
    print('ok 2')


# =====================================================================
#  Рисунок 3. Последовательность: формирование сметы
# =====================================================================
def fig_03():
    c = Canvas(1400, 900, scale=3)
    top, bottom = 96, 800
    X = {'pto': 70, 'view': 270, 'vm': 520, 'repo': 780,
         'stock': 1030, 'mat': 1270}
    lifelines = [
        (X['pto'], 'Инженер ПТО', 'actor'),
        (X['view'], 'раздел «Сметы»\n: EstimatesView', 'object'),
        (X['vm'], 'модель раздела\n: EstimatesViewModel', 'object'),
        (X['repo'], 'репозиторий\n: EstimateRepository', 'object'),
        (X['stock'], 'сервис запаса\n: MinStockService', 'object'),
        (X['mat'], 'справочник\n: MaterialsViewModel', 'object'),
    ]
    seq_top(c, lifelines, top, bottom)

    seq_message(c, X['pto'], X['view'], 175, '1: открыть раздел «Сметы»')
    seq_message(c, X['view'], X['vm'], 221, '2: LoadAsync()')
    seq_message(c, X['vm'], X['repo'], 267, '3: GetAllWithItemsAsync()')
    seq_message(c, X['repo'], X['vm'], 313, '4: IReadOnlyList<Estimate>', 'return')
    seq_message(c, X['vm'], X['view'], 359, '5: сметы для таблицы', 'return')
    seq_message(c, X['pto'], X['view'], 405, '6: правка позиции сметы')
    seq_message(c, X['view'], X['vm'], 451, '7: SaveItemAsync(item)')
    seq_message(c, X['vm'], X['repo'], 497, '8: сохранение позиции')
    seq_message(c, X['repo'], X['vm'], 543, '9: item.Id', 'return')
    seq_message(c, X['vm'], X['stock'], 589, '10: BuildSuggestionsAsync(projectId)')
    seq_message(c, X['stock'], X['repo'], 635, '11: SUM(PlannedQuantity) по сметам')
    seq_message(c, X['stock'], X['mat'], 681, '12: пометить «ниже минимума»')
    seq_message(c, X['vm'], X['view'], 727, '13: итоги и сводка', 'return')
    seq_message(c, X['vm'], X['vm'], 773, '14: PlannedCost = Qty × Price', 'self')

    c.text(700, 855, 'Предложения по минимальному запасу пересчитываются после сохранения '
                     'каждой позиции-материала', size=FONT - 1)
    check(c, 'рис. 3')
    c.save(os.path.join(OUT, '07-sequence-estimate.png'))
    print('ok 3')


def edge_label(c, a, b, text, t=0.5, off=20, size=FONT - 1, anchor=None):
    """Подпись связи: у вертикальных линий — справа/слева, у горизонтальных — сверху/снизу."""
    p, q = clip_between(a, b)
    lx, ly = q[0] - p[0], q[1] - p[1]
    ln = math.hypot(lx, ly) or 1.0
    x = p[0] + lx * t
    y = p[1] + ly * t
    if abs(ly) > abs(lx) * 1.6:            # почти вертикальная линия
        c.text(x + (14 if off > 0 else -14), y, text, size=size,
               anchor=anchor or ('lm' if off > 0 else 'rm'))
    else:                                   # горизонтальная или наклонная
        c.text(x, y - off, text, size=size, anchor=anchor or 'mm')


def collab(c, cx, cy, name, w=180, h=56):
    """Объект диаграммы кооперации: «имя : Класс» с подчёркиванием."""
    x, y = cx - w / 2, cy - h / 2
    c.rect(x, y, w, h)
    lines = name.split('\n')
    c.text(cx, cy - 9, lines[0], size=FONT)
    c.text(cx, cy + 10, lines[1], size=FONT - 1, italic=True)
    lw = c.tw(lines[0], FONT) / 2
    c.d.line([(cx - lw) * c.s, (cy - 18) * c.s, (cx + lw) * c.s, (cy - 18) * c.s],
             fill=INK, width=max(1, int(round(1.0 * c.s))))
    return (cx, cy, w, h)


def collab_link(c, a, b, labels, dash=False):
    """Связь кооперации: подписи сообщений вдоль линии."""
    p, q = clip_between(a, b)
    c.path([p, q], arrow=True, dash=dash, width=1.2)
    n = len(labels)
    for i, text in enumerate(labels):
        t = (i + 1) / (n + 1)
        x = p[0] + (q[0] - p[0]) * t
        y = p[1] + (q[1] - p[1]) * t
        vert = abs(q[0] - p[0]) < abs(q[1] - p[1])
        if vert:
            c.text(x + 12, y, text, size=FONT - 1, anchor='lm')
        else:
            c.text(x, y - 12, text, size=FONT - 1)


def msg2(c, x, y, main, gloss, anchor='mm', size=FONT - 1, gsize=FONT - 2):
    """Подпись сообщения кооперации: обозначение и перевод в скобках."""
    c.text(x, y - 10, main, size=size, anchor=anchor)
    c.text(x, y + 11, gloss, size=gsize, anchor=anchor, italic=True)


# =====================================================================
#  Рисунок 4. Кооперация: вход в систему
# =====================================================================
def fig_04():
    """Кооперация «вход в систему»: сетка объектов, ортогональные связи,
    нумерованные сообщения, возвраты — пунктиром рядом с вызовом."""
    c = Canvas(1360, 920, scale=3)
    W, H = 300, 70

    a = actor(c, 120, 174, 'Пользователь', size=FONT)
    win = collab(c, 620, 200, 'окно входа\n: LoginWindow', w=W, h=H)
    vm = collab(c, 620, 400, 'модель входа\n: LoginViewModel', w=W, h=H)
    auth = collab(c, 1080, 400, 'сервис доступа\n: AuthService', w=W, h=H)
    repo = collab(c, 1080, 620, 'репозиторий\n: UserRepository', w=W, h=H)
    db = collab(c, 1080, 840, 'база данных\n: SQL Server', w=W, h=H)
    sess = collab(c, 620, 620, 'сервис сессии\n: SessionService', w=W, h=H)

    # 1: логин и пароль
    c.path([(140, 200), (470, 200)], arrow=True, width=1.2)
    msg2(c, 305, 200, '1: логин и пароль', '(ввод учётных данных)')

    # 2: LoginCommand
    c.path([(620, 235), (620, 365)], arrow=True, width=1.2)
    msg2(c, 632, 300, '2: LoginCommand', '(команда входа)', anchor='lm')

    # 3: SignInAsync()
    c.path([(770, 400), (930, 400)], arrow=True, width=1.2)
    msg2(c, 850, 400, '3: SignInAsync()', '(проверка пароля)')

    # 4: FindByLoginAsync() и возврат «учётная запись»
    c.path([(1092, 435), (1092, 585)], arrow=True, width=1.2)
    msg2(c, 1104, 496, '4: FindByLoginAsync()', '(поиск по логину)', anchor='lm')
    c.path([(1066, 585), (1066, 437)], arrow=True, dash=True, width=1.2)
    c.text(1054, 545, '«учётная запись»', size=FONT - 2, anchor='rm')

    # 5: SELECT dbo.users и возврат «строка пользователя»
    c.path([(1092, 655), (1092, 805)], arrow=True, width=1.2)
    msg2(c, 1104, 730, '5: SELECT dbo.users', '(выборка учётных записей)', anchor='lm')
    c.path([(1066, 805), (1066, 657)], arrow=True, dash=True, width=1.2)
    c.text(1054, 700, '«строка пользователя»', size=FONT - 2, anchor='rm')

    # 6: SignIn(user) и возврат «права роли»
    c.path([(620, 435), (620, 585)], arrow=True, width=1.2)
    msg2(c, 632, 510, '6: SignIn(user)', '(открытие сессии)', anchor='lm')
    c.path([(594, 585), (594, 437)], arrow=True, dash=True, width=1.2)
    c.text(582, 548, '«права роли»', size=FONT - 2, anchor='rm')

    c.text(680, 895, 'Номер сообщения задаёт порядок обмена; возвраты показаны пунктиром',
           size=FONT - 1)
    check(c, 'рис. 4')
    c.save(os.path.join(OUT, '08-cooperation-login.png'))
    print('ok 4')


# =====================================================================
#  Рисунок 5. Кооперация: отчёт об отклонениях
# =====================================================================
def fig_05():
    """Кооперация «отчёт об отклонениях»: те же правила — сетка, ортогональные
    связи, нумерация по порядку обмена."""
    c = Canvas(1360, 940, scale=3)
    W, H = 300, 70

    actor(c, 120, 174, 'Пользователь', size=FONT)
    view = collab(c, 620, 200, 'раздел «Отклонения»\n: DeviationsView', w=W, h=H)
    vm = collab(c, 620, 400, 'модель раздела\n: DeviationsViewModel', w=W, h=H)
    service = collab(c, 1080, 400, 'сервис анализа\n: DeviationService', w=W, h=H)
    repo = collab(c, 1080, 620, 'репозиторий\n: EstimateRepository', w=W, h=H)
    db = collab(c, 1080, 840, 'база данных\n: SQL Server', w=W, h=H)
    calc = collab(c, 180, 400, 'калькулятор\n: DeviationCalculator', w=W, h=H)
    exp = collab(c, 180, 620, 'экспортёр\n: XlsxReportExporter', w=W, h=H)

    # 1: «Сформировать»
    c.path([(140, 200), (470, 200)], arrow=True, width=1.2)
    msg2(c, 305, 200, '1: «Сформировать»', '(команда пользователя)')

    # 2: команда построения отчёта
    c.path([(620, 235), (620, 365)], arrow=True, width=1.2)
    msg2(c, 632, 300, '2: BuildReportCommand', '(команда построения)', anchor='lm')

    # 3: BuildReportAsync()
    c.path([(770, 400), (930, 400)], arrow=True, width=1.2)
    msg2(c, 850, 400, '3: BuildReportAsync()', '(построение отчёта)')

    # 4: запросы плана и факта
    c.path([(1092, 435), (1092, 585)], arrow=True, width=1.2)
    c.text(1104, 480, '4: GetPlanAsync(),', size=FONT - 2, anchor='lm')
    c.text(1104, 496, 'GetFactAsync()', size=FONT - 2, anchor='lm')
    c.text(1104, 512, '(запросы плана и факта)', size=FONT - 2, anchor='lm', italic=True)
    c.path([(1066, 585), (1066, 437)], arrow=True, dash=True, width=1.2)
    c.text(1054, 545, '«план и факт»', size=FONT - 2, anchor='rm')

    # 5: выборка смет и списаний из базы
    c.path([(1092, 655), (1092, 805)], arrow=True, width=1.2)
    msg2(c, 1104, 730, '5: SELECT смет и списаний', '(выборка из базы)', anchor='lm')
    c.path([(1066, 805), (1066, 657)], arrow=True, dash=True, width=1.2)
    c.text(1054, 700, '«строки выборки»', size=FONT - 2, anchor='rm')

    # 6: CreateRow() и возврат строки отчёта
    c.path([(470, 400), (330, 400)], arrow=True, width=1.2)
    c.text(400, 371, '6: CreateRow()', size=FONT - 1)
    c.text(400, 389, '(расчёт строки)', size=FONT - 2, italic=True)
    c.path([(330, 414), (468, 414)], arrow=True, dash=True, width=1.2)
    c.text(400, 432, '«строка отчёта»', size=FONT - 2)

    # 7: Export(rows) — от модели представления к экспортёру
    c.path([(500, 435), (500, 520), (180, 520), (180, 585)], arrow=True, width=1.2)
    msg2(c, 340, 520, '7: Export(rows)', '(сохранение файла)')

    c.text(680, 915, 'Расчёт отклонений вынесен в статический калькулятор, поэтому '
                     'формула покрыта модульными тестами', size=FONT - 1)
    check(c, 'рис. 5')
    c.save(os.path.join(OUT, '09-cooperation-deviation.png'))
    print('ok 5')


# =====================================================================
#  Рисунок 6. Классы анализа: границы, управления, сущности
# =====================================================================
def fig_06():
    c = Canvas(1120, 720, scale=3)
    W_B, W_C, W_E = 176, 200, 180
    y_b, y_c, y_e = 60, 250, 470

    cols = [
        (150, 'Окно входа', ['+ ShowDialog()', '+ ErrorText : string'],
         'Сервис доступа', ['+ SignInAsync(login, pass)', '+ SignOut()'],
         'Пользователь', ['+ Login : string', '+ PasswordHash : string', '+ Role : UserRole']),
        (440, 'Главное окно', ['+ Navigation : list', '+ ShowPage(page)'],
         'Сервис сессии', ['+ CurrentUser : User', '+ CanEditEstimates : bool'],
         'Сессия', ['+ User : Пользователь', '+ Started : DateTime']),
        (730, 'Окно редактора', ['+ ShowDialog() : bool', '+ Validate() : string'],
         'Сервис учёта', ['+ CreateDeliveryAsync()', '+ CreateUsageAsync()'],
         'Поступление', ['+ Number : string', '+ Date : DateTime', '+ Items : list']),
        (1000, 'Раздел отчёта', ['+ Period : date', '+ Export()'],
         'Сервис анализа', ['+ BuildReportAsync(id)', '+ Classify(row)'],
         'Отклонение', ['+ Material : string', '+ CostDeviation : decimal']),
    ]

    for (cx, bn, battrs, cn, cops, en, eattrs) in cols:
        b = uml_class(c, cx - W_B / 2, y_b, W_B, bn, battrs, [], 'boundary')
        ctl = uml_class(c, cx - W_C / 2, y_c, W_C, cn, [], cops, 'control')
        e = uml_class(c, cx - W_E / 2, y_e, W_E, en, eattrs, [], 'entity')
        link(c, b, ctl)
        link(c, ctl, e)

    c.text(560, 700, 'Границы (boundary) — окна WPF, управления (control) — сервисы, '
                     'сущности (entity) — модель EF Core', size=FONT - 1)
    check(c, 'рис. 6')
    c.save(os.path.join(OUT, '02-analysis-classes.png'))
    print('ok 6')


def exit_pt(box, cx, cy):
    """Точка на границе блока по направлению к точке (cx, cy) из центра блока."""
    bcx, bcy, w, h = box
    return rect_pt(bcx, bcy, w, h, cx, cy)


def pair_links(c, a, b, sep=11):
    """Две параллельные связи «туда» и «обратно» между блоками a и b."""
    (cx1, cy1, w1, h1) = a
    (cx2, cy2, w2, h2) = b
    dx, dy = cx2 - cx1, cy2 - cy1
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    for sgn in (1, -1):
        t1 = (cx1 + nx * sep * sgn, cy1 + ny * sep * sgn)
        t2 = (cx2 + nx * sep * sgn, cy2 + ny * sep * sgn)
        p = exit_pt(a, *t2)
        q = exit_pt(b, *t1)
        c.path([p, q], arrow=True, width=1.1)


# =====================================================================
#  Рисунок 7. Классы проектирования: шаблоны Repository, MVVM, Strategy
# =====================================================================
def fig_07():
    """Классы проектирования: три дерева наследования (репозитории,
    сущности, модели представления) в оформлении «Исправленной курсовой»."""
    c = Canvas(1310, 800, scale=3)
    XA, XB, XC_ = 30, 490, 950
    W, WCH = 330, 290

    repo = ik_box(c, XA, 30, W, 'RepositoryBase<TEntity>', 'Абстрактный класс',
                  [('Поля', ['Factory : IDbContextFactory']),
                   ('Методы', ['GetAllAsync()', 'GetByIdAsync(id)', 'AddAsync(entity)',
                               'UpdateAsync(entity)', 'DeleteAsync(id)'])])
    kids_a = [('ProjectRepository', 'GetByCodeAsync(code)'),
              ('EstimateRepository', 'ConfirmAsync(id)'),
              ('MaterialRepository', 'GetLowStockAsync()'),
              ('SupplierRepository', 'GetWithMaterialsAsync()'),
              ('DeliveryRepository', 'GetByPeriodAsync(from, to)'),
              ('UserRepository', 'FindByLoginAsync(login)')]
    boxes_a = []
    for i, (nm, member) in enumerate(kids_a):
        boxes_a.append(ik_box(c, XA + 40, 290 + i * 70, WCH, nm, None, [(None, [member])]))
    ik_tree(c, repo, boxes_a)

    ent = ik_box(c, XB, 30, W, 'EntityBase', 'Абстрактный класс',
                 [('Свойства', ['Id : int', 'RowVersion : int', 'CreatedAt : DateTime',
                                'UpdatedAt : DateTime?'])])
    kids_b = [('Project', 'Customer : string'),
              ('Estimate', 'Status : EstimateStatus'),
              ('EstimateItem', 'PlannedQuantity : decimal'),
              ('Material', 'StockQuantity : decimal'),
              ('Delivery', 'Number : string'),
              ('User', 'Role : UserRole')]
    boxes_b = []
    for i, (nm, member) in enumerate(kids_b):
        boxes_b.append(ik_box(c, XB + 40, 270 + i * 70, WCH, nm, None, [(None, [member])]))
    ik_tree(c, ent, boxes_b)

    vm = ik_box(c, XC_, 30, W, 'ViewModelBase', 'Абстрактный класс',
                [('Свойства', ['IsBusy : bool', 'ErrorMessage : string', 'Title : string']),
                 ('Методы', ['LoadAsync()', 'ExecuteAsync(action)'])])
    kids_c = [('MainViewModel', 'CurrentUser : User'),
              ('EstimatesViewModel', 'Estimates : List<EstimateRow>'),
              ('MaterialsViewModel', 'Materials : List<MaterialRow>'),
              ('DeliveriesViewModel', 'Deliveries : List<DeliveryRow>'),
              ('DeviationsViewModel', 'Rows : List<DeviationRow>'),
              ('LoginViewModel', 'Login : string')]
    boxes_c = []
    for i, (nm, member) in enumerate(kids_c):
        boxes_c.append(ik_box(c, XC_ + 40, 290 + i * 70, WCH, nm, None, [(None, [member])]))
    ik_tree(c, vm, boxes_c)

    check(c, 'рис. 7')
    c.save(os.path.join(OUT, '11-classes-design.png'))
    print('ok 7')


# =====================================================================
#  Рисунок 8. Состояния: навигация по разделам
# =====================================================================
def fig_08():
    c = Canvas(880, 640, scale=3)
    main = (200, 330, 180, 480)
    c.rect(main[0] - main[2] / 2, main[1] - main[3] / 2, main[2], main[3], radius=12)
    c.text(main[0], main[1] - 20, 'Главное окно', size=FONT, bold=True)
    c.text(main[0], main[1], 'приложения', size=FONT, bold=True)
    c.text(main[0], main[1] + 26, 'область содержимого', size=FONT - 2, italic=True)

    sections = [
        ('Раздел «Сметы»', 130),
        ('Раздел «Поступления»', 270),
        ('Раздел «Отклонения»', 410),
        ('Раздел «Сотрудники»', 550),
    ]
    W, H = 240, 54
    for name, cy in sections:
        cx = 660
        c.rect(cx - W / 2, cy - H / 2, W, H, radius=11)
        c.text(cx, cy, name, size=FONT)
        p = (main[0] + main[2] / 2, cy)
        q = (cx - W / 2 - 2, cy)
        c.path([p, q], arrow=True, width=1.2)
        c.head((q[0], q[1]), p, size=8)      # вторая стрелка — в сторону главного окна

    c.text(430, 96, 'выбор раздела', size=FONT - 1)
    c.text(430, 600, 'Каждый раздел открывается в области содержимого главного окна; '
                     'возврат не меняет данные', size=FONT - 1)
    check(c, 'рис. 8')
    c.save(os.path.join(OUT, '06-state-navigation.png'))
    print('ok 8')


# =====================================================================
#  Рисунок 9. Состояния: жизненный цикл сметы
# =====================================================================
def fig_09():
    """Жизненный цикл сметы в оформлении «Исправленной курсовой»:
    нумерованные блоки статусов, терминаторы «Начало»/«Конец»,
    боковая ветвь удаления и возврат на доработку."""
    c = Canvas(1500, 1160, scale=3)
    W, H = 520, 96
    X = 700

    states = [
        ('1', 'Статус «Черновик»\nправка состава и сумм, удаление', 200),
        ('2', 'Статус «На проверке»\nпроверка полноты позиций', 380),
        ('3', 'Статус «Утверждена»\nсостав и суммы зафиксированы', 560),
        ('4', 'Статус «В работе»\nфакт собирается по актам', 740),
        ('5', 'Статус «Архив»\nтолько просмотр и отчёты', 920),
    ]

    boxes = {}
    for num, text, cy in states:
        c.rect(X - W / 2, cy - H / 2, W, H)
        c.text(X, cy - 11, text.split('\n')[0], size=FONT)
        c.text(X, cy + 13, text.split('\n')[1], size=FONT)
        c.text(X - W / 2 - 14, cy - H / 2 + 2, num, size=FONT, anchor='rm')
        boxes[num] = (X, cy, W, H)

    top = c.shape('term', X, 100, 300, 56, 'Начало', size=FONT)
    bottom = c.shape('term', X, 1055, 300, 56, 'Конец', size=FONT)

    c.path([(X, 128), (X, 152)], arrow=True, width=1.2)

    labels = [('отправить на проверку', '1', '2'), ('утвердить', '2', '3'),
              ('в работу', '3', '4'), ('в архив', '4', '5')]
    for text, a, b in labels:
        ya = boxes[a][1] + H / 2
        yb = boxes[b][1] - H / 2
        c.path([(X, ya), (X, yb)], arrow=True, width=1.2)
        c.text(X + 14, (ya + yb) / 2, text, size=FONT - 1, anchor='lm')

    c.path([(X, 968), (X, 1027)], arrow=True, width=1.2)

    # возврат на доработку: слева от блоков 1 и 2
    y1, y2 = boxes['1'][1], boxes['2'][1]
    c.path([(X - W / 2, y2), (270, y2), (270, y1), (X - W / 2, y1)], arrow=True, width=1.2)
    c.text(352, (y1 + y2) / 2, 'вернуть', size=FONT - 1)
    c.text(352, (y1 + y2) / 2 + 18, 'на доработку', size=FONT - 1)

    # удаление черновика: боковая ветвь справа
    SX, SY, SW, SH = 1250, 200, 400, 96
    c.rect(SX - SW / 2, SY - SH / 2, SW, SH)
    c.text(SX, SY - 11, 'Удаление сметы', size=FONT)
    c.text(SX, SY + 13, 'только черновик', size=FONT)
    c.text(SX - SW / 2 - 14, SY - SH / 2 + 2, '6', size=FONT, anchor='rm')
    c.path([(X + W / 2, SY), (SX - SW / 2, SY)], arrow=True, width=1.2)
    c.text((X + W / 2 + SX - SW / 2) / 2, SY - 16, 'удалить', size=FONT - 1)
    c.path([(SX, SY + SH / 2), (SX, 1055), (X + 150, 1055)], arrow=True, width=1.2)

    check(c, 'рис. 9')
    c.save(os.path.join(OUT, '10-state-estimate.png'))
    print('ok 9')


# =====================================================================
#  Рисунок 10. Деятельность: оформление списания материала
# =====================================================================
def fig_10():
    c = Canvas(700, 900, scale=3)
    X = 280
    W, H = 300, 52
    row = [('term', 40, 150, 44), ('rect', 130, W, H), ('rect', 216, W, H),
           ('rect', 302, W, H), ('diamond', 412, 250, 96), ('rect', 530, 320, H),
           ('rect', 618, 320, H), ('term', 706, 150, 44)]
    texts = ['Начало', 'Открыть раздел «Списания»', 'Выбрать объект и материал',
             'Ввести количество и цену', 'Количество\nне больше остатка?',
             'Уменьшить остаток, сохранить документ', 'Обновить анализ отклонений', 'Конец']
    boxes = []
    for (kind, cy, w, h), text in zip(row, texts):
        c.shape(kind, X, cy, w, h, text)
        boxes.append((X, cy, w, h))

    for i in range(3):
        top = boxes[i][1] + boxes[i][3] / 2 + 2
        bot = boxes[i + 1][1] - boxes[i + 1][3] / 2 - 3
        c.path([(X, top), (X, bot)], arrow=True, width=1.2)
    c.path([(X, 328), (X, 361)], arrow=True, width=1.2)          # в ромб
    c.path([(X, 460), (X, 501)], arrow=True, width=1.2)          # да
    c.text(X + 10, 480, 'да', size=FONT - 1, anchor='lm')
    c.path([(X, 556), (X, 589)], arrow=True, width=1.2)
    c.path([(X, 644), (X, 681)], arrow=True, width=1.2)

    err = c.shape('rect', 560, 412, 190, 68, 'Сообщить об ошибке')
    c.path([(405, 412), (463, 412)], arrow=True, width=1.2)      # нет → ошибка
    c.text(415, 396, 'нет', size=FONT - 1, anchor='lm')
    c.path([(560, 378), (560, 302), (432, 302)], arrow=True, width=1.2)

    c.text(350, 866, 'Ветвь «нет» возвращает пользователя к вводу количества; '
                     'документ не сохраняется', size=FONT - 1)
    c.number_blocks(size=FONT - 1, dx=8, dy=4)
    check(c, 'рис. 10')
    c.save(os.path.join(OUT, '04-activity-usage.png'))
    print('ok 10')


# =====================================================================
#  Рисунок 11. Деятельность: работа со сметой
# =====================================================================
def fig_11():
    c = Canvas(720, 1060, scale=3)
    X = 300
    W, H = 320, 52
    c.shape('term', X, 40, 150, 44, 'Начало')
    c.shape('rect', X, 130, W, H, 'Открыть раздел «Сметы»')
    c.shape('rect', X, 216, W, H, 'Выбрать объект и создать смету')
    c.shape('rect', X, 302, W, H, 'Добавить позиции сметы')
    c.shape('diamond', X, 412, 240, 92, 'Смета заполнена?')
    c.shape('rect', X, 520, W, H, 'Рассчитать итог сметы')
    c.shape('rect', X, 606, W, H, 'Проверить права на изменение')
    c.shape('diamond', X, 712, 240, 92, 'Права есть?')
    c.shape('rect', X, 820, W, H, 'Установить статус «Утверждена»')
    c.shape('term', X, 908, 150, 44, 'Конец')

    for y1, y2 in ((40, 130), (130, 216), (216, 302)):
        c.path([(X, y1 + 28), (X, y2 - 30)], arrow=True, width=1.2)
    c.path([(X, 328), (X, 366)], arrow=True, width=1.2)
    c.path([(X, 458), (X, 494)], arrow=True, width=1.2)
    c.text(X + 10, 476, 'да', size=FONT - 1, anchor='lm')
    c.path([(X, 546), (X, 580)], arrow=True, width=1.2)
    c.path([(X, 632), (X, 666)], arrow=True, width=1.2)
    c.path([(X, 758), (X, 794)], arrow=True, width=1.2)
    c.text(X + 10, 776, 'да', size=FONT - 1, anchor='lm')
    c.path([(X, 846), (X, 886)], arrow=True, width=1.2)

    # «нет» из первого ромба — обратно к добавлению позиций (слева)
    c.path([(180, 412), (95, 412), (95, 302), (138, 302)], arrow=True, width=1.2)
    c.text(112, 396, 'нет', size=FONT - 1, anchor='lm')

    # «нет» из второго ромба — сообщение об отказе и выход
    c.shape('rect', 600, 712, 170, 68, 'Сообщение об отказе')
    c.path([(420, 712), (513, 712)], arrow=True, width=1.2)
    c.text(432, 696, 'нет', size=FONT - 1, anchor='lm')
    c.path([(600, 746), (600, 908), (378, 908)], arrow=True, width=1.2)

    c.text(350, 1026, 'Смету можно изменить только в состоянии «Черновик»; '
                      'утверждённая смета доступна только для просмотра', size=FONT - 1)
    c.number_blocks(size=FONT - 1, dx=8, dy=4)
    check(c, 'рис. 11')
    c.save(os.path.join(OUT, '05-activity-estimate.png'))
    print('ok 11')


# =====================================================================
#  Рисунок 12. Компоненты
# =====================================================================
def fig_12():
    c = Canvas(760, 640, scale=3)
    comps = [
        (380, 90, 340, 80, 'StroyControl.App\nокна WPF, модели представления'),
        (380, 280, 340, 80, 'StroyControl.Core\nсущности, сервисы, интерфейсы'),
        (380, 470, 340, 80, 'StroyControl.Data\nAppDbContext, репозитории'),
    ]
    boxes = []
    for cx, cy, w, h, name in comps:
        x, y = cx - w / 2, cy - h / 2
        c.rect(x, y, w, h)
        # значок компонента
        c.rect(x + 10, cy - 12, 20, 24, node=False)
        c.rect(x + 17, cy - 12, 20, 24, node=False)
        lines = name.split('\n')
        c.text(cx + 14, cy - 9, lines[0], size=FONT, bold=True)
        c.text(cx + 14, cy + 11, lines[1], size=FONT - 2)
        boxes.append((cx, cy, w, h))

    for i in range(len(boxes) - 1):
        p, q = clip_between(boxes[i], boxes[i + 1])
        c.path([p, q], arrow=True, dash=True, width=1.2)
        c.text((p[0] + q[0]) / 2 + 10, (p[1] + q[1]) / 2, '«use»', size=FONT - 1, anchor='lm')

    c.text(380, 600, 'Зависимости направлены от приложения к данным: '
                     'уровни подключаются через интерфейсы', size=FONT - 1)
    check(c, 'рис. 12')
    c.save(os.path.join(OUT, '12-components.png'))
    print('ok 12')


# =====================================================================
#  Рисунок 13. Размещение
# =====================================================================
def fig_13():
    c = Canvas(900, 560, scale=3)
    left = node3d(c, 230, 180, 300, 210, 'Рабочая станция', 'device',
                  members=('StroyControl.exe (WPF, .NET 8)', 'appsettings.json', '', 'Windows 10/11'))
    right = node3d(c, 680, 180, 300, 210, 'Сервер базы данных', 'device',
                   members=('SQL Server Express', 'база StroyControl', '', 'TDS, порт 1433'))
    p = (230 + 150 - 12, 285)
    q = (680 - 150, 285)
    c.line(p, q, width=1.4)
    c.text((p[0] + q[0]) / 2, 268, 'TDS, порт 1433', size=FONT - 1)
    c.text(450, 470, 'Клиентское приложение работает на рабочем месте пользователя, '
                     'база данных — на сервере организации', size=FONT - 1)
    check(c, 'рис. 13')
    c.save(os.path.join(OUT, '13-deployment.png'))
    print('ok 13')


# ---- RUNNER ----
if __name__ == '__main__':
    fig_01()
    fig_02()
    fig_03()
    fig_04()
    fig_05()
    fig_06()
    fig_07()
    fig_08()
    fig_09()
    fig_10()
    fig_11()
    fig_12()
    fig_13()
