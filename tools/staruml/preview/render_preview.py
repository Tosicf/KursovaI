'''Рендер макетов диаграмм по layout.json (см. dump_layout.js).
   Запуск: python3 tools/staruml/preview/render_preview.py'''
import json, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / 'tools'))
from pzcanvas import Canvas

data = json.loads(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(tempfile.gettempdir()) / 'layout.json').read_text(encoding='utf-8'))
names = {1: '01-vse-roli', 2: '02-snab-i-prorab', 3: '03-sostoyaniya',
         4: '04-akt', 5: '05-otkloneniya', 6: '06-klassy'}
outdir = pathlib.Path(__file__).resolve().parent
for idx, d in enumerate(data, 1):
    nodes = d['nodes']; edges = d['edges']
    x0 = min(n['box'][0] for n in nodes); y0 = min(n['box'][1] for n in nodes)
    W = int(max(n['box'][2] for n in nodes) - x0 + 200); H = int(max(n['box'][3] for n in nodes) - y0 + 120)
    c = Canvas(W, H)
    pt = lambda b: ((b[0] + b[2]) / 2 - x0 + 110, (b[1] + b[3]) / 2 - y0 + 60)
    for e in edges:
        c.arrow(pt(e['from']), pt(e['to']))
    for n in nodes:
        b = n['box']; w, h = b[2] - b[0], b[3] - b[1]
        x1, y1 = b[0] - x0 + 110, b[1] - y0 + 60
        cx, cy = pt(b); kind = n['id']
        if kind == 'UMLActorView':
            c.actor(cx, cy + 6, n['name'], size=12, label_side='left')
        elif kind == 'UMLUseCaseView':
            c.ellipse(cx, cy, w / 2, h / 2, n['name'], size=11)
        elif kind == 'UMLInitialNodeView':
            c.circle(cx, cy, 11)
        elif kind == 'UMLFinalNodeView':
            c.circle(cx, cy, 12); c.circle(cx, cy, 7)
        elif kind == 'UMLClassView':
            c.rect(x1, y1, w, h)
            c.text(cx, y1 + 17, n['name'], size=12, bold=True)
            c.line((x1, y1 + 32), (x1 + w, y1 + 32), width=1.0)
            for k, attr in enumerate(n.get('attrs', [])):
                c.text(x1 + 10, y1 + 44 + k * 18, attr, size=10, anchor='lm')
        else:
            c.shape('round', cx, cy, w, h, n['name'], size=11)
    for e in edges:
        if e['label']:
            p, q = pt(e['from']), pt(e['to'])
            mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            if abs(p[0] - q[0]) < 5 and abs(p[1] - q[1]) < 5:
                mx, my = p[0] + 120, p[1] - 40
            c.label(mx, my - 10, e['label'], size=10)
    c.save(str(outdir / (names[idx] + '.png')), dpi=140)
    print(names[idx], f"{W}x{H}")
