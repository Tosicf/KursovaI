'use strict'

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
