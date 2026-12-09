---
title: "Ошибка и проверка поля ui.forms"
description: "Показ ошибки в ui.forms: модификатор --error на элементе ввода, ui-ctl-label-text-error, классы ui-ctl-warning и ui-ctl-success на контейнере."
ai_summary: "Ошибку показывают на трех уровнях: --error на элементе ввода красит рамку, ui-ctl-label-text-error красит подпись, ui-ctl-warning на ui-ctl-container красит рамку и подсказку ui-ctl-bottom. ui-ctl-success дает зеленый цвет. Классы добавляет и снимает код формы, проверку значения расширение не выполняет."
tags: [bitrix, ui, forms, validation, error, css]
---

# Ошибка и проверка поля ui.forms

## Описание

Ошибку показывают на трех уровнях: на самом поле, на его подписи и на внешнем контейнере. Классы ошибки добавляет и снимает код формы: проверку значения расширение не выполняет.

## Границы

- Покрывает: показ ошибки через модификатор `--error`, класс `ui-ctl-label-text-error`, `ui-ctl-warning` на контейнере и `ui-ctl-success`.
- Не покрывает: цвета и отключенные состояния поля, сборку поля и контейнера.
- Смежное — `@docs/ui/forms/forms-layout.md`, `@docs/ui/forms/forms-appearance.md`.

## Как выбрать

- Если ошибка одного поля — `--error` на `ui-ctl-element`; если нужен текст подсказки — `ui-ctl-warning` на `ui-ctl-container`.
- Если значение прошло проверку — `ui-ctl-success` по тем же правилам, что и ошибка.

## Параметры

- Модификатор `--error` на элементе ввода делает его рамку красной. Модификатор ставят на тот же тег, что и класс `ui-ctl-element`.
- Класс `ui-ctl-label-text-error` на подписи выводит ее красным.
- Класс `ui-ctl-warning` на внешнем контейнере `ui-ctl-container` делает красной и рамку поля, и подсказку `ui-ctl-bottom`. Подсказка теряет курсив, поэтому в ней выводят текст ошибки.
- Класс `ui-ctl-success` работает по тем же правилам, но задает зеленый цвет: рамка и подсказка показывают, что значение прошло проверку.

Класс `ui-ctl-warning` ставят именно на контейнер, а не на обертку `ui-ctl`: подсказка `ui-ctl-bottom` лежит вне обертки, поэтому на обертке класс покрасит только рамку поля.

## Пример

```html
<div class="ui-ctl-container ui-ctl-warning">
    <div class="ui-ctl-top">
        <div class="ui-ctl-title">Электронная почта</div>
    </div>
    <div class="ui-ctl ui-ctl-w100">
        <input type="text" class="ui-ctl-element --error" value="office@">
    </div>
    <div class="ui-ctl-bottom">Укажите адрес в формате name@example.com</div>
</div>
```

## Антипаттерны

### ❌ ui-ctl-warning на обертке вместо контейнера
```html
<!-- ПЛОХО: подсказка останется серой -->
<div class="ui-ctl-container">
    <div class="ui-ctl ui-ctl-warning">
        <input type="text" class="ui-ctl-element" value="office@">
    </div>
    <div class="ui-ctl-bottom">Укажите адрес в формате name@example.com</div>
</div>
```
**Почему плохо:** подсказка `ui-ctl-bottom` лежит вне обертки, поэтому на обертке класс покрасит только рамку поля, а текст ошибки останется обычным.
**Как надо:** ставить `ui-ctl-warning` на `ui-ctl-container`.

### ❌ --error на обертке
```html
<!-- ПЛОХО -->
<div class="ui-ctl --error">
    <input type="text" class="ui-ctl-element">
</div>
```
**Почему плохо:** модификатор `--error` рассчитан на элемент ввода вместе с классом `ui-ctl-element`; на обертке он не покрасит рамку.
**Как надо:** `<input class="ui-ctl-element --error">`.

### ❌ Ожидание проверки значения от расширения
```html
<!-- ПЛОХО: класс есть, проверки нет -->
<input class="ui-ctl-element --error" value="office@">
```
**Почему плохо:** `ui.forms` — только таблица стилей, проверку значения и переключение классов выполняет код формы.
**Как надо:** проверять значение в JavaScript или на сервере и добавлять/снимать классы ошибки самостоятельно.

## Чек-лист

- [ ] `ui-ctl-warning` стоит на `ui-ctl-container`, а не на обертке `ui-ctl`?
- [ ] Модификатор `--error` стоит на элементе ввода вместе с `ui-ctl-element`?
- [ ] Классы ошибки добавляет и снимает код формы?
- [ ] Текст ошибки выведен в `ui-ctl-bottom`?
- [ ] Проверка значения выполняется в JavaScript или на сервере, а не расширением?

## Связанные разделы

- @docs/ui/forms/forms-layout.md — сборка поля и контейнер.
- @docs/ui/forms/forms-appearance.md — цвета и состояния поля.
- @docs/ui/forms/forms-file-checkbox.md — составное поле и его рамка.
