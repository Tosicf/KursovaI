/*
  StroyControl: пять UML-диаграмм в StarUML с автоматической расстановкой.
    1. File -> New (шаблон UMLMinimal) или File -> Open.
    2. View -> Script Console (Ctrl+Alt+J).
    3. Вставить весь текст файла в строку ввода, нажать Enter.
  Повторный запуск безопасен: прежняя модель StroyControl удаляется и строится заново.
*/
(function () {

var MODEL_NAME = 'StroyControl'

/* ручная расстановка состояний: ромб, в котором видны все девять переходов */
var SC_STATE_POS = {
  'Черновик': { x: 200, y: 60 },
  'На проверке': { x: 540, y: 120 },
  'Утверждена': { x: 380, y: 260 },
  'В работе': { x: 700, y: 380 },
  'Архив': { x: 380, y: 520 }
}

var SC_DATA = {
  "actors": [
    "Администратор",
    "Инженер ПТО",
    "Снабженец",
    "Прораб",
    "Бухгалтер"
  ],
  "useCases": [
    "Войти в систему",
    "Вести поставщиков",
    "Вести справочник материалов",
    "Вести сметы и позиции",
    "Утвердить смету и ввести в работу",
    "Архивировать смету",
    "Оформить поступление материалов",
    "Закупить дефицит",
    "Зарегистрировать акт выполненных работ",
    "Смотреть журнал списаний",
    "Напечатать акт",
    "Смотреть остатки и дефицит",
    "Анализировать отклонения",
    "Формировать отчёты и экспорт",
    "Управлять пользователями и ролями",
    "Проверить полноту позиций",
    "Выбрать смету «В работе»",
    "Списать материалы по акту",
    "Проверить остаток и дефицит"
  ],
  "assoc": [
    [
      "Администратор",
      "Войти в систему"
    ],
    [
      "Администратор",
      "Вести справочник материалов"
    ],
    [
      "Администратор",
      "Вести сметы и позиции"
    ],
    [
      "Администратор",
      "Архивировать смету"
    ],
    [
      "Администратор",
      "Управлять пользователями и ролями"
    ],
    [
      "Инженер ПТО",
      "Войти в систему"
    ],
    [
      "Инженер ПТО",
      "Вести сметы и позиции"
    ],
    [
      "Инженер ПТО",
      "Утвердить смету и ввести в работу"
    ],
    [
      "Инженер ПТО",
      "Зарегистрировать акт выполненных работ"
    ],
    [
      "Инженер ПТО",
      "Анализировать отклонения"
    ],
    [
      "Инженер ПТО",
      "Формировать отчёты и экспорт"
    ],
    [
      "Инженер ПТО",
      "Архивировать смету"
    ],
    [
      "Снабженец",
      "Войти в систему"
    ],
    [
      "Снабженец",
      "Оформить поступление материалов"
    ],
    [
      "Снабженец",
      "Смотреть остатки и дефицит"
    ],
    [
      "Прораб",
      "Войти в систему"
    ],
    [
      "Прораб",
      "Зарегистрировать акт выполненных работ"
    ],
    [
      "Прораб",
      "Смотреть журнал списаний"
    ],
    [
      "Бухгалтер",
      "Войти в систему"
    ],
    [
      "Бухгалтер",
      "Анализировать отклонения"
    ],
    [
      "Бухгалтер",
      "Формировать отчёты и экспорт"
    ],
    [
      "Снабженец",
      "Вести поставщиков"
    ],
    [
      "Снабженец",
      "Закупить дефицит"
    ],
    [
      "Прораб",
      "Напечатать акт"
    ]
  ],
  "includes": [
    [
      "Утвердить смету и ввести в работу",
      "Проверить полноту позиций"
    ],
    [
      "Зарегистрировать акт выполненных работ",
      "Выбрать смету «В работе»"
    ],
    [
      "Зарегистрировать акт выполненных работ",
      "Списать материалы по акту"
    ],
    [
      "Оформить поступление материалов",
      "Проверить остаток и дефицит"
    ]
  ],
  "storeActors": [
    "Снабженец",
    "Прораб"
  ],
  "storeUseCases": [
    "Вести поставщиков",
    "Оформить поступление материалов",
    "Закупить дефицит",
    "Зарегистрировать акт выполненных работ",
    "Смотреть журнал списаний",
    "Напечатать акт",
    "Смотреть остатки и дефицит",
    "Проверить остаток и дефицит",
    "Выбрать смету «В работе»",
    "Списать материалы по акту"
  ],
  "storeAssoc": [
    [
      "Снабженец",
      "Вести поставщиков"
    ],
    [
      "Снабженец",
      "Оформить поступление материалов"
    ],
    [
      "Снабженец",
      "Закупить дефицит"
    ],
    [
      "Прораб",
      "Зарегистрировать акт выполненных работ"
    ],
    [
      "Прораб",
      "Смотреть журнал списаний"
    ],
    [
      "Прораб",
      "Напечатать акт"
    ],
    [
      "Прораб",
      "Смотреть остатки и дефицит"
    ]
  ],
  "storeIncludes": [
    [
      "Оформить поступление материалов",
      "Проверить остаток и дефицит"
    ],
    [
      "Зарегистрировать акт выполненных работ",
      "Выбрать смету «В работе»"
    ],
    [
      "Зарегистрировать акт выполненных работ",
      "Списать материалы по акту"
    ]
  ],
  "states": [
    "Черновик",
    "На проверке",
    "Утверждена",
    "В работе",
    "Архив"
  ],
  "transitions": [
    [
      "Черновик",
      "На проверке",
      "передать на проверку"
    ],
    [
      "На проверке",
      "Черновик",
      "вернуть на доработку"
    ],
    [
      "Черновик",
      "Утверждена",
      "подтвердить [есть позиции]"
    ],
    [
      "На проверке",
      "Утверждена",
      "подтвердить [есть позиции]"
    ],
    [
      "Утверждена",
      "В работе",
      "в работу"
    ],
    [
      "В работе",
      "В работе",
      "акт работ: факт по позициям"
    ],
    [
      "Утверждена",
      "Архив",
      "в архив"
    ],
    [
      "В работе",
      "Архив",
      "в архив"
    ],
    [
      "Архив",
      "Архив",
      "просмотр и отчёты"
    ]
  ],
  "actActions": [
    "Открыть акт работ",
    "Выбрать смету «В работе»",
    "Внести объёмы работ",
    "Добавить материалы по смете",
    "Проверить остаток и цены",
    "Предупредить о нехватке",
    "Рассчитать итоги акта",
    "Сохранить акт и списания",
    "Уменьшить остаток склада",
    "Записать движение в журнал",
    "Сформировать печатную форму",
    "Подписать и передать акт"
  ],
  "actFlows": [
    [
      "Открыть акт работ",
      "Выбрать смету «В работе»"
    ],
    [
      "Выбрать смету «В работе»",
      "Внести объёмы работ"
    ],
    [
      "Внести объёмы работ",
      "Добавить материалы по смете"
    ],
    [
      "Добавить материалы по смете",
      "Проверить остаток и цены"
    ],
    [
      "Проверить остаток и цены",
      "Предупредить о нехватке"
    ],
    [
      "Проверить остаток и цены",
      "Рассчитать итоги акта"
    ],
    [
      "Предупредить о нехватке",
      "Добавить материалы по смете"
    ],
    [
      "Рассчитать итоги акта",
      "Сохранить акт и списания"
    ],
    [
      "Сохранить акт и списания",
      "Уменьшить остаток склада"
    ],
    [
      "Уменьшить остаток склада",
      "Записать движение в журнал"
    ],
    [
      "Записать движение в журнал",
      "Сформировать печатную форму"
    ],
    [
      "Сформировать печатную форму",
      "Подписать и передать акт"
    ]
  ],
  "devActions": [
    "Выбрать объект и период",
    "Собрать план по сметам",
    "Собрать факт по актам",
    "Рассчитать отклонения",
    "Классифицировать отклонения",
    "Показать отчёт и графики",
    "Проанализировать критические позиции",
    "Сформировать XLSX, CSV или PDF",
    "Передать отчёт руководителю",
    "Записать действие в журнал"
  ],
  "devFlows": [
    [
      "Выбрать объект и период",
      "Собрать план по сметам"
    ],
    [
      "Собрать план по сметам",
      "Собрать факт по актам"
    ],
    [
      "Собрать факт по актам",
      "Рассчитать отклонения"
    ],
    [
      "Рассчитать отклонения",
      "Классифицировать отклонения"
    ],
    [
      "Классифицировать отклонения",
      "Показать отчёт и графики"
    ],
    [
      "Показать отчёт и графики",
      "Проанализировать критические позиции"
    ],
    [
      "Проанализировать критические позиции",
      "Сформировать XLSX, CSV или PDF"
    ],
    [
      "Сформировать XLSX, CSV или PDF",
      "Передать отчёт руководителю"
    ],
    [
      "Передать отчёт руководителю",
      "Записать действие в журнал"
    ]
  ]
};

/* ---------- расстановка ---------- */

function bfsDepth (names, edges, startName) {
  var depth = {}
  var queue = []
  var i, j, cur, to, maxd = 0
  for (i = 0; i < names.length; i++) depth[names[i]] = -1
  var start = names.indexOf(startName) >= 0 ? startName : names[0]
  depth[start] = 0
  queue.push(start)
  while (queue.length > 0) {
    cur = queue.shift()
    for (j = 0; j < edges.length; j++) {
      if (edges[j][0] === cur) {
        to = edges[j][1]
        if (depth[to] === -1) {
          depth[to] = depth[cur] + 1
          queue.push(to)
        }
      }
    }
  }
  for (i = 0; i < names.length; i++) if (depth[names[i]] > maxd) maxd = depth[names[i]]
  for (i = 0; i < names.length; i++) if (depth[names[i]] === -1) depth[names[i]] = maxd + 1
  return depth
}

/* поток сверху вниз: узел — отдельная строка; узлы, из которых идёт
   возвратная связь, смещаются в правую колонку, чтобы стрелка шла мимо */
/* поток «змейкой»: две колонки, чётные строки — левая, нечётные — правая;
   так длинная линейная цепочка занимает половину высоты */
function snakeLayout (names, edges, startName, x0, y0, dy, stepX) {
  var depth = bfsDepth(names, edges, startName)
  var order = names.slice().sort(function (a, b) {
    return (depth[a] - depth[b]) || (names.indexOf(a) - names.indexOf(b))
  })
  var pos = {}
  var i
  for (i = 0; i < order.length; i++) {
    var row = Math.floor(i / 2)
    var inRow = i % 2
    /* нечётные ряды идут справа налево: соседние шаги оказываются рядом */
    var leftToRight = (row % 2 === 0)
    var col = leftToRight ? inRow : (1 - inRow)
    pos[order[i]] = { x: x0 + col * stepX, y: y0 + row * dy }
  }
  return pos
}

function flowLayout (names, edges, startName, x0, y0, dy, sideX) {
  var depth = bfsDepth(names, edges, startName)
  var order = names.slice().sort(function (a, b) {
    return (depth[a] - depth[b]) || (names.indexOf(a) - names.indexOf(b))
  })
  var row = {}
  var i, j
  for (i = 0; i < order.length; i++) row[order[i]] = i
  var lane = {}
  for (i = 0; i < names.length; i++) lane[names[i]] = 0
  for (j = 0; j < edges.length; j++) {
    if (row[edges[j][1]] < row[edges[j][0]]) lane[edges[j][0]] = 1
  }
  var pos = {}
  for (i = 0; i < order.length; i++) {
    var n = order[i]
    pos[n] = { x: x0 + lane[n] * sideX, y: y0 + row[n] * dy }
  }
  return pos
}

/* актёры слева, напротив середины своих вариантов использования */
/* Пояс на каждого актёра: актёр слева, его варианты использования — справа в той же
   строке; общие ВИ (три и более актёра) выносятся в верхний ряд. Соседние элементы
   смещены по вертикали, чтобы линия «актёр — ВИ» не шла сквозь соседние овалы. */
function bandLayout (actors, useCases, assoc) {
  var counts = {}
  var ucPos = {}
  var actPos = {}
  var i, j, u, col, y
  for (i = 0; i < useCases.length; i++) counts[useCases[i]] = 0
  for (j = 0; j < assoc.length; j++) {
    u = assoc[j][1]
    counts[u] = (counts[u] || 0) + 1
  }
  var top = 40
  for (i = 0; i < useCases.length; i++) {
    u = useCases[i]
    if (counts[u] >= 3) {
      ucPos[u] = { x: 300 + i * 240, y: top + (i % 2) * 40 }
    }
  }
  y = 200
  for (i = 0; i < actors.length; i++) {
    actPos[actors[i]] = { x: 30, y: y + 35 }
    col = 0
    for (j = 0; j < assoc.length; j++) {
      if (assoc[j][0] !== actors[i]) continue
      u = assoc[j][1]
      if (ucPos[u]) continue
      ucPos[u] = { x: 300 + col * 245, y: y + (col % 2) * 48 }
      col = col + 1
    }
    y = y + 185
  }
  /* ВИ, не связанные ни с одним актёром (цели include), — компактной сеткой */
  var rest = 0
  for (i = 0; i < useCases.length; i++) {
    u = useCases[i]
    if (ucPos[u]) continue
    ucPos[u] = { x: 300 + (rest % 4) * 245, y: y + Math.floor(rest / 4) * 105 }
    rest = rest + 1
  }
  return { uc: ucPos, actor: actPos }
}

function actorLayout (actors, assoc, ucPos) {
  var pos = {}
  var i, j
  for (i = 0; i < actors.length; i++) {
    var ys = []
    for (j = 0; j < assoc.length; j++) {
      if (assoc[j][0] === actors[i]) ys.push(ucPos[assoc[j][1]].y)
    }
    var y = ys.length === 0 ? 60 + i * 130 : (Math.min.apply(null, ys) + Math.max.apply(null, ys)) / 2
    pos[actors[i]] = { x: 30, y: y }
  }
  var ordered = actors.slice().sort(function (a, b) { return pos[a].y - pos[b].y })
  var prev = -1e9
  for (i = 0; i < ordered.length; i++) {
    if (pos[ordered[i]].y < prev + 150) pos[ordered[i]].y = prev + 150
    prev = pos[ordered[i]].y
  }
  return pos
}

function buildStroyControl () {
  var summary = { diagrams: 0, created: 0, views: 0, linked: 0, errors: 0, messages: [] }
  var elementCache = {}
  var canCreateView = (typeof app.factory.createView === 'function')
  var viewWarned = false

  function note (msg) { summary.messages.push(msg) }
  function fail (msg) { note(msg); summary.errors++ }

  var project = app.repository.select('@Project')[0]
  if (!project) {
    note('Проект не открыт: File -> New (шаблон UMLMinimal) и запустите снова.')
    return summary
  }

  /* повторный запуск не должен плодить дубли: старая модель StroyControl удаляется */
  var i
  for (i = project.ownedElements.length - 1; i >= 0; i--) {
    var old = project.ownedElements[i]
    if (old instanceof type.UMLModel && old.name === MODEL_NAME) {
      try {
        app.engine.deleteElements([old])
      } catch (e) {
        fail('удаление прежней модели ' + MODEL_NAME + ': ' + e.message)
      }
    }
  }

  var model
  try {
    model = app.factory.createModel({
      id: 'UMLModel',
      parent: project,
      modelInitializer: function (m) { m.name = MODEL_NAME }
    })
  } catch (e2) {
    fail('создание модели: ' + e2.message)
    return summary
  }

  var SIZES = {
    UMLActor: { w: 60, h: 90 },
    UMLUseCase: { w: 200, h: 60 },
    UMLState: { w: 190, h: 50 },
    UMLAction: { w: 200, h: 60 },
    UMLInitialNode: { w: 24, h: 24 },
    UMLFinalNode: { w: 26, h: 26 }
  }

  function elem (modelId, name, parent) {
    var key = modelId + '::' + name
    if (elementCache[key]) return elementCache[key]
    try {
      var m = app.factory.createModel({
        id: modelId,
        parent: parent || model,
        modelInitializer: function (x) { x.name = name }
      })
      elementCache[key] = m
      summary.created++
      return m
    } catch (e) {
      fail('элемент ' + modelId + ' «' + name + '»: ' + e.message)
      return null
    }
  }

  function place (dg, modelId, name, modelElem, x, y) {
    var size = SIZES[modelId] || { w: 160, h: 60 }
    var opts = {
      x1: x, y1: y, x2: x + size.w, y2: y + size.h
    }
    if (canCreateView && modelElem) {
      try {
        var v = app.factory.createView({
          id: modelId + 'View', parent: dg, model: modelElem, diagram: dg,
          x1: opts.x1, y1: opts.y1, x2: opts.x2, y2: opts.y2
        })
        if (v) { summary.views++; return v }
      } catch (e) {
        canCreateView = false
        if (!viewWarned) {
          viewWarned = true
          note('app.factory.createView недоступен (' + e.message + '), виды создаются через createModelAndView')
        }
      }
    }
    try {
      var w = app.factory.createModelAndView({
        id: modelId, parent: dg._parent, diagram: dg,
        x1: opts.x1, y1: opts.y1, x2: opts.x2, y2: opts.y2,
        modelInitializer: function (x) { x.name = name }
      })
      summary.views++
      return w
    } catch (e2) {
      fail('вид ' + modelId + ' «' + name + '»: ' + e2.message)
      return null
    }
  }

  function link (dg, relId, tail, head, stereotype) {
    if (!tail || !head) return null
    try {
      var v = app.factory.createModelAndView({
        id: relId, parent: dg._parent, diagram: dg,
        tailView: tail, headView: head, tailModel: tail.model, headModel: head.model,
        modelInitializer: function (m) { if (stereotype) m.stereotype = stereotype }
      })
      summary.linked++
      return v
    } catch (e) {
      fail('связь ' + relId + ': ' + e.message)
      return null
    }
  }

  function newDiagram (diagramId, name, parent) {
    try {
      var d = app.factory.createDiagram({
        id: diagramId,
        parent: parent || model,
        diagramInitializer: function (x) { x.name = name }
      })
      summary.diagrams++
      return d
    } catch (e) {
      fail('диаграмма ' + name + ': ' + e.message)
      return null
    }
  }

  function placeAll (dg, modelId, names, pos) {
    var views = {}
    var k
    for (k = 0; k < names.length; k++) {
      if (!pos[names[k]]) continue
      views[names[k]] = place(dg, modelId, names[k], elem(modelId, names[k]),
                              pos[names[k]].x, pos[names[k]].y)
    }
    return views
  }

  /* ---------- 1-2. диаграммы вариантов использования ---------- */
  function useCaseDiagram (name, actors, useCases, assoc, includes) {
    var dg = newDiagram('UMLUseCaseDiagram', name)
    if (!dg) return
    /* при большом числе ВИ раскладываем их в две колонки: рисунок получается
       ближе к квадрату, а не вытянутой в высоту полосой */
    var layout = bandLayout(actors, useCases, assoc)
    var ucPos = layout.uc
    var actPos = layout.actor
    var i

    var ucViews = placeAll(dg, 'UMLUseCase', useCases, ucPos)
    var actViews = placeAll(dg, 'UMLActor', actors, actPos)

    for (i = 0; i < assoc.length; i++) {
      link(dg, 'UMLAssociation', actViews[assoc[i][0]], ucViews[assoc[i][1]])
    }
    for (i = 0; i < includes.length; i++) {
      link(dg, 'UMLDependency', ucViews[includes[i][0]], ucViews[includes[i][1]], 'include')
    }
  }

  /* ---------- 3. диаграмма состояний ---------- */
  function statechartDiagram (name, states, transitions) {
    var sm
    try {
      sm = app.factory.createModel({
        id: 'UMLStateMachine', parent: model,
        modelInitializer: function (m) { m.name = 'Смета' }
      })
    } catch (e) {
      fail('UMLStateMachine: ' + e.message)
      sm = model
    }
    var dg = newDiagram('UMLStatechartDiagram', name, sm)
    if (!dg) return

    var pos = {}
    var k
    for (k = 0; k < states.length; k++) {
      pos[states[k]] = SC_STATE_POS[states[k]] ||
        { x: 240, y: 60 + k * 130 }
    }
    var views = placeAll(dg, 'UMLState', states, pos)
    var i
    for (i = 0; i < transitions.length; i++) {
      var rel = link(dg, 'UMLTransition', views[transitions[i][0]], views[transitions[i][1]])
      if (rel && rel.model) {
        try { rel.model.name = transitions[i][2] } catch (e2) { fail('подпись перехода: ' + e2.message) }
      }
    }
    /* начальное состояние */
    var start = elem('UMLInitialNode', 'начало', sm)
    var sv = place(dg, 'UMLInitialNode', 'начало', start, pos[states[0]].x + 83, 10)
    if (sv) link(dg, 'UMLTransition', sv, views[states[0]])
  }

  /* ---------- 4-5. диаграммы деятельности ---------- */
  function activityDiagram (name, actions, flows) {
    var dg = newDiagram('UMLActivityDiagram', name)
    if (!dg) return
    var pos = snakeLayout(actions, flows, actions[0], 120, 90, 115, 470)
    var views = placeAll(dg, 'UMLAction', actions, pos)
    var i
    for (i = 0; i < flows.length; i++) {
      link(dg, 'UMLControlFlow', views[flows[i][0]], views[flows[i][1]])
    }
    var start = elem('UMLInitialNode', 'начало', model)
    var sv = place(dg, 'UMLInitialNode', 'начало', start, pos[actions[0]].x + 90, 30)
    if (sv) link(dg, 'UMLControlFlow', sv, views[actions[0]])
    var end = elem('UMLFinalNode', 'конец', model)
    var ev = place(dg, 'UMLFinalNode', 'конец', end,
                   pos[actions[actions.length - 1]].x + 90,
                   pos[actions[actions.length - 1]].y + 110)
    if (ev) link(dg, 'UMLControlFlow', views[actions[actions.length - 1]], ev)
  }

  useCaseDiagram('ВИ - все роли', SC_DATA.actors, SC_DATA.useCases, SC_DATA.assoc, SC_DATA.includes)
  useCaseDiagram('ВИ - снабженец и прораб', SC_DATA.storeActors, SC_DATA.storeUseCases,
                 SC_DATA.storeAssoc, SC_DATA.storeIncludes)
  statechartDiagram('Состояния сметы', SC_DATA.states, SC_DATA.transitions)
  activityDiagram('Деятельность - оформление акта работ', SC_DATA.actActions, SC_DATA.actFlows)
  activityDiagram('Деятельность - анализ отклонений', SC_DATA.devActions, SC_DATA.devFlows)

  return summary
}

  var r = buildStroyControl()
  var i
  for (i = 0; i < r.messages.length; i++) console.log(r.messages[i])
  var text = 'StroyControl: диаграмм ' + r.diagrams + ', элементов ' + r.created + ', видов ' + r.views +
             ', связей ' + r.linked + ', ошибок ' + r.errors
  console.log(text)
  try { app.toast.info(text) } catch (e) { console.log(text) }
  return text
})()
