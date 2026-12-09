---
title: "Изоляция содержимого за пределами FocusTrap"
description: "Режим isolateOutside добавляет inert элементам вне ловушки; outsideExceptionSelectors и data-a11y-ignore-inert оставляют часть страницы доступной."
ai_summary: "При isolateOutside: true ловушка добавляет inert всем элементам вне контейнера: они не получают клики и фокус, а скринридер их не читает. outsideExceptionSelectors перечисляет CSS-селекторы исключений, data-a11y-ignore-inert помечает отдельный элемент. При деактивации inert снимается, если атрибут не был задан до активации."
tags: [bitrix, ui, a11y, focus, focus-trap, inert, javascript]
---

# Изоляция содержимого за пределами FocusTrap

## Описание

При `isolateOutside: true` ловушка добавляет атрибут `inert` всем элементам вне контейнера. Элементы вне контейнера не получают клики и фокус, а скринридер исключает их из чтения. Это дополняет удержание фокуса: пользователь не может взаимодействовать с фоновым интерфейсом даже через мышь.

Если часть страницы должна остаться доступной, передайте ее CSS-селектор в `outsideExceptionSelectors`. Селекторы должны быть валидными: если список нельзя обработать, исключения не применятся.

При деактивации атрибут `inert` снимается. Если элемент уже имел `inert` до активации ловушки, он остается `inert` после деактивации.

## Границы

- Покрывает: `isolateOutside`, `outsideExceptionSelectors`, атрибут `data-a11y-ignore-inert` и снятие `inert`.
- Не покрывает: начальный фокус, `restoreFocus`, проверку фокусируемости внутри `inert`.
- Смежное — `@docs/ui/a11y/focus-trap.md`, `@docs/ui/a11y/interactivity-checker-focus.md`.

## Как выбрать

- Подсказки и тултипы показываются поверх окна — перечислить их в `outsideExceptionSelectors`.
- Исключение относится к одному элементу — пометить его `data-a11y-ignore-inert`.
- Фон должен быть недоступен и мышью — включить `isolateOutside: true`.

## Параметры

- `isolateOutside` — `boolean`, по умолчанию `false`. Добавляет `inert` элементам вне контейнера на время активности ловушки.
- `outsideExceptionSelectors` — `string[]`. CSS-селекторы элементов вне контейнера, которые не получают `inert`.
- `data-a11y-ignore-inert` — атрибут элемента. Оставляет элемент без `inert` при обработке соседних элементов.

Для обычных исключений используйте `outsideExceptionSelectors`: этот параметр явно связывает исключение с конкретной ловушкой.

## Пример

```js
import { FocusTrap } from 'ui.a11y';

const container = document.querySelector('#modal');
if (!container)
{
    throw new Error('Modal container was not found.');
}

const trap = new FocusTrap(container, {
    isolateOutside: true,
    // Тултип показывается поверх модального окна, поэтому исключаем его из inert.
    outsideExceptionSelectors: ['#global-tooltip'],
});

trap.activate();
```

## Антипаттерны

### ❌ `inert` на элементах, которые должны оставаться интерактивными
```js
// ПЛОХО: глобальный тултип или выпадающая подсказка окажется вне доступа
const trap = new FocusTrap(container, { isolateOutside: true });
```
**Почему плохо:** элементы вне контейнера перестают получать клики и фокус, а скринридер их не читает. Подсказки и уведомления поверх окна становятся недоступными.
**Как надо:** перечислять такие элементы в `outsideExceptionSelectors` или помечать атрибутом `data-a11y-ignore-inert`.

### ❌ Невалидные селекторы в `outsideExceptionSelectors`

```js
const trap = new FocusTrap(container, {
    isolateOutside: true,
    outsideExceptionSelectors: ['#tooltip['],
});
```
**Почему плохо:** список исключений не обрабатывается, и все внешние элементы получают `inert`.
**Как надо:** передавать валидные CSS-селекторы и проверять сценарий клавиатурой.

### ❌ Ожидание снятия заранее заданного `inert`

```js
// ПЛОХО: элемент уже был inert до активации ловушки
trap.activate();
trap.deactivate();
```
**Почему плохо:** ловушка не снимает `inert`, который был у элемента до активации, поэтому элемент останется недоступным.
**Как надо:** управлять таким `inert` в коде компонента отдельно от ловушки.

## Чек-лист

- [ ] `isolateOutside` включен только для модальных сценариев?
- [ ] `outsideExceptionSelectors` содержит валидные CSS-селекторы?
- [ ] Интерактивные элементы поверх окна не получили `inert`?
- [ ] Сценарий проверен клавиатурой и скринридером?
- [ ] Заранее заданный `inert` не передан ловушке для снятия?

## Связанные разделы

- @docs/ui/a11y/focus-trap.md — жизненный цикл ловушки.
- @docs/ui/a11y/focus-trap-options.md — полный состав параметров.
- @docs/ui/a11y/interactivity-checker-focus.md — учет `inert` при проверке фокуса.
