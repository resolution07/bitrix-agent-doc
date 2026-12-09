---
title: "Фокусируемость и переход по Tab"
description: "Разница между isFocusable и isTabbable в InteractivityChecker: tabindex=-1, inert, видимость и выбор метода под сценарий."
ai_summary: "isFocusable возвращает true, если элемент в DOM, видим, не внутри inert и может получить фокус. isTabbable дополнительно требует участие в обычном переходе по Tab. Элемент с tabindex=-1 фокусируется из кода, но пропускается Tab. Перед focus() используют isFocusable, для клавиатурного обхода — isTabbable."
tags: [bitrix, ui, a11y, focus, interactivity-checker, tabindex, javascript]
---

# Фокусируемость и переход по Tab

## Описание

Элемент с `tabindex="-1"` может получить фокус программно, но не участвует в обычном переходе по `Tab`. Поэтому `InteractivityChecker` разделяет две проверки: `isFocusable()` и `isTabbable()`.

Выбирайте метод по сценарию:

- `isFocusable()` — если планируете вызвать `focus()` из кода;
- `isTabbable()` — если нужно проверить доступность элемента для клавиатурного обхода.

## Границы

- Покрывает: `isFocusable()` и `isTabbable()`, разницу `tabindex="-1"` и учет `inert`.
- Не покрывает: `isDisabled()`, `isVisible()`, `hasNegativeTabIndex()`, перемещение фокуса.
- Смежное — `@docs/ui/a11y/interactivity-checker.md`, `@docs/ui/a11y/focus-trap-isolate.md`.

## Как выбрать

- Планируется программный `focus()` — `isFocusable()`.
- Нужен обычный обход по `Tab` — `isTabbable()`.
- Элемент может быть в изолированной области — `isFocusable()` учитывает `inert`.

## Параметры

- `isFocusable(element)` — возвращает `true`, если элемент подходит для фокуса, находится в DOM, видим и не расположен внутри контейнера с атрибутом `inert`.
- `isTabbable(element)` — возвращает `true`, если элемент может получить фокус и доступен в обычном переходе по `Tab`.

Обе проверки не вызывают `focus()` и не меняют атрибуты элемента. `isTabbable()` не меняет `tabindex`.

## Пример

```js
import { InteractivityChecker } from 'ui.a11y';

const panel = document.querySelector('#details-panel');
if (!panel)
{
    throw new Error('Details panel was not found.');
}

panel.setAttribute('tabindex', '-1');

const canFocusFromCode = InteractivityChecker.isFocusable(panel);
const canReachByTab = InteractivityChecker.isTabbable(panel);
```

В этом примере:

- `canFocusFromCode` будет `true`, если панель находится в DOM и видима;
- `canReachByTab` будет `false`, потому что отрицательный `tabindex` исключает элемент из обычной последовательности `Tab`.

Проверка с учетом `inert`:

```js
import { InteractivityChecker } from 'ui.a11y';

const target = document.querySelector('#menu-item');
if (!target)
{
    throw new Error('Menu item was not found.');
}

if (InteractivityChecker.isVisible(target) && InteractivityChecker.isFocusable(target))
{
    target.focus();
}
```

Метод `isFocusable()` возвращает `false`, если элемент находится внутри предка с атрибутом `inert`. Такой элемент не должен получать фокус, пока внешняя область интерфейса изолирована.

## Антипаттерны

### ❌ Проверка `isTabbable()` перед программным `focus()`
```js
// ПЛОХО: панель с tabindex=-1 не пройдет проверку, хотя фокус возможен
if (InteractivityChecker.isTabbable(panel))
{
    panel.focus();
}
```
**Почему плохо:** `isTabbable()` проверяет обычный переход по `Tab`, а не возможность программного фокуса. Панели и контейнеры с `tabindex="-1"` не попадут в условие.
**Как надо:** использовать `isFocusable()`.

### ❌ Проверка `isFocusable()` для клавиатурного обхода

```js
if (InteractivityChecker.isFocusable(menuItem))
{
    enableTabNavigation(menuItem);
}
```
**Почему плохо:** элемент с `tabindex="-1"` пройдет проверку, но пользователь не сможет добраться до него клавишей `Tab`.
**Как надо:** использовать `isTabbable()`.

### ❌ Игнорирование `inert`

```js
if (!target.hasAttribute('disabled'))
{
    target.focus();
}
```
**Почему плохо:** элемент внутри изолированной области кажется фокусируемым по атрибутам, но фактически недоступен.
**Как надо:** вызывать `isFocusable()`: метод учитывает предков с `inert`.

## Чек-лист

- [ ] Перед `focus()` вызывается `isFocusable()`, а не `isTabbable()`?
- [ ] Для клавиатурного обхода используется `isTabbable()`?
- [ ] Элемент с `tabindex="-1"` не проверяется через `isTabbable()` как фокусируемый?
- [ ] Учтены предки с атрибутом `inert`?
- [ ] Проверки не вызывают `focus()` и не меняют атрибуты?

## Связанные разделы

- @docs/ui/a11y/interactivity-checker.md — обзор и контракты методов.
- @docs/ui/a11y/interactivity-checker-state.md — `disabled`, видимость и `tabindex`.
- @docs/ui/a11y/focus-trap-isolate.md — изоляция через `inert`.
