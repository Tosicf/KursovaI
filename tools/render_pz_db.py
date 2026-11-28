"""Схемы базы данных и классов для ПЗ в стиле методических примеров из папки doc.

Стиль повторяет примеры:
  * «Проектировани_БД_этап1+» — инфологическая модель: белые блоки с заголовком и
    списком атрибутов, ортогональные связи, обозначение кратности «вороньей лапкой»,
    подписи связей («содержит», «включает») вдоль линий;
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


def one_mark(c, tip, towards, size=9, width=1.4):
    """Обозначение стороны «один» — поперечная черта у конца линии."""
    dx, dy = towards[0] - tip[0], towards[1] - tip[1]
    ln = (dx * dx + dy * dy) ** 0.5 or 1.0
    ux, uy = dx / ln, dy / ln
    cx, cy = tip[0] + ux * size, tip[1] + uy * size
    c.line((cx - uy * 8, cy + ux * 8), (cx + uy * 8, cy - ux * 8), width=width)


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


def entity(c, x, y, w, title, attrs, key_attr=None, lh=16, size=12.5, title_size=13.5):
    """Блок сущности инфологической модели: заголовок + список атрибутов."""
    head = 24
    h = head + len(attrs) * lh + 10
    c.d.rectangle([x * c.s, y * c.s, (x + w) * c.s, (y + h) * c.s],
                  fill='white', outline=INK, width=max(1, int(round(1.4 * c.s))))
    c.d.line([x * c.s, (y + head) * c.s, (x + w) * c.s, (y + head) * c.s],
             fill=INK, width=max(1, int(round(1.2 * c.s))))
    c.text(x + w / 2, y + head / 2 + 1, title, size=title_size, bold=True)
    for i, a in enumerate(attrs):
        ty = y + head + 9 + i * lh + lh / 2 - 2
        c.text(x + 9, ty, a, size=size, anchor='lm')
        if key_attr and a == key_attr:
            tw = c.tw(a, size)
            c.d.line([(x + 9) * c.s, (ty + size * 0.55) * c.s,
                      (x + 9 + tw) * c.s, (ty + size * 0.55) * c.s],
                     fill=INK, width=max(1, int(round(1.0 * c.s))))
    c.nodes.append(('entity', x, y, w, h))
    return x, y, w, h


# =====================================================================
#  1. Инфологическая (концептуальная) модель — стиль «этап 1»
# =====================================================================
def er_concept():
    c = Canvas(960, 690)
    c._owner_ctx('concept')

    W = 196
    lh = 16

    # ---------------------------------------------------------- сущности
    sup = entity(c, 26, 40, W, 'Поставщик', ['наименование', 'УНП', 'телефон', 'e-mail'], lh=lh)
    mat = entity(c, 330, 40, W, 'Материал',
                 ['код', 'категория', 'единица измерения', 'цена', 'остаток'], lh=lh)
    pos = entity(c, 634, 40, W, 'Позиция сметы', ['раздел', 'количество', 'цена'], lh=lh)
    post = entity(c, 26, 250, W, 'Поступление', ['номер', 'дата', 'сумма'], lh=lh)
    spi = entity(c, 330, 250, W, 'Списание', ['дата', 'количество', 'цена'], lh=lh)
    sm = entity(c, 634, 250, W, 'Смета', ['номер', 'дата', 'статус'], lh=lh)
    act = entity(c, 330, 470, W, 'Акт работ', ['номер', 'дата'], lh=lh)
    obj = entity(c, 634, 470, W, 'Объект', ['код', 'наименование', 'заказчик'], lh=lh)

    # ---------------------------------------------------------- связи
    # Поставщик 1 — N Материал
    y = 100
    hline(c, sup[0] + W, mat[0], y)
    one_mark(c, (sup[0] + W, y), (mat[0], y))
    crow(c, (mat[0], y), (sup[0] + W, y))
    c.text((sup[0] + W + mat[0]) / 2, y - 10, 'поставляет', size=10.5)

    # Материал 1 — N Позиция сметы
    hline(c, mat[0] + W, pos[0], y)
    one_mark(c, (mat[0] + W, y), (pos[0], y))
    crow(c, (pos[0], y), (mat[0] + W, y))
    c.text((mat[0] + W + pos[0]) / 2, y - 10, 'включает', size=10.5)

    # Поставщик 1 — N Поступление
    x = sup[0] + W / 2
    vline(c, x, sup[1] + sup[3], post[1])
    one_mark(c, (x, sup[1] + sup[3]), (x, post[1]))
    crow(c, (x, post[1]), (x, sup[1] + sup[3]))
    rot_text(c, x - 13, (sup[1] + sup[3] + post[1]) / 2, 'оформляет', size=10.5)

    # Материал 1 — N Списание
    x = mat[0] + W / 2
    vline(c, x, mat[1] + mat[3], spi[1])
    one_mark(c, (x, mat[1] + mat[3]), (x, spi[1]))
    crow(c, (x, spi[1]), (x, mat[1] + mat[3]))
    rot_text(c, x - 13, (mat[1] + mat[3] + spi[1]) / 2, 'списывается', size=10.5)

    # Смета 1 — N Позиция сметы
    x = pos[0] + W / 2
    vline(c, x, pos[1] + pos[3], sm[1])
    one_mark(c, (x, pos[1] + pos[3]), (x, sm[1]))
    crow(c, (x, sm[1]), (x, pos[1] + pos[3]))
    rot_text(c, x - 13, (pos[1] + pos[3] + sm[1]) / 2, 'содержит', size=10.5)

    # Объект 1 — N Смета
    x = sm[0] + W / 2
    vline(c, x, sm[1] + sm[3], obj[1])
    one_mark(c, (x, sm[1] + sm[3]), (x, obj[1]))
    crow(c, (x, obj[1]), (x, sm[1] + sm[3]))
    rot_text(c, x - 13, (sm[1] + sm[3] + obj[1]) / 2, 'имеет', size=10.5)

    # Акт работ 1 — N Списание
    x = spi[0] + W / 2
    vline(c, x, spi[1] + spi[3], act[1])
    one_mark(c, (x, spi[1] + spi[3]), (x, act[1]))
    crow(c, (x, act[1]), (x, spi[1] + spi[3]))
    rot_text(c, x - 13, (spi[1] + spi[3] + act[1]) / 2, 'фиксирует', size=10.5)

    # Объект 1 — N Списание
    elbow(c, [(obj[0], obj[1] + 48), (574, obj[1] + 48), (574, spi[1] + 48), (spi[0] + W, spi[1] + 48)])
    one_mark(c, (obj[0], obj[1] + 48), (574, obj[1] + 48))
    crow(c, (spi[0] + W, spi[1] + 48), (574, spi[1] + 48))
    rot_text(c, 588, (obj[1] + 48 + spi[1] + 48) / 2, 'относится', size=10.5)

    # Объект 1 — N Поступление (по нижнему краю схемы)
    elbow(c, [(obj[0] + W / 2, obj[1] + obj[3]), (obj[0] + W / 2, 640), (post[0] + W / 2, 640),
              (post[0] + W / 2, post[1] + post[3])])
    one_mark(c, (obj[0] + W / 2, obj[1] + obj[3]), (obj[0] + W / 2, 600))
    crow(c, (post[0] + W / 2, post[1] + post[3]), (post[0] + W / 2, 600))
    c.text(330, 628, 'принимается на объект', size=10.5)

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


def rel_h(c, x1, x2, y, n_at_right=True, label='1'):
    """Горизонтальная связь 1:N: слева «1», справа «N»."""
    hline(c, x1, x2, y)
    if n_at_right:
        c.mult(x1 + 6, y - 14, '1')
        crow(c, (x2, y), (x1, y))
        c.mult(x2 - 20, y - 14, 'N')
    else:
        c.mult(x2 - 16, y - 14, '1')
        crow(c, (x1, y), (x2, y))
        c.mult(x1 + 6, y - 14, 'N')


def rel_v(c, y1, y2, x, one_top=True):
    """Вертикальная связь 1:N: сверху «1», снизу «N»."""
    vline(c, x, y1, y2)
    c.mult(x + 8, y1 + 12, '1')
    crow(c, (x, y2), (x, y1))
    c.mult(x - 16, y2 - 12, 'N')


def log_estimates():
    """Фрагмент логической модели: объекты, сметы, материалы, поставки."""
    c = Canvas(820, 460)
    c._owner_ctx('logical1')

    sup = lcard(c, 60, 60, 'suppliers', [('PK', 'id'), ('', 'name'), ('', 'unp'), ('', 'phone')])
    mat = lcard(c, 300, 60, 'materials',
                [('PK', 'id'), ('FK', 'supplier_id'), ('', 'code'), ('', 'price'), ('', 'stock_quantity')])
    dlv = lcard(c, 580, 60, 'deliveries',
                [('PK', 'id'), ('FK', 'supplier_id'), ('FK', 'project_id'), ('', 'number'), ('', 'date')])
    prj = lcard(c, 60, 300, 'projects', [('PK', 'id'), ('', 'code'), ('', 'name'), ('', 'customer')])
    est = lcard(c, 300, 300, 'estimates',
                [('PK', 'id'), ('FK', 'project_id'), ('', 'number'), ('', 'date'), ('', 'status')])
    eit = lcard(c, 580, 300, 'estimate_items',
                [('PK', 'id'), ('FK', 'estimate_id'), ('FK', 'material_id'), ('', 'section'),
                 ('', 'planned_quantity'), ('', 'planned_unit_price')])

    # suppliers 1 — N materials
    rel_h(c, card_right(sup), mat[0], 95)

    # suppliers 1 — N deliveries: верхний канал и вход в левую грань
    elbow(c, [(sup[0] + 40, sup[1]), (sup[0] + 40, 30), (560, 30), (560, 140), (dlv[0], 140)])
    c.mult(sup[0] + 48, sup[1] - 12, '1')
    crow(c, (dlv[0], 140), (560, 140))
    c.mult(dlv[0] - 16, 126, 'N')

    # projects 1 — N deliveries: левый канал и вход в верхнюю грань
    elbow(c, [(prj[0], 320), (25, 320), (25, 20), (620, 20), (620, dlv[1])])
    c.mult(prj[0] - 16, 332, '1')
    crow(c, (620, dlv[1]), (620, 20))
    c.mult(604, dlv[1] - 12, 'N')

    # projects 1 — N estimates
    rel_h(c, card_right(prj), est[0], 335)
    # estimates 1 — N estimate_items
    rel_h(c, card_right(est), eit[0], 335)

    # materials 1 — N estimate_items
    elbow(c, [(mat[0] + 150, card_bottom(mat)), (mat[0] + 150, 240), (650, 240), (650, eit[1])])
    c.mult(mat[0] + 158, card_bottom(mat) + 12, '1')
    crow(c, (650, eit[1]), (650, 240))
    c.mult(634, eit[1] - 12, 'N')

    c.save(os.path.join(OUT, '2-10-er-logical.png'))
    return c


def log_fact():
    """Фрагмент логической модели: акты работ, позиции и списания."""
    c = Canvas(920, 660)
    c._owner_ctx('logical2')

    prj = lcard(c, 20, 60, 'projects', [('PK', 'id'), ('', 'code'), ('', 'name')])
    est = lcard(c, 300, 60, 'estimates', [('PK', 'id'), ('FK', 'project_id'), ('', 'number'), ('', 'status')])
    wco = lcard(c, 580, 60, 'work_completions',
                [('PK', 'id'), ('FK', 'estimate_id'), ('FK', 'project_id'), ('', 'date'),
                 ('', 'document_number')])
    mat = lcard(c, 20, 300, 'materials', [('PK', 'id'), ('', 'code'), ('', 'price')])
    eit = lcard(c, 300, 300, 'estimate_items',
                [('PK', 'id'), ('FK', 'estimate_id'), ('FK', 'material_id'), ('', 'planned_quantity')])
    wci = lcard(c, 580, 300, 'work_completion_items',
                [('PK', 'id'), ('FK', 'work_completion_id'), ('FK', 'estimate_item_id'), ('', 'quantity')])
    usu = lcard(c, 300, 500, 'material_usages',
                [('PK', 'id'), ('FK', 'project_id'), ('FK', 'material_id'), ('FK', 'estimate_item_id'),
                 ('FK', 'work_completion_id'), ('', 'quantity'), ('', 'date')], w=200)

    # projects 1 — N estimates
    rel_h(c, card_right(prj), est[0], 95)
    # projects 1 — N work_completions (верхний канал)
    elbow(c, [(prj[0] + 40, prj[1]), (prj[0] + 40, 30), (wco[0] + 130, 30), (wco[0] + 130, wco[1])])
    c.mult(prj[0] + 48, prj[1] - 12, '1')
    crow(c, (wco[0] + 130, wco[1]), (wco[0] + 130, 30))
    c.mult(wco[0] + 114, wco[1] - 12, 'N')

    # estimates 1 — N work_completions
    rel_h(c, card_right(est), wco[0], 95)
    # estimates 1 — N estimate_items
    rel_v(c, card_bottom(est), eit[1], est[0] + 60)

    # materials 1 — N estimate_items
    rel_h(c, card_right(mat), eit[0], 335)
    # estimate_items 1 — N work_completion_items
    rel_h(c, card_right(eit), wci[0], 335)
    # work_completions 1 — N work_completion_items
    rel_v(c, card_bottom(wco), wci[1], wco[0] + 60)
    # estimate_items 1 — N material_usages
    rel_v(c, card_bottom(eit), usu[1], eit[0] + 120)

    # materials 1 — N material_usages
    elbow(c, [(mat[0] + 90, card_bottom(mat)), (mat[0] + 90, 450), (275, 450), (275, 540), (usu[0], 540)])
    c.mult(mat[0] + 98, card_bottom(mat) + 12, '1')
    crow(c, (usu[0], 540), (275, 540))
    c.mult(usu[0] - 16, 526, 'N')

    # work_completions 1 — N material_usages (правый обход)
    elbow(c, [(card_right(wco), 130), (890, 130), (890, 470), (card_right(usu), 470)])
    c.mult(card_right(wco) + 8, 118, '1')
    crow(c, (card_right(usu), 470), (890, 470))
    c.mult(card_right(usu) + 8, 456, 'N')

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


def classes():
    """Схема классов: три иерархии, как в примере из папки doc."""
    c = Canvas(880, 400)
    c._owner_ctx('classes')

    repo = class_box(c, 16, 30, 'RepositoryBase<T>', [
        ('section', 'Поля'), ('field', '_context : DbContext'),
        ('section', 'Методы'), ('method', 'GetAllAsync() : Task<List<T>>'),
        ('method', 'SaveAsync(entity) : Task')], w=232, abstract=True)
    erep = class_box(c, 16, 240, 'EstimateRepository', [
        ('section', 'Методы'), ('method', 'GetArchivedAsync() : Task'),
        ('method', 'ConfirmAsync(id) : Task'),
        ('method', 'ArchiveAsync(id, reason) : Task')], w=232)

    base = class_box(c, 292, 30, 'EntityBase', [
        ('section', 'Свойства'), ('prop', 'Id : int'),
        ('prop', 'CreatedAt : DateTime'), ('prop', 'UpdatedAt : DateTime'),
        ('prop', 'RowVersion : int')], w=250, abstract=True)
    est = class_box(c, 292, 240, 'Estimate', [
        ('section', 'Поля'), ('field', '_items : List<EstimateItem>'),
        ('section', 'Свойства'), ('prop', 'Number : string'),
        ('prop', 'Status : EstimateStatus')], w=250)

    vm = class_box(c, 596, 30, 'ViewModelBase', [
        ('section', 'Свойства'), ('prop', 'IsBusy : bool'),
        ('prop', 'StatusMessage : string'),
        ('section', 'Методы'), ('method', 'RunAsync(work) : Task')], w=264, abstract=True)
    evm = class_box(c, 596, 240, 'EstimatesViewModel', [
        ('section', 'Поля'), ('field', '_service : IEstimateService'),
        ('section', 'Свойства'), ('prop', 'Estimates : List<EstimateRow>'),
        ('prop', 'SelectedEstimate : EstimateRow')], w=264)

    # наследование: EstimateRepository → RepositoryBase<T>
    x = erep[0] + erep[2] / 2
    vline(c, x, card_bottom(repo), erep[1])
    c.hollow_head((x, card_bottom(repo)), (x, erep[1]), size=10)
    # Estimate → EntityBase
    x = est[0] + est[2] / 2
    vline(c, x, card_bottom(base), est[1])
    c.hollow_head((x, card_bottom(base)), (x, est[1]), size=10)
    # EstimatesViewModel → ViewModelBase
    x = evm[0] + evm[2] / 2
    vline(c, x, card_bottom(vm), evm[1])
    c.hollow_head((x, card_bottom(vm)), (x, evm[1]), size=10)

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
