---
title: "Системный хайлайтер ui.system.highlighter"
description: "CSS-обводка ui.system.highlighter: класс ui-highlighter, свечение --with-glow, оформление --success и --alert, толщина рамки и CSS-переменные."
ai_summary: "ui.system.highlighter выделяет элемент анимированной градиентной рамкой через класс ui-highlighter и CSS-переменные. Свечение включает --with-glow, схемы задают --success и --alert, толщину — --border-md, --border-lg, --glow-md и --glow-lg. Компонент только показывает выделение."
tags: [bitrix, ui, highlighter, css, javascript]
---

# Системный хайлайтер ui.system.highlighter

## Описание

Системный хайлайтер — CSS-обводка для временного выделения элемента интерфейса. Расширение добавляет анимированную градиентную рамку и при необходимости внешнее свечение.

Хайлайтер используют, когда нужно привлечь внимание к уже существующему блоку: новому элементу, результату действия, важному состоянию или области, с которой пользователь должен продолжить работу.

Расширение `ui.system.highlighter` работает через CSS-классы и CSS-переменные на DOM-элементе. Оно не добавляет и не удаляет классы, не меняет содержимое элемента и не обрабатывает клики.

## Границы

- Покрывает: класс `ui-highlighter`, модификаторы `--with-glow`, `--success`, `--alert`, толщину рамки и переменные `--ui-highlighter-*`.
- Не покрывает: блоки уведомлений, метки статуса, компоненты, создающие разметку.
- Смежное — `@docs/ui/system/alert.md`; компактный статус — `@docs/ui/system/label.md`.

## Параметры

- `ui-highlighter` — базовый класс выделения.
- `--with-glow` — внешнее свечение; после цикла анимации оно плавно скрывается, рамка остается.
- `--success` — зеленая рамка с зеленым переходом.
- `--alert` — оранжевая рамка с желтым переходом.
- `--border-md` — рамка `1px`, `--border-lg` — рамка `2px`.
- `--glow-md` — свечение `1px`, `--glow-lg` — свечение `2px`; работают только вместе с `--with-glow`.
- `--ui-highlighter-radius` — радиус скругления рамки. По умолчанию `29px`.
- `--ui-highlighter-border-size` — толщина рамки. По умолчанию `1px`.
- `--ui-highlighter-glow-size` — толщина свечения. По умолчанию `2px`.
- `--ui-highlighter-animation-duration` — длительность одного оборота градиента. По умолчанию `5s`.
- `--ui-highlighter-iteration-count` — количество оборотов градиента. По умолчанию `2`.

## Пример

```php
\Bitrix\Main\UI\Extension::load('ui.system.highlighter');
```

```html
<div class="task-card ui-highlighter --success --with-glow">
    Задача выполнена
</div>
```

```css
.task-card {
    position: relative;
    border-radius: 12px;
    --ui-highlighter-radius: 12px;
    --ui-highlighter-border-size: 2px;
    --ui-highlighter-glow-size: 4px;
    --ui-highlighter-animation-duration: 3s;
    --ui-highlighter-iteration-count: 3;
}
```

Управление выделением из кода:

```javascript
import { Dom } from 'main.core';

const taskCard = document.querySelector('.task-card');

if (taskCard)
{
    // Показать выделение после действия.
    Dom.addClass(taskCard, ['ui-highlighter', '--with-glow', '--success']);

    setTimeout(() => {
        // Убрать выделение, когда оно больше не нужно.
        Dom.removeClass(taskCard, ['ui-highlighter', '--with-glow', '--success']);
    }, 12000);
}
```

## Антипаттерны

### ❌ Хайлайтер без `position: relative`
```css
/* ПЛОХО */
.task-card { border-radius: 12px; }
```
**Почему плохо:** рамка позиционируется относительно элемента, без `position: relative` она отображается некорректно.
**Как надо:** задавать выделяемому элементу `position: relative`.

### ❌ Свечение внутри контейнера с `overflow: hidden`
```html
<!-- ПЛОХО -->
<div style="overflow: hidden"><div class="card ui-highlighter --with-glow">...</div></div>
```
**Почему плохо:** внешнее свечение обрезается родителем, и выделение выглядит обрубленным.
**Как надо:** учитывать обрезку для карточек, строк таблиц и прокручиваемых контейнеров — переносить свечение внутрь или отказываться от `--with-glow`.

### ❌ Ожидание, что хайлайтер снимется сам
```javascript
// ПЛОХО
Dom.addClass(card, 'ui-highlighter');
```
**Почему плохо:** компонент отвечает только за визуальное выделение; класс останется на элементе навсегда.
**Как надо:** удалять классы через `Dom.removeClass()` после завершения сценария.

## Чек-лист

- [ ] Задан ли выделяемому элементу `position: relative`?
- [ ] Учитывается ли `overflow: hidden` родителя при использовании `--with-glow`?
- [ ] Удаляются ли классы `ui-highlighter` через `Dom.removeClass()` после сценария?
- [ ] Настроены ли переменные `--ui-highlighter-*` под радиус и толщину элемента?
- [ ] Подключено ли расширение `ui.system.highlighter`?

## Связанные разделы

- @docs/ui/system/alert.md — блок уведомления.
- @docs/ui/system/label.md — компактный статус элемента.
