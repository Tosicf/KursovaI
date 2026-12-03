# -*- coding: utf-8 -*-
"""Перерисовка схем по замечаниям преподавателя (раунд 4).

  * 03-activity-delivery.png — один конечный узел;
  * 2-19-akt.png             — «Начало»/«Конец» обозначены по-разному, один конец;
  * 13-algo-delete.png       — один конечный узел;
  * 14-algo-auth.png         — один конечный узел;
  * 16-algo-estimate.png     — один конечный узел.

Диаграмма актёров (02) — tools/render_pz_actors.py,
диаграммы вариантов использования (05, 06) — tools/render_pz_diagrams.py.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pzcanvas import Canvas  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'pz', 'img')
FS = 14
SM = 12


def ylab(c, x, y, s):
    """Подпись ветви на вертикальной линии — справа от линии."""
    c.text(x + 15, y, s, size=SM, anchor='lm')


def hlab(c, x, y, s):
    """Подпись ветви на горизонтальной линии — над линией."""
    c.text(x, y - 13, s, size=SM)


def done(c, name):
    # все схемы этого модуля — блок-схемы: нумеруем блоки, терминаторы пропускаем
    c.number_blocks()
    c.save(os.path.join(OUT, name))
    print(name, '-', len(c.check()), 'замечаний')
    for i in c.issues[:8]:
        print('   !', i)
    return c


# ------------------------------------------------------------------ 2.3
def activity_delivery():
    """Оформление поступления: ветвь отказа сходится к единственному «Концу»."""
    c = Canvas(720, 600)
    c._owner_ctx('activity-delivery')
    X = 230
    c.shape('term', X, 56, 150, 40, 'Начало', size=FS)
    c.arrow((X, 76), (X, 92))
    c.shape('rect', X, 116, 300, 48, 'Открыть «Поступления»', size=FS)
    c.arrow((X, 140), (X, 158))
    c.shape('diamond', X, 200, 240, 84, 'Право есть?', size=SM + 0.5)
    ylab(c, X, 254, 'да')
    c.arrow((X, 242), (X, 266))
    c.arrow((X + 120, 200), (468, 200))
    hlab(c, 408, 200, 'нет')
    c.shape('rect', 560, 200, 180, 48, 'Отказ в доступе', size=SM)
    c.shape('rect', X, 290, 300, 48, 'Внести накладную и строки', size=13)
    c.arrow((X, 314), (X, 334))
    c.shape('rect', X, 358, 300, 48, 'Сохранить в транзакции', size=13)
    c.arrow((X, 382), (X, 402))
    c.shape('rect', X, 426, 300, 48, 'Записать в журнал', size=FS)
    c.arrow((X, 450), (X, 500))
    c.shape('term', X, 520, 150, 40, 'Конец', size=FS)
    c.path([(650, 200), (680, 200), (680, 520), (307, 520)])
    return done(c, '03-activity-delivery.png')


# ------------------------------------------------------------------ 2.10
def activity_akt():
    """Акт работ: разные фигуры начала и конца, ветвь «нехватка» — возврат."""
    c = Canvas(700, 900)
    c._owner_ctx('activity-akt')
    X = 240
    c.shape('term', X, 52, 150, 40, 'Начало', size=FS)
    c.arrow((X, 72), (X, 92))
    c.shape('round', X, 116, 330, 48, 'Открыть акт работ', size=FS)
    c.arrow((X, 140), (X, 160))
    c.shape('round', X, 184, 330, 48, 'Выбрать смету «В работе»', size=13)
    c.arrow((X, 208), (X, 228))
    c.shape('round', X, 252, 330, 48, 'Внести объёмы работ', size=FS)
    c.arrow((X, 276), (X, 296))
    c.shape('round', X, 320, 330, 48, 'Добавить материалы по смете', size=13)
    c.arrow((X, 344), (X, 372))
    c.shape('diamond', X, 414, 280, 84, 'Остаток достаточен?', size=SM - 0.5)
    ylab(c, X, 474, 'да')
    c.arrow((X, 456), (X, 490))
    c.arrow((X + 140, 414), (468, 414))
    hlab(c, 404, 414, 'нет')
    c.shape('round', 560, 414, 180, 64, 'Предупредить\nо нехватке', size=SM)
    c.path([(560, 382), (560, 320), (408, 320)])
    c.shape('round', X, 514, 330, 48, 'Рассчитать итоги акта', size=13)
    c.arrow((X, 538), (X, 558))
    c.shape('round', X, 582, 330, 48, 'Сохранить акт и списания', size=13)
    c.arrow((X, 606), (X, 626))
    c.shape('round', X, 650, 330, 48, 'Уменьшить остаток склада', size=13)
    c.arrow((X, 674), (X, 694))
    c.shape('round', X, 718, 330, 48, 'Сформировать печатную форму', size=12.5)
    c.arrow((X, 742), (X, 762))
    c.shape('round', X, 786, 330, 48, 'Показать результат', size=FS)
    c.arrow((X, 810), (X, 830))
    c.shape('term', X, 850, 150, 40, 'Конец', size=FS)
    return done(c, '2-19-akt.png')


# ------------------------------------------------------------------ 3.3
def algo_delete():
    """Удаление записи: две ветви отказа, один «Конец»."""
    c = Canvas(720, 700)
    c._owner_ctx('algo-delete')
    X = 230
    c.shape('term', X, 52, 150, 40, 'Начало', size=FS)
    c.arrow((X, 72), (X, 92))
    c.shape('rect', X, 116, 300, 48, 'Выбрать запись', size=FS)
    c.arrow((X, 140), (X, 158))
    c.shape('diamond', X, 200, 240, 84, 'Право есть?', size=SM + 0.5)
    ylab(c, X, 254, 'да')
    c.arrow((X, 242), (X, 266))
    c.arrow((X + 120, 200), (468, 200))
    hlab(c, 408, 200, 'нет')
    c.shape('rect', 560, 200, 180, 48, 'Отказ в доступе', size=SM)
    c.shape('rect', X, 290, 300, 48, 'Проверить связи', size=FS)
    c.arrow((X, 314), (X, 334))
    c.shape('diamond', X, 376, 260, 84, 'Связи есть?', size=SM + 0.5)
    ylab(c, X, 436, 'нет')
    c.arrow((X, 418), (X, 452))
    c.arrow((X + 130, 376), (468, 376))
    hlab(c, 410, 376, 'да')
    c.shape('rect', 560, 376, 180, 48, 'Сообщение', size=SM)
    c.shape('rect', X, 476, 300, 48, 'Удалить запись', size=FS)
    c.arrow((X, 500), (X, 524))
    c.shape('rect', X, 548, 300, 48, 'Записать в журнал', size=FS)
    c.arrow((X, 572), (X, 626))
    c.shape('term', X, 646, 150, 40, 'Конец', size=FS)
    c.path([(650, 200), (680, 200), (680, 646), (307, 646)])
    c.path([(650, 376), (680, 376)], arrow=False)
    return done(c, '13-algo-delete.png')


# ------------------------------------------------------------------ 3.4
def algo_auth():
    """Авторизация: отказы сходятся к одному «Концу», без висячих блоков."""
    c = Canvas(720, 690)
    c._owner_ctx('algo-auth')
    X = 230
    c.shape('term', X, 52, 150, 40, 'Начало', size=FS)
    c.arrow((X, 72), (X, 92))
    c.shape('parallelogram', X, 116, 300, 48, 'Логин и пароль', size=13)
    c.arrow((X, 140), (X, 158))
    c.shape('diamond', X, 200, 280, 84, 'Учётная запись активна?', size=11.5)
    ylab(c, X, 254, 'да')
    c.arrow((X, 242), (X, 268))
    c.arrow((X + 140, 200), (468, 200))
    hlab(c, 408, 200, 'нет')
    c.shape('rect', 560, 200, 180, 48, 'Ошибка входа', size=SM)
    c.shape('rect', X, 292, 320, 48, 'Хеш PBKDF2', size=FS)
    c.arrow((X, 316), (X, 336))
    c.shape('diamond', X, 378, 240, 84, 'Хеш совпал?', size=SM + 0.5)
    ylab(c, X, 438, 'да')
    c.arrow((X, 420), (X, 454))
    c.arrow((X + 120, 378), (468, 378))
    hlab(c, 410, 378, 'нет')
    c.shape('rect', 560, 378, 180, 48, 'Отказ во входе', size=SM)
    c.shape('rect', X, 478, 320, 48, 'Создать сессию', size=FS)
    c.arrow((X, 502), (X, 522))
    c.shape('rect', X, 546, 320, 48, 'Открыть главное окно', size=13)
    c.arrow((X, 570), (X, 606))
    c.shape('term', X, 626, 150, 40, 'Конец', size=FS)
    c.path([(650, 200), (680, 200), (680, 626), (307, 626)])
    c.path([(650, 378), (680, 378)], arrow=False)
    return done(c, '14-algo-auth.png')


# ------------------------------------------------------------------ 3.6
def algo_estimate():
    """Фиксация и архивация сметы: ветви «нет» и «архив» — к одному «Концу»."""
    c = Canvas(720, 690)
    c._owner_ctx('algo-estimate')
    X = 230
    c.shape('term', X, 52, 150, 40, 'Начало', size=FS)
    c.arrow((X, 72), (X, 92))
    c.shape('rect', X, 116, 320, 48, 'Команда «Подтвердить»', size=13)
    c.arrow((X, 140), (X, 158))
    c.shape('diamond', X, 200, 300, 84, 'Есть позиции и статус «Черновик»?', size=10.5)
    ylab(c, X, 254, 'да')
    c.arrow((X, 242), (X, 268))
    c.arrow((X + 150, 200), (468, 200))
    hlab(c, 408, 200, 'нет')
    c.shape('rect', 560, 200, 180, 48, 'Сообщение', size=SM)
    c.shape('rect', X, 292, 320, 48, 'Статус «Утверждена»', size=13)
    c.arrow((X, 316), (X, 336))
    c.shape('rect', X, 360, 320, 48, 'Блокировка правки позиций', size=12)
    c.arrow((X, 384), (X, 404))
    c.shape('rect', X, 428, 320, 48, 'Запись в журнал', size=FS)
    c.arrow((X, 452), (X, 472))
    c.shape('diamond', X, 514, 260, 84, 'Архивировать?', size=SM + 0.5)
    ylab(c, X, 574, 'нет')
    c.arrow((X, 556), (X, 590))
    c.arrow((X + 130, 514), (468, 514))
    hlab(c, 410, 514, 'да')
    c.shape('rect', 560, 514, 180, 56, 'Статус «Архив»', size=SM)
    c.shape('term', X, 626, 150, 40, 'Конец', size=FS)
    c.path([(650, 200), (680, 200), (680, 626), (307, 626)])
    c.path([(650, 514), (680, 514)], arrow=False)
    return done(c, '16-algo-estimate.png')


def main():
    for fn in (activity_delivery, activity_akt, algo_delete, algo_auth, algo_estimate):
        fn()


if __name__ == '__main__':
    main()
