---
title: "События и методы диалога с флажками"
description: "События CheckboxList onApply, onCancel и onDefault, params окна, compactField, переименование вариантов, customFooterElements, методы show, apply, saveColumns."
ai_summary: "onApply отдает fields, switcher и data.titles, onDefault можно отменить через preventDefault, onCancel не вызывается крестиком и Esc. params управляют поиском, группировкой и закрытием. Методы selectOption, apply и saveColumns меняют выбор из кода."
tags: [bitrix, ui, dialogs, checkbox-list, javascript, events]
---

# События и методы диалога с флажками

## Описание

Когда пользователь нажимает «Применить», окно вызывает событие `onApply`. Обработчик получает объект `BaseEvent` из `main.core.events`; метод `getData()` возвращает `fields` — массив идентификаторов отмеченных вариантов, включая заблокированные; `switcher` — объект `compactField` или `null`; `data.titles` — объект новых подписей вариантов.

После обработчика окно запоминает отмеченные флажки как текущее состояние и закрывается. Чтобы окно осталось открытым, передайте `params.closeAfterApply: false`: метод `hide()` закроет его, когда выбор будет сохранен.

Кнопка «Отменить» вызывает `onCancel` без данных и закрывает окно. Крестик, `Esc` и щелчок вне окна событие `onCancel` не вызывают. Отмена не возвращает флажки в состояние на момент открытия.

Ссылка «по умолчанию» отмечает флажки по `defaultValue`, очищает поиск и возвращает переключатель, вызывая перед сбросом `onDefault`. Метод `event.preventDefault()` отменяет стандартный сброс.

## Границы

- Покрывает: события `onApply`, `onCancel`, `onDefault` и их данные, параметры `params`, методы `show()`, `hide()`, `selectOption()`, `apply()`, `saveColumns()`, `subscribe()`.
- Не покрывает: структуру вариантов и категорий, подключение окна.
- Смежное — `@docs/ui/dialogs/checkbox-list.md`; варианты — `@docs/ui/dialogs/checkbox-list-options.md`.

## Как выбрать

- Окно должно остаться открытым после применения — `params.closeAfterApply: false` и `hide()` после сохранения.
- Нужно изменить выбор из кода — `selectOption()` и `apply()`; нужен перехват сброса — `onDefault` с `preventDefault()`.

## Параметры

`params`: `useSearch` (`true`), `useSectioning` (`true`), `closeAfterApply` (`true`), `destroyPopupAfterClose` (`true`), `showBackToDefaultSettings` (`true`), `isEditableOptionsTitle` (`false`).

Методы: `show()`, `hide()`, `destroy()`, `isShown()`, `getSelectedOptions()`, `getOptions()`, `selectOption(id, value)`, `handleOptionToggled(id)`, `apply()`, `saveColumns(ids)`, `handleSwitcherToggled()`. Метод `subscribe()` подписывает на события после создания экземпляра.

## Пример

```js
const dialog = new CheckboxList({
    categories,
    options,
    params: {
        closeAfterApply: false,
        destroyPopupAfterClose: false,
    },
    events: {
        onApply: (event) => {
            const { fields } = event.getData();

            BX.ajax.runAction('my:module.columns.save', {
                data: {
                    columns: fields,
                },
            }).then(() => dialog.hide());
        },
    },
});
```

```js
dialog.selectOption('PRIORITY');
dialog.apply();
```

```js
dialog.subscribe('onCancel', () => {
    console.log('Выбор отменен');
});
```

## Антипаттерны

### ❌ Ожидание `onCancel` при закрытии крестиком
```js
// ПЛОХО
events: { onCancel: () => rollbackSelection() }
```
**Почему плохо:** крестик, `Esc` и щелчок вне окна закрывают окно без события, поэтому откат не выполнится.
**Как надо:** не полагаться на `onCancel` для очистки состояния — создавать новый экземпляр с сохраненными `value`.

### ❌ `closeAfterApply` на верхнем уровне
```js
// ПЛОХО
new CheckboxList({ categories, options, closeAfterApply: false });
```
**Почему плохо:** одноименный параметр верхнего уровня конструктор принимает, но окно его не читает — окно закроется.
**Как надо:** передавать `params: { closeAfterApply: false }`.

### ❌ Переименование без `isEditableOptionsTitle`
```js
// ПЛОХО
events: { onApply: (event) => saveTitles(event.getData().data.titles) }
```
**Почему плохо:** без `params.isEditableOptionsTitle: true` иконки карандаша нет, и `data.titles` останется исходным.
**Как надо:** включать параметр, если подписи должны редактироваться.

## Чек-лист

- [ ] `onCancel` не используется для откатов: крестик и `Esc` его не вызывают?
- [ ] `closeAfterApply` передан внутри `params`, а не на верхнем уровне?
- [ ] Для редактирования подписей включен `params.isEditableOptionsTitle`?
- [ ] Обработчик `onApply` сохраняет `event.getData().fields`?
- [ ] Сброс по умолчанию отменяется через `event.preventDefault()` в `onDefault`?

## Связанные разделы

- @docs/ui/dialogs/checkbox-list.md — подключение и повторное открытие.
- @docs/ui/dialogs/checkbox-list-options.md — структура вариантов и категорий.
- @docs/ui/dialogs/messagebox.md — окно подтверждения перед сбросом.
