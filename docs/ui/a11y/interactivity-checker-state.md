---
title: "Состояние элемента: disabled, видимость, tabindex"
description: "Методы isDisabled, isVisible и hasNegativeTabIndex проверяют состояние DOM-элемента перед действием и не меняют страницу."
ai_summary: "isDisabled возвращает true для disabled и aria-disabled=true, при этом aria-disabled не исключает элемент из фокуса. isVisible проверяет подключение к DOM и видимость, включая скрытую геометрию, visibility hidden и opacity 0. hasNegativeTabIndex проверяет только атрибут tabindex и не определяет видимость или фокусируемость."
tags: [bitrix, ui, a11y, interactivity-checker, disabled, visibility, tabindex]
---

# Состояние элемента: disabled, видимость, tabindex

## Описание

Три метода `InteractivityChecker` проверяют отдельные состояния DOM-элемента. Они не заменяют друг друга: каждый отвечает только за свое условие и не меняет атрибуты или стили страницы.

## Границы

- Покрывает: `isDisabled()`, `isVisible()`, `hasNegativeTabIndex()` и их ограничения.
- Не покрывает: `isFocusable()`, `isTabbable()`, изоляцию через `inert`.
- Смежное — `@docs/ui/a11y/interactivity-checker.md`, `@docs/ui/a11y/interactivity-checker-focus.md`.

## Как выбрать

- Нужно заблокировать действие — `isDisabled()`, учитывая `aria-disabled`.
- Нужно проверить показ элемента — `isVisible()`.
- Нужно понять назначение `tabindex` — `hasNegativeTabIndex()`, не удаляя атрибут.

## Параметры

- `isDisabled(element)` — возвращает `true`, если у элемента есть атрибут `disabled` или `aria-disabled="true"`.
- `isVisible(element)` — возвращает `true`, если элемент находится в DOM и видим на странице.
- `hasNegativeTabIndex(element)` — возвращает `true`, если у элемента задан отрицательный `tabindex`.

## Пример

Проверка отключенного состояния:

```js
import { InteractivityChecker } from 'ui.a11y';

const saveButton = document.querySelector('#save-button');
if (!saveButton)
{
    throw new Error('Save button was not found.');
}

if (!InteractivityChecker.isDisabled(saveButton))
{
    saveButton.click();
}
```

Метод `isDisabled()` возвращает `true` для `aria-disabled="true"`. Значение `aria-disabled="false"` не считается отключенным состоянием. Метод `isFocusable()` может вернуть `true`, потому что ARIA-состояние само по себе не исключает элемент из фокуса.

Проверка видимости:

```js
import { InteractivityChecker } from 'ui.a11y';

const popup = document.querySelector('#help-popup');
if (!popup)
{
    throw new Error('Help popup was not found.');
}

if (InteractivityChecker.isVisible(popup))
{
    popup.setAttribute('aria-live', 'polite');
}
```

Метод `isVisible()` возвращает `false`, если элемент не подключен к DOM или скрыт. Например, скрытым считается элемент без видимой геометрии, с `visibility: hidden` или с `opacity: 0` в браузерах, где доступна такая проверка.

Проверка отрицательного `tabindex`:

```js
import { InteractivityChecker } from 'ui.a11y';

const closeButton = document.querySelector('#close-button');
if (!closeButton)
{
    throw new Error('Close button was not found.');
}

if (InteractivityChecker.hasNegativeTabIndex(closeButton))
{
    closeButton.removeAttribute('tabindex');
}
```

## Антипаттерны

### ❌ Удаление `tabindex` без понимания роли элемента
```js
// ПЛОХО: контейнер панели получит обычный Tab-переход
if (InteractivityChecker.hasNegativeTabIndex(panel))
{
    panel.removeAttribute('tabindex');
}
```
**Почему плохо:** `tabindex="-1"` часто задан намеренно — для контейнера, который фокусируется только из кода. Удаление атрибута добавляет его в последовательность `Tab` и ломает порядок обхода.
**Как надо:** убирать отрицательный `tabindex` только у элементов, которые действительно должны быть доступны по `Tab`.

### ❌ Проверка видимости вместо фокусируемости

```js
if (InteractivityChecker.isVisible(element))
{
    element.focus();
}
```
**Почему плохо:** видимый элемент может быть отключен или находиться внутри `inert`.
**Как надо:** для `focus()` дополнительно вызывать `isFocusable()`.

### ❌ Трактовка `aria-disabled="true"` как запрета фокуса

```js
element.setAttribute('aria-disabled', 'true');
element.setAttribute('tabindex', '-1');
```
**Почему плохо:** ARIA-состояние не убирает элемент из последовательности `Tab`; скринридер должен сообщить о недоступности, но фокус на элементе допустим.
**Как надо:** блокировать действие по `isDisabled()`, а не пытаться исключить элемент из фокуса.

## Чек-лист

- [ ] `aria-disabled="true"` трактуется как запрет действия, а не фокуса?
- [ ] `isVisible()` не используется как замена `isFocusable()`?
- [ ] `tabindex="-1"` не удаляется у контейнеров без проверки роли?
- [ ] Учтено, что `hasNegativeTabIndex()` не определяет видимость?
- [ ] Методы вызываются с существующим элементом, а не с `null`?

## Связанные разделы

- @docs/ui/a11y/interactivity-checker.md — обзор методов.
- @docs/ui/a11y/interactivity-checker-focus.md — `isFocusable()` и `isTabbable()`.
- @docs/ui/a11y/focus-trap-isolate.md — `inert` и доступность.
