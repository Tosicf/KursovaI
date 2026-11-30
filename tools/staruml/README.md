# Построение пяти UML-диаграмм в StarUML

Скрипт создаёт в StarUML те же диаграммы, что описаны в таблице 2.20 записки:
5 актёров, 19 вариантов использования, 5 состояний с переходами, два действия-потока
(оформление акта работ и анализ отклонений).

Состав: `console-snippet.js` — для Script Console, `stroycontrol/` — то же в виде
расширения с пунктом меню.

## Способ 1. Script Console (быстрее всего)

1. Открыть StarUML (`staruml.io`, версия 3 и новее), создать проект:
   `File → New` → шаблон `UMLMinimal` (или открыть существующий `.mdj`).
2. `View → Script Console` (горячие клавиши `Ctrl+Alt+J`).
3. Открыть `tools/staruml/console-snippet.js`, выделить **весь** текст, скопировать.
4. Вставить в строку ввода Script Console и нажать `Enter` (вставка многострочного
   текста в консоль допускается, `Shift+Enter` — только перенос строки без запуска).
5. Внизу, в панели Script Console, появится строка итога, например:

   ```
   StroyControl: диаграмм 5, элементов 51, связей 65, ошибок 0
   ```

6. Диаграммы появятся в `Model Explorer`; открыть их можно двойным щелчком.

## Способ 2. Расширение с пунктом меню

1. Скопировать папку `tools/staruml/stroycontrol` в каталог расширений:

   ```
   C:\Users\<пользователь>\AppData\Roaming\StarUML\extensions\user\stroycontrol
   ```

   (macOS: `~/Library/Application Support/StarUML/extensions/user`,
   Linux: `~/.config/StarUML/extensions/user`).
2. Перезапустить StarUML.
3. `Tools → StroyControl: построить диаграммы`.

## Экспорт рисунков

1. Открыть диаграмму, нажать на её вкладку правой кнопкой → `Export Diagram...`
   (или `File → Export Diagram...`), формат — PNG, масштаб 100–200 %.
2. Сохранить файлы как `2-18-vse-roli.png`, `2-19-snab-i-prorab.png`,
   `2-20-sostoyaniya.png`, `2-21-akt.png`, `2-22-otkloneniya.png`.
3. Вставить их в записку на место рамок 2.18–2.22 (ширина 15–16 см, подпись
   «Рисунок 2.18 – …»).

## Если консоль сообщает ошибку

Скрипт печатает строки вида `элемент UMLAction «…»: <текст>`. Наиболее вероятные причины:

| сообщение | причина | решение |
| --- | --- | --- |
| `UMLAction` не найден | в StarUML 2 действия называются `UMLActionState` | заменить в скрипте `UMLAction` на `UMLActionState` |
| `createView недоступен` | в версии нет `app.factory.createView` | не ошибка: элементы размещаются через `createModelAndView` (во втором рисунке они будут отдельными копиями) |
| `Проект не открыт` | нет открытого проекта | `File → New` (шаблон `UMLMinimal`) |

Полный список идентификаторов конкретной версии: выполнить в Script Console

```
app.factory.getModelIds()
```

и посмотреть вывод в панели Script Console.
