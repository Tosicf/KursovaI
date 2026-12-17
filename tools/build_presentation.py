"""Сборка презентации к защите курсового проекта «СтройКонтроль» по требованиям кафедры.

Оформление: светлый фон, чёрный текст, Times New Roman, минимум текста —
основное содержание вынесено в диаграммы, таблицы и снимки экранов.
Порядок слайдов повторяет требования: титул, актуальность, цель и задачи,
аналоги, формулы, средства разработки, проектирование (контекст, актёры,
варианты использования, деятельности и состояний, последовательности
и кооперации, ресурсы и компоненты), модели БД, блок-схемы, тестирование,
скриншоты, заключение.

Запуск: python3 tools/build_presentation.py
Требует: python-pptx, Pillow.  Рисунки — docs/presentation/img, экраны — docs/presentation/shots.
"""

from __future__ import annotations

import os

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

SLIDE_W, SLIDE_H = 13.333, 7.5

BLACK = RGBColor(0, 0, 0)
GRAY = RGBColor(0x44, 0x44, 0x44)
LIGHT = RGBColor(0xEE, 0xEE, 0xEE)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRID = RGBColor(0x99, 0x99, 0x99)

FONT = "Times New Roman"
IMG = "docs/presentation/img"
SHOTS = "docs/presentation/shots"

TABLE_GRID_STYLE = "{5940675A-B579-460E-94D1-54222C63F5DA}"  # No Style, Table Grid


# ------------------------------------------------------------------ утилиты

def text_frame(slide, left, top, width, height, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = frame.margin_right = Inches(0.02)
    frame.margin_top = frame.margin_bottom = 0
    return frame


def write(frame, text, size=18, bold=False, italic=False, color=BLACK, first=False,
          align=PP_ALIGN.LEFT, space_before=0, space_after=6, line=1.0):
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
    run.font.name = FONT
    run.font.color.rgb = color
    # Times New Roman для кириллицы задаётся и в cs/latin
    rpr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:cs"):
        element = rpr.find(qn(tag))
        if element is None:
            element = rpr.makeelement(qn(tag), {})
            rpr.append(element)
        element.set("typeface", FONT)
    return paragraph


def new_slide(prs, title=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    if title is None:
        return slide

    frame = text_frame(slide, 0.55, 0.22, 12.25, 0.72, anchor=MSO_ANCHOR.MIDDLE)
    write(frame, title, size=24, bold=True, color=BLACK, first=True, space_after=0)

    line = slide.shapes.add_connector(1, Inches(0.55), Inches(1.02), Inches(12.78), Inches(1.02))
    line.line.color.rgb = GRID
    line.line.width = Pt(0.75)
    return slide


def numbered(prs):
    for index, slide in enumerate(prs.slides, start=1):
        if index == 1:
            continue
        frame = text_frame(slide, 12.3, 7.05, 0.8, 0.3)
        write(frame, str(index), size=11, color=GRAY, first=True, align=PP_ALIGN.RIGHT, space_after=0)


def bullets(slide, items, left=0.75, top=1.35, width=11.9, height=5.4, size=19):
    frame = text_frame(slide, left, top, width, height)
    first = True
    for level, text in items:
        if level == 0:
            write(frame, "–  " + text, size=size, color=BLACK, first=first,
                  space_after=10, line=1.12)
        else:
            write(frame, "      " + text, size=size - 2, color=GRAY, first=first,
                  space_after=6, line=1.1)
        first = False
    return frame


def caption(slide, text, top=6.45, size=13):
    frame = text_frame(slide, 0.6, top, 12.15, 0.55)
    write(frame, text, size=size, color=GRAY, first=True, align=PP_ALIGN.CENTER,
          space_after=0, line=1.05)


def picture(prs, title, image, text, box=(0.55, 1.20, 12.25, 5.15), folder=IMG):
    slide = new_slide(prs, title)
    path = image if os.path.isabs(image) else os.path.join(folder, image)
    with Image.open(path) as img:
        ratio = img.width / img.height

    left, top, width, height = box
    draw_w, draw_h = width, width / ratio
    if draw_h > height:
        draw_h, draw_w = height, height * ratio

    slide.shapes.add_picture(path, Inches(left + (width - draw_w) / 2),
                             Inches(top + (height - draw_h) / 2),
                             Inches(draw_w), Inches(draw_h))
    if text:
        caption(slide, text)
    return slide


def two_pictures(prs, title, left_image, left_text, right_image, right_text):
    slide = new_slide(prs, title)
    for image, text, x in ((left_image, left_text, 0.45), (right_image, right_text, 6.85)):
        path = os.path.join(IMG, image)
        with Image.open(path) as img:
            ratio = img.width / img.height
        box_w, box_h = 6.0, 4.85
        draw_w, draw_h = box_w, box_w / ratio
        if draw_h > box_h:
            draw_h, draw_w = box_h, box_h * ratio
        slide.shapes.add_picture(path, Inches(x + (box_w - draw_w) / 2),
                                 Inches(1.25 + (box_h - draw_h) / 2),
                                 Inches(draw_w), Inches(draw_h))
        frame = text_frame(slide, x, 6.2, box_w, 0.6)
        write(frame, text, size=13, color=GRAY, first=True, align=PP_ALIGN.CENTER,
              space_after=0, line=1.05)
    return slide


def _cell_borders(cell, color=GRID, width=6350):
    tc_pr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        for old in tc_pr.findall(qn(tag)):
            tc_pr.remove(old)
        line = tc_pr.makeelement(qn(tag), {"w": str(width), "cap": "flat", "cmpd": "sng", "algn": "ctr"})
        fill = line.makeelement(qn("a:solidFill"), {})
        clr = fill.makeelement(qn("a:srgbClr"), {"val": "%02X%02X%02X" % (color[0], color[1], color[2])})
        fill.append(clr)
        line.append(fill)
        tc_pr.append(line)


def table(slide, header, rows, widths, top=1.30, font_size=13, header_size=13, row_height=0.5):
    shape = slide.shapes.add_table(len(rows) + 1, len(header), Inches(0.6), Inches(top),
                                   Inches(sum(widths)), Inches(row_height * (len(rows) + 1)))
    table_obj = shape.table

    style = shape._element.graphic.graphicData.tbl.tblPr
    for existing in style.findall(qn("a:tableStyleId")):
        existing.text = TABLE_GRID_STYLE
    if not style.findall(qn("a:tableStyleId")):
        element = style.makeelement(qn("a:tableStyleId"), {})
        element.text = TABLE_GRID_STYLE
        style.append(element)

    for index, width in enumerate(widths):
        table_obj.columns[index].width = Inches(width)

    for row in range(len(rows) + 1):
        table_obj.rows[row].height = Inches(row_height)

    def fill_cell(cell, text, bold, size, fill):
        cell.text = text
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = cell.margin_right = Inches(0.08)
        cell.margin_top = cell.margin_bottom = Inches(0.02)
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill
        _cell_borders(cell)
        for paragraph in cell.text_frame.paragraphs:
            paragraph.line_spacing = 1.0
            paragraph.space_after = Pt(0)
            for run in paragraph.runs:
                run.font.size = Pt(size)
                run.font.bold = bold
                run.font.name = FONT
                run.font.color.rgb = BLACK
                rpr = run._r.get_or_add_rPr()
                for tag in ("a:latin", "a:cs"):
                    element = rpr.find(qn(tag))
                    if element is None:
                        element = rpr.makeelement(qn(tag), {})
                        rpr.append(element)
                    element.set("typeface", FONT)

    for column, text in enumerate(header):
        fill_cell(table_obj.cell(0, column), text, True, header_size, LIGHT)
    for row_index, row in enumerate(rows, start=1):
        for column, text in enumerate(row):
            fill_cell(table_obj.cell(row_index, column), text, column == 0, font_size, WHITE)
    return table_obj


# ------------------------------------------------------------------ заметки

NOTES = {
    2: "Два-три предложения: учёт ведётся в разрозненных таблицах, перерасход и дефицит "
       "видны с опозданием. Практическая значимость — единый журнал и автоматический расчёт.",
    3: "Цель одной фразой, затем объект и предмет, затем задачи списком — коротко.",
    4: "Аналоги: Excel, 1С:Предприятие, «Гранд-Смета». Ключевое отличие — контроль "
       "минимального запаса и расчёт отклонений по актам при локальной работе.",
    5: "Формулы с пояснениями: если спросят про расчёт, вернуться к этому слайду. "
       "Уметь назвать пример: план 27 377,20; факт 27 430,00; отклонение 0,19 %.",
    6: "Стек: .NET 8 и WPF, EF Core 8, SQL Server, MVVM, xUnit. Экспорт CSV, Excel и PDF "
       "реализован собственными модулями без сторонних библиотек.",
    7: "ВОПРОС, КОТОРЫЙ ЗАДАЮТ: входные и выходные данные. Входные — данные о пользователях "
       "и ролях; справочники объектов, поставщиков и материалов; сметы с позициями; "
       "приходные накладные с ценами; акты выполненных работ. Выходные — отчёт об "
       "отклонениях (CSV, Excel, PDF), минимальный запас и список дефицита, остатки склада, "
       "показатели панели управления, печатные формы сметы, акта и накладной.",
    8: "Пять акторов: администратор, инженер ПТО, снабженец, прораб, бухгалтер. "
       "Кратко назвать обязанности каждого.",
    9: "Общая диаграмма вариантов использования по всем ролям.",
    10: "Отдельные диаграммы для инженера ПТО и для склада (снабженец, прораб).",
    11: "Диаграмма деятельности — оформление списания материала; диаграмма состояний — "
        "жизненный цикл сметы (черновик, в работе, архив).",
    12: "Диаграмма последовательности — вход в систему; диаграмма кооперации — "
        "формирование отчёта об отклонениях.",
    13: "Схема ресурсов программы и схема работы программы (компоненты).",
    14: "ЕР-диаграмма в нотации Чена: сущности и связи предметной области.",
    15: "Логическая модель: 11 таблиц, ключи и связи, третья нормальная форма.",
    16: "Логическая модель с таблицами фактических данных по актам.",
    17: "Физическая модель: типы данных SQL Server, ограничения и индексы.",
    18: "Блок-схемы: расчёт минимального запаса и оформление сметы. Нумерация блоков "
        "по ГОСТ 19.701, начало и конец не нумеруются.",
    19: "Виды тестирования: модульное, функциональное, интеграционное, приёмочное. "
        "Все тесты пройдены успешно.",
    20: "Скриншоты: панель управления. Перечислить вслух, что разработано: диаграммы "
        "вариантов использования по ролям, схема БД, блок-схемы. Без пояснений.",
    21: "Поступления и акты: показать, что материалы списываются только актом.",
    22: "Анализ отклонений: план, факт, процент отклонения, критические позиции.",
    23: "Выводы по задачам, одно направление развития. Поблагодарить и быть готовым "
        "к вопросам.",
}


def add_notes(prs):
    for index, slide in enumerate(prs.slides, start=1):
        text = NOTES.get(index)
        if not text:
            continue
        slide.notes_slide.notes_text_frame.text = text


# ------------------------------------------------------------------ сборка

def build(path: str = "Презентация_СтройКонтроль.pptx") -> str:
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)

    # 1 — титульный лист
    slide = new_slide(prs)
    head = text_frame(slide, 0.7, 0.45, 11.9, 1.5)
    write(head, "Учреждение образования", size=16, color=BLACK, first=True,
          align=PP_ALIGN.CENTER, space_after=2)
    write(head, "«Полесский государственный университет»", size=18, bold=True,
          color=BLACK, align=PP_ALIGN.CENTER, space_after=6)
    write(head, "Факультет экономики и финансов", size=14, color=GRAY,
          align=PP_ALIGN.CENTER, space_after=0)
    write(head, "Кафедра информационных технологий и бизнес-администрирования", size=14,
          color=GRAY, align=PP_ALIGN.CENTER)

    title = text_frame(slide, 0.7, 2.35, 11.9, 2.2)
    write(title, "КУРСОВОЙ ПРОЕКТ", size=20, bold=True, color=BLACK, first=True,
          align=PP_ALIGN.CENTER, space_after=14)
    write(title, "«Разработка информационной системы контроля строительных работ "
                 "“СтройКонтроль”»", size=28, bold=True, color=BLACK,
          align=PP_ALIGN.CENTER, space_after=0, line=1.1)

    discipline = text_frame(slide, 0.7, 4.65, 11.9, 0.4)
    write(discipline, "по дисциплине «Средства и технологии анализа и разработки "
                      "информационных систем»", size=14, color=GRAY, first=True,
          align=PP_ALIGN.CENTER, space_after=0)

    authors = text_frame(slide, 1.7, 5.3, 10.0, 1.4)
    write(authors, "Исполнитель: студент группы ________  /И.О. Фамилия/", size=15,
          color=BLACK, first=True, space_after=8)
    write(authors, "Руководитель: ____________________, должность ______________  "
                   "/И.О. Фамилия/", size=15, color=BLACK, space_after=0)

    city = text_frame(slide, 0.7, 6.85, 11.9, 0.4)
    write(city, "Пинск, 2026", size=13, color=GRAY, first=True, align=PP_ALIGN.CENTER,
          space_after=0)

    # 2 — актуальность
    slide = new_slide(prs, "Актуальность и практическая значимость")
    bullets(slide, [
        (0, "Учёт строительных работ в небольших организациях ведётся в разрозненных "
            "таблицах: смета, накладные и акты выполненных работ не связаны между собой."),
        (0, "Перерасход средств обнаруживается после закрытия месяца, а нехватка материала — "
            "уже на объекте, когда работа остановлена."),
        (0, "Практическая значимость: единый журнал документов и автоматический расчёт "
            "отклонений — план, факт и остаток материалов видны на одном экране."),
    ], size=20)

    # 3 — цель, задачи, объект, предмет
    slide = new_slide(prs, "Цель, задачи, объект и предмет проекта")
    frame = text_frame(slide, 0.75, 1.30, 11.9, 5.4)
    write(frame, "Цель — разработать информационную систему контроля строительных работ, "
                 "связывающую смету, поступление материалов и акт выполненных работ.",
          size=17, color=BLACK, first=True, space_after=8, line=1.1)
    write(frame, "Объект — процессы учёта и контроля строительных работ на участке.",
          size=17, color=BLACK, space_after=6, line=1.1)
    write(frame, "Предмет — методы и средства автоматизации учёта смет, движения "
                 "материалов и расчёта отклонений факта от плана.",
          size=17, color=BLACK, space_after=10, line=1.1)
    write(frame, "Задачи проекта:", size=17, bold=True, color=BLACK, space_after=6)
    for task in [
        "проанализировать предметную область и программные средства-аналоги;",
        "спроектировать архитектуру и модель данных (UML, ER, 11 таблиц);",
        "реализовать учёт объектов, смет, материалов, поступлений и актов;",
        "реализовать расчёт отклонений и минимального запаса;",
        "провести тестирование и оформить пояснительную записку.",
    ]:
        write(frame, "–  " + task, size=16, color=BLACK, space_after=3, line=1.05)

    # 4 — аналоги
    slide = new_slide(prs, "Сравнительный анализ программ-аналогов")
    table(slide,
          ["Критерий", "Excel", "1С:Предприятие", "«Гранд-Смета»", "«СтройКонтроль»"],
          [["Учёт смет и актов", "вручную", "есть", "частично", "есть"],
           ["Расчёт отклонений факта", "нет", "настройка", "нет", "автоматически"],
           ["Контроль минимального запаса", "нет", "настройка", "нет", "автоматически"],
           ["Стоимость владения", "низкая", "высокая", "высокая", "бесплатно"],
           ["Работа без сети и облака", "да", "локально", "локально", "да"]],
          [3.6, 1.9, 2.4, 2.3, 2.1], top=1.35, font_size=14, header_size=14, row_height=0.62)

    # 5 — формулы
    slide = new_slide(prs, "Расчётные формулы и их пояснение")
    table(slide,
          ["Формула", "Пояснение"],
          [["S = Q × P", "Стоимость позиции: плановое количество × плановая цена"],
           ["S(смета) = Σ S(i)", "Плановый итог сметы — сумма стоимостей всех позиций"],
           ["ΔS = S(факт) − S(план);   δ = ΔS ÷ S(план) × 100 %",
            "Отклонение факта (по актам) от плана; δ ≥ 5 % — внимание, δ ≥ 10 % — критично"],
           ["M = max( Q(потр) − Q(ост) ; 0,1 × Q(потр) )",
            "Минимальный запас: непокрытая потребность, но не меньше резерва 10 % потребности"],
           ["P(нац) = P × (1 + Н/100);   П = S(раб) × Пр/100",
            "Цена с наценкой; прибыль начисляется только на позиции-работы"],
           ["B = min(100 ; S(факт) ÷ S(план) × 100 %)",
            "Исполнение бюджета объекта на панели управления"]],
          [5.9, 6.2], top=1.25, font_size=13, header_size=14, row_height=0.78)

    # 6 — средства разработки
    slide = new_slide(prs, "Программные средства разработки")
    bullets(slide, [
        (0, "Microsoft Visual Studio 2022 — среда разработки."),
        (0, "C# 12, .NET 8 — язык и платформа."),
        (0, "WPF и шаблон MVVM (CommunityToolkit.Mvvm) — пользовательский интерфейс."),
        (0, "Entity Framework Core 8 — доступ к данным, миграции."),
        (0, "Microsoft SQL Server Express / LocalDB — база данных."),
        (0, "StarUML и Rational Rose — UML-диаграммы проекта."),
        (0, "xUnit — модульные тесты расчётной логики."),
        (0, "Собственные модули экспорта — CSV, Excel, PDF."),
    ], size=18)

    # 7 — контекстная диаграмма
    picture(prs, "Контекстная диаграмма работы приложения", "context.png",
            "Входные данные: справочники, сметы, накладные, акты.   "
            "Выходные данные: отчёты, отклонения, минимальный запас, печатные формы.",
            box=(1.1, 1.15, 11.1, 5.1))

    # 8 — бизнес-актёры
    picture(prs, "Бизнес-актёры и их функциональные обязанности", "actors.png",
            "Администратор, инженер ПТО, снабженец, прораб, бухгалтер",
            box=(1.6, 1.15, 10.1, 5.1))

    # 9 — варианты использования: все роли
    picture(prs, "Диаграмма вариантов использования: все роли", "use-case-all.png",
            "Прецеденты по разделам: объекты, сметы, материалы, поступления, "
            "акты, отчёты, пользователи",
            box=(2.4, 1.10, 8.5, 5.15))

    # 10 — варианты использования: по ролям
    two_pictures(prs, "Диаграмма вариантов использования: роли отдельно",
                 "use-case-pto.png", "Инженер ПТО: сметы, акты, отчёты",
                 "use-case-store.png", "Снабженец и прораб: материалы, поступления, списания")

    # 11 — деятельность и состояния
    two_pictures(prs, "Диаграммы деятельности и состояний",
                 "activity-usage.png", "Деятельность: оформление списания материала",
                 "state-estimate.png", "Состояния: жизненный цикл сметы")

    # 12 — последовательность и кооперация
    two_pictures(prs, "Диаграммы последовательности и кооперации",
                 "sequence-login.png", "Последовательность: вход пользователя в систему",
                 "cooperation-deviation.png", "Кооперация: формирование отчёта об отклонениях")

    # 13 — ресурсы и компоненты
    two_pictures(prs, "Схема ресурсов и схема работы программы",
                 "resources.png", "Схема ресурсов программы",
                 "components.png", "Схема работы программы (компоненты)")

    # 14 — ЕР-диаграмма
    picture(prs, "ЕР-диаграмма предметной области (нотация Чена)", "er-chen.png",
            "Сущности: объект, смета, материал, поставщик, документы, пользователь и связи между ними",
            box=(1.7, 1.10, 9.9, 5.2))

    # 15 — логическая модель
    picture(prs, "Логическая модель базы данных", "db-logical.png",
            "11 таблиц, первичные и внешние ключи, связи один-ко-многим, третья нормальная форма",
            box=(1.1, 1.15, 11.1, 5.1))

    # 16 — логическая модель, фактические таблицы
    picture(prs, "Логическая модель: таблицы фактических данных", "db-logical-fact.png",
            "Акты выполненных работ, списания материалов и позиции акта",
            box=(2.2, 1.10, 8.9, 5.2))

    # 17 — физическая модель
    picture(prs, "Физическая модель базы данных", "db-physical.png",
            "Типы данных SQL Server, ограничения NOT NULL, первичные и внешние ключи, индексы",
            box=(1.1, 1.15, 11.1, 5.1))

    # 18 — блок-схемы
    two_pictures(prs, "Блок-схемы алгоритмов",
                 "algo-minstock.png", "Алгоритм расчёта минимального запаса",
                 "algo-estimate.png", "Алгоритм работы со сметой")

    # 19 — тестирование
    slide = new_slide(prs, "Тестирование программного средства")
    frame = text_frame(slide, 0.75, 1.30, 11.9, 5.3)
    write(frame, "Проведённые виды тестирования:", size=18, bold=True, color=BLACK,
          first=True, space_after=10)
    for line_text in [
        "модульное — расчёт минимального запаса, отклонений и оценка критичности;",
        "функциональное — сценарии по ролям: вход, сметы, поступления, акты, отчёты;",
        "интеграционное — работа с базой данных через Entity Framework Core;",
        "приёмочное — ручная проверка печатных форм и экспорта CSV, Excel, PDF;",
        "проверка локализации — русский, английский и белорусский интерфейс.",
    ]:
        write(frame, "–  " + line_text, size=17, color=BLACK, space_after=6, line=1.1)

    write(frame, "Все тесты пройдены успешно.", size=19, bold=True, color=BLACK,
          space_before=14, space_after=0)

    # 20 — скриншоты, первая пара
    slide = new_slide(prs, "Скриншоты приложения: панель управления")
    shot = os.path.join(SHOTS, "dashboard-header.png")
    slide.shapes.add_picture(shot, Inches(0.85), Inches(1.40), width=Inches(11.6))
    caption(slide, "Шапка: приветствие с ролью пользователя, выбранный период, переключение языка",
            top=3.15)

    shot = os.path.join(SHOTS, "kpi-row.png")
    slide.shapes.add_picture(shot, Inches(2.65), Inches(3.90), width=Inches(8.0))
    caption(slide, "Показатели: план по сметам, фактические затраты, отклонение, "
                   "критические позиции", top=6.05)

    # 21 — скриншоты: поступления и акты
    two_pictures(prs, "Скриншоты приложения: поступления и акты",
                 "../shots/deliveries.png", "Поступления материалов: накладные и состав документа",
                 "../shots/work-completions.png",
                 "Акты выполненных работ: списание материалов по акту")

    # 22 — скриншоты: анализ отклонений
    two_pictures(prs, "Скриншоты приложения: анализ отклонений",
                 "../shots/deviations-dark.png", "План, факт, отклонение и оценка позиций",
                 "../shots/deviations-light.png", "Тот же расчёт в светлой теме")

    # 22 — заключение
    slide = new_slide(prs, "Заключение")
    bullets(slide, [
        (0, "Разработана информационная система контроля строительных работ «СтройКонтроль» "
            "на платформе .NET 8 с базой данных SQL Server."),
        (0, "Реализованы учёт объектов и смет, поступления, списание материалов актами, "
            "справочники материалов и поставщиков, отчёты и печатные формы."),
        (0, "Расчёты вынесены в статические классы: стоимость сметы, наценка, прибыль, "
            "отклонение и его оценка, минимальный запас, исполнение бюджета."),
        (0, "Разграничены права пяти ролей, выполнена локализация на три языка."),
        (0, "Цель проекта достигнута, задачи выполнены. Развитие — учёт договоров подряда "
            "и календарное планирование работ."),
    ], size=18)

    add_notes(prs)
    numbered(prs)
    prs.save(path)
    return path


if __name__ == "__main__":
    print("saved:", build())
