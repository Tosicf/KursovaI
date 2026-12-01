"""Схемы базы данных и классов для ПЗ в стиле методических примеров из папки doc.

Стиль повторяет примеры:
  * «Проектировани_БД_этап1+» — информационная (ER) модель в нотации Чена:
    сущность — прямоугольник, атрибуты — эллипсы (первичный ключ подчёркнут,
    внешний помечен «(FK)»), связи — ромбы с подписью-действием и кратностями
    1 и M у концов линий;
  * «Проектировани_БД_этап2+» — логическая модель: блок таблицы, слева колонка
    PK/FK, первичный ключ подчёркнут, у концов линий стоят «1» и «N»;
  * «Проектировани_БД_этап3+» — физическая модель: карточки таблиц в стиле SSMS
    (имя столбца, тип данных, «Разрешить NULL»), ключи отмечены значком ключа;
  * «Схема классов (пример)+» — диаграмма классов в стиле конструктора Visual
    Studio: три секции (поля, свойства, методы) со значками, стрелки обобщения.

Запуск:  python tools/render_pz_db.py
Результат: docs/pz/img/2-9-er-concept.png, 2-10-er-logical.png,
          2-11-db-physical.png, 2-12-classes.png
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageChops, ImageDraw  # noqa: E402

from pzcanvas import Canvas, FONT, FONT_BOLD  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'pz', 'img')
os.makedirs(OUT, exist_ok=True)

INK = '#000000'
GREY_LINE = '#8c8c8c'
HEADER_BG = '#e8e8e8'      # шапка карточки таблицы (как в SSMS)
KEY_YELLOW = '#f2d24b'     # значок первичного ключа


# ------------------------------------------------------------------ утилиты
def hline(c, x1, x2, y, width=1.4):
    c.line((x1, y), (x2, y), width=width)


def vline(c, x, y1, y2, width=1.4):
    c.line((x, y1), (x, y2), width=width)


def elbow(c, points, width=1.4):
    """Ортогональная линия по списку точек."""
    for i in range(len(points) - 1):
        c.line(points[i], points[i + 1], width=width)


def crow(c, tip, towards, size=12, spread=9, width=1.4):
    """«Воронья лапка» — сторона «много». tip — конец линии у блока,
    towards — точка на линии внутри схемы (задаёт направление от блока)."""
    dx, dy = towards[0] - tip[0], towards[1] - tip[1]
    ln = (dx * dx + dy * dy) ** 0.5 or 1.0
    ux, uy = dx / ln, dy / ln
    base = (tip[0] + ux * size, tip[1] + uy * size)
    for k in (-1, 0, 1):
        c.line((base[0] - uy * spread * k, base[1] + ux * spread * k), tip, width=width)


def rot_text(c, x, y, s, size=12, bold=False, vertical=True):
    """Подпись связи, повёрнутая на 90° (как «включает» в примере из папки doc)."""
    if not vertical:
        c.text(x, y, s, size=size, bold=bold)
        return
    font = c.font(size, bold)
    w = int(c.tw(s, size, bold)) + 6
    h = int(size) + 8
    img = Image.new('RGBA', (w * c.s, h * c.s), (255, 255, 255, 0))
    d = ImageDraw.Draw(img)
    d.text((3 * c.s, (h - size) / 2 * c.s), s, font=font, fill=INK)
    img = img.rotate(90, expand=True)
    c.img.paste(img, (int(x * c.s - img.width / 2), int(y * c.s - img.height / 2)), img)


def _near(p, q, dist=34, off=15):
    """Точка для подписи кратности: чуть в стороне от конца линии у сущности."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    length = math.hypot(dx, dy) or 1.0
    ux, uy = dx / length, dy / length
    return p[0] + ux * dist - uy * off, p[1] + uy * dist + ux * off


def _mult_pos(p, q, box):
    """Подпись кратности у конца линии; если она попала на рамку сущности —
    отводим её по другую сторону линии."""
    cx, cy, w, h = box
    x, y = _near(p, q)
    if abs(x - cx) < w / 2 + 8 and abs(y - cy) < h / 2 + 8:
        x, y = _near(p, q, off=-15)
    return x, y


def _ink_line(c, p, q, width=1.0, dash=False):
    """Линия без регистрации в проверке пересечений (подчёркивание ключа)."""
    pts = [(p[0] * c.s, p[1] * c.s), (q[0] * c.s, q[1] * c.s)]
    if dash:
        c._dashed(p, q, width=width, dash=5, gap=4)
        return
    c.d.line(pts, fill=INK, width=max(1, int(round(width * c.s))))


def _clip_rect(cx, cy, w, h, tx, ty):
    """Точка на границе прямоугольника по направлению к (tx, ty)."""
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    hw, hh = w / 2.0, h / 2.0
    sx = hw / abs(dx) if dx else float('inf')
    sy = hh / abs(dy) if dy else float('inf')
    k = min(sx, sy)
    return cx + dx * k, cy + dy * k


def _clip_diamond(cx, cy, w, h, tx, ty):
    """Точка на границе ромба (|dx|/hw + |dy|/hh = 1)."""
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    k = 1.0 / (abs(dx) / (w / 2.0) + abs(dy) / (h / 2.0))
    return cx + dx * k, cy + dy * k


def _clip_ellipse(cx, cy, rx, ry, tx, ty):
    """Точка на границе эллипса по направлению к (tx, ty)."""
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    k = 1.0 / ((dx / rx) ** 2 + (dy / ry) ** 2) ** 0.5
    return cx + dx * k, cy + dy * k


def er_concept():
    """Информационная (ER) модель в нотации Чена.

    Сущность — прямоугольник, атрибут — эллипс (первичный ключ подчёркнут,
    внешний помечен «(FK)»), связь — ромб с подписью-действием, у концов
    линий стоят кратности 1 и M.
    """
    c = Canvas(1500, 1040)
    c._owner_ctx('er')

    EW, EH = 150, 44
    DW, DH = 122, 58
    A_SZ = 10.5

    ent_pos = {
        'Поставщик': (270, 190),
        'Материал': (760, 190),
        'Позиция сметы': (1250, 190),
        'Поступление': (270, 540),
        'Списание': (760, 540),
        'Смета': (1250, 540),
        'Объект': (270, 880),
        'Акт работ': (1000, 880),
    }

    # атрибуты: (сущность, текст, x, y, признак ключа)
    attrs = [
        ('Поставщик', 'ID_поставщика (PK)', 185, 85, 'pk'),
        ('Поставщик', 'наименование', 95, 150, ''),
        ('Поставщик', 'УНП', 95, 240, ''),
        ('Поставщик', 'телефон', 185, 300, ''),

        ('Материал', 'ID_материала (PK)', 760, 85, 'pk'),
        ('Материал', 'код', 620, 140, ''),
        ('Материал', 'категория', 620, 240, ''),
        ('Материал', 'ед. измерения', 880, 250, ''),
        ('Материал', 'цена', 900, 90, ''),
        ('Материал', 'остаток', 1060, 110, ''),

        ('Позиция сметы', 'ID_позиции (PK)', 1250, 85, 'pk'),
        ('Позиция сметы', 'раздел', 1120, 140, ''),
        ('Позиция сметы', 'количество', 1120, 240, ''),
        ('Позиция сметы', 'цена', 1380, 140, ''),
        ('Позиция сметы', 'ID_сметы (FK)', 1380, 240, 'fk'),

        ('Поступление', 'ID_поступления (PK)', 185, 440, 'pk'),
        ('Поступление', 'номер', 95, 505, ''),
        ('Поступление', 'дата', 95, 570, ''),
        ('Поступление', 'сумма', 185, 640, ''),
        ('Поступление', 'ID_поставщика (FK)', 390, 470, 'fk'),

        ('Списание', 'ID_списания (PK)', 650, 440, 'pk'),
        ('Списание', 'дата', 650, 500, ''),
        ('Списание', 'количество', 870, 440, ''),
        ('Списание', 'ID_материала (FK)', 870, 500, 'fk'),
        ('Списание', 'ID_объекта (FK)', 960, 600, 'fk'),
        ('Списание', 'ID_акта (FK)', 520, 620, 'fk'),

        ('Смета', 'ID_сметы (PK)', 1140, 440, 'pk'),
        ('Смета', 'номер', 1360, 440, ''),
        ('Смета', 'дата', 1360, 500, ''),
        ('Смета', 'статус', 1140, 500, ''),
        ('Смета', 'ID_объекта (FK)', 1140, 620, 'fk'),

        ('Объект', 'ID_объекта (PK)', 150, 790, 'pk'),
        ('Объект', 'код', 95, 880, ''),
        ('Объект', 'наименование', 150, 975, ''),
        ('Объект', 'заказчик', 300, 975, ''),

        ('Акт работ', 'ID_акта (PK)', 1160, 860, 'pk'),
        ('Акт работ', 'номер', 830, 860, ''),
        ('Акт работ', 'дата', 830, 930, ''),
        ('Акт работ', 'ID_сметы (FK)', 1000, 985, 'fk'),
    ]

    # связи: (сущность A, сущность B, ромб, подпись, кратность у A, кратность у B)
    rels = [
        ('Поставщик', 'Материал', (515, 190), 'поставляет', '1', 'M'),
        ('Материал', 'Позиция сметы', (1005, 190), 'включается в', '1', 'M'),
        ('Поставщик', 'Поступление', (270, 365), 'оформляет', '1', 'M'),
        ('Материал', 'Списание', (760, 365), 'расходуется', '1', 'M'),
        ('Смета', 'Позиция сметы', (1250, 365), 'содержит', '1', 'M'),
        ('Поступление', 'Объект', (270, 710), 'принимается на', 'M', '1'),
        ('Списание', 'Объект', (515, 710), 'относится к', 'M', '1'),
        ('Списание', 'Акт работ', (880, 710), 'фиксирует', 'M', '1'),
        ('Смета', 'Акт работ', (1125, 710), 'порождает', '1', 'M'),
    ]

    # 1. атрибуты (эллипсы) и их линии к сущностям
    for name, text, ax, ay, kind in attrs:
        ex, ey = ent_pos[name]
        rx = max(46, c.tw(text, A_SZ) / 2 + 12)
        ry = 19
        px, py = _clip_rect(ex, ey, EW, EH, ax, ay)
        qx, qy = _clip_ellipse(ax, ay, rx, ry, ex, ey)
        c.line((px, py), (qx, qy), width=1.0)
        c.ellipse(ax, ay, rx, ry, '')
        c.text(ax, ay, text, size=A_SZ)
        if kind == 'pk':
            tw = c.tw(text, A_SZ)
            _ink_line(c, (ax - tw / 2, ay + 9), (ax + tw / 2, ay + 9))

    # 2. связи (ромбы) и линии к сущностям
    for a, b, (dx_, dy_), label, ma, mb in rels:
        ax, ay = ent_pos[a]
        bx, by = ent_pos[b]
        # линии «сущность — ромб»
        p1 = _clip_rect(ax, ay, EW, EH, dx_, dy_)
        p2 = _clip_diamond(dx_, dy_, DW, DH, ax, ay)
        c.line(p1, p2, width=1.3)
        p3 = _clip_diamond(dx_, dy_, DW, DH, bx, by)
        p4 = _clip_rect(bx, by, EW, EH, dx_, dy_)
        c.line(p3, p4, width=1.3)
        # ромб с подписью
        c.shape('diamond', dx_, dy_, DW, DH, '', node=True)
        words = label.split(' ')
        if len(words) == 1 or c.tw(label, A_SZ) <= DW - 18:
            c.text(dx_, dy_, label, size=A_SZ)
        else:
            cut = len(words) // 2
            c.text(dx_, dy_ - 8, ' '.join(words[:cut]), size=A_SZ)
            c.text(dx_, dy_ + 8, ' '.join(words[cut:]), size=A_SZ)
        # кратности у соответствующих концов
        mx, my = _mult_pos(p1, p2, (ax, ay, EW, EH))
        c.mult(mx, my, ma)
        nx, ny = _mult_pos(p4, p3, (bx, by, EW, EH))
        c.mult(nx, ny, mb)

    # 3. сами сущности (рисуются последними, чтобы линии уходили под рамку)
    for name, (x, y) in ent_pos.items():
        c.shape('rect', x, y, EW, EH, name, size=12, bold=True)

    canvas_path = os.path.join(OUT, '2-9-er-concept.png')
    c.save(canvas_path)
    return c


# =====================================================================
#  2–3. Логическая модель — стиль «этап 2» (колонки PK/FK и кратности 1:N)
# =====================================================================
def lcard(c, x, y, title, rows, w=178, lh=15, size=11.5, title_size=12):
    """Карточка таблицы логической модели: слева PK/FK, справа поле."""
    head = 22
    key_w = 26
    h = head + len(rows) * lh + 8
    c.d.rectangle([x * c.s, y * c.s, (x + w) * c.s, (y + h) * c.s],
                  fill='white', outline=INK, width=max(1, int(round(1.3 * c.s))))
    c.d.line([x * c.s, (y + head) * c.s, (x + w) * c.s, (y + head) * c.s],
             fill=INK, width=max(1, int(round(1.1 * c.s))))
    c.d.line([(x + key_w) * c.s, (y + head) * c.s, (x + key_w) * c.s, (y + h) * c.s],
             fill=INK, width=max(1, int(round(1.0 * c.s))))
    c.text(x + w / 2, y + head / 2 + 1, title, size=title_size, bold=True)
    for i, (key, name) in enumerate(rows):
        ty = y + head + 7 + i * lh + lh / 2 - 2
        if key:
            c.text(x + key_w / 2, ty, key, size=size - 1, bold=True)
        c.text(x + key_w + 7, ty, name, size=size, anchor='lm')
        if key == 'PK':
            tw = c.tw(name, size)
            c.d.line([(x + key_w + 7) * c.s, (ty + size * 0.55) * c.s,
                      (x + key_w + 7 + tw) * c.s, (ty + size * 0.55) * c.s],
                     fill=INK, width=max(1, int(round(1.0 * c.s))))
    c.nodes.append(('table', x, y, w, h))
    return x, y, w, h


def card_bottom(box):
    return box[1] + box[3]


def card_right(box):
    return box[0] + box[2]


def _seg_label(p, q, dist, off, boxes):
    """Подпись у конца отрезка: отступ по линии + перпендикуляр,
    с переносом на другую сторону, если точка попала на карточку."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    length = math.hypot(dx, dy) or 1.0
    ux, uy = dx / length, dy / length
    px, py = -uy, ux

    def point(sign):
        return p[0] + ux * dist + px * off * sign, p[1] + uy * dist + py * off * sign

    x, y = point(1)
    for bx, by, bw, bh in boxes:
        if bx - 2 <= x <= bx + bw + 2 and by - 2 <= y <= by + bh + 2:
            x, y = point(-1)
            break
    return x, y


def db_link(c, path, boxes, many='end', one_label='1', many_label='N'):
    """Ортогональная связь 1:N между карточками таблиц.

    path — список точек; первая лежит на рамке первой карточки, последняя —
    на рамке второй. many — с какой стороны кратность «много».
    """
    for i in range(len(path) - 1):
        c.line(path[i], path[i + 1], width=1.4)
    if many == 'end':
        crow(c, path[-1], path[-2])
        mx, my = _seg_label(path[-1], path[-2], 26, 13, boxes)
        ox, oy = _seg_label(path[0], path[1], 24, 13, boxes)
    else:
        crow(c, path[0], path[1])
        mx, my = _seg_label(path[0], path[1], 26, 13, boxes)
        ox, oy = _seg_label(path[-1], path[-2], 24, 13, boxes)
    c.mult(ox, oy, one_label)
    c.mult(mx, my, many_label)


def log_estimates():
    """Фрагмент логической модели: объекты, сметы, материалы, поставки."""
    c = Canvas(880, 520)
    c._owner_ctx('logical1')

    # три колонки и два ряда: все связи идут по прямой, без обходов
    sup = lcard(c, 60, 80, 'suppliers', [('PK', 'id'), ('', 'name'), ('', 'unp'), ('', 'phone')])
    mat = lcard(c, 350, 80, 'materials',
                [('PK', 'id'), ('FK', 'supplier_id'), ('', 'code'), ('', 'price'), ('', 'stock_quantity')])
    eit = lcard(c, 640, 80, 'estimate_items',
                [('PK', 'id'), ('FK', 'estimate_id'), ('FK', 'material_id'), ('', 'section'),
                 ('', 'planned_quantity'), ('', 'planned_unit_price')])
    dlv = lcard(c, 60, 320, 'deliveries',
                [('PK', 'id'), ('FK', 'supplier_id'), ('FK', 'project_id'), ('', 'number'), ('', 'date')])
    prj = lcard(c, 350, 320, 'projects', [('PK', 'id'), ('', 'code'), ('', 'name'), ('', 'customer')])
    est = lcard(c, 640, 320, 'estimates',
                [('PK', 'id'), ('FK', 'project_id'), ('', 'number'), ('', 'date'), ('', 'status')])

    boxes = [sup, mat, eit, dlv, prj, est]

    # suppliers 1 — N materials
    db_link(c, [(card_right(sup), sup[1] + 55), (mat[0], mat[1] + 55)], boxes, many='end')
    # materials 1 — N estimate_items
    db_link(c, [(card_right(mat), mat[1] + 55), (eit[0], eit[1] + 55)], boxes, many='end')
    # suppliers 1 — N deliveries
    db_link(c, [(sup[0] + 55, card_bottom(sup)), (dlv[0] + 55, dlv[1])], boxes, many='end')
    # projects 1 — N deliveries
    db_link(c, [(card_right(dlv), dlv[1] + 60), (prj[0], prj[1] + 60)], boxes, many='start')
    # projects 1 — N estimates
    db_link(c, [(card_right(prj), prj[1] + 60), (est[0], est[1] + 60)], boxes, many='end')
    # estimates 1 — N estimate_items
    db_link(c, [(est[0] + 55, est[1]), (eit[0] + 55, card_bottom(eit))], boxes, many='start')

    c.save(os.path.join(OUT, '2-10-er-logical.png'))
    return c


def log_fact():
    """Фрагмент логической модели: акты работ, позиции и списания."""
    c = Canvas(900, 720)
    c._owner_ctx('logical2')

    prj = lcard(c, 40, 60, 'projects', [('PK', 'id'), ('', 'code'), ('', 'name')])
    est = lcard(c, 330, 60, 'estimates', [('PK', 'id'), ('FK', 'project_id'), ('', 'number'), ('', 'status')])
    wco = lcard(c, 620, 60, 'work_completions',
                [('PK', 'id'), ('FK', 'estimate_id'), ('FK', 'project_id'), ('', 'date'),
                 ('', 'document_number')])
    mat = lcard(c, 40, 290, 'materials', [('PK', 'id'), ('', 'code'), ('', 'price')])
    eit = lcard(c, 330, 290, 'estimate_items',
                [('PK', 'id'), ('FK', 'estimate_id'), ('FK', 'material_id'), ('', 'planned_quantity')])
    wci = lcard(c, 620, 290, 'work_completion_items',
                [('PK', 'id'), ('FK', 'work_completion_id'), ('FK', 'estimate_item_id'), ('', 'quantity')])
    usu = lcard(c, 321, 520, 'material_usages',
                [('PK', 'id'), ('FK', 'project_id'), ('FK', 'material_id'), ('FK', 'estimate_item_id'),
                 ('FK', 'work_completion_id'), ('', 'quantity'), ('', 'date')], w=196)

    boxes = [prj, est, wco, mat, eit, wci, usu]

    # projects 1 — N estimates
    db_link(c, [(card_right(prj), prj[1] + 50), (est[0], est[1] + 50)], boxes, many='end')
    # estimates 1 — N work_completions
    db_link(c, [(card_right(est), est[1] + 50), (wco[0], wco[1] + 50)], boxes, many='end')
    # estimates 1 — N estimate_items
    db_link(c, [(est[0] + 55, card_bottom(est)), (eit[0] + 55, eit[1])], boxes, many='end')
    # materials 1 — N estimate_items
    db_link(c, [(card_right(mat), mat[1] + 40), (eit[0], eit[1] + 40)], boxes, many='end')
    # estimate_items 1 — N work_completion_items
    db_link(c, [(card_right(eit), eit[1] + 40), (wci[0], wci[1] + 40)], boxes, many='end')
    # work_completions 1 — N work_completion_items
    db_link(c, [(wco[0] + 55, card_bottom(wco)), (wci[0] + 55, wci[1])], boxes, many='end')
    # estimate_items 1 — N material_usages
    db_link(c, [(430, card_bottom(eit)), (430, usu[1])], boxes, many='end')
    # materials 1 — N material_usages (левый обход)
    db_link(c, [(mat[0] + 60, card_bottom(mat)), (mat[0] + 60, 580), (usu[0], 580)],
            boxes, many='end')
    # projects 1 — N material_usages (левый внешний канал)
    db_link(c, [(prj[0], prj[1] + 60), (18, prj[1] + 60), (18, 645), (usu[0], 645)],
            boxes, many='end')
    # work_completions 1 — N material_usages (правый внешний канал)
    db_link(c, [(card_right(wco), wco[1] + 60), (868, wco[1] + 60), (868, 660),
                (card_right(usu), 660)], boxes, many='end')

    c.save(os.path.join(OUT, '2-11-er-logical-fact.png'))
    return c


# =====================================================================
#  4. Физическая модель — стиль «этап 3» (карточки таблиц как в SSMS)
# =====================================================================
def key_icon(c, x, y):
    """Жёлтый значок ключа у имени столбца."""
    r = 4.2
    c.d.ellipse([(x - r) * c.s, (y - r) * c.s, (x + r) * c.s, (y + r) * c.s],
                outline='#8a6d00', fill=KEY_YELLOW, width=max(1, int(round(0.9 * c.s))))
    c.d.line([x * c.s, (y + r) * c.s, x * c.s, (y + r + 5) * c.s], fill='#8a6d00',
             width=max(1, int(round(1.1 * c.s))))
    c.d.line([x * c.s, (y + r + 5) * c.s, (x + 4) * c.s, (y + r + 5) * c.s], fill='#8a6d00',
             width=max(1, int(round(1.1 * c.s))))


def checkbox(c, x, y, checked):
    s = 5.0
    c.d.rectangle([(x - s) * c.s, (y - s) * c.s, (x + s) * c.s, (y + s) * c.s],
                  fill='white', outline=GREY_LINE, width=max(1, int(round(1.0 * c.s))))
    if checked:
        c.d.line([(x - s + 1) * c.s, y * c.s, (x - 1) * c.s, (y + s - 1) * c.s],
                 fill=INK, width=max(1, int(round(1.3 * c.s))))
        c.d.line([(x - 1) * c.s, (y + s - 1) * c.s, (x + s - 1) * c.s, (y - s + 1) * c.s],
                 fill=INK, width=max(1, int(round(1.3 * c.s))))


def tcard(c, x, y, title, rows, w=410, lh=16, size=11):
    """Карточка таблицы физической модели в стиле SSMS."""
    head, sub = 22, 17
    h = head + sub + len(rows) * lh + 6
    c.d.rectangle([x * c.s, y * c.s, (x + w) * c.s, (y + h) * c.s],
                  fill='white', outline=GREY_LINE, width=max(1, int(round(1.1 * c.s))))
    c.d.rectangle([x * c.s, y * c.s, (x + w) * c.s, (y + head) * c.s], fill=HEADER_BG,
                  outline=GREY_LINE, width=max(1, int(round(1.1 * c.s))))
    c.text(x + 8, y + head / 2, title, size=12.5, bold=True, anchor='lm')
    # заголовки столбцов
    c.d.line([x * c.s, (y + head + sub) * c.s, (x + w) * c.s, (y + head + sub) * c.s],
             fill=GREY_LINE, width=max(1, int(round(1.0 * c.s))))
    c.text(x + 26, y + head + sub / 2, 'Имя столбца', size=size - 0.5, anchor='lm', fill='#404040')
    c.text(x + 176, y + head + sub / 2, 'Тип данных', size=size - 0.5, anchor='lm', fill='#404040')
    c.text(x + 332, y + head + sub / 2, 'Разреш. NULL', size=size - 0.5, anchor='lm', fill='#404040')
    for sep in (170, 326):
        c.d.line([(x + sep) * c.s, (y + head) * c.s, (x + sep) * c.s, (y + h) * c.s],
                 fill=GREY_LINE, width=max(1, int(round(0.8 * c.s))))
    for i, (kind, name, typ, nullable) in enumerate(rows):
        ry = y + head + sub + i * lh + lh / 2
        if kind:
            key_icon(c, x + 12, ry)
        c.text(x + 26, ry, name, size=size, anchor='lm')
        c.text(x + 176, ry, typ, size=size, anchor='lm')
        checkbox(c, x + 366, ry, nullable)
        if i:
            c.d.line([x * c.s, (ry - lh / 2) * c.s, (x + w) * c.s, (ry - lh / 2) * c.s],
                     fill='#e0e0e0', width=max(1, int(round(0.8 * c.s))))
    c.d.rectangle([x * c.s, y * c.s, (x + w) * c.s, (y + h) * c.s],
                  fill=None, outline=GREY_LINE, width=max(1, int(round(1.1 * c.s))))
    c.nodes.append(('ptable', x, y, w, h))
    return x, y, w, h


def db_physical():
    """Физическая модель: типы данных, ключи и обязательность полей."""
    c = Canvas(920, 620)
    c._owner_ctx('physical')

    prj = tcard(c, 20, 40, 'projects', [
        ('PK', 'Id', 'int', False), ('', 'Code', 'nvarchar(20)', False),
        ('', 'Name', 'nvarchar(150)', False), ('', 'Customer', 'nvarchar(150)', True),
        ('', 'Status', 'int', False), ('', 'ProgressPercent', 'int', False)])
    est = tcard(c, 20, 220, 'estimates', [
        ('PK', 'Id', 'int', False), ('FK', 'ProjectId', 'int', False),
        ('', 'Number', 'nvarchar(20)', False), ('', 'Date', 'datetime2', False),
        ('', 'Status', 'int', False)])
    wco = tcard(c, 20, 400, 'work_completions', [
        ('PK', 'Id', 'int', False), ('FK', 'EstimateId', 'int', False),
        ('FK', 'ProjectId', 'int', False), ('', 'Date', 'datetime2', False),
        ('', 'DocumentNumber', 'nvarchar(32)', False)])
    mat = tcard(c, 470, 40, 'materials', [
        ('PK', 'Id', 'int', False), ('FK', 'SupplierId', 'int', False),
        ('', 'Code', 'nvarchar(30)', False), ('', 'Unit', 'int', False),
        ('', 'Price', 'decimal(18,2)', False), ('', 'StockQuantity', 'decimal(18,3)', False)])
    usu = tcard(c, 470, 220, 'material_usages', [
        ('PK', 'Id', 'int', False), ('FK', 'ProjectId', 'int', False),
        ('FK', 'MaterialId', 'int', False), ('FK', 'EstimateItemId', 'int', True),
        ('FK', 'WorkCompletionId', 'int', True), ('', 'Quantity', 'decimal(18,3)', False),
        ('', 'Date', 'datetime2', False)])
    usr = tcard(c, 470, 420, 'users', [
        ('PK', 'Id', 'int', False), ('', 'Login', 'nvarchar(50)', False),
        ('', 'DisplayName', 'nvarchar(120)', False), ('', 'Role', 'int', False),
        ('', 'IsActive', 'bit', False)])

    # projects 1 — ∞ estimates
    x = prj[0] + 100
    vline(c, x, card_bottom(prj), est[1])
    c.mult(x - 16, card_bottom(prj) + 12, '1')
    crow(c, (x, est[1]), (x, card_bottom(prj)))
    c.mult(x - 16, est[1] - 12, '∞')

    # estimates 1 — ∞ work_completions
    vline(c, x, card_bottom(est), wco[1])
    c.mult(x - 16, card_bottom(est) + 12, '1')
    crow(c, (x, wco[1]), (x, card_bottom(est)))
    c.mult(x - 16, wco[1] - 12, '∞')

    # materials 1 — ∞ material_usages
    x = mat[0] + 100
    vline(c, x, card_bottom(mat), usu[1])
    c.mult(x - 16, card_bottom(mat) + 12, '1')
    crow(c, (x, usu[1]), (x, card_bottom(mat)))
    c.mult(x - 16, usu[1] - 12, '∞')

    # estimates 1 — ∞ material_usages
    elbow(c, [(card_right(est), 300), (445, 300), (445, 330), (usu[0], 330)])
    c.mult(card_right(est) + 8, 288, '1')
    crow(c, (usu[0], 330), (445, 330))
    c.mult(usu[0] - 16, 316, '∞')

    # work_completions 1 — ∞ material_usages (нижний канал)
    elbow(c, [(wco[0] + 300, card_bottom(wco)), (wco[0] + 300, 595), (900, 595), (900, card_bottom(usu))])
    c.mult(wco[0] + 308, card_bottom(wco) + 12, '1')
    crow(c, (900, card_bottom(usu)), (900, 595))
    c.mult(884, card_bottom(usu) + 14, '∞')

    c.save(os.path.join(OUT, '2-12-db-physical.png'))
    return c


# =====================================================================
#  5. Схема классов — стиль «Схема классов (пример)» (конструктор VS)
# =====================================================================
def cicon(c, x, y, kind):
    """Значок строки в блоке класса: поле, свойство, метод."""
    size = 4.2
    if kind == 'field':
        c.d.rectangle([(x - size) * c.s, (y - size) * c.s, (x + size) * c.s, (y + size) * c.s],
                      outline='#5a5a5a', fill='white', width=max(1, int(round(0.9 * c.s))))
        c.d.line([(x - size) * c.s, y * c.s, (x + size) * c.s, y * c.s],
                 fill='#5a5a5a', width=max(1, int(round(0.9 * c.s))))
    elif kind == 'prop':
        c.d.rectangle([(x - size) * c.s, (y - size) * c.s, (x + size) * c.s, (y + size) * c.s],
                      outline='#5a5a5a', fill='#d8d8d8', width=max(1, int(round(0.9 * c.s))))
    else:
        c.d.polygon([(x * c.s, (y - size) * c.s), ((x + size) * c.s, y * c.s),
                     (x * c.s, (y + size) * c.s), ((x - size) * c.s, y * c.s)],
                    outline='#5a5a5a', fill='#c9c9c9')


def class_box(c, x, y, name, rows, w=220, abstract=False, lh=15, size=11):
    """Блок класса с секциями «Поля», «Свойства», «Методы»."""
    head, sub = 34, 14
    h = head + len(rows) * lh + 8
    c.d.rectangle([x * c.s, y * c.s, (x + w) * c.s, (y + h) * c.s],
                  fill='white', outline='#7a7a7a', width=max(1, int(round(1.1 * c.s))))
    c.d.rectangle([x * c.s, y * c.s, (x + w) * c.s, (y + head) * c.s], fill='#f2f2f2',
                  outline='#7a7a7a', width=max(1, int(round(1.1 * c.s))))
    c.text(x + 10, y + 12, name, size=12, bold=True, anchor='lm')
    label = 'Абстрактный класс' if abstract else 'Класс'
    c.text(x + 10, y + 26, label, size=9.5, anchor='lm', fill='#5a5a5a')
    for i, (kind, text) in enumerate(rows):
        ry = y + head + 6 + i * lh + lh / 2 - 2
        if kind == 'section':
            c.text(x + 10, ry, text, size=10, anchor='lm', fill='#4a4a4a')
        else:
            cicon(c, x + 14, ry, kind)
            c.text(x + 26, ry, text, size=size, anchor='lm')
        if i:
            c.d.line([x * c.s, (ry - lh / 2) * c.s, (x + w) * c.s, (ry - lh / 2) * c.s],
                     fill='#e2e2e2', width=max(1, int(round(0.8 * c.s))))
    c.nodes.append(('class', x, y, w, h))
    return x, y, w, h


def cls_compact(c, x, y, name, member, w=164, h=40):
    """Компактный блок класса-наследника: имя и одна строка состава."""
    c.d.rectangle([x * c.s, y * c.s, (x + w) * c.s, (y + h) * c.s],
                  fill='white', outline='#7a7a7a', width=max(1, int(round(1.1 * c.s))))
    c.d.rectangle([x * c.s, y * c.s, (x + w) * c.s, (y + 20) * c.s], fill='#f2f2f2',
                  outline='#7a7a7a', width=max(1, int(round(1.1 * c.s))))
    c.text(x + 8, y + 10, name, size=10, bold=True, anchor='lm')
    c.text(x + 8, y + 30, member, size=8.5, anchor='lm')
    c.nodes.append(('class', x, y, w, h))
    return x, y, w, h


def hierarchy(c, base, children):
    """Стрелка наследования от основания к шине и стяжки к наследникам."""
    bx, by, bw, bh = base
    bus_x = bx - 14
    top = by + bh + 12
    c.path([(bx + 14, by + bh), (bx + 14, top), (bus_x, top)], arrow=False)
    c.hollow_head((bx + 14, by + bh), (bx + 14, top + 1), size=9)
    last = children[-1][1] + children[-1][3] / 2
    c.line((bus_x, top), (bus_x, last))
    for cx, cy, cw, ch in children:
        mid = cy + ch / 2
        c.line((bus_x, mid), (cx, mid))


def classes():
    """Схема классов: три иерархии наследования по слоям приложения."""
    c = Canvas(640, 700)
    c._owner_ctx('classes')

    W = 164
    x1, x2, x3 = 24, 232, 440
    y0 = 24

    repo = class_box(c, x1, y0, 'RepositoryBase<T>', [
        ('section', 'Поля'), ('field', '_context : DbContext'),
        ('section', 'Методы'), ('method', 'GetAllAsync()'),
        ('method', 'SaveAsync(entity)'), ('method', 'DeleteAsync(id)')],
        w=W, abstract=True, size=10)
    base = class_box(c, x2, y0, 'EntityBase', [
        ('section', 'Свойства'), ('prop', 'Id : int'),
        ('prop', 'CreatedAt : DateTime'), ('prop', 'UpdatedAt : DateTime'),
        ('prop', 'RowVersion : int')], w=W, abstract=True, size=10)
    vm = class_box(c, x3, y0, 'ViewModelBase', [
        ('section', 'Свойства'), ('prop', 'IsBusy : bool'),
        ('prop', 'StatusMessage : string'),
        ('section', 'Методы'), ('method', 'RunAsync(work)')],
        w=W, abstract=True, size=10)

    repos = ['ProjectRepository', 'EstimateRepository', 'MaterialRepository',
             'SupplierRepository', 'DeliveryRepository', 'UserRepository']
    repo_members = ['GetByCodeAsync(code)', 'ConfirmAsync(id) : Task',
                    'GetLowStockAsync()', 'GetWithMaterialsAsync()',
                    'GetByPeriodAsync(from, to)', 'FindByLoginAsync(login)']

    ents = ['Project', 'Estimate', 'EstimateItem', 'Material', 'Supplier',
            'Delivery', 'DeliveryItem', 'MaterialUsage', 'User']
    ent_members = ['Customer : string', 'Status : EstimateStatus',
                   'PlannedQuantity : decimal', 'StockQuantity : decimal',
                   'Unp : string', 'Number : string', 'Quantity : decimal',
                   'Quantity : decimal', 'Role : UserRole']

    vms = ['MainViewModel', 'EstimatesViewModel', 'ArchiveViewModel',
           'MaterialsViewModel', 'DeliveriesViewModel', 'UsagesViewModel',
           'DashboardViewModel']
    vm_members = ['CurrentUser : User', 'Estimates : List<EstimateRow>',
                  'ArchivedEstimates', 'Materials : List<MaterialRow>',
                  'Deliveries : List<DeliveryRow>', 'Usages : List<UsageRow>',
                  'ProjectRows : List<ProjectRow>']

    def column(x, top, names, members):
        out = []
        y = top
        for n, m in zip(names, members):
            out.append(cls_compact(c, x, y, n, m))
            y += 50
        return out

    y_children = max(repo[1] + repo[3], base[1] + base[3], vm[1] + vm[3]) + 60

    rk = column(x1, y_children, repos, repo_members)
    ek = column(x2, y_children, ents, ent_members)
    vk = column(x3, y_children, vms, vm_members)

    hierarchy(c, repo, rk)
    hierarchy(c, base, ek)
    hierarchy(c, vm, vk)

    c.save(os.path.join(OUT, '2-13-classes.png'))
    return c


def _trim(path, margin=24):
    """Обрезает белые поля вокруг схемы, чтобы рисунок крупнее вставал на страницу."""
    img = Image.open(path).convert('RGB')
    bg = Image.new('RGB', img.size, 'white')
    box = ImageChops.difference(img, bg).getbbox()
    if not box:
        return
    left, top, right, bottom = box
    left, top = max(0, left - margin), max(0, top - margin)
    right, bottom = min(img.width, right + margin), min(img.height, bottom + margin)
    img.crop((left, top, right, bottom)).save(path, 'PNG', dpi=(220, 220))


if __name__ == '__main__':
    for render in (er_concept, log_estimates, log_fact, db_physical, classes):
        canvas = render()
        name = render.__name__
        for file in os.listdir(OUT):
            pass
        print('готово:', name)
        for issue in canvas.check():
            print('  !', issue)

    for name in ('2-9-er-concept.png', '2-10-er-logical.png', '2-11-er-logical-fact.png',
                 '2-12-db-physical.png', '2-13-classes.png'):
        _trim(os.path.join(OUT, name))
        img = Image.open(os.path.join(OUT, name))
        print('  ', name, img.size, '→ ширина %.1f см при 16 см' % (16 * img.width / img.width))


# =====================================================================
#  Полная физическая модель: все таблицы и все внешние ключи
# =====================================================================
import heapq  # noqa: E402

STEP = 8            # шаг сетки трассировки, ед.
CARD_W = 240
ROW_H = 24
HEAD_H = 38


def pcard(c, x, y, title, rows, w=CARD_W, lh=ROW_H, size=9.6, head=HEAD_H, types=True):
    """Компактная карточка: ключ, поле, тип, признак NULL (в логической — только ключи)."""
    h = head + len(rows) * lh + 8
    c.d.rectangle([x * c.s, y * c.s, (x + w) * c.s, (y + h) * c.s],
                  fill='white', outline=INK, width=max(1, int(round(1.3 * c.s))))
    c.d.rectangle([x * c.s, y * c.s, (x + w) * c.s, (y + head) * c.s],
                  fill='#e8e8e8', outline=INK, width=max(1, int(round(1.3 * c.s))))
    c.text(x + w / 2, y + head / 2 + 1, title, size=11, bold=True)
    for i, (key, name, typ, null) in enumerate(rows):
        ry = row_y((x, y, w, h), i, lh, head)
        if i:
            c.d.line([x * c.s, (ry - lh / 2) * c.s, (x + w) * c.s, (ry - lh / 2) * c.s],
                     fill='#e2e2e2', width=max(1, int(round(0.7 * c.s))))
        if key:
            c.text(x + 7, ry, key, size=7.2, bold=True, anchor='lm', fill='#8a6d00')
        if types:
            t = typ + ('' if null is False else '  ∅')
            c.text(x + w - 7, ry, t, size=8.2, anchor='rm', fill='#3a3a3a')
        c.text(x + 30, ry, name, size=size, anchor='lm')
        if key == 'PK':
            tw = c.tw(name, size)
            c.d.line([(x + 30) * c.s, (ry + 6) * c.s, (x + 30 + tw) * c.s, (ry + 6) * c.s],
                     fill=INK, width=max(1, int(round(0.9 * c.s))))
    c.nodes.append(('table', x, y, w, h))
    return (x, y, w, h)


def row_y(card, i, lh=ROW_H, head=HEAD_H):
    return card[1] + head + 6 + i * lh + lh / 2


class Router:
    """Трассировка связей по сетке: A* с штрафом за поворот.

    Пройденные линии считаются занятыми, поэтому пути не пересекаются
    ни между собой, ни с карточками таблиц.
    """

    def __init__(self, w, h, step=STEP):
        self.step = step
        self.w, self.h = w, h
        self.nx = int(w / step) + 1
        self.ny = int(h / step) + 1
        self.blocked = set()      # стены: карточки таблиц
        self.used = set()         # клетки, занятые проложенными линиями
        self.near = set()
        self.band = set()
        self._rects = []

    def build_band(self, pad=40):
        """Полоса вокруг карточек: по ней линии не ходят, чтобы не занимать порты."""
        self.band = set()
        for (x, y, w, h) in self._rects:
            for cx in range(int((x - pad) / self.step), int((x + w + pad) / self.step) + 1):
                for cy in range(int((y - pad) / self.step), int((y + h + pad) / self.step) + 1):
                    if (cx, cy) not in self.blocked:
                        self.band.add((cx, cy))

    def build_near(self):
        """Клетки у самых стен — проезд по ним дороже, линии не липнут к рамкам."""
        self.near = set()
        for (cx, cy) in self.blocked:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    self.near.add((cx + dx, cy + dy))
        self.near -= self.blocked

    def block_rect(self, x, y, w, h, pad=10):
        self._rects.append((x, y, w, h))
        for cx in range(int((x - pad) / self.step), int((x + w + pad) / self.step) + 1):
            for cy in range(int((y - pad) / self.step), int((y + h + pad) / self.step) + 1):
                self.blocked.add((cx, cy))

    def cell(self, x, y):
        return int(round(x / self.step)), int(round(y / self.step))

    def xy(self, cell):
        return cell[0] * self.step, cell[1] * self.step

    def free(self, cell):
        cx, cy = cell
        return (0 <= cx < self.nx and 0 <= cy < self.ny
                and cell not in self.blocked and cell not in self.used)

    def route_soft(self, start, goal, avoid=frozenset(), pf=900):
        """Путь, который может пройти рядом с чужими линиями, но дорого."""
        return self.route(start, goal, keep=False, occupancy={}, own=set(),
                          pf=pf, avoid=avoid, soft_used=True)

    def route(self, start, goal, keep=True, occupancy=None, own=None, pf=60, avoid=None,
              soft_used=False):
        """A* из клетки start в goal; occupancy — сколько линий уже в клетке.

        Стоимость прохода растёт с занятостью клетки, поэтому при повторных
        проходах линии «расходятся» и в итоге не пересекаются.
        """
        occ = occupancy or {}
        mine = own or set()
        avoid = avoid or set()
        if start in avoid or goal in avoid:
            return None
        if not self.free(start) or not self.free(goal):
            return None
        moves = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        h0 = abs(start[0] - goal[0]) + abs(start[1] - goal[1])
        seen = {start: 0}
        prev = {}
        heap = [(h0, 0, start, -1)]
        goal_state = None
        while heap:
            f, g, cell, d = heapq.heappop(heap)
            if cell == goal:
                goal_state = (cell, d)
                break
            if g > seen.get(cell, 1 << 30):
                continue
            for nd, (dx, dy) in enumerate(moves):
                nxt = (cell[0] + dx, cell[1] + dy)
                if nxt in avoid:
                    continue
                if soft_used:
                    if (0 <= nxt[0] < self.nx and 0 <= nxt[1] < self.ny
                            and nxt not in self.blocked):
                        pass
                    else:
                        continue
                elif not self.free(nxt):
                    continue
                load = occ.get(nxt, 0) - (1 if nxt in mine else 0)
                if load > 0:
                    continue
                if soft_used and nxt in self.used:
                    load = max(load, 1)
                cost = (g + 1 + (0 if d in (-1, nd) else 7)
                        + (2 if nxt in self.near else 0)
                        + (1 if nxt in self.band else 0) + pf * max(0, load))
                if cost >= seen.get(nxt, 1 << 30):
                    continue
                seen[nxt] = cost
                prev[nxt] = cell
                hh = abs(nxt[0] - goal[0]) + abs(nxt[1] - goal[1])
                heapq.heappush(heap, (cost + hh, cost, nxt, nd))
        if goal_state is None:
            return None
        path = [goal_state[0]]
        while path[-1] != start:
            path.append(prev[path[-1]])
        path.reverse()
        if keep:
            for cell in path:
                self.used.add(cell)
        return path


def _path_points(c, path, step):
    """Клетки A* → вершины ортогональной ломаной без лишних точек."""
    pts = [(cell[0] * step, cell[1] * step) for cell in path]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        ax, ay = out[-1]
        bx, by = pts[i]
        cx, cy = pts[i + 1]
        if (ax == bx == cx) or (ay == by == cy):
            continue
        out.append((bx, by))
    out.append(pts[-1])
    return out


SCHEMA = {
    'projects': [
        ('PK', 'Id', 'int', False), ('', 'Code', 'nvarchar(20)', False),
        ('', 'Name', 'nvarchar(150)', False), ('', 'Customer', 'nvarchar(150)', True),
        ('', 'Status', 'int', False), ('', 'ProgressPercent', 'int', False)],
    'estimates': [
        ('PK', 'Id', 'int', False), ('FK', 'ProjectId', 'int', False),
        ('', 'Number', 'nvarchar(20)', False), ('', 'Date', 'datetime2', False),
        ('', 'Status', 'int', False)],
    'estimate_items': [
        ('PK', 'Id', 'int', False), ('FK', 'EstimateId', 'int', False),
        ('FK', 'MaterialId', 'int', True), ('', 'Section', 'nvarchar(60)', False),
        ('', 'PlannedQuantity', 'decimal(18,3)', False),
        ('', 'PlannedUnitPrice', 'decimal(18,2)', False)],
    'work_completions': [
        ('PK', 'Id', 'int', False), ('FK', 'EstimateId', 'int', False),
        ('FK', 'ProjectId', 'int', False), ('', 'Date', 'datetime2', False),
        ('', 'DocumentNumber', 'nvarchar(32)', False)],
    'work_completion_items': [
        ('PK', 'Id', 'int', False), ('FK', 'WorkCompletionId', 'int', False),
        ('FK', 'EstimateItemId', 'int', False), ('', 'Quantity', 'decimal(18,3)', False)],
    'material_usages': [
        ('PK', 'Id', 'int', False), ('FK', 'ProjectId', 'int', False),
        ('FK', 'MaterialId', 'int', False), ('FK', 'EstimateId', 'int', True),
        ('FK', 'EstimateItemId', 'int', True), ('FK', 'WorkCompletionId', 'int', True),
        ('FK', 'CreatedByUserId', 'int', True), ('', 'Quantity', 'decimal(18,3)', False),
        ('', 'UsedOn', 'datetime2', False)],
    'materials': [
        ('PK', 'Id', 'int', False), ('FK', 'SupplierId', 'int', True),
        ('', 'Code', 'nvarchar(30)', False), ('', 'Unit', 'int', False),
        ('', 'Price', 'decimal(18,2)', False), ('', 'StockQuantity', 'decimal(18,3)', False)],
    'suppliers': [
        ('PK', 'Id', 'int', False), ('', 'Name', 'nvarchar(150)', False),
        ('', 'Unp', 'nvarchar(9)', True), ('', 'Phone', 'nvarchar(20)', True),
        ('', 'Rating', 'int', False)],
    'deliveries': [
        ('PK', 'Id', 'int', False), ('FK', 'SupplierId', 'int', False),
        ('FK', 'ProjectId', 'int', True), ('', 'Number', 'nvarchar(20)', False),
        ('', 'Date', 'datetime2', False)],
    'delivery_items': [
        ('PK', 'Id', 'int', False), ('FK', 'DeliveryId', 'int', False),
        ('FK', 'MaterialId', 'int', False), ('', 'Quantity', 'decimal(18,3)', False),
        ('', 'UnitPrice', 'decimal(18,2)', False)],
    'users': [
        ('PK', 'Id', 'int', False), ('', 'Login', 'nvarchar(50)', False),
        ('', 'DisplayName', 'nvarchar(120)', False), ('', 'Role', 'int', False),
        ('', 'IsActive', 'bit', False)],
}

def _keys_only(rows):
    """Из полного описания таблицы — только столбцы ключей (для логической модели)."""
    return [(key, name, '', False) for (key, name, typ, null) in rows if key]


SCHEMA_KEYS = {name: _keys_only(rows) for name, rows in SCHEMA.items()}

# логическая модель: плотная сетка — на страницу А4 в альбомной ориентации
PLACE_LOG = {
    'suppliers': (50, 60),
    'materials': (390, 60),
    'work_completions': (730, 60),
    'users': (1070, 60),
    'projects': (50, 360),
    'estimates': (390, 360),
    'estimate_items': (730, 360),
    'work_completion_items': (1070, 360),
    'deliveries': (50, 660),
    'delivery_items': (390, 660),
    'material_usages': (730, 660),
}

LINKS = [
    # (потомок, столбец-внешний ключ, родитель)
    ('materials', 'SupplierId', 'suppliers'),
    ('deliveries', 'SupplierId', 'suppliers'),
    ('deliveries', 'ProjectId', 'projects'),
    ('delivery_items', 'DeliveryId', 'deliveries'),
    ('delivery_items', 'MaterialId', 'materials'),
    ('estimates', 'ProjectId', 'projects'),
    ('estimate_items', 'EstimateId', 'estimates'),
    ('estimate_items', 'MaterialId', 'materials'),
    ('work_completions', 'EstimateId', 'estimates'),
    ('work_completions', 'ProjectId', 'projects'),
    ('work_completion_items', 'WorkCompletionId', 'work_completions'),
    ('work_completion_items', 'EstimateItemId', 'estimate_items'),
    ('material_usages', 'ProjectId', 'projects'),
    ('material_usages', 'MaterialId', 'materials'),
    ('material_usages', 'EstimateId', 'estimates'),
    ('material_usages', 'EstimateItemId', 'estimate_items'),
    ('material_usages', 'WorkCompletionId', 'work_completions'),
    ('material_usages', 'CreatedByUserId', 'users'),
]

# «Списания» — в центре, вокруг него его родители, снаружи — остальные таблицы
PLACE = {
    'suppliers': (64, 80),
    'materials': (664, 80),
    'work_completions': (1264, 80),
    'users': (1864, 80),
    'projects': (64, 500),
    'material_usages': (664, 500),
    'estimate_items': (1264, 500),
    'work_completion_items': (1864, 500),
    'deliveries': (64, 920),
    'estimates': (664, 920),
    'delivery_items': (1264, 920),
}


def db_full(source='phys'):
    """Полная модель: все таблицы и все внешние ключи.

    source='phys' — физическая модель (типы данных, «Разреш. NULL»),
    source='log'  — логическая модель (только ключи и кратности 1 : N).

    Линии прокладываются по сетке (A*): каждая следующая идёт только по
    свободным клеткам, поэтому линии не пересекают ни карточки, ни друг друга.
    Концы линий подключены ровно к строкам ключей: «воронья лапка» — к строке
    внешнего ключа потомка, подпись «1» — к строке Id родителя.
    """
    logical = source == 'log'
    schema = SCHEMA_KEYS if logical else SCHEMA
    place = PLACE_LOG          # плотная сетка 4 × 3 — на альбомный лист А4
    cw, ch = 1500, 1010
    c = Canvas(cw, ch)
    c._owner_ctx('full')

    cards = {}
    for name, (x, y) in place.items():
        cards[name] = pcard(c, x, y, name, schema[name], types=not logical)

    router = Router(cw, ch)
    for box in cards.values():
        router.block_rect(*box, pad=8)
    router.build_near()
    router.build_band(pad=18)

    # work_completions.project_id не показан линией: объект акта берётся из его сметы
    links = list(LINKS)

    def dist(ln):
        return (abs(place[ln[0]][0] - place[ln[2]][0])
                + abs(place[ln[0]][1] - place[ln[2]][1]))
    # сначала «веер» связей, входящих в «Списания», затем местные связи
    order = ([ln for ln in sorted(links, key=dist) if ln[0] == 'material_usages']
             + [ln for ln in sorted(links, key=dist) if ln[0] != 'material_usages'])

    def border_point(card, row, side):
        x, y, w, h = card
        return ((x if side == 'left' else x + w), row_y(card, row))

    # ---------------------------------------------------------- порты связей
    net_rows = []
    slot = {}          # (карточка, строка, сторона) → сколько портов уже занято
    for child, col, parent in order:
        ci = [r[1] for r in schema[child]].index(col)
        cside = 'left' if place[parent][0] < place[child][0] else 'right'
        pside = 'left' if place[child][0] < place[parent][0] else 'right'
        ck = slot.get((child, ci, cside), 0)
        pk = slot.get((parent, 0, pside), 0)
        slot[(child, ci, cside)] = ck + 1
        slot[(parent, 0, pside)] = pk + 1
        net_rows.append({'child': child, 'col': col, 'parent': parent, 'ci': ci,
                         'cside': cside, 'pside': pside, 'ck': ck, 'pk': pk})

    def net_ports(net, cside=None, pside=None, extra=0):
        """Точки на рамке, точки на сетке и занятые коридоры до портов."""
        cside = cside or net['cside']
        pside = pside or net['pside']
        dirc = -1 if cside == 'left' else 1
        dirp = -1 if pside == 'left' else 1
        dya = (0, -8, 8)[net['ck'] % 3]
        dyb = (0, -8, 8)[net['pk'] % 3]
        a0 = border_point(cards[net['child']], net['ci'], cside)
        b0 = border_point(cards[net['parent']], 0, pside)
        a = (a0[0], int(round((a0[1] + dya) / STEP)) * STEP)
        b = (b0[0], int(round((b0[1] + dyb) / STEP)) * STEP)
        ka = 3 + (net['ck'] + extra) % 5
        kb = 3 + (net['pk'] + extra) % 5
        pa = (a[0] + dirc * ka * STEP, a[1])
        pb = (b[0] + dirp * kb * STEP, b[1])

        def corridor(p, d, k):
            cx, cy = router.cell(*p)
            end = cx + d * k
            cells = {(x, cy) for x in range(min(cx, end), max(cx, end) + 1)}
            return cells, (end, cy)

        ca, sc = corridor(a, dirc, ka)
        cb, gc = corridor(b, dirp, kb)
        return a, b, pa, pb, list(ca | cb), sc, gc

    # ---- раскладка линий: случайные перезапуски + обход по внешнему коридору
    import random
    import time as _time

    W, H = cw, ch

    def attempt(seed, deadline):
        rnd = random.Random(seed)
        router.used = set()
        nets = [{**n, 'a': None, 'b': None, 'pa': None, 'pb': None, 'stubs': [],
                 'start': None, 'goal': None, 'path': None} for n in net_rows]
        idx = list(range(len(nets)))
        idx.sort(key=lambda i: (abs(PLACE[nets[i]['child']][0] - PLACE[nets[i]['parent']][0])
                                + abs(PLACE[nets[i]['child']][1] - PLACE[nets[i]['parent']][1])))
        for k in range(len(idx) - 1):
            if rnd.random() < 0.3:
                idx[k], idx[k + 1] = idx[k + 1], idx[k]

        def place(i, variants):
            net = nets[i]
            for cvar, pvar in variants:
                for extra in range(2):
                    a, b, pa, pb, stubs, sc, gc = net_ports(net, cside=cvar, pside=pvar, extra=extra)
                    if any(cell in router.used for cell in stubs):
                        continue
                    if not router.free(sc) or not router.free(gc):
                        continue
                    path = router.route(sc, gc, keep=False, avoid=set(stubs) - {sc, gc})
                    if not path:
                        continue
                    for cell in stubs + path:
                        router.used.add(cell)
                    net.update(a=a, b=b, pa=pa, pb=pb, stubs=stubs, start=sc, goal=gc, path=path)
                    return True
            return False

        def natural(n):
            return [(None, None), ('right' if n['cside'] == 'left' else 'left', None),
                    (None, 'right' if n['pside'] == 'left' else 'left')]
        for i in idx:
            place(i, natural(nets[i]))

        placed = sum(1 for n in nets if n['path'])
        total = sum(len(n['path']) for n in nets if n['path'])
        return placed, total, nets

    best = ((0, 10 ** 9), None)
    t0 = _time.time()
    seed = 0
    allow = t0 + 200
    while _time.time() < allow:
        placed, total, nets = attempt(seed, allow)
        seed += 1
        if (placed, -total) > best[0]:
            best = ((placed, -total), nets)

    (placed, _neg), nets = best

    # ---- «подтяжка»: каждую линию пробуем проложить заново, оставляем короткий вариант
    def try_route(net, cvar, pvar):
        a, b, pa, pb, stubs, sc, gc = net_ports(net, cside=cvar, pside=pvar)
        if any(cell in router.used for cell in stubs):
            return None
        if not router.free(sc) or not router.free(gc):
            return None
        path = router.route(sc, gc, keep=False, avoid=set(stubs) - {sc, gc})
        if not path:
            return None
        return a, b, pa, pb, stubs, sc, gc, path

    def trim(nets, rounds=2):
        for _ in range(rounds):
            order = sorted([i for i, n in enumerate(nets) if n['path']],
                           key=lambda i: -len(nets[i]['path']))
            for i in order:
                net = nets[i]
                saved = (net['a'], net['b'], net['pa'], net['pb'],
                         list(net['stubs']), list(net['path']))
                for cell in saved[4] + saved[5]:
                    router.used.discard(cell)
                variants = [(None, None),
                            ('right' if net['cside'] == 'left' else 'left', None),
                            (None, 'right' if net['pside'] == 'left' else 'left')]
                got = None
                for cvar, pvar in variants:
                    r = try_route(net, cvar, pvar)
                    if r and (got is None or len(r[7]) < len(got[7])):
                        got = r
                if got and len(got[7]) < len(saved[5]):
                    a, b, pa, pb, stubs, sc, gc, path = got
                    for cell in stubs + path:
                        router.used.add(cell)
                    net.update(a=a, b=b, pa=pa, pb=pb, stubs=stubs, start=sc, goal=gc, path=path)
                else:
                    net.update(a=saved[0], b=saved[1], pa=saved[2], pb=saved[3],
                               stubs=saved[4], path=saved[5])
                    for cell in saved[4] + saved[5]:
                        router.used.add(cell)
        return sum(1 for n in nets if n['path'])

    placed = trim(nets)

    # ---- вторая фаза: недостающие линии допускают пересечение (потом — разрыв)
    for net in nets:
        if net['path'] is not None:
            continue
        for cvar, pvar in [(None, None), ('right' if net['cside'] == 'left' else 'left', None),
                           (None, 'right' if net['pside'] == 'left' else 'left')]:
            a, b, pa, pb, stubs, sc, gc = net_ports(net, cside=cvar, pside=pvar)
            if any(cell in router.used for cell in stubs):
                continue
            path = router.route_soft(sc, gc, avoid=set(stubs) - {sc, gc})
            if not path:
                continue
            for cell in stubs + path:
                router.used.add(cell)
            net.update(a=a, b=b, pa=pa, pb=pb, stubs=stubs, start=sc, goal=gc, path=path)
            placed += 1
            break

    failed = [n for n in nets if not n['path']]

    # ---- ломаные
    polys = []
    for net in nets:
        if not net['path']:
            continue
        pts = [net['a'], net['pa']] + _path_points(c, net['path'], STEP) + [net['pb'], net['b']]
        clean = [pts[0]]
        for pt in pts[1:]:
            if pt != clean[-1]:
                clean.append(pt)
        polys.append(clean)

    def _segs(poly):
        return [(poly[i], poly[i + 1]) for i in range(len(poly) - 1)]

    def _cross(s1, s2):
        """Точка пересечения двух ортогональных отрезков (внутри обоих)."""
        (x1, y1), (x2, y2) = s1
        (x3, y3), (x4, y4) = s2
        h1 = (y1 == y2)
        h2 = (y3 == y4)
        if h1 == h2:
            return None
        if h1:
            (xa, xb), y = (min(x1, x2), max(x1, x2)), y1
            x, (ya, yb) = x3, (min(y3, y4), max(y3, y4))
        else:
            (xa, xb), y = (min(x3, x4), max(x3, x4)), y3
            x, (ya, yb) = x1, (min(y1, y2), max(y1, y2))
        if xa + 1 < x < xb - 1 and ya + 1 < y < yb - 1:
            return (float(x), float(y))
        return None

    gaps = {i: [] for i in range(len(polys))}
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            for s1 in _segs(polys[i]):
                for s2 in _segs(polys[j]):
                    pt = _cross(s1, s2)
                    if pt:
                        gaps[j].append(pt)

    half = 4.0
    for i, poly in enumerate(polys):
        pts = gaps[i]
        for k in range(len(poly) - 1):
            p0, p1 = poly[k], poly[k + 1]
            cuts = []
            for (gx, gy) in pts:
                if p0[1] == p1[1] == gy and min(p0[0], p1[0]) - half <= gx <= max(p0[0], p1[0]) + half:
                    cuts.append((gx, 0))
                elif p0[0] == p1[0] == gx and min(p0[1], p1[1]) - half <= gy <= max(p0[1], p1[1]) + half:
                    cuts.append((gy, 1))
            if not cuts:
                c.line(p0, p1, width=1.3)
                continue
            horiz = p0[1] == p1[1]
            vals = sorted(t[0] for t in cuts)
            if horiz:
                x0, x1 = min(p0[0], p1[0]), max(p0[0], p1[0])
                spans = []
                cur = x0
                for v in vals:
                    if v - half > cur:
                        spans.append((cur, v - half))
                    cur = max(cur, v + half)
                if x1 > cur:
                    spans.append((cur, x1))
                for (xa, xb) in spans:
                    if xb - xa >= 2:
                        c.line((xa, p0[1]), (xb, p0[1]), width=1.3)
            else:
                y0, y1 = min(p0[1], p1[1]), max(p0[1], p1[1])
                spans = []
                cur = y0
                for v in vals:
                    if v - half > cur:
                        spans.append((cur, v - half))
                    cur = max(cur, v + half)
                if y1 > cur:
                    spans.append((cur, y1))
                for (ya, yb) in spans:
                    if yb - ya >= 2:
                        c.line((p0[0], ya), (p0[0], yb), width=1.3)

    # ---- легенда (в нижнем поле листа, вне схемы)
    if logical:
        legend = ['PK — первичный ключ (подчёркнут),  FK — внешний ключ;  '
                  '1 — одна запись-родитель, N — много записей-потомков',
                  'Линия выходит из строки внешнего ключа дочерней таблицы и входит в '
                  'строку Id родительской таблицы']
    else:
        legend = ['PK — первичный ключ,  FK — внешний ключ;  ∅ (в правом столбце) — «Разреш. NULL»: '
                  'NULL допустим;  без ∅ — NOT NULL',
                  'Стрелка указывает на родительскую таблицу: линия выходит из строки внешнего '
                  'ключа и входит в строку Id родителя']
    for k, line in enumerate(legend):
        c.d.text((120, c.h * c.s - 96 + k * 44), line, font=c.font(7.6), fill=INK)

    for net in nets:
        if not net['path']:
            continue
        bx, by = net['b']
        d = -1 if net['pside'] == 'left' else 1
        if logical:
            # кратности: N у дочерней таблицы, 1 у родительской
            c.text(bx + d * 9, by - 9, '1', size=8.6, bold=True, anchor='mm')
            ax, ay = net['a']
            dc = -1 if net['cside'] == 'left' else 1
            c.text(ax + dc * 9, ay - 9, 'N', size=8.6, bold=True, anchor='mm')
            continue
        for ddy in (-4.0, 0.0, 4.0):
            c.d.line([(bx * c.s, by * c.s),
                      ((bx + d * 7) * c.s, (by + ddy) * c.s)],
                     fill=INK, width=max(1, int(round(0.95 * c.s))))

    print('проложено:', placed, 'из', len(net_rows), '| разрывов:', sum(len(v) for v in gaps.values()),
          '| нет:', [(n['child'], n['col'], n['parent']) for n in failed])

    c.save(os.path.join(OUT, 'pril-g-logical.png' if logical else 'db-full.png'))
    return c
