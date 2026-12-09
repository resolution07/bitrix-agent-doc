---
title: "Проверка интерактивности InteractivityChecker"
description: "InteractivityChecker из ui.a11y проверяет disabled, видимость, tabindex, фокусируемость и доступность элемента при переходе по Tab."
ai_summary: "InteractivityChecker — статический класс ui.a11y для проверки состояния DOM-элемента. isDisabled учитывает disabled и aria-disabled, isVisible — подключение к DOM и видимость, hasNegativeTabIndex — атрибут tabindex, isFocusable — возможность получить фокус, isTabbable — участие в переходе по Tab. Методы возвращают boolean и не меняют страницу."
tags: [bitrix, ui, a11y, interactivity-checker, focus, javascript]
---

# Проверка интерактивности InteractivityChecker

## Описание

`InteractivityChecker` проверяет состояние DOM-элемента перед сценариями фокуса: отключен ли он, видим ли на странице, может ли получить фокус и участвует ли в обычном переходе по `Tab`. Используйте его перед вызовом `focus()`, настройкой навигации или выбором элемента для восстановления фокуса.

Методы `InteractivityChecker` ожидают DOM-элемент, возвращают `boolean` и не меняют состояние страницы. Если вы получаете элемент через `querySelector()`, сначала обработайте ситуацию, когда элемент не найден, и не передавайте `null` в метод проверки.

## Границы

- Покрывает: статический `InteractivityChecker` — `isDisabled()`, `isVisible()`, `hasNegativeTabIndex()`, `isFocusable()`, `isTabbable()`.
- Не покрывает: подробности проверки фокуса и состояния, перемещение фокуса.
- Смежное — `@docs/ui/a11y/interactivity-checker-state.md`, `@docs/ui/a11y/interactivity-checker-focus.md`.

## Как выбрать

- Перед `focus()` — `isFocusable()`; для обхода по `Tab` — `isTabbable()`.
- Нужна проверка состояния — `isDisabled()`, `isVisible()` или `hasNegativeTabIndex()`.

## Параметры

#|
|| **Метод** | **Параметры** | **Результат** | **Что учитывает** ||
|| `isDisabled(element)` | `element` — DOM-элемент | `boolean` | Учитывает `disabled` и `aria-disabled="true"`. Не меняет атрибуты элемента ||
|| `isVisible(element)` | `element` — DOM-элемент | `boolean` | Проверяет подключение к DOM и видимость на странице ||
|| `hasNegativeTabIndex(element)` | `element` — DOM-элемент | `boolean` | Проверяет только атрибут `tabindex`. Не определяет видимость и фокусируемость ||
|| `isFocusable(element)` | `element` — DOM-элемент | `boolean` | Проверяет, может ли элемент получить фокус программно или через клавиатурный сценарий. Не вызывает `focus()` ||
|| `isTabbable(element)` | `element` — DOM-элемент | `boolean` | Проверяет, может ли элемент участвовать в обычном переходе по `Tab` ||
|#

Используйте результат проверки перед действием: вызовом `focus()`, `click()`, изменением ARIA-атрибутов или выбором элемента для навигации.

## Пример

```js
import { InteractivityChecker } from 'ui.a11y';

const submitButton = document.querySelector('#submit-button');
if (!submitButton)
{
    throw new Error('Submit button was not found.');
}

if (InteractivityChecker.isFocusable(submitButton))
{
    submitButton.focus({ preventScroll: true });
}
```

### Ограничения проверок

- Отключенное состояние определяет `isDisabled()`, но `aria-disabled="true"` само по себе не исключает элемент из фокуса.
- Видимость определяет `isVisible()`, но этот метод не проверяет доступность для фокуса.
- Отрицательный `tabindex` проверяет `hasNegativeTabIndex()`, но метод не гарантирует, что элемент находится в DOM.
- Перед программным вызовом `focus()` используйте `isFocusable()`.
- Для проверки обычного перехода по `Tab` используйте `isTabbable()`.

## Антипаттерны

### ❌ Передача `null` в метод проверки
```js
// ПЛОХО: элемент может отсутствовать
if (InteractivityChecker.isFocusable(document.querySelector('#save')))
{
    save.focus();
}
```
**Почему плохо:** методы ожидают DOM-элемент; `null` приводит к ошибке вместо понятной ветки сценария.
**Как надо:** проверять результат `querySelector()` и обрабатывать отсутствие элемента.

### ❌ Замена проверки фокусируемости проверкой видимости

```js
if (InteractivityChecker.isVisible(button))
{
    button.focus();
}
```
**Почему плохо:** видимый элемент может быть `inert`, отключен или не входить в последовательность `Tab`.
**Как надо:** для `focus()` использовать `isFocusable()`, для клавиатурного обхода — `isTabbable()`.

## Чек-лист

- [ ] Метод выбран по сценарию: фокус или обход по `Tab`?
- [ ] В проверку не передается `null` из `querySelector()`?
- [ ] `isVisible()` не заменяет проверку фокусируемости?
- [ ] Методы не меняют атрибуты и состояние страницы?
- [ ] Учтено, что `aria-disabled` не исключает элемент из фокуса?

## Связанные разделы

- @docs/ui/a11y/interactivity-checker-state.md — `disabled`, видимость и `tabindex`.
- @docs/ui/a11y/interactivity-checker-focus.md — фокусируемость и переход по `Tab`.
- @docs/ui/a11y/focus-navigator-move.md — перемещение фокуса.
