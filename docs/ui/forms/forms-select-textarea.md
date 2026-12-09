---
title: "Список, textarea и дата в ui.forms"
description: "Типы полей ui.forms: ui-ctl-dropdown для select, ui-ctl-multiple-select и ui-ctl-finer, ui-ctl-textarea с классами resize, ui-ctl-date, time и datetime."
ai_summary: "Список собирают из select, иконки ui-ctl-icon-angle и класса ui-ctl-dropdown. ui-ctl-multiple-select рассчитан на select multiple, ui-ctl-finer показывает выбранные значения метками. ui-ctl-textarea задает обертку textarea шириной 491 px, resize ограничивают ui-ctl-no-resize, resize-y и resize-x. Дата и время используют ui-ctl-date, ui-ctl-time, ui-ctl-datetime."
tags: [bitrix, ui, forms, select, textarea, date, css]
---

# Список, textarea и дата в ui.forms

## Описание

Для каждого типа поля расширение задает свою обертку. Она меняет высоту, ширину и внутреннюю раскладку, а элемент ввода остается обычным HTML-тегом.

## Границы

- Покрывает: обертки `ui-ctl-dropdown`, `ui-ctl-multiple-select`, `ui-ctl-finer`, `ui-ctl-textarea`, `ui-ctl-date`, `ui-ctl-time`, `ui-ctl-datetime`.
- Не покрывает: сборку поля, файл и флажки, выпадающий список `ui.select`.
- Смежное — `@docs/ui/forms/forms-layout.md`, `@docs/ui/forms/forms-file-checkbox.md`.

## Как выбрать

- Если список строится на серверной разметке — `select` с `ui-ctl-dropdown`; если меню из JavaScript — `@docs/ui/controls/select.md`.
- Если выбранные значения показывают метками — `ui-ctl-finer`; если обычный множественный выбор — `ui-ctl-multiple-select`.

## Параметры

Список: поле собирают из тега `select` и иконки со стрелкой `ui-ctl-icon-angle`; класс `ui-ctl-dropdown` на обертке отмечает поле как список. Собственных правил у `ui-ctl-dropdown` в `ui.forms` нет — класс нужен как метка типа для стилей модулей и компонентов. Если список нужно создать из JavaScript и открывать собственным меню, используют `ui.select`.

Множественный выбор: `ui-ctl-multiple-select` рассчитан на `select` с атрибутом `multiple`. Обертка получает высоту в три стандартных размера поля, а список значений прокручивается. Класс `ui-ctl-finer` задает поле, которое показывает выбранные значения метками; элемент ввода должен быть `div`, а каждую метку оформляет `ui-ctl-option-selected`.

Многострочное поле: `ui-ctl-textarea` задает обертку для `textarea` шириной 491 пиксель и высотой в три стандартных размера; с `ui-ctl-sm` ширина уменьшается до 292 пикселей. Изменение размера ограничивают `ui-ctl-no-resize`, `ui-ctl-resize-y` и `ui-ctl-resize-x`.

Дата и время: три обертки с подобранной шириной — `ui-ctl-date`, `ui-ctl-time`, `ui-ctl-datetime`. В этих полях `ui-ctl-before-icon` и `ui-ctl-after-icon` дополнительно расширяют обертку на размер иконки, поэтому календарь не сокращает место под значение.

## Пример

```html
<div class="ui-ctl ui-ctl-after-icon ui-ctl-dropdown">
    <div class="ui-ctl-after ui-ctl-icon-angle"></div>
    <select class="ui-ctl-element">
        <option value="1">Новая</option>
        <option value="2">В работе</option>
    </select>
</div>
```

```html
<div class="ui-ctl ui-ctl-multiple-select ui-ctl-w100">
    <select class="ui-ctl-element" multiple>
        <option value="1">Звонок</option>
        <option value="2">Письмо</option>
        <option value="3">Встреча</option>
    </select>
</div>
```

```html
<div class="ui-ctl ui-ctl-textarea ui-ctl-no-resize ui-ctl-w100">
    <textarea class="ui-ctl-element" placeholder="Комментарий"></textarea>
</div>
```

```html
<div class="ui-ctl ui-ctl-before-icon ui-ctl-datetime">
    <div class="ui-ctl-before ui-ctl-icon-calendar"></div>
    <input type="text" class="ui-ctl-element" value="02.09.2026 12:00">
</div>
```

## Антипаттерны

### ❌ Ожидание календаря от класса ui-ctl-datetime
```html
<!-- ПЛОХО: календарь по клику не откроется -->
<div class="ui-ctl ui-ctl-datetime">
    <input type="text" class="ui-ctl-element">
</div>
```
**Почему плохо:** расширение не открывает календарь по клику: обработчик и сам календарь подключает разработчик, класс задает только обертку.
**Как надо:** подключать календарь и его обработчик отдельно, например компонентом выбора даты.

### ❌ textarea без обертки ui-ctl-textarea
```html
<!-- ПЛОХО -->
<div class="ui-ctl">
    <textarea class="ui-ctl-element"></textarea>
</div>
```
**Почему плохо:** обертка типа задает многострочному полю ширину 491 пиксель и высоту в три размера; без нее поле получит размеры обычного однострочного ввода.
**Как надо:** добавлять `ui-ctl-textarea` на обертку и при необходимости `ui-ctl-w100`.

### ❌ multiple-select без класса обертки
```html
<!-- ПЛОХО -->
<select class="ui-ctl-element" multiple>
```
**Почему плохо:** без `ui-ctl-multiple-select` обертка не получит высоту в три размера и прокрутку списка значений.
**Как надо:** оборачивать в `<div class="ui-ctl ui-ctl-multiple-select">`.

## Чек-лист

- [ ] Многострочное поле обернуто в `ui-ctl-textarea`?
- [ ] Множественный выбор обернут в `ui-ctl-multiple-select`?
- [ ] Календарь и его обработчик подключены отдельно от класса `ui-ctl-datetime`?
- [ ] Для ограничения изменения размера выбран `ui-ctl-no-resize`, `ui-ctl-resize-y` или `ui-ctl-resize-x`?

## Связанные разделы

- @docs/ui/forms/forms-layout.md — сборка поля.
- @docs/ui/forms/forms-file-checkbox.md — файл, флажки и составное поле.
- @docs/ui/controls/select.md — выпадающий список `ui.select`.
