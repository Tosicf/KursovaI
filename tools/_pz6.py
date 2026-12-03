# -*- coding: utf-8 -*-
"""Раунд 6: нумерация блоков на всех блок-схемах пояснительной записки.

Замечание: «в блок-схемах должна быть нумерация блоков, но “начало” и “конец”
не нумеруются».

Скрипт:
  1) подменяет в «Курсач-3-2.docx» изображения блок-схем на перерисованные
     (нумерация добавлена в tools/pzcanvas.Canvas.number_blocks);
  2) дописывает в текст пояснения о нумерации блоков (ГОСТ 19.701-90).

Запуск:  python3 tools/_pz6.py
"""
import hashlib
import os
import subprocess
import sys

import docx
from docx.oxml.ns import qn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCX = os.path.join(ROOT, 'Курсач-3-2.docx')
IMG = os.path.join(ROOT, 'docs', 'pz', 'img')

# рисунок -> файл блок-схемы с нумерацией
FIGURES = {
    '03-activity-delivery.png': '2.3',      # деятельность «Оформление поступления»
    '04-activity-deviation.png': '2.4',     # деятельность «Анализ отклонений»
    '2-18-sostoyaniya.png': '2.9',          # состояния сметы
    '2-19-akt.png': '2.10',                 # деятельность «Оформление акта»
    '12-algo-calc.png': '3.2',              # расчёт отклонений
    '13-algo-delete.png': '3.3',            # удаление записи
    '14-algo-auth.png': '3.4',              # авторизация
    '15-algo-add-user.png': '3.5',          # добавление пользователя
    '16-algo-estimate.png': '3.6',          # фиксация и архивация сметы
}


def md5(data):
    return hashlib.md5(data).hexdigest()


def replace_figures(d):
    """Подменяет части изображений по md5 старой (закоммиченной) картинки."""
    replaced = []
    for name, fig in FIGURES.items():
        old = subprocess.run(['git', 'show', f'HEAD:docs/pz/img/{name}'],
                             cwd=ROOT, capture_output=True, check=True).stdout
        new = open(os.path.join(IMG, name), 'rb').read()
        if md5(old) == md5(new):
            continue
        part = next((p for p in d.part.package.iter_parts()
                     if str(p.partname).startswith('/word/media/') and md5(p.blob) == md5(old)), None)
        if part is None:
            print(f'!! {name}: часть с прежним изображением не найдена')
            continue
        part._blob = new
        replaced.append((fig, name, str(part.partname)))
    return replaced


def append_sentence(d, needle, sentence):
    """Дописывает предложение в конец абзаца, содержащего needle."""
    for p in d.paragraphs:
        if needle in p.text:
            if sentence.strip() in p.text:
                return False
            runs = p.runs
            if not runs:
                return False
            runs[-1].text = runs[-1].text.rstrip() + ' ' + sentence
            return True
    return False


S1 = ('Блоки на всех блок-схемах пронумерованы в порядке расположения сверху вниз '
      'и слева направо по ГОСТ 19.701–90; блоки «Начало» и «Конец» не нумеруются.')
S2 = ('Блоки схем пронумерованы в порядке выполнения сверху вниз и слева направо, '
      'кроме блоков «Начало» и «Конец».')


def main():
    d = docx.Document(DOCX)
    for fig, name, part in replace_figures(d):
        print(f'рис. {fig}: {name} -> {part}')
    print('текст 2.1.9:', append_sentence(d, 'Поведение системы описано', S1))
    print('текст 3.3  :', append_sentence(d, 'В разделе описаны пять алгоритмов', S2))
    d.save(DOCX)
    print('сохранено')


if __name__ == '__main__':
    main()
