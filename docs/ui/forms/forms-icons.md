---
title: "Иконки в поле ui.forms"
description: "Иконки ui.forms: классы положения before и after, отступы ui-ctl-before-icon, набор search, calendar, clear и значки объектов CRM."
ai_summary: "Иконку размещают отдельным элементом внутри ui-ctl: ui-ctl-before слева, ui-ctl-after справа, ext-варианты для второй иконки. Классы ui-ctl-before-icon и ui-ctl-after-icon освобождают место, иначе иконка перекрывает текст. Набор включает search, clear, angle, calendar, clock, phone, mail и значки CRM. Клики иконка пропускает к полю, кроме button, a и ui-ctl-icon-btn."
tags: [bitrix, ui, forms, css, icons, ui-ctl]
---

# Иконки в поле ui.forms

## Описание

Иконку размещают в отдельном элементе внутри обертки `ui-ctl`. Место элемента задает один класс, изображение — второй. Одного класса положения недостаточно: иконка выводится поверх поля и перекрывает текст, поэтому на обертку добавляют класс отступа.

## Границы

- Покрывает: иконки внутри поля `ui.forms` — классы положения `ui-ctl-before` и `ui-ctl-after`, отступы `ui-ctl-before-icon`, набор изображений и значки CRM.
- Не покрывает: наборы иконок `ui.icon-set`, сборку поля и его цвета.
- Смежное — `@docs/ui/forms/forms-layout.md`, `@docs/ui/icons/icon-sets.md`.

## Как выбрать

- Если иконка должна принимать клик — `button`, `a` или класс `ui-ctl-icon-btn`; если декоративная — `div`.
- Если нужны две иконки на одной стороне — `ui-ctl-ext-before` или `ui-ctl-ext-after`.

## Параметры

- `ui-ctl-before` — иконка у левого края поля;
- `ui-ctl-after` — иконка у правого края поля;
- `ui-ctl-ext-before` и `ui-ctl-ext-after` — вторая иконка на той же стороне;
- `ui-ctl-before-icon` и `ui-ctl-after-icon` — увеличивают внутренний отступ поля со своей стороны;
- `ui-ctl-ext-before-icon` и `ui-ctl-ext-after-icon` — отступ для второй иконки;
- `ui-ctl-icon-border` — вертикальная линия у правого края, отделяет служебную область от текста;
- `ui-ctl-icon-btn` — делает иконку кликабельной на любом теге.

Порядок двух иконок на одной стороне различается. Слева у края поля стоит `ui-ctl-before`, а `ui-ctl-ext-before` сдвигается внутрь. Справа наоборот: у края стоит `ui-ctl-ext-after`, а `ui-ctl-after` сдвигается внутрь.

Набор изображений: `ui-ctl-icon-search` (лупа), `ui-ctl-icon-clear` (крестик очистки), `ui-ctl-icon-close-special` (крестик в круге), `ui-ctl-icon-angle` и `ui-ctl-icon-arrow-down` (стрелка вниз), `ui-ctl-icon-forward`, `ui-ctl-icon-change`, `ui-ctl-icon-dots`, `ui-ctl-icon-loader`, `ui-ctl-icon-calendar`, `ui-ctl-icon-calendar-dot`, `ui-ctl-icon-clock`, `ui-ctl-icon-phone`, `ui-ctl-icon-mail`, `ui-ctl-icon-location`, `ui-ctl-icon-chain`, `ui-ctl-icon-unchain`.

Значки объектов CRM: `ui-ctl-icon-crm-contact`, `ui-ctl-icon-crm-lead`, `ui-ctl-icon-crm-deal`, `ui-ctl-icon-crm-company`, `ui-ctl-icon-crm-dynamic`.

## Пример

```html
<div class="ui-ctl ui-ctl-before-icon ui-ctl-after-icon">
    <div class="ui-ctl-before ui-ctl-icon-search"></div>
    <input type="text" class="ui-ctl-element" placeholder="Поиск">
    <button type="button" class="ui-ctl-after ui-ctl-icon-clear"></button>
</div>
```

## Антипаттерны

### ❌ Иконка очистки в div
```html
<!-- ПЛОХО: курсор-указатель есть, клик не работает -->
<div class="ui-ctl ui-ctl-after-icon">
    <input type="text" class="ui-ctl-element">
    <div class="ui-ctl-after ui-ctl-icon-clear"></div>
</div>
```
**Почему плохо:** класс `ui-ctl-icon-clear` меняет курсор на указатель, но сам клики не включает. Иконка не принимает клики и пропускает их к полю, поэтому пользователь увидит указатель, а обработчик не сработает.
**Как надо:** размещать иконку очистки в теге `button` или `a` либо добавлять класс `ui-ctl-icon-btn`.

### ❌ Иконка без класса отступа
```html
<!-- ПЛОХО: иконка перекрывает текст -->
<div class="ui-ctl">
    <div class="ui-ctl-before ui-ctl-icon-search"></div>
    <input type="text" class="ui-ctl-element">
</div>
```
**Почему плохо:** класс положения выводит иконку поверх поля, и она перекрывает начало текста.
**Как надо:** добавлять на обертку `ui-ctl-before-icon` или `ui-ctl-after-icon` (для второй иконки — `ui-ctl-ext-*`).

### ❌ Переопределение отступов иконки своим селектором
```css
/* ПЛОХО */
.ui-ctl { padding-left: 8px; }
```
**Почему плохо:** классы `ui-ctl-before-icon`, `ui-ctl-after-icon` и `ext`-варианты объявлены с `!important`, поэтому боковые отступы поля своим селектором не перебить.
**Как надо:** задавать отступ через предусмотренные классы и переменные, а не переопределять padding.

## Чек-лист

- [ ] На обертке есть класс отступа `ui-ctl-before-icon` или `ui-ctl-after-icon`?
- [ ] Иконка очистки лежит в `button`/`a` или имеет класс `ui-ctl-icon-btn`?
- [ ] Порядок двух иконок на одной стороне соответствует правилам расширения?
- [ ] Боковые отступы поля не переопределяются своим селектором?

## Связанные разделы

- @docs/ui/forms/forms-layout.md — сборка поля.
- @docs/ui/forms/forms-appearance.md — цвета и форма поля.
- @docs/ui/icons/icon-sets.md — наборы иконок Bitrix Framework.
