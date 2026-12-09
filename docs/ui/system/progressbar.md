---
title: "Линейный индикатор ProgressBar"
description: "Класс ProgressBar из ui.progressbar: создание полосы, параметры value, maxValue, size, color, fill, column, собственные цвета и пример обновления."
ai_summary: "ProgressBar создает горизонтальную полосу. Параметры: value и maxValue (по умолчанию 0 и 100), color из ProgressBar.Color, size из ProgressBar.Size или число пикселей, fill — подложка, column — вертикальная раскладка, colorBar и colorTrack — собственные CSS-цвета. renderTo() размещает полосу, update() меняет значение."
tags: [bitrix, ui, progress, progressbar, javascript]
---

# Линейный индикатор ProgressBar

## Описание

`ProgressBar` из `ui.progressbar` создает горизонтальную полосу прогресса. Чтобы вывести полосу, создайте экземпляр с текущим и предельным значением, разместите его методом `renderTo()` и после каждого шага операции передавайте новое значение в `update()`.

```js
import { ProgressBar } from 'ui.progressbar';

const bar = new ProgressBar({
    value: 0,
    maxValue: 40,
    size: ProgressBar.Size.LARGE,
    statusType: ProgressBar.Status.COUNTER,
    textBefore: 'Обработка документов',
});

bar.renderTo(document.getElementById('progress-container'));
bar.update(12);
```

`renderTo()` добавляет индикатор в конец переданного узла и возвращает DOM-узел. Если аргумент не DOM-узел, метод возвращает `null`. `getContainer()` возвращает узел и создает его при первом вызове.

## Границы

- Покрывает: `ProgressBar` — `value`, `maxValue`, `color` из `ProgressBar.Color`, `size`, `fill`, `column`, `colorBar`, `colorTrack`, `renderTo()`.
- Не покрывает: методы изменения, статусы и подписи, круговой индикатор.
- Смежное — `@docs/ui/system/progressbar-methods.md`; статусы — `@docs/ui/system/progressbar-status-labels.md`.

## Как выбрать

- Если нужен свой цвет полосы — `colorBar` и `colorTrack`, подложка `fill` не сработает.
- Если нужен цвет из набора и подложка — `color` вместе с `fill: true`.
- Если нужна вертикальная раскладка — `column: true`.

## Параметры

Заполнение:

- `value` — текущее значение. Конструктор принимает только число, любое другое значение заменяет на `0`. По умолчанию `0`.
- `maxValue` — предельное значение, которому соответствует полностью заполненная полоса. По умолчанию `100`.

Оформление:

- `color` — цвет из `ProgressBar.Color`, по умолчанию `PRIMARY`.
- `size` — толщина из `ProgressBar.Size` или число пикселей, по умолчанию `MEDIUM`.
- `fill` — светлая подложка вокруг полосы в текущем цвете, по умолчанию `false`.
- `column` — вертикальная раскладка, по умолчанию `false`.
- `colorBar` — собственный цвет полосы, любое значение CSS-цвета.
- `colorTrack` — собственный цвет дорожки под полосой.

Статус и подписи: `statusType`, `textBefore`, `textAfter`, `clickAfterCallback`.

Поведение: `infiniteLoading` — бесконечное движение полосы вместо доли выполнения.

Цвет `ProgressBar.Color`: `PRIMARY` (по умолчанию), `SUCCESS`, `WARNING`, `DANGER`, `NONE`. Значение `NONE` класс подставляет сам, когда задан `colorBar` или `colorTrack`.

Толщина `ProgressBar.Size`: `MEDIUM` — 8 px (по умолчанию), `LARGE` — 16 px. Число в параметре `size` задает толщину напрямую: `size: 4` дает 4 px.

## Пример

Собственные цвета полосы и дорожки:

```js
import { ProgressBar } from 'ui.progressbar';

const bar = new ProgressBar({
    value: 30,
    maxValue: 100,
    colorBar: '#00a2e8',
    colorTrack: '#f0f2f5',
});

bar.renderTo(document.getElementById('progress-container'));
```

Вертикальная раскладка:

```js
import { ProgressBar } from 'ui.progressbar';

const bar = new ProgressBar({
    value: 8,
    maxValue: 20,
    column: true,
    fill: true,
    statusType: ProgressBar.Status.PERCENT,
    textBefore: 'Проверка данных',
});

bar.renderTo(document.getElementById('progress-container'));
```

## Антипаттерны

### ❌ Свои цвета вместе с ожиданием подложки fill
```js
// ПЛОХО
const bar = new ProgressBar({
    value: 30,
    colorBar: '#00a2e8',
    fill: true,
});
```
**Почему плохо:** `colorBar` и `colorTrack` отменяют цвет из набора и подложку: класс подставляет `ProgressBar.Color.NONE` и снимает подложку, даже если передан `fill: true`.
**Как надо:** если нужен и свой цвет, и фон вокруг полосы, задавать фон блоку-обертке средствами CSS.

### ❌ Нечисловое значение в value
```js
// ПЛОХО
const bar = new ProgressBar({ value: '12' });
```
**Почему плохо:** конструктор принимает только число, любое другое значение заменяет на `0` — полоса останется пустой.
**Как надо:** приводить значение к числу перед передачей в конструктор или в `update()`.

## Чек-лист

- [ ] Передается ли в `value` число, а не строка?
- [ ] Не ожидается ли `fill` при заданных `colorBar` и `colorTrack`?
- [ ] Задается ли толщина числом, если нужен размер вне набора?
- [ ] Размещается ли полоса через `renderTo()` с проверкой результата на `null`?
- [ ] Передается ли `statusType`, если нужен статус?

## Связанные разделы

- @docs/ui/system/progress-overview.md — выбор индикатора и подключение.
- @docs/ui/system/progressbar-status-labels.md — статусы и подписи полосы.
- @docs/ui/system/progressbar-methods.md — методы и бесконечная загрузка.
- @docs/ui/system/progressround.md — круговой индикатор.
