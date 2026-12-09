---
title: "События TagSelector"
description: "События TagSelector: onBeforeTagAdd, onTagAdd, onBeforeTagRemove, TagItem:onClick, onInput, onEnter, onAddButtonClick и onCreateButtonClick."
ai_summary: "Обработчики TagSelector передают в events; данные приходят через event.getData(). onBeforeTagAdd и onBeforeTagRemove отменяются preventDefault(), остальные события служат для реакции на действие. В данных tag и item передаются TagItem, event — DOM-событие. onEnter, onMetaEnter и onInput используют для ввода и создания тегов."
tags: [bitrix, ui, entity-selector, tag-selector, events, javascript]
---

# События TagSelector

## Описание

Передайте обработчики в параметр `events`. События приходят через объект `BaseEvent`, данные доступны через `event.getData()`.

События `onBeforeTagAdd` и `onBeforeTagRemove` можно отменять через `event.preventDefault()`. Остальные события используйте для реакции на действие, а не для отмены. В данных `tag` и `item` передаются объекты `TagItem`, `event` — DOM-событие исходного действия.

## Границы

- Покрывает: события `TagSelector` — `onBeforeTagAdd`, `onTagAdd`, `onBeforeTagRemove`, `onTagRemove`, `TagItem:onClick`, `onInput`, `onEnter`, `onAddButtonClick`.
- Не покрывает: методы `TagSelector`, класс `TagItem` и события `Dialog`.
- Смежное — `@docs/ui/entity-selector/tag-selector.md`: создание селектора.
- Смежное — `@docs/ui/entity-selector/tag-selector-methods.md`: методы `TagSelector`.

## Как выбрать

- Если нужно запретить действие до его выполнения — `onBeforeTagAdd` или `onBeforeTagRemove`.
- Если нужно отреагировать после действия — `onTagAdd`, `onTagRemove` или `onAfter...`.

## Параметры

| Событие | Данные события | Когда происходит |
| --- | --- | --- |
| `onBeforeTagAdd` | `tag` | При добавлении тега, до подтверждения |
| `onTagAdd` | `tag` | При добавлении тега |
| `onAfterTagAdd` | `tag` | При завершении добавления тега |
| `onBeforeTagRemove` | `tag` | При удалении тега, до подтверждения |
| `onTagRemove` | `tag` | При удалении тега |
| `onAfterTagRemove` | `tag` | При завершении удаления тега |
| `TagItem:onClick` | `item` | При клике по тегу |
| `onContainerClick` | `event` | При клике по контейнеру селектора |
| `onInput` | `event` | При вводе текста |
| `onBlur` | `event` | При потере фокуса текстовым полем |
| `onKeyUp` | `event` | При отпускании клавиши |
| `onEnter` | `event` | При нажатии Enter |
| `onMetaEnter` | `event` | При нажатии Enter с Meta или Ctrl |
| `onKeyDown` | `event` | При нажатии клавиши |
| `onAddButtonClick` | `event` | При клике по кнопке добавления |
| `onCreateButtonClick` | `event` | При клике по кнопке создания |

## Пример

```js
const selector = new TagSelector({
    events: {
        onBeforeTagRemove: (event) => {
            const { tag } = event.getData();

            if (!tag.isDeselectable())
            {
                event.preventDefault();
            }
        },
        onAddButtonClick: () => {
            selector.getDialog()?.show();
        },
    },
});
```

## Антипаттерны

### ❌ Отмена удаления в `onTagRemove`
```js
// ПЛОХО: тег уже удален
onTagRemove: (event) => {
    event.preventDefault();
}
```
**Почему плохо:** отменять можно только `onBeforeTagRemove`. В `onTagRemove` удаление уже произошло, и `preventDefault()` не вернет тег.
**Как надо:** проверять условие в `onBeforeTagRemove`.

### ❌ Подписка на `onEnter` без проверки пустой строки
```js
// ПЛОХО: добавится тег с пустым заголовком
onEnter: (event) => {
    selector.addTag({ id: Date.now(), entityId: 'manual', title: selector.getTextBoxValue() });
}
```
**Почему плохо:** пустой или пробельный текст создает тег без подписи, который нельзя осмысленно удалить или отличить.
**Как надо:** обрезать значение, проверять его на пустоту и очищать поле после добавления.

### ❌ Показ диалога из `onAddButtonClick` без проверки связи
```js
// ПЛОХО: у селектора может не быть dialogOptions
selector.getDialog().show();
```
**Почему плохо:** без связанного диалога `getDialog()` вернет `null`, и вызов `show()` приведет к ошибке.
**Как надо:** проверять результат или использовать `?.show()`.

## Чек-лист

- [ ] Отмена добавления или удаления выполняется в событии `onBefore...`?
- [ ] Пустая или пробельная строка не создает тег в `onEnter`?
- [ ] `getDialog()` проверяется на `null` перед `show()`?
- [ ] Данные читаются через `event.getData()`?

## Связанные разделы

- @docs/ui/entity-selector/tag-selector.md — создание селектора.
- @docs/ui/entity-selector/tag-selector-methods.md — методы `TagSelector`.
- @docs/ui/entity-selector/tag-selector-tagitem.md — класс `TagItem`.
