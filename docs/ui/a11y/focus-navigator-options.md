---
title: "Параметры обхода FocusNavigatorOptions"
description: "FocusNavigatorOptions задает начальный элемент from, фильтр accept, циклический переход wrap, tabbableOnly и параметры вызова focus()."
ai_summary: "Параметры обхода задают начальную точку from, направление и правила выбора элементов. tabbableOnly по умолчанию true для поиска и перехода, wrap по умолчанию false, accept фильтрует элементы, preventScroll и focusVisible передаются в focus(). Служебные методы getActiveElement и createWalker нужны для собственной навигации."
tags: [bitrix, ui, a11y, focus, focus-navigator, options, javascript]
---

# Параметры обхода FocusNavigatorOptions

## Описание

Параметры обхода задают начальную точку, направление и дополнительные правила выбора элементов. Методы поиска и перемещения фокуса принимают необязательный объект `FocusNavigatorOptions`.

Если `from` не передан и текущий активный элемент находится вне контейнера, поиск следующего элемента начинается с начала контейнера. Для `getPrevious()` и `focusPrevious()` в такой ситуации подходящий предыдущий элемент не определяется, если не включен `wrap`.

## Границы

- Покрывает: `FocusNavigatorOptions` — `from`, `tabbableOnly`, `wrap`, `accept`, `preventScroll`, `focusVisible`.
- Не покрывает: методы поиска и перемещения, проверку `isFocusable()` и `isTabbable()`.
- Смежное — `@docs/ui/a11y/focus-navigator.md`, `@docs/ui/a11y/interactivity-checker-focus.md`.

## Как выбрать

- Нужен переход только по обычным `Tab`-элементам — `tabbableOnly: true`.
- Нужны программно фокусируемые элементы с `tabindex="-1"` — `tabbableOnly: false`.
- Нужен переход с последнего элемента на первый — `wrap: true`.

## Параметры

```ts
type FocusNavigatorOptions = {
    from?: HTMLElement;
    tabbableOnly?: boolean;
    wrap?: boolean;
    accept?: (el: HTMLElement) => boolean;
    preventScroll?: boolean;
    focusVisible?: boolean;
};
```

#|
|| **Параметр** | **Тип** | **По умолчанию** | **Описание** ||
|| `from` | `HTMLElement` | Текущий активный элемент внутри контейнера | Задает элемент, от которого начинается поиск следующего или предыдущего элемента ||
|| `tabbableOnly` | `boolean` | `true` для методов поиска и перехода. Для `focusBySelector()` и `createWalker()` задайте значение явно | Учитывает только элементы, доступные для перехода по `Tab`. Передайте `false`, чтобы учитывать элементы с `tabindex="-1"` ||
|| `wrap` | `boolean` | `false` | Разрешает циклический переход: после последнего элемента поиск продолжается с первого, а перед первым — с последнего ||
|| `accept` | `(el: HTMLElement) => boolean` | Все найденные элементы проходят фильтр | Фильтрует найденные элементы. Верните `true`, чтобы элемент участвовал в навигации ||
|| `preventScroll` | `boolean` | Поведение `focus()` без дополнительного запрета прокрутки | Передается в `focus()` и управляет прокруткой при перемещении фокуса ||
|| `focusVisible` | `boolean` | Поведение `focus()` без дополнительного управления видимостью фокуса | Передается в `focus()` для управления видимостью фокусного состояния ||
|#

## Пример

Переход от конкретной кнопки с циклическим обходом:

```js
import { FocusNavigator } from 'ui.a11y';

const container = document.querySelector('#toolbar');
if (!container)
{
    throw new Error('Toolbar was not found.');
}

const currentButton = container.querySelector('[data-role="save"]');
if (!currentButton)
{
    throw new Error('Save button was not found.');
}

FocusNavigator.focusNext(container, {
    from: currentButton,
    wrap: true,
    preventScroll: true,
});
```

Исключение части элементов через `accept`:

```js
import { FocusNavigator } from 'ui.a11y';

const container = document.querySelector('#actions-menu');
if (!container)
{
    throw new Error('Actions menu was not found.');
}

FocusNavigator.focusFirst(container, {
    accept: (element) => element.dataset.hiddenAction !== 'true',
});
```

### Служебные методы

- `getActiveElement(node?)` — возвращает активный `HTMLElement` для документа или узла. Если фокус внутри доступного `iframe`, возвращает активный элемент внутри него.
- `createWalker(container, options?)` — создает объект обхода элементов с учетом `tabbableOnly` и `accept`. Передайте `tabbableOnly: true`, если обход должен учитывать только элементы, доступные через `Tab`.

## Антипаттерны

### ❌ `from` из другого контейнера

```js
FocusNavigator.focusNext(menu, { from: toolbarButton });
```
**Почему плохо:** следующий или предыдущий элемент выбирается относительно неожиданной точки, и навигация перескакивает элементы.
**Как надо:** передавать элемент из того же контейнера, в котором выполняется поиск.

### ❌ Невалидный CSS-селектор в `focusBySelector()`

```js
FocusNavigator.focusBySelector(container, 'input[name=');
```
**Почему плохо:** исключение прерывает сценарий перемещения фокуса.
**Как надо:** использовать валидный селектор и проверять результат на `null`.

## Чек-лист

- [ ] `from` принадлежит тому же контейнеру, где идет поиск?
- [ ] `tabbableOnly` задан явно для `focusBySelector()` и `createWalker()`?
- [ ] `accept` возвращает `true` для элементов, участвующих в навигации?
- [ ] `wrap` включен только там, где циклический переход нужен?
- [ ] Для `focusBySelector()` передан валидный CSS-селектор?

## Связанные разделы

- @docs/ui/a11y/focus-navigator.md — методы поиска.
- @docs/ui/a11y/focus-navigator-move.md — методы перемещения.
- @docs/ui/a11y/interactivity-checker-focus.md — отличие фокусируемого элемента от доступного по `Tab`.
