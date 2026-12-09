---
title: "Начальный фокус и границы FocusTrap"
description: "FocusTrap выбирает начальный элемент через initialFocus и forceInitialFocus, а startBoundary и endBoundary задают переходы на краях контейнера."
ai_summary: "initialFocus принимает true, first-tabbable, container, CSS-селектор, false, функцию или массив кандидатов. Если фокус уже внутри контейнера, значение не применяется без forceInitialFocus: true. Если ни один кандидат не подошел, фокус переходит на контейнер с tabindex=-1. Внутри ловушки фокус двигают методами focusFirst, focusNext, focusBySelector и applyInitialFocus."
tags: [bitrix, ui, a11y, focus, focus-trap, initial-focus, javascript]
---

# Начальный фокус и границы FocusTrap

## Описание

Параметр `initialFocus` определяет, какой элемент получит фокус при вызове `activate()`. Он принимает одно значение или массив значений — ловушка перебирает кандидатов по порядку и устанавливает фокус на первом подходящем.

Если фокус уже находится внутри контейнера, `initialFocus` не применяется. Чтобы проигнорировать текущий фокус и все равно выполнить `initialFocus`, передайте `forceInitialFocus: true`.

Если в `initialFocus` передан CSS-селектор, используйте валидный селектор. Если селектор валидный, но элемент не найден или не может получить фокус, ловушка переходит к следующему кандидату.

## Границы

- Покрывает: `initialFocus`, `forceInitialFocus`, `startBoundary`, `endBoundary`, методы `applyInitialFocus()` и `focus*()` ловушки.
- Не покрывает: `restoreFocus`, изоляцию через `inert`, жизненный цикл ловушки.
- Смежное — `@docs/ui/a11y/focus-trap.md`, `@docs/ui/a11y/focus-trap-options.md`.

## Как выбрать

- Элемент важен всегда, даже при фокусе внутри контейнера — `forceInitialFocus: true`.
- Нужен запасной вариант — передавать массив кандидатов в `initialFocus`.
- Фокус не должен перемещаться при активации — `initialFocus: false`.

## Параметры

#|
|| **Значение** | **Поведение** ||
|| `true` или `'first-tabbable'` | Фокус на первом элементе внутри контейнера, доступном для перехода по `Tab`. Поведение по умолчанию ||
|| `'container'` | Фокус на самом контейнере ||
|| CSS-селектор | Фокус на первом элементе, совпадающем с селектором ||
|| `false` | Фокус не перемещается при активации ||
|| Функция | Фокус на элементе, который возвращает функция, если он доступен для фокуса ||
|#

Если ни один кандидат не подошел или в контейнере нет элементов, доступных для перехода по `Tab`, фокус перемещается на сам контейнер. В этом случае `FocusTrap` добавляет контейнеру `tabindex="-1"`, если атрибут не был задан.

Границы `startBoundary` и `endBoundary` задают элемент, который получает фокус при `Shift+Tab` на первом элементе и `Tab` на последнем. Элемент должен быть доступен для фокуса; иначе фокус переходит на последний или первый элемент контейнера.

## Пример

```js
import { FocusTrap } from 'ui.a11y';

const container = document.querySelector('#dialog');
if (!container)
{
    throw new Error('Dialog container was not found.');
}

const trap = new FocusTrap(container, {
    // Попробовать сфокусировать кнопку подтверждения,
    // если ее нет — первый элемент, доступный для перехода по `Tab`.
    initialFocus: ['#confirm-button', true],
});

trap.activate();
```

### Перемещение фокуса из кода

#|
|| **Метод** | **Описание** | **Возвращает** ||
|| `focusFirst(options?)` | Фокус на первый элемент, доступный для перехода по `Tab` | <code>HTMLElement &#124; null</code> ||
|| `focusLast(options?)` | Фокус на последний такой элемент | <code>HTMLElement &#124; null</code> ||
|| `focusNext(options?)` | Фокус на следующий элемент относительно текущего | <code>HTMLElement &#124; null</code> ||
|| `focusPrevious(options?)` | Фокус на предыдущий элемент относительно текущего | <code>HTMLElement &#124; null</code> ||
|| `focusContainer(options?)` | Фокус на контейнер | `HTMLElement` ||
|| `focusBySelector(selector, options?)` | Фокус на первый элемент по CSS-селектору внутри контейнера | <code>HTMLElement &#124; null</code> ||
|| `applyInitialFocus()` | Применяет логику `initialFocus` вручную | — ||
|#

Все методы принимают необязательный объект `FocusNavigatorOptions`. Его `preventScroll` управляет только конкретным вызовом и не связан с одноименным параметром конструктора.

## Антипаттерны

### ❌ `initialFocus` на заблокированную кнопку
```js
// ПЛОХО: кнопка может быть disabled
const trap = new FocusTrap(container, { initialFocus: '#submit' });
```
**Почему плохо:** ловушка не сможет сфокусировать элемент и перейдет к следующему кандидату или контейнеру — фокус окажется не там, где ожидает разработчик.
**Как надо:** передавать массив кандидатов и проверять фокусируемость через `InteractivityChecker.isFocusable()`.

### ❌ Расчет на `initialFocus` при уже установленном фокусе

```js
const trap = new FocusTrap(container, { initialFocus: '#confirm-button' });
```
**Почему плохо:** если фокус уже внутри контейнера, `initialFocus` не выполняется.
**Как надо:** передавать `forceInitialFocus: true`, когда начальный элемент важен всегда.

## Чек-лист

- [ ] `initialFocus` указывает на элемент, доступный для фокуса?
- [ ] Для необязательного элемента передан массив кандидатов?
- [ ] `forceInitialFocus` не включен без необходимости?
- [ ] CSS-селектор в `initialFocus` валиден?
- [ ] Границы `startBoundary` и `endBoundary` указывают на фокусируемые элементы?

## Связанные разделы

- @docs/ui/a11y/focus-trap.md — жизненный цикл ловушки.
- @docs/ui/a11y/focus-trap-options.md — полный состав параметров.
- @docs/ui/a11y/focus-trap-restore-focus.md — возврат фокуса.
- @docs/ui/a11y/interactivity-checker-focus.md — проверка фокусируемости элемента.
