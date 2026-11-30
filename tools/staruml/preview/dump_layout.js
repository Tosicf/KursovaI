/* Макет StarUML API: строит диаграммы и выгружает координаты для рендера макетов.
   Запуск: node tools/staruml/preview/dump_layout.js */
const fs = require('fs')
class Base { constructor (t) { this._type = t; this.ownedElements = [] } }
class UMLModel extends Base {}; class UMLStateMachine extends Base {}
const project = new Base('Project'); const diags = []
const app = {
  repository: { select: () => [project] },
  engine: { deleteElements: els => els.forEach(e => { const i = project.ownedElements.indexOf(e); if (i >= 0) project.ownedElements.splice(i, 1) }) },
  toast: { info: () => {} },
  factory: {
    createModel ({ id, parent, field, modelInitializer }) {
      const Cls = id === 'UMLModel' ? UMLModel : id === 'UMLStateMachine' ? UMLStateMachine : Base
      const el = new Cls(id); el.name = ''; el._parent = parent
      if (modelInitializer) modelInitializer(el)
      if (field) { parent[field] = parent[field] || []; parent[field].push(el) }
      else parent.ownedElements.push(el)
      return el
    },
    createDiagram ({ id, parent, diagramInitializer }) {
      const d = new Base(id); d._parent = parent; d.name = ''; d.views = []
      if (diagramInitializer) diagramInitializer(d)
      parent.ownedElements.push(d); diags.push(d); return d
    },
    createView ({ id, parent, model, diagram, x1, y1, x2, y2 }) {
      const v = { id, model, box: [x1, y1, x2, y2], kind: 'node' }
      diagram.views.push(v); return v
    },
    createModelAndView (o) {
      if (o.tailView || o.headView) {
        const e = { kind: 'edge', tail: o.tailView, head: o.headView, model: { name: '' } }
        o.diagram.views.push(e); return e
      }
      const el = this.createModel({ id: o.id, parent: o.parent, modelInitializer: o.modelInitializer })
      const v = { id: o.id, model: el, box: [o.x1, o.y1, o.x2, o.y2], kind: 'node' }
      o.diagram.views.push(v); return v
    }
  }
}
global.app = app; global.type = { UMLModel, UMLStateMachine }
eval(fs.readFileSync(require('path').join(__dirname, '..', 'console-snippet.js'), 'utf8'))

const out = diags.map(d => ({
  name: d.name,
  type: d._type,
  nodes: d.views.filter(v => v.kind === 'node').map(v => ({
    id: v.id, name: v.model ? v.model.name : '',
    attrs: (v.model && v.model.attributes ? v.model.attributes.map(a => a.name + (a.type ? ': ' + a.type : '')) : []),
    box: v.box
  })),
  edges: d.views.filter(v => v.kind === 'edge').map(v => ({
    from: v.tail.box, to: v.head.box, label: (v.model && v.model.name) || ''
  }))
}))
fs.writeFileSync(require('path').join(require('os').tmpdir(), 'layout.json'), JSON.stringify(out, null, 1))
console.log('диаграмм:', out.length)
