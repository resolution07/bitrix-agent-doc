---
title: "Системный чип ui.system.chip: создание"
description: "Компонент Chip расширения ui.system.chip: создание чипа с текстом, размеры ChipSize, иконка, изображение, очистка, выпадающий список и блокировка."
ai_summary: "Chip создают с text, size и design, узел получают через render(). Размеры задает ChipSize (Lg, Md, Sm, Xs), содержимое — icon, image или text. Параметры withClear, dropdown, lock и trimmable управляют правой частью. Компонент не удаляет чип сам."
tags: [bitrix, ui, chip, javascript, system]
---

# Системный чип ui.system.chip: создание

## Описание

Системный чип — компактный элемент интерфейса для короткой текстовой метки, выбранного значения или действия. Чип используют для выбранного значения в фильтре, статуса, участника, категории или действия в ограниченном пространстве.

Основное содержимое чипа — текст, иконка из `ui.icon-set.api.core` или изображение. Дополнительные элементы — иконка очистки, стрелка выпадающего списка и значок блокировки.

В Bitrix Framework за системный чип отвечает расширение `ui.system.chip`. Для Vue используйте отдельное расширение `ui.system.chip.vue`.

## Границы

- Покрывает: `Chip` — `text`, `size` из `ChipSize`, `icon`, `image`, `withClear`, `dropdown`, `lock`, `trimmable`, обработчики `onClick` и `onClear`.
- Не покрывает: варианты `ChipDesign`, методы изменения чипа, чипы внутри поля ввода.
- Смежное — `@docs/ui/system/chip-design.md`; методы — `@docs/ui/system/chip-methods.md`.

## Как выбрать

- Если интерфейс на обычном JavaScript — расширение `ui.system.chip`.
- Если интерфейс на Vue — отдельное расширение `ui.system.chip.vue`.

## Параметры

Содержимое и внешний вид:

- `size` — размер чипа, по умолчанию `ChipSize.Lg`.
- `design` — вариант оформления, по умолчанию `ChipDesign.Outline`.
- `icon` — иконка из `ui.icon-set.api.core`.
- `iconColor` — цвет иконки.
- `iconBackground` — фон области иконки.
- `image` — изображение слева от текста: объект с `src` и `alt`.
- `text` — текст чипа; по умолчанию пустая строка.
- `rounded` — скругление до овальной формы.
- `collapsed` — свернутый режим, текст визуально скрыт.

Правая часть и поведение:

- `withClear` — иконка очистки, очистка обрабатывается через `onClear`.
- `dropdown` — стрелка выпадающего списка.
- `dropdownActive` — активное состояние стрелки, поворот на 180 градусов.
- `lock` — значок блокировки.
- `compact` — ограничение ширины по содержимому, по умолчанию `true`.
- `trimmable` — обрезка длинного текста.
- `onClick` — клик по чипу или `Enter` при фокусе без `Ctrl` и `Cmd`.
- `onClear` — клик по иконке очистки; событие не всплывает до `onClick`.

По умолчанию `withClear`, `dropdown`, `dropdownActive`, `lock` и `trimmable` выключены.

Размеры: `ChipSize.Lg`, `ChipSize.Md`, `ChipSize.Sm`, `ChipSize.Xs`.

## Пример

```js
import { Chip, ChipDesign, ChipSize } from 'ui.system.chip';

const chip = new Chip({
    text: 'Ответственный',
    size: ChipSize.Md,
    design: ChipDesign.Outline,
});

document.getElementById('chip-container').append(chip.render());
```

```php
\Bitrix\Main\UI\Extension::load('ui.system.chip');
```

## Антипаттерны

### ❌ Передача иконки и изображения одновременно
```js
// ПЛОХО
new Chip({ text: 'Иван', icon: Outline.PERSON, image: { src: '/a.png' } });
```
**Почему плохо:** если переданы оба параметра, компонент показывает изображение, а иконка молча игнорируется — оформление расходится с ожиданием.
**Как надо:** выбирать что-то одно: `image` для аватара или `icon` для типа значения.

### ❌ Расчет на блокировку по `lock` или `ChipDesign.Disabled`
```js
// ПЛОХО
new Chip({ text: 'Архив', lock: true, onClick: () => deleteItem() });
```
**Почему плохо:** `lock` и оформление `Disabled` не блокируют обработчики, поэтому клик выполнит действие.
**Как надо:** не передавать `onClick` или проверять доступность внутри обработчика.

## Чек-лист

- [ ] Передается ли что-то одно: `icon` или `image`?
- [ ] Не рассчитывает ли код на `lock` и `ChipDesign.Disabled` как на блокировку действия?
- [ ] Задается ли содержимое параметрами конструктора, а не пересозданием чипа?
- [ ] Подключено ли расширение `ui.system.chip` или `ui.system.chip.vue`?
- [ ] Задан ли `size` из `ChipSize`, если нужен размер не `Lg`?

## Связанные разделы

- @docs/ui/system/chip-design.md — варианты оформления `ChipDesign`.
- @docs/ui/system/chip-methods.md — методы, `getByNode` и Vue-компонент.
- @docs/ui/system/input.md — поле ввода с чипами.
