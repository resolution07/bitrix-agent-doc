---
title: "Перемещение и возврат фокуса в FocusNavigator"
description: "FocusNavigator перемещает фокус методами focusFirst, focusNext и focusBySelector, а restoreFocus возвращает его с событием a11y:restore-focus."
ai_summary: "Методы перемещения находят элемент и вызывают focus(), возвращая HTMLElement или null. focusContainer() всегда возвращает контейнер и при необходимости добавляет tabindex=-1. restoreFocus(target) перед фокусировкой отправляет событие a11y:restore-focus; если обработчик вызвал preventDefault(), фокус не перемещается."
tags: [bitrix, ui, a11y, focus, focus-navigator, restore-focus, javascript]
---

# Перемещение и возврат фокуса в FocusNavigator

## Описание

Методы перемещения находят элемент и вызывают для него `focus()`. Если подходящий элемент не найден, метод возвращает `null` и текущий фокус не меняется.

Проверяйте результат методов перемещения перед действиями с найденным элементом. Если метод вернул `null`, оставьте текущий фокус без изменений или выберите запасную точку фокуса, например контейнер.

## Границы

- Покрывает: `focusFirst()`, `focusLast()`, `focusNext()`, `focusPrevious()`, `focusContainer()`, `focusBySelector()`, `focusTarget()`, `restoreFocus()`.
- Не покрывает: методы поиска без перемещения, параметры обхода, проверку фокусируемости.
- Смежное — `@docs/ui/a11y/focus-navigator.md`, `@docs/ui/a11y/focus-navigator-options.md`.

## Как выбрать

- Нужно только найти элемент — методы `get*`, фокус не перемещается.
- Нужно переместить фокус — методы `focus*` с проверкой результата на `null`.
- Нужен возврат на кнопку-инициатор — `restoreFocus()` с обработкой `a11y:restore-focus`.

## Параметры

#|
|| **Метод** | **Что делает** | **Возвращает** ||
|| `focusFirst(container, options?)` | Перемещает фокус на первый подходящий элемент внутри контейнера | <code>HTMLElement &#124; null</code> ||
|| `focusLast(container, options?)` | Перемещает фокус на последний подходящий элемент внутри контейнера | <code>HTMLElement &#124; null</code> ||
|| `focusNext(container, options?)` | Перемещает фокус на следующий подходящий элемент | <code>HTMLElement &#124; null</code> ||
|| `focusPrevious(container, options?)` | Перемещает фокус на предыдущий подходящий элемент | <code>HTMLElement &#124; null</code> ||
|| `focusContainer(container, options?)` | Перемещает фокус на контейнер. Если у контейнера нет `tabindex`, добавляет `tabindex="-1"` | `HTMLElement` ||
|| `focusBySelector(container, selector, options?)` | Перемещает фокус на первый элемент, который совпадает с CSS-селектором и проходит параметры обхода | <code>HTMLElement &#124; null</code> ||
|| `focusTarget(target, options?)` | Перемещает фокус на переданный элемент. Если передан `null`, возвращает `null` | <code>HTMLElement &#124; null</code> ||
|#

В `focusBySelector()` передавайте валидный CSS-селектор. Если селектор не совпал ни с одним подходящим элементом, метод возвращает `null`.

## Пример

Перемещение фокуса с запасным вариантом:

```js
import { FocusNavigator } from 'ui.a11y';

const container = document.querySelector('#filter-panel');
if (!container)
{
    throw new Error('Filter panel was not found.');
}

const focusedElement = FocusNavigator.focusBySelector(container, '[name="search"]');
if (!focusedElement)
{
    FocusNavigator.focusContainer(container);
}
```

Возврат фокуса на кнопку, которая открыла интерфейс:

```js
import { FocusNavigator, RESTORE_FOCUS_EVENT } from 'ui.a11y';

const openButton = document.querySelector('#open-menu-button');
if (!openButton)
{
    throw new Error('Open menu button was not found.');
}

openButton.addEventListener(RESTORE_FOCUS_EVENT, (event) => {
    if (openButton.disabled)
    {
        event.preventDefault();
    }
});

FocusNavigator.restoreFocus(openButton, {
    preventScroll: true,
});
```

Метод `restoreFocus(target, options?)` перед вызовом `focus()` отправляет на элемент событие `a11y:restore-focus`. Если обработчик события вызывает `preventDefault()`, фокус не перемещается, а метод возвращает `null`.

## Антипаттерны

### ❌ Игнорирование `null` после `restoreFocus()`

```js
FocusNavigator.restoreFocus(openButton);
closePanel();
```
**Почему плохо:** обработчик `a11y:restore-focus` мог отменить перенос, например для заблокированной кнопки. Код, который сразу считает фокус возвращенным, ошибается.
**Как надо:** проверять результат и при `null` выбирать другую точку фокуса.

### ❌ Возврат фокуса на удаленный элемент

```js
setTimeout(() => {
    FocusNavigator.restoreFocus(openButton);
}, 0);
```
**Почему плохо:** кнопка-инициатор могла быть удалена или перерисована, и фокус уйдет в никуда.
**Как надо:** проверять `InteractivityChecker.isFocusable()` перед возвратом.

## Чек-лист

- [ ] Результат методов `focus*` проверяется на `null`?
- [ ] При `null` выбран запасной элемент, например через `focusContainer()`?
- [ ] `focusBySelector()` получает валидный CSS-селектор?
- [ ] Обработчик `a11y:restore-focus` может отменить перенос через `preventDefault()`?
- [ ] Фокусируемость цели проверена до возврата фокуса?

## Связанные разделы

- @docs/ui/a11y/focus-navigator.md — методы поиска элементов.
- @docs/ui/a11y/focus-navigator-options.md — `FocusNavigatorOptions`.
- @docs/ui/a11y/interactivity-checker-focus.md — проверка фокусируемости.
