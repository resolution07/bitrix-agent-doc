---
title: "Иконка через HTML и CSS-переменные"
description: "Вывод иконки ui.icon-set обычным DOM-элементом: классы ui-icon-set и --имя, размер и цвет через --ui-icon-set__icon-size и --ui-icon-set__icon-color."
ai_summary: "Если иконке не нужно управление из JavaScript, подключают CSS-расширение набора и добавляют классы ui-icon-set и --имя-иконки. Размер и цвет задают переменными --ui-icon-set__icon-size и --ui-icon-set__icon-color. Базовый размер — 24px, цвет — var(--ui-color-base-90)."
tags: [bitrix, ui, icons, html, css]
---

# Иконка через HTML и CSS-переменные

## Описание

Если иконка не требует управления из JavaScript, ее выводят обычным DOM-элементом. Подключите CSS-расширение с нужным набором и добавьте классы `ui-icon-set` и `--<имя иконки>`.

Значение из объекта с именами иконок совпадает с CSS-модификатором без начального `--`. Например, `Outline.CHECK_L` соответствует модификатору `--check-l`.

Размер и цвет задаются через CSS-переменные. Базовый размер иконки — `24px`, базовый цвет — `var(--ui-color-base-90)`.

Способ подходит для статичной разметки и шаблонов, где иконка не меняет цвет по состоянию и не настраивается из кода.

## Границы

- Покрывает: вывод иконки элементом с классами `ui-icon-set` и `--<имя>`, переменные `--ui-icon-set__icon-size` и `--ui-icon-set__icon-color`.
- Не покрывает: создание иконки классом `Icon`, наборы и их CSS-расширения.
- Смежное — `@docs/ui/icons/connection.md`, `@docs/ui/icons/icon-sets.md`, `@docs/ui/icons/js-icon.md`.

## Как выбрать

- Если иконка статична и не настраивается из кода — HTML с `ui-icon-set`.
- Если цвет или размер меняются по состоянию — `Icon` из `@docs/ui/icons/js-icon.md`.

## Параметры

- `ui-icon-set` — базовый класс иконки.
- `--<имя иконки>` — модификатор набора, например `--check-l` или `--o-person`.
- `--ui-icon-set__icon-size` — размер иконки, например `32px`.
- `--ui-icon-set__icon-color` — цвет иконки: CSS-цвет или дизайн-токен.

## Пример

```html
<div class="ui-icon-set --check-l"></div>
```

```html
<div
    class="ui-icon-set --o-person"
    style="--ui-icon-set__icon-size: 32px; --ui-icon-set__icon-color: var(--ui-color-base-70);"
></div>
```

Подключение набора из PHP:

```php
\Bitrix\Main\UI\Extension::load('ui.icon-set.outline');
```

## Антипаттерны

### ❌ Значение из объекта как класс
```html
<!-- ПЛОХО -->
<div class="ui-icon-set --Outline.CHECK_L"></div>
```
**Почему плохо:** модификатор строится из CSS-класса набора (`--check-l`), а не из имени константы.
**Как надо:** писать `class="ui-icon-set --check-l"`.

### ❌ Размер и цвет через `font-size` и `color`
```html
<!-- ПЛОХО -->
<div class="ui-icon-set --check-l" style="font-size: 32px; color: red;"></div>
```
**Почему плохо:** иконка рисуется не шрифтом, поэтому свойства не влияют на ее размер и цвет.
**Как надо:** задавать `--ui-icon-set__icon-size` и `--ui-icon-set__icon-color`.

### ❌ Иконка без подключенного набора
```html
<!-- ПЛОХО -->
<div class="ui-icon-set --check-l"></div>
<!-- расширение ui.icon-set.outline не загружено -->
```
**Почему плохо:** классы без CSS набора ничего не рисуют, и пользователь видит пустое место.
**Как надо:** подключать CSS-расширение набора на странице или в шаблоне компонента.

## Чек-лист

- [ ] Класс модификатора записан как `--check-l`, а не как имя константы?
- [ ] Размер и цвет заданы переменными `--ui-icon-set__icon-size` и `--ui-icon-set__icon-color`?
- [ ] CSS-расширение набора подключено на странице или в шаблоне?
- [ ] Иконка не требует управления из JavaScript?

## Связанные разделы

- @docs/ui/icons/connection.md — подключение библиотеки.
- @docs/ui/icons/icon-sets.md — наборы и CSS-расширения.
- @docs/ui/icons/js-icon.md — иконка с управлением из JavaScript.
