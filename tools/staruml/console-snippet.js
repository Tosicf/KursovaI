/*
  StroyControl: построение пяти UML-диаграмм в StarUML.
  Как запускать:
    1. Откройте или создайте проект: File -> New (шаблон UMLMinimal) либо File -> Open.
    2. View -> Script Console (или Ctrl+Alt+J).
    3. Вставьте ВЕСЬ текст этого файла в строку ввода и нажмите Enter.
    4. Нижняя панель Script Console покажет итог; диаграммы появятся в Model Explorer.
  Файл целиком — одно выражение, поэтому консоль выполнит его за один Enter.
*/
(function () {

function buildStroyControl () {
  var summary = { created: 0, linked: 0, diagrams: 0, errors: 0, messages: [] }
  var elementCache = {}
  var canCreateView = (typeof app.factory.createView === 'function')
  var viewWarned = false

  function note (msg) {
    summary.messages.push(msg)
  }

  var project = app.repository.select('@Project')[0]
  if (!project) {
    note('Проект не открыт: File -> New (или File -> Open) и запустите снова.')
    return summary
  }

  var model = null
  var i
  for (i = 0; i < project.ownedElements.length; i++) {
    if (project.ownedElements[i] instanceof type.UMLModel) { model = project.ownedElements[i]; break }
  }
  if (!model) {
    try {
      model = app.factory.createModel({
        id: 'UMLModel',
        parent: project,
        modelInitializer: function (m) { m.name = 'StroyControl' }
      })
    } catch (e) {
      note('UMLModel: ' + e.message)
      return summary
    }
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
      note('элемент ' + modelId + ' «' + name + '»: ' + e.message)
      summary.errors++
      return null
    }
  }

  function placeView (dg, modelId, name, modelElem, x1, y1, x2, y2) {
    if (canCreateView && modelElem) {
      try {
        var v = app.factory.createView({
          id: modelId + 'View', parent: dg, model: modelElem, diagram: dg,
          x1: x1, y1: y1, x2: x2, y2: y2
        })
        if (v) return v
      } catch (e) {
        canCreateView = false
        if (!viewWarned) {
          viewWarned = true
          note('createView недоступен (' + e.message + '): элементы размещаются через createModelAndView')
        }
      }
    }
    try {
      return app.factory.createModelAndView({
        id: modelId, parent: dg._parent, diagram: dg,
        x1: x1, y1: y1, x2: x2, y2: y2,
        modelInitializer: function (x) { x.name = name }
      })
    } catch (e2) {
      note('вид ' + modelId + ' «' + name + '»: ' + e2.message)
      summary.errors++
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
      note('связь ' + relId + ': ' + e.message)
      summary.errors++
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
      note('диаграмма ' + name + ': ' + e.message)
      summary.errors++
      return null
    }
  }

  function useCaseDiagram (name, actors, useCases, assoc, includes) {
    var dg = newDiagram('UMLUseCaseDiagram', name)
    if (!dg) return
    var views = {}
    var k
    for (k = 0; k < actors.length; k++) {
      views[actors[k]] = placeView(dg, 'UMLActor', actors[k], elem('UMLActor', actors[k]),
                                   40, 80 + k * 140, 100, 180 + k * 140)
    }
    for (k = 0; k < useCases.length; k++) {
      views[useCases[k]] = placeView(dg, 'UMLUseCase', useCases[k], elem('UMLUseCase', useCases[k]),
                                     330, 60 + k * 95, 490, 120 + k * 95)
    }
    for (k = 0; k < assoc.length; k++) {
      link(dg, 'UMLAssociation', views[assoc[k][0]], views[assoc[k][1]])
    }
    for (k = 0; k < includes.length; k++) {
      link(dg, 'UMLDependency', views[includes[k][0]], views[includes[k][1]], 'include')
    }
  }

  function statechartDiagram (name, states, transitions) {
    var sm = null
    try {
      sm = app.factory.createModel({
        id: 'UMLStateMachine', parent: model,
        modelInitializer: function (m) { m.name = 'Смета: состояния' }
      })
    } catch (e) {
      note('UMLStateMachine: ' + e.message)
      sm = model
    }
    var dg = newDiagram('UMLStatechartDiagram', name, sm)
    if (!dg) return
    var views = {}
    var k
    for (k = 0; k < states.length; k++) {
      views[states[k]] = placeView(dg, 'UMLState', states[k], elem('UMLState', states[k], sm),
                                   160, 70 + k * 110, 300, 120 + k * 110)
    }
    for (k = 0; k < transitions.length; k++) {
      var rel = link(dg, 'UMLTransition', views[transitions[k][0]], views[transitions[k][1]])
      if (rel && rel.model) {
        try { rel.model.name = transitions[k][2] } catch (e2) { note('подпись перехода: ' + e2.message) }
      }
    }
  }

  function activityDiagram (name, actions, flows) {
    var dg = newDiagram('UMLActivityDiagram', name)
    if (!dg) return
    var views = {}
    var k, col, row
    for (k = 0; k < actions.length; k++) {
      col = k % 3
      row = Math.floor(k / 3)
      views[actions[k]] = placeView(dg, 'UMLAction', actions[k], elem('UMLAction', actions[k]),
                                    60 + col * 240, 70 + row * 130,
                                    220 + col * 240, 120 + row * 130)
    }
    for (k = 0; k < flows.length; k++) {
      link(dg, 'UMLControlFlow', views[flows[k][0]], views[flows[k][1]])
    }
  }

  var ASSOC_ALL = [["Администратор", "Войти в систему"], ["Администратор", "Вести справочник материалов"], ["Администратор", "Вести сметы и позиции"], ["Администратор", "Архивировать смету"], ["Администратор", "Управлять пользователями и ролями"], ["Инженер ПТО", "Войти в систему"], ["Инженер ПТО", "Вести сметы и позиции"], ["Инженер ПТО", "Утвердить смету и ввести в работу"], ["Инженер ПТО", "Зарегистрировать акт выполненных работ"], ["Инженер ПТО", "Анализировать отклонения"], ["Инженер ПТО", "Формировать отчёты и экспорт"], ["Инженер ПТО", "Архивировать смету"], ["Снабженец", "Войти в систему"], ["Снабженец", "Оформить поступление материалов"], ["Снабженец", "Смотреть остатки и дефицит"], ["Прораб", "Войти в систему"], ["Прораб", "Зарегистрировать акт выполненных работ"], ["Прораб", "Смотреть журнал списаний"], ["Бухгалтер", "Войти в систему"], ["Бухгалтер", "Анализировать отклонения"], ["Бухгалтер", "Формировать отчёты и экспорт"]]
  var INCL_ALL = [["Утвердить смету и ввести в работу", "Проверить полноту позиций"], ["Зарегистрировать акт выполненных работ", "Выбрать смету «В работе»"], ["Зарегистрировать акт выполненных работ", "Списать материалы по акту"], ["Оформить поступление материалов", "Проверить остаток и дефицит"]]
  var ASSOC_STORE = [["Снабженец", "Вести поставщиков"], ["Снабженец", "Оформить поступление материалов"], ["Снабженец", "Закупить дефицит"], ["Прораб", "Зарегистрировать акт выполненных работ"], ["Прораб", "Смотреть журнал списаний"], ["Прораб", "Напечатать акт"], ["Прораб", "Смотреть остатки и дефицит"]]
  var INCL_STORE = [["Оформить поступление материалов", "Проверить остаток и дефицит"], ["Зарегистрировать акт выполненных работ", "Выбрать смету «В работе»"], ["Зарегистрировать акт выполненных работ", "Списать материалы по акту"]]

  useCaseDiagram('ВИ - все роли', ["Администратор", "Инженер ПТО", "Снабженец", "Прораб", "Бухгалтер"], ["Войти в систему", "Вести поставщиков", "Вести справочник материалов", "Вести сметы и позиции", "Утвердить смету и ввести в работу", "Архивировать смету", "Оформить поступление материалов", "Закупить дефицит", "Зарегистрировать акт выполненных работ", "Смотреть журнал списаний", "Напечатать акт", "Смотреть остатки и дефицит", "Анализировать отклонения", "Формировать отчёты и экспорт", "Управлять пользователями и ролями", "Проверить полноту позиций", "Выбрать смету «В работе»", "Списать материалы по акту", "Проверить остаток и дефицит"], ASSOC_ALL, INCL_ALL)
  useCaseDiagram('ВИ - снабженец и прораб', ['Снабженец', 'Прораб'], ["Вести поставщиков", "Оформить поступление материалов", "Закупить дефицит", "Зарегистрировать акт выполненных работ", "Смотреть журнал списаний", "Напечатать акт", "Смотреть остатки и дефицит", "Проверить остаток и дефицит", "Выбрать смету «В работе»", "Списать материалы по акту"], ASSOC_STORE, INCL_STORE)
  statechartDiagram('Состояния сметы', ["Черновик", "На проверке", "Утверждена", "В работе", "Архив"], [["Черновик", "На проверке", "передать на проверку"], ["На проверке", "Черновик", "вернуть на доработку"], ["Черновик", "Утверждена", "подтвердить [есть позиции]"], ["На проверке", "Утверждена", "подтвердить [есть позиции]"], ["Утверждена", "В работе", "в работу"], ["В работе", "В работе", "акт работ: факт по позициям"], ["Утверждена", "Архив", "в архив"], ["В работе", "Архив", "в архив"], ["Архив", "Архив", "просмотр и отчёты"]])
  activityDiagram('Деятельность - оформление акта работ', ["Открыть акт работ", "Выбрать смету «В работе»", "Внести объёмы работ", "Добавить материалы по смете", "Проверить остаток и цены", "Предупредить о нехватке", "Рассчитать итоги акта", "Сохранить акт и списания", "Уменьшить остаток склада", "Записать движение в журнал", "Сформировать печатную форму", "Подписать и передать акт"], [["Открыть акт работ", "Выбрать смету «В работе»"], ["Выбрать смету «В работе»", "Внести объёмы работ"], ["Внести объёмы работ", "Добавить материалы по смете"], ["Добавить материалы по смете", "Проверить остаток и цены"], ["Проверить остаток и цены", "Предупредить о нехватке"], ["Проверить остаток и цены", "Рассчитать итоги акта"], ["Предупредить о нехватке", "Добавить материалы по смете"], ["Рассчитать итоги акта", "Сохранить акт и списания"], ["Сохранить акт и списания", "Уменьшить остаток склада"], ["Уменьшить остаток склада", "Записать движение в журнал"], ["Записать движение в журнал", "Сформировать печатную форму"], ["Сформировать печатную форму", "Подписать и передать акт"]])
  activityDiagram('Деятельность - анализ отклонений', ["Выбрать объект и период", "Собрать план по сметам", "Собрать факт по актам", "Рассчитать отклонения", "Классифицировать отклонения", "Показать отчёт и графики", "Проанализировать критические позиции", "Сформировать XLSX, CSV или PDF", "Передать отчёт руководителю", "Записать действие в журнал"], [["Выбрать объект и период", "Собрать план по сметам"], ["Собрать план по сметам", "Собрать факт по актам"], ["Собрать факт по актам", "Рассчитать отклонения"], ["Рассчитать отклонения", "Классифицировать отклонения"], ["Классифицировать отклонения", "Показать отчёт и графики"], ["Показать отчёт и графики", "Проанализировать критические позиции"], ["Проанализировать критические позиции", "Сформировать XLSX, CSV или PDF"], ["Сформировать XLSX, CSV или PDF", "Передать отчёт руководителю"], ["Передать отчёт руководителю", "Записать действие в журнал"]])

  return summary
}

  var r = buildStroyControl()
  for (var i = 0; i < r.messages.length; i++) console.log(r.messages[i])
  var text = 'StroyControl: диаграмм ' + r.diagrams + ', элементов ' + r.created +
             ', связей ' + r.linked + ', ошибок ' + r.errors
  console.log(text)
  try { app.toast.info(text) } catch (e) { console.log(text) }
  return text
})()
