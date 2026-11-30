#!/usr/bin/env python3
"""Собирает main.js расширения из console-snippet.js.

Ядро (данные + функции построения) хранится в одном месте — в console-snippet.js
для Script Console. Расширению нужен тот же код, но без авто-запуска и с
exports.init: скрипт вырезает ядро, снимает лишний отступ и добавляет обвязку.

    python3 tools/staruml/build_extension.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
CORE = ROOT / 'console-snippet.js'
OUT = ROOT / 'stroycontrol' / 'main.js'

HEADER = "'use strict'\n\n"

TAIL = """
function init () {
  app.commands.register('stroycontrol:build', function () {
    var r = buildStroyControl()
    var i
    for (i = 0; i < r.messages.length; i++) console.log(r.messages[i])
    var text = 'диаграмм ' + r.diagrams + ', элементов ' + r.created + ', видов ' + r.views +
               ', связей ' + r.linked + ', ошибок ' + r.errors
    console.log('StroyControl: ' + text)
    try { app.toast.info('StroyControl: ' + text) } catch (e) { window.alert('StroyControl: ' + text) }
  }, 'StroyControl: построить диаграммы')
}

exports.init = init
exports.buildStroyControl = buildStroyControl
"""


def core_text (src):
    start_mark = '(function () {\n'
    end_mark = '\n  var r = buildStroyControl()'
    i = src.index(start_mark) + len(start_mark)
    j = src.index(end_mark)
    body = src[i:j]
    lines = []
    for line in body.split('\n'):
        if line.startswith('  '):
            lines.append(line[2:])
        else:
            lines.append(line)
    return '\n'.join(lines).rstrip() + '\n'


def main ():
    src = CORE.read_text(encoding='utf-8')
    text = HEADER + core_text(src) + TAIL
    OUT.write_text(text, encoding='utf-8')
    print(f'{OUT.relative_to(ROOT.parent.parent)}: {len(text.splitlines())} строк')


if __name__ == '__main__':
    main()
