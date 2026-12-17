"""Сборка презентации к защите курсового проекта «СтройКонтроль».

Скрипт создаёт файл «Презентация_СтройКонтроль.pptx» в корне репозитория:
16:9, единое оформление (тёмно-синий заголовок, акцентная линия, номер слайда),
отдельные слайды с формулами и их разъяснением, рисунки из пояснительной записки.

Запуск: python3 tools/build_presentation.py
Требует: python-pptx, Pillow; исходные рисунки — /tmp/fig/*.png (извлекаются из .docx).
"""

from __future__ import annotations

import os

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# ---------------------------------------------------------------- оформление

SLIDE_W, SLIDE_H = 13.333, 7.5

NAVY = RGBColor(0x16, 0x22, 0x3B)
ACCENT = RGBColor(0x5B, 0x4B, 0xDB)
ACCENT_SOFT = RGBColor(0xED, 0xEA, 0xFB)
TEXT = RGBColor(0x1F, 0x27, 0x33)
MUTED = RGBColor(0x62, 0x6B, 0x7A)
CARD = RGBColor(0xF5, 0xF6, 0xFB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK_BG = RGBColor(0x14, 0x16, 0x2A)

FONT = "Arial"
FIG = "/tmp/fig"
SHOTS = "docs/presentation/shots"


# ---------------------------------------------------------------- утилиты

def text_frame(slide, left, top, width, height, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = frame.margin_right = Inches(0.02)
    frame.margin_top = frame.margin_bottom = 0
    return frame


def write(frame, text, size=17, bold=False, color=TEXT, first=False, italic=False,
          align=PP_ALIGN.LEFT, space_before=0, space_after=6, line=1.15, font=FONT):
    paragraph = frame.paragraphs[0] if first else frame.add_paragraph()
    paragraph.alignment = align
    paragraph.space_before = Pt(space_before)
    paragraph.space_after = Pt(space_after)
    paragraph.line_spacing = line
    run = paragraph.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = font
    run.font.color.rgb = color
    return paragraph


def shape(slide, kind, left, top, width, height, fill=None, line=None, line_width=1.0, radius=None):
    item = slide.shapes.add_shape(kind, Inches(left), Inches(top), Inches(width), Inches(height))
    if radius is not None and item.adjustments:
        item.adjustments[0] = radius
    if fill is None:
        item.fill.background()
    else:
        item.fill.solid()
        item.fill.fore_color.rgb = fill
    if line is None:
        item.line.fill.background()
    else:
        item.line.color.rgb = line
        item.line.width = Pt(line_width)
    item.shadow.inherit = False
    item.text_frame.word_wrap = True
    return item


def new_slide(prs, title=None, subtitle=None, dark=False):
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    if dark:
        shape(slide, MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, SLIDE_H, fill=DARK_BG)

    if title is None:
        return slide

    frame = text_frame(slide, 0.58, 0.30, 12.2, 0.72, anchor=MSO_ANCHOR.MIDDLE)
    write(frame, title, size=26, bold=True, color=WHITE if dark else NAVY, first=True, space_after=0)

    if subtitle:
        sub = text_frame(slide, 0.58, 0.98, 12.2, 0.34)
        write(sub, subtitle, size=13,
              color=RGBColor(0xB9, 0xBE, 0xD0) if dark else MUTED,
              first=True, space_after=0)

    shape(slide, MSO_SHAPE.RECTANGLE, 0.58, 1.17 if not subtitle else 1.34, 1.5, 0.045, fill=ACCENT)
    shape(slide, MSO_SHAPE.RECTANGLE, 2.13, 1.185 if not subtitle else 1.36, 10.6, 0.012,
          fill=RGBColor(0xD8, 0xDB, 0xE6))
    return slide


def numbered(prs, dark_slides=()):
    """Номера слайдов — после того как все слайды созданы."""
    for index, slide in enumerate(prs.slides, start=1):
        if index == 1:
            continue
        on_dark = index in dark_slides
        number_color = RGBColor(0xC9, 0xCD, 0xDB) if on_dark else MUTED
        footer_color = RGBColor(0x8E, 0x94, 0xA8) if on_dark else RGBColor(0x9A, 0xA1, 0xB0)

        frame = text_frame(slide, 12.35, 7.02, 0.75, 0.3)
        write(frame, str(index), size=11, color=number_color, first=True,
              align=PP_ALIGN.RIGHT, space_after=0)

        footer = text_frame(slide, 0.58, 7.02, 6.0, 0.3)
        write(footer, "СтройКонтроль · курсовой проект", size=10, color=footer_color,
              first=True, space_after=0)


def bullets(slide, items, left=0.62, top=1.55, width=12.05, height=5.25, size=17):
    frame = text_frame(slide, left, top, width, height)
    first = True
    for level, content in items:
        if level == 0:
            write(frame, "•   " + content, size=size, color=TEXT, first=first, space_after=9, line=1.12)
        else:
            write(frame, "       –   " + content, size=size - 2, color=MUTED, first=first,
                  space_after=6, line=1.1)
        first = False
    return frame


def formula_slide(prs, title, blocks, example, note=None):
    """blocks: [(формула, пояснение)] — формула в карточке, пояснение под ней."""
    slide = new_slide(prs, title)
    top = 1.50
    for expression, explanation in blocks:
        card = shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.62, top, 12.1, 0.86,
                     fill=ACCENT_SOFT, radius=0.12)
        frame = card.text_frame
        frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        write(frame, expression, size=21, bold=True, color=NAVY, first=True,
              align=PP_ALIGN.CENTER, space_after=0, font="Cambria Math")

        explanation_frame = text_frame(slide, 0.85, top + 0.93, 11.7, 0.5)
        write(explanation_frame, explanation, size=14, color=MUTED, first=True,
              space_after=0, line=1.05)
        top += 0.93 + 0.52

    example_top = 6.12 if len(blocks) > 2 else 5.72
    card = shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.62, example_top, 12.1, 0.68, fill=CARD, radius=0.14)
    card.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    write(card.text_frame, example, size=14, color=ACCENT, first=True, italic=False, space_after=0)

    if note:
        frame = text_frame(slide, 0.62, 6.86, 12.1, 0.3)
        write(frame, note, size=11, color=MUTED, first=True, space_after=0)
    return slide


def picture_slide(prs, title, image, caption, subtitle=None, box=(0.62, 1.50, 12.1, 4.9), dark=False):
    slide = new_slide(prs, title, subtitle=subtitle, dark=dark)
    path = image if os.path.isabs(image) else os.path.join(FIG, image)
    with Image.open(path) as img:
        ratio = img.width / img.height

    left, top, width, height = box
    draw_w, draw_h = width, width / ratio
    if draw_h > height:
        draw_h, draw_w = height, height * ratio
    draw_left = left + (width - draw_w) / 2
    draw_top = top + (height - draw_h) / 2

    slide.shapes.add_picture(path, Inches(draw_left), Inches(draw_top), Inches(draw_w), Inches(draw_h))

    frame = text_frame(slide, 0.62, 6.52, 12.1, 0.34)
    write(frame, caption, size=12, color=MUTED, first=True, align=PP_ALIGN.CENTER, space_after=0)
    return slide


def table_slide(prs, title, header, rows, widths, subtitle=None, font_size=13, note=None):
    slide = new_slide(prs, title, subtitle=subtitle)
    shape_width = sum(widths)
    table_shape = slide.shapes.add_table(len(rows) + 1, len(header), Inches(0.62), Inches(1.60),
                                         Inches(shape_width), Inches(0.42 * (len(rows) + 1)))
    table = table_shape.table
    table.first_row = True

    for column, width in enumerate(widths):
        table.columns[column].width = Inches(width)

    for column, text in enumerate(header):
        cell = table.cell(0, column)
        cell.text = text
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = cell.margin_right = Inches(0.08)
        for paragraph in cell.text_frame.paragraphs:
            paragraph.alignment = PP_ALIGN.LEFT
            for run in paragraph.runs:
                run.font.size = Pt(font_size)
                run.font.bold = True
                run.font.color.rgb = WHITE
                run.font.name = FONT

    for row_index, row in enumerate(rows, start=1):
        table.rows[row_index].height = Inches(0.44)
        for column, text in enumerate(row):
            cell = table.cell(row_index, column)
            cell.text = text
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if row_index % 2 else CARD
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Inches(0.08)
            for paragraph in cell.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(font_size)
                    run.font.color.rgb = TEXT
                    run.font.name = FONT
                    if column == 0:
                        run.font.bold = True

    if note:
        frame = text_frame(slide, 0.62, 1.60 + 0.46 * (len(rows) + 1) + 0.15, 12.1, 1.0)
        write(frame, note, size=13, color=MUTED, first=True, space_after=0, line=1.15)
    return slide



# ---------------------------------------------------------------- заметки

NOTES = {
    2: "Начать с проблемы: смета, накладные и акты живут в разных файлах Excel. "
       "Отсюда два следствия — перерасход виден только после закрытия месяца, "
       "а дефицит материала обнаруживается на объекте. Отсюда цель проекта.",
    3: "Цель формулировать одной фразой: связать смету, поступление и акт. "
       "Задачи перечислять кратко, по одной строке — они же станут структурой доклада.",
    4: "Показать три группы возможностей и подчеркнуть главное ограничение: "
       "списание возможно только актом выполненных работ.",
    5: "Права приведены по таблице из записки. Достаточно сказать, что доступ "
       "проверяется и в интерфейсе, и в слое данных.",
    6: "Сравнение по критериям, важным для участка: стоимость владения, учёт актов, "
       "контроль запаса, работа без облака, языки интерфейса.",
    7: "Компоненты: представление (WPF), модели представления (MVVM), сервисы, "
       "репозитории, EF Core, SQL Server. Расчёты — в статических классах слоя Core.",
    8: "11 таблиц, третья нормальная форма; документы ссылаются на смету и объект, "
       "позиции акта — на материалы и работы.",
    9: "Пять акторов; у каждого свой набор вариантов использования, "
       "администратор имеет полный доступ.",
    10: "Формула стоимости позиции и суммы по смете — база для всех остальных расчётов. "
        "Пример считать вслух: 120 умножить на 4,20 — 504 рубля.",
    11: "Наценка не меняет цену в справочнике, а применяется в отчёте. Прибыль и доля "
        "зарплаты начисляются только на позиции-работы.",
    12: "Ключевая формула проекта: факт собирается только по актам, поэтому план и факт "
        "сопоставимы. Пример: 27 377,20 и 27 430,00 — отклонение 0,19 %, то есть норма.",
    13: "Пороги 5 и 10 % заданы константами, поэтому меняются в одном месте. "
        "Минимальный запас — большее из двух значений: непокрытая потребность "
        "или страховой резерв 10 %.",
    14: "Исполнение бюджета ограничено 100 %, чтобы перерасход не ломал шкалу. "
        "Готовность вводится вручную и не путается с бюджетом.",
    15: "Панель управления: приветствие с ролью, период, четыре показателя. "
        "Показать, что план и факт считаются автоматически по документам.",
    16: "Поступления: одна транзакция увеличивает остаток; фильтры по объекту и периоду, "
        "поиск по номеру, поставщику и счёту-фактуре.",
    17: "Акты: именно акт списывает материалы, поэтому журнал списаний формируется "
        "из актов, а не вводится вручную.",
    18: "Отклонения: четыре показателя, расшифровка по разделам сметы и оценка позиций "
        "по порогам 5 и 10 %.",
    19: "Светлая тема показывает, что оформление не влияет на расчёты — цифры те же, "
        "меняется палитра.",
    20: "Подчеркнуть: переводятся и строки, собираемые в коде; данные из базы "
        "не переводятся — это справочная информация пользователя.",
    21: "Назвать виды тестирования: модульные тесты расчётов и функциональные "
        "сценарии по ролям.",
    22: "Выводы по задачам, затем одно направление развития — договоры подряда "
        "и календарный план.",
}


def add_notes(prs):
    for index, slide in enumerate(prs.slides, start=1):
        text = NOTES.get(index)
        if not text:
            continue
        slide.notes_slide.notes_text_frame.text = text



def screenshot_slide(prs, title, image, caption, subtitle=None, dark=True,
                     box=(0.55, 1.44, 12.23, 5.02)):
    """Слайд со снимком экрана программы: тёмный фон, подпись под рисунком."""
    slide = new_slide(prs, title, subtitle=subtitle, dark=dark)
    path = image if os.path.isabs(image) else os.path.join(SHOTS, image)
    with Image.open(path) as img:
        ratio = img.width / img.height

    left, top, width, height = box
    draw_w, draw_h = width, width / ratio
    if draw_h > height:
        draw_h, draw_w = height, height * ratio

    slide.shapes.add_picture(path, Inches(left + (width - draw_w) / 2),
                             Inches(top + (height - draw_h) / 2),
                             Inches(draw_w), Inches(draw_h))

    frame = text_frame(slide, 0.62, 6.52, 12.1, 0.42)
    write(frame, caption, size=11.5,
          color=RGBColor(0xB9, 0xBE, 0xD0) if dark else MUTED,
          first=True, align=PP_ALIGN.CENTER, space_after=0, line=1.1)
    return slide


# ---------------------------------------------------------------- содержание

def build(path: str = "Презентация_СтройКонтроль.pptx") -> str:
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)

    # 1 — титульный ------------------------------------------------------
    slide = new_slide(prs)
    shape(slide, MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, 0.16, fill=NAVY)
    shape(slide, MSO_SHAPE.RECTANGLE, 0, SLIDE_H - 0.16, SLIDE_W, 0.16, fill=ACCENT)

    head = text_frame(slide, 0.9, 0.62, 11.5, 1.3)
    write(head, "МИНИСТЕРСТВО ОБРАЗОВАНИЯ РЕСПУБЛИКИ БЕЛАРУСЬ", size=14, bold=True,
          color=NAVY, first=True, align=PP_ALIGN.CENTER, space_after=2)
    write(head, "Учреждение образования «Полесский государственный университет»", size=14,
          bold=True, color=NAVY, align=PP_ALIGN.CENTER, space_after=2)
    write(head, "Факультет экономики и финансов · Кафедра информационных технологий "
                "и бизнес-администрирования", size=12, color=MUTED, align=PP_ALIGN.CENTER)

    title = text_frame(slide, 0.85, 2.15, 11.6, 2.0)
    write(title, "КУРСОВОЙ ПРОЕКТ", size=22, bold=True, color=ACCENT, first=True,
          align=PP_ALIGN.CENTER, space_after=12)
    write(title, "«Разработка информационной системы контроля строительных работ "
                 "“СтройКонтроль”»", size=30, bold=True, color=NAVY,
          align=PP_ALIGN.CENTER, space_after=0, line=1.1)

    discipline = text_frame(slide, 0.85, 4.35, 11.6, 0.5)
    write(discipline, "по дисциплине «Средства и технологии анализа и разработки "
                      "информационных систем»", size=14, color=MUTED, first=True,
          align=PP_ALIGN.CENTER, space_after=0)

    authors = text_frame(slide, 1.55, 5.15, 10.2, 1.3)
    write(authors, "Исполнитель: студент ____ курса группы ________  /И.О. Фамилия/",
          size=14, color=TEXT, first=True, space_after=6)
    write(authors, "Руководитель: ______________________________  /И.О. Фамилия/",
          size=14, color=TEXT, space_after=0)

    city = text_frame(slide, 0.85, 6.85, 11.6, 0.4)
    write(city, "Пинск, 2026", size=13, color=MUTED, first=True, align=PP_ALIGN.CENTER, space_after=0)

    dark_slides = set()

    # 2 — актуальность ---------------------------------------------------
    slide = new_slide(prs, "Актуальность и практическая значимость")
    bullets(slide, [
        (0, "Учёт строительных работ в небольших организациях ведётся в разрозненных "
            "книгах Excel: смета, накладные и акты выполненных работ не связаны между собой."),
        (0, "Из-за этого план и факт расходятся незаметно: перерасход обнаруживается "
            "постфактум, когда материалы уже израсходованы и деньги потрачены."),
        (0, "Остатки материалов на складе никто не сверяет с потребностью по сметам — "
            "дефицит выявляется в момент, когда материал нужен на объекте."),
        (0, "Готовые пакеты (1С, «Гранд-Смета») избыточны для небольшого участка: "
            "дорогие, требуют обучения и постоянного сопровождения."),
        (0, "Практическая значимость: локальное приложение с единым журналом документов "
            "и расчётом отклонений — план, факт и остаток видны на одном экране."),
    ])

    # 3 — цель и задачи --------------------------------------------------
    slide = new_slide(prs, "Цель, объект, предмет и задачи")
    frame = text_frame(slide, 0.62, 1.52, 12.05, 5.3)
    write(frame, "Цель — разработать информационную систему контроля строительных работ, "
                 "которая связывает смету, поступление материалов и акт выполненных работ "
                 "и рассчитывает отклонения автоматически.", size=16, color=TEXT, first=True,
          space_after=10)
    write(frame, "Объект исследования — процессы учёта и контроля строительных работ "
                 "на участке.", size=15, color=TEXT, space_after=6)
    write(frame, "Предмет исследования — методы и средства автоматизации учёта смет, "
                 "движения материалов и расчёта отклонений факта от плана.", size=15,
          color=TEXT, space_after=10)
    write(frame, "Задачи:", size=15, bold=True, color=NAVY, space_after=6)
    for task in [
        "проанализировать предметную область и существующие программные средства;",
        "спроектировать модель данных и архитектуру приложения (UML, ER, 11 таблиц);",
        "реализовать учёт объектов, смет, поставщиков, материалов, поступлений и списаний;",
        "реализовать расчёт факта по актам, отклонений и минимального запаса;",
        "предусмотреть роли и права доступа, экспорт отчётов и резервное копирование;",
        "проверить работу сценариев тестированием и оформить пояснительную записку.",
    ]:
        write(frame, "•   " + task, size=14, color=MUTED, space_after=3)

    # 4 — функции --------------------------------------------------------
    slide = new_slide(prs, "Функциональные возможности системы")
    columns = [
        ("Учёт", ["объекты строительства и их готовность",
                  "сметы: позиции-материалы и позиции-работы",
                  "справочники материалов и поставщиков"]),
        ("Движение материалов", ["поступления с накладными и ценами",
                                 "списания только через акты выполненных работ",
                                 "остаток = поступления − списания"]),
        ("Контроль и отчёты", ["отклонение факта от плана и его оценка",
                               "минимальный запас и дефицитные позиции",
                               "экспорт CSV, Excel, PDF; печатные формы"]),
    ]
    for index, (head, items) in enumerate(columns):
        left = 0.62 + index * 4.12
        card = shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, left, 1.55, 3.86, 4.55, fill=CARD, radius=0.06)
        frame = card.text_frame
        frame.margin_left = frame.margin_right = Inches(0.16)
        frame.margin_top = Inches(0.16)
        write(frame, head, size=16, bold=True, color=ACCENT, first=True, space_after=10)
        for item in items:
            write(frame, "•   " + item, size=13, color=TEXT, space_after=8, line=1.1)

    frame = text_frame(slide, 0.62, 6.28, 12.05, 0.6)
    write(frame, "Дополнительно: разграничение прав по пяти ролям, вход по логину и паролю "
                 "(PBKDF2), интерфейс на русском, английском и белорусском языках.",
          size=12, color=MUTED, first=True, space_after=0, line=1.1)

    # 5 — роли -----------------------------------------------------------
    table_slide(
        prs, "Роли пользователей и права доступа",
        ["Роль", "Сметы", "Склад", "Отчёты"],
        [["Администратор", "полный доступ", "полный доступ", "полный доступ"],
         ["Инженер ПТО", "полный доступ", "полный доступ", "просмотр и экспорт"],
         ["Снабженец", "просмотр", "поступления", "просмотр и экспорт"],
         ["Прораб", "просмотр", "поступления и списания", "просмотр"],
         ["Бухгалтер", "просмотр", "просмотр", "просмотр и экспорт"]],
        [3.0, 2.9, 3.4, 2.8],
        subtitle="Права проверяются в модели представления и дублируются в слое данных",
        note="Ограничения заданы политикой ролей: кнопки недоступных операций блокируются, "
             "а попытка выполнить операцию в обход интерфейса отклоняется сервисом.")

    # 6 — аналоги --------------------------------------------------------
    table_slide(
        prs, "Сравнительный анализ программ-аналогов",
        ["Критерий", "Excel", "1С:Предприятие", "«Гранд-Смета»", "«СтройКонтроль»"],
        [["Стоимость владения", "низкая", "высокая", "высокая", "бесплатно (курсовой проект)"],
         ["Учёт актов и списаний", "вручную", "есть", "частично", "есть"],
         ["Контроль минимального запаса", "нет", "настройка", "нет", "автоматически"],
         ["Работа без сети и облака", "да", "локально", "локально", "да (SQL Server/LocalDB)"],
         ["Языки интерфейса", "—", "русский", "русский", "русский, английский, белорусский"]],
        [3.05, 1.85, 2.5, 2.3, 2.4],
        subtitle="Сравнение по критериям, существенным для небольшого строительного участка",
        font_size=12)

    # 7 — архитектура ----------------------------------------------------
    picture_slide(prs, "Архитектура программного средства", "components.png",
                  "Рисунок — диаграмма компонентов: представление, модели представления, "
                  "сервисы, репозитории и база данных",
                  subtitle="WPF + MVVM, .NET 8, EF Core, Microsoft SQL Server",
                  box=(2.4, 1.55, 8.5, 4.75))

    # 8 — модель данных --------------------------------------------------
    picture_slide(prs, "Модель данных: 11 таблиц", "er.png",
                  "Логическая модель: объекты, сметы и позиции, материалы, поставщики, "
                  "документы поступления и списания, пользователи и роли",
                  subtitle="Нормализация до 3НФ, внешние ключи и ограничения целостности",
                  box=(5.15, 1.5, 5.4, 4.85))

    # 9 — варианты использования -----------------------------------------
    picture_slide(prs, "Варианты использования", "vi.png",
                  "Акторы: администратор, инженер ПТО, снабженец, прораб, бухгалтер",
                  subtitle="Сценарии: сметы, поступления, акты, отчёты, справочники, администрирование",
                  box=(3.4, 1.5, 6.5, 4.8))

    # 12 — формулы: стоимость --------------------------------------------
    formula_slide(
        prs, "Формулы: стоимость позиции и итог сметы",
        [("S = Q × P",
          "S — стоимость позиции, Q — плановое количество, P — плановая цена за единицу "
          "из справочника материалов или из позиции-работы."),
         ("S(смета) = Σ S(i)",
          "Плановый итог сметы — сумма стоимостей всех её позиций (материалов и работ).")],
        "Пример: Q = 120 кг, P = 4,20 BYN/кг → S = 120 × 4,20 = 504,00 BYN",
        note="Значения хранятся с точностью до 0,001 по количеству и 0,01 BYN по сумме.")

    # 13 — формулы: наценка ----------------------------------------------
    formula_slide(
        prs, "Формулы: наценка, прибыль и фонд оплаты труда",
        [("P(нац) = P × (1 + Н / 100)",
          "Цена с наценкой: Н — наценка в процентах, задаётся по смете и применяется "
          "в отчёте, не изменяя цену в справочнике."),
         ("П = S(раб) × Пр / 100",
          "Прибыль начисляется только на позиции-работы: Пр — процент прибыли по смете."),
         ("ЗП = S(раб) × Д / 100",
          "Фонд оплаты труда рабочих: Д — доля заработной платы в стоимости работ.")],
        "Пример: S(раб) = 8 000,00; Пр = 12 %; Д = 35 % → П = 960,00; ЗП = 2 800,00 BYN")

    # 14 — формулы: факт и отклонение ------------------------------------
    formula_slide(
        prs, "Формулы: факт по актам и отклонение от плана",
        [("S(факт) = Σ (Q(факт) × P(факт))",
          "Факт собирается только по актам выполненных работ: ручные списания в факт "
          "не входят, поэтому план и факт сопоставимы."),
         ("ΔS = S(факт) − S(план)",
          "Абсолютное отклонение: положительное значение — перерасход, "
          "отрицательное — экономия."),
         ("δ = ΔS ÷ S(план) × 100 %",
          "Относительное отклонение; при S(план) = 0 принимается равным нулю.")],
        "Пример: план 27 377,20; факт 27 430,00 → ΔS = 52,80; δ = 0,19 % (норма)",
        )

    # 15 — формулы: пороги и запас ---------------------------------------
    formula_slide(
        prs, "Формулы: оценка отклонения и минимальный запас",
        [("δ < 5 % — норма;   5 % ≤ δ < 10 % — внимание;   δ ≥ 10 % — критично",
          "Пороги заданы константами WarningThreshold = 5 и CriticalThreshold = 10 "
          "в классе DeviationCalculator."),
         ("M = max( Q(потребность) − Q(остаток) ; 0,1 × Q(потребность) ) ≥ 0",
          "Минимальный запас: непокрытая потребность по действующим сметам, но не меньше "
          "страхового резерва 10 % потребности; результат округляется до 0,001."),
         ("Остаток = Σ Поступления − Σ Списания",
          "Остаток склада пересчитывается по документам, поэтому не может «разойтись» "
          "со сметой, как в таблице Excel.")],
        "Пример: потребность 480 кг, остаток 300 кг → max(180; 48) = 180 кг — минимум")

    # 16 — формулы: бюджет и готовность ----------------------------------
    formula_slide(
        prs, "Формулы: исполнение бюджета и готовность объекта",
        [("B = min(100 ; S(факт) ÷ S(план) × 100 %)",
          "Исполнение бюджета по объекту выводится на панели управления; значение "
          "ограничено 100 %, чтобы перерасход не искажал шкалу."),
         ("G — вводится вручную, 0…100 %",
          "Готовность — экспертная оценка физического выполнения работ; она не вычисляется "
          "из документов и не путается с исполнением бюджета."),
         ("Дефицит: D = Q(потребность) − Q(остаток),  если Q(остаток) < M",
          "Позиция попадает в список дефицитных и подсвечивается на панели управления "
          "и на странице «Материалы».")],
        "Пример: план 100 000,00; факт 62 500,00 → B = 62,5 %; остаток 12 кг ниже M = 15 кг → дефицит",
        )

    # 17 — скриншот: панель управления ---------------------------------
    slide = new_slide(prs, "Панель управления", dark=True,
                      subtitle="Показатели плана и факта, быстрые действия, лента операций")
    dark_slides.add(len(prs.slides._sldIdLst))
    header = os.path.join(SHOTS, "dashboard-header.png")
    kpi = os.path.join(SHOTS, "kpi-row.png")
    if os.path.exists(header):
        slide.shapes.add_picture(header, Inches(1.15), Inches(1.60), width=Inches(11.0))
    if os.path.exists(kpi):
        slide.shapes.add_picture(kpi, Inches(2.85), Inches(3.28), width=Inches(7.6))
    frame = text_frame(slide, 0.9, 5.12, 11.5, 1.35)
    write(frame, "Сверху — приветствие с ролью пользователя и выбранный период, "
                 "ниже — четыре показателя: план по сметам, фактические затраты, "
                 "отклонение и критические позиции.", size=14, color=WHITE, first=True,
          align=PP_ALIGN.CENTER, space_after=8, line=1.15)
    write(frame, "Тема оформления и язык переключаются в шапке; данные — "
                 "демонстрационный набор за ноябрь — декабрь 2026 года.",
          size=12, color=RGBColor(0xB9, 0xBE, 0xD0), align=PP_ALIGN.CENTER, space_after=0)

    # 18 — скриншот: поступления ---------------------------------------
    screenshot_slide(prs, "Поступления материалов", "deliveries.png",
                     "Каждое поступление увеличивает остаток склада в одной транзакции; "
                     "фильтры по объекту, периоду и поиск по номеру, поставщику, счёту-фактуре",
                     subtitle="Журнал приходных накладных с составом документа и суммой")

    # 19 — скриншот: акты ----------------------------------------------
    screenshot_slide(prs, "Акты выполненных работ", "work-completions.png",
                     "Акт учитывает объём работ и списывает израсходованные материалы: "
                     "его сумма и есть фактические затраты по смете",
                     subtitle="Списание материалов выполняется только актом — вручную расход не вводится")

    # 20 — скриншот: отклонения (тёмная тема) --------------------------
    screenshot_slide(prs, "Анализ отклонений: расчёт и оценка", "deviations-dark.png",
                     "План по сметам, фактические затраты, отклонение в процентах и критические "
                     "позиции; ниже — расшифровка по разделам сметы и оценка каждой позиции",
                     subtitle="Порог внимания 5 %, критично 10 %")

    # 21 — скриншот: светлая тема --------------------------------------
    screenshot_slide(prs, "Анализ отклонений: светлая тема", "deviations-light.png",
                     "Тот же расчёт в светлой теме: количество, цена и стоимость по каждой "
                     "позиции с отметкой «критично», «внимание» или «экономия»",
                     subtitle="Оформление не влияет на расчёты — меняется только палитра",
                     dark=False)

    # 18 — локализация ---------------------------------------------------
    slide = new_slide(prs, "Локализация и демонстрационные данные")
    bullets(slide, [
        (0, "Интерфейс полностью переводится на русский, английский и белорусский языки: "
            "словари содержат более 660 ключей на каждый язык."),
        (0, "Переводятся не только подписи разметки, но и строки, собираемые в коде: "
            "приветствие пользователя, подписи показателей, всплывающие сообщения, "
            "заголовки диалогов, проверки полей и печатные формы."),
        (0, "Названия месяцев и формат дат следуют выбранной культуре: «Ноябрь 2026», "
            "«November 2026», «Лістапад 2026»."),
        (0, "Данные из базы не переводятся: названия объектов, поставщиков и материалов "
            "остаются такими, какими их ввёл пользователь."),
        (1, "выбор языка сохраняется в %LOCALAPPDATA%\\StroyControl\\ui-settings.json"),
        (0, "Демонстрационный набор: 6 объектов, сметы, 18 поставок и акты за ноябрь и "
            "декабрь (документы распределены по дням с 1 по 17 декабря)."),
    ])

    # 19 — тестирование --------------------------------------------------
    slide = new_slide(prs, "Тестирование программного средства")
    bullets(slide, [
        (0, "Модульные тесты слоя Core: формулы минимального запаса, отклонений "
            "и оценка критичности (пороговые значения 5 % и 10 %)."),
        (0, "Функциональные сценарии: вход и ограничения ролей; создание сметы, "
            "подтверждение и перевод в работу; поступление; акт и списание; отчёты."),
        (0, "Проверка целостности данных: остаток склада пересчитывается по документам, "
            "попытка списать больше остатка отклоняется."),
        (0, "Проверка отчётов: экспорт CSV, Excel и PDF, печатные формы сметы, "
            "акта и отчёта об отклонениях."),
        (0, "Проверка локализации: переключение языка не теряет данные и не ломает "
            "фильтры — маркерные значения фильтров остаются служебными."),
    ])

    # 20 — заключение ----------------------------------------------------
    slide = new_slide(prs, "Заключение")
    bullets(slide, [
        (0, "Разработана информационная система контроля строительных работ «СтройКонтроль»: "
            "WPF-приложение с базой данных SQL Server."),
        (0, "Реализованы учёт объектов и смет, поступления и списания только через акты, "
            "справочники материалов и поставщиков."),
        (0, "Расчётная часть вынесена в статические классы: стоимость и итог сметы, наценка, "
            "прибыль и фонд оплаты труда, отклонение и его оценка, минимальный запас, "
            "исполнение бюджета."),
        (0, "Разграничены права пяти ролей, добавлены экспорт отчётов, печатные формы "
            "и полная локализация интерфейса."),
        (0, "Цель курсового проекта достигнута, задачи выполнены; направление развития — "
            "учёт договоров подряда и календарное планирование работ."),
    ])

    # 21 — финал ---------------------------------------------------------
    slide = new_slide(prs, dark=True)
    dark_slides.add(len(prs.slides._sldIdLst))
    frame = text_frame(slide, 0.9, 2.35, 11.5, 2.4)
    write(frame, "Спасибо за внимание!", size=44, bold=True, color=WHITE, first=True,
          align=PP_ALIGN.CENTER, space_after=18)
    write(frame, "«Разработка информационной системы контроля строительных работ "
                 "“СтройКонтроль”»", size=18, color=RGBColor(0xB9, 0xBE, 0xD0),
          align=PP_ALIGN.CENTER, space_after=0, line=1.2)

    shape(slide, MSO_SHAPE.RECTANGLE, 5.67, 5.15, 2.0, 0.05, fill=ACCENT)

    frame = text_frame(slide, 0.9, 5.45, 11.5, 0.5)
    write(frame, "Готов ответить на вопросы", size=15, color=RGBColor(0xB9, 0xBE, 0xD0),
          first=True, align=PP_ALIGN.CENTER, space_after=0)

    add_notes(prs)
    numbered(prs, dark_slides=dark_slides)
    prs.save(path)
    return path


if __name__ == "__main__":
    saved = build()
    print("saved:", saved)
