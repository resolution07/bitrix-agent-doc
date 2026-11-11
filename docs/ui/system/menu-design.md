---
title: "Оформление системного меню: пункты, секции, заголовок"
description: "Значения MenuItemDesign для пунктов ui.system.menu, оформление секций MenuSectionDesign, заголовок richHeader с MenuRichHeaderDesign и группировка пунктов."
ai_summary: "MenuItemDesign задает цвет текста и иконок пункта: Default, Accent1, Accent2, Alert, Copilot, Disabled. MenuSectionDesign оформляет заголовки секций, MenuRichHeaderDesign — верхний блок. Секции связываются с пунктами через code и sectionCode."
tags: [bitrix, ui, menu, design, javascript]
---

# Оформление системного меню: пункты, секции, заголовок

## Описание

Оформление пункта меняет цвет текста и служебных иконок. Используйте константы `MenuItemDesign`, а не строковые значения.

`MenuItemDesign.Disabled` меняет оформление пункта и не открывает вложенное меню при наведении, но не отменяет обработчик `onClick`. Если пункт не должен выполнять действие, не передавайте ему обработчик или обрабатывайте блокировку в своем коде.

Секции помогают разделить пункты по группам: у секции должен быть `code`, а у пункта — такой же `sectionCode`. Пункты без `sectionCode` выводятся до секций, а секция без пунктов не выводится.

## Параметры

Значения `MenuItemDesign`:

- `MenuItemDesign.Default` — обычный пункт без акцента: темный текст и нейтральные иконки.
- `MenuItemDesign.Accent1` — акцентные служебные иконки при нейтральном тексте.
- `MenuItemDesign.Accent2` — акцентные текст и иконки для основного или рекомендуемого действия.
- `MenuItemDesign.Alert` — красный цвет для опасного действия, например удаления.
- `MenuItemDesign.Copilot` — цвета BitrixGPT.
- `MenuItemDesign.Disabled` — приглушенный серый цвет недоступного пункта.

Значения `MenuSectionDesign`:

- `MenuSectionDesign.Default` — небольшой серый текст и разделитель.
- `MenuSectionDesign.Accent` — более крупный и плотный заголовок, разделитель нейтральный.

Значения `MenuRichHeaderDesign`:

- `MenuRichHeaderDesign.Default` — мягкий синий фон, синяя иконка, акцентный текст.
- `MenuRichHeaderDesign.Copilot` — фиолетовый фон и иконка, акцентный текст для сценариев BitrixGPT.

## Пример

```js
import { Menu, MenuItemDesign, MenuSectionDesign } from 'ui.system.menu';
import { Outline } from 'ui.icon-set.api.core';

const targetElement = document.getElementById('menu-button');

const createItem = ({ id, subtitle, design, extraIconSelected = true }) => ({
    id,
    title: 'Название',
    subtitle,
    design,
    badgeText: {
        title: 'новое',
    },
    isLocked: true,
    isSelected: true,
    extraIcon: {
        icon: Outline.CHEVRON_RIGHT_L,
        isSelected: extraIconSelected,
    },
    counter: {
        value: 1,
    },
    icon: Outline.PERSON,
});

const menu = new Menu({
    sections: [
        {
            code: 'accent',
            title: 'Секция с акцентом',
            design: MenuSectionDesign.Accent,
        },
        {
            code: 'default',
            title: 'Обычная секция',
        },
    ],
    items: [
        createItem({
            id: 'default',
            subtitle: 'Подназвание (Default)',
            extraIconSelected: false,
        }),
        createItem({
            id: 'accent-1',
            subtitle: 'Подназвание (Accent1)',
            design: MenuItemDesign.Accent1,
        }),
        createItem({
            id: 'alert',
            subtitle: 'Подназвание (Alert)',
            design: MenuItemDesign.Alert,
        }),
        createItem({
            id: 'bitrix-gpt',
            subtitle: 'Подназвание (BitrixGPT)',
            design: MenuItemDesign.Copilot,
        }),
        createItem({
            id: 'disabled',
            subtitle: 'Подназвание (Disabled)',
            design: MenuItemDesign.Disabled,
            extraIconSelected: false,
        }),
    ],
});

menu.show(targetElement);
```

Заголовок меню:

```js
import { Menu, MenuRichHeaderDesign } from 'ui.system.menu';
import { Outline } from 'ui.icon-set.api.core';

const menu = new Menu({
    richHeader: {
        design: MenuRichHeaderDesign.Copilot,
        title: 'BitrixGPT',
        subtitle: 'Помощник',
        icon: Outline.CHEVRON_RIGHT_L,
        onClick: () => {
            console.log('Открыть раздел BitrixGPT');
        },
    },
    items: [
        {
            id: 'create-text',
            title: 'Создать текст',
            onClick: () => {},
        },
    ],
});
```

## Антипаттерны

### ❌ `MenuItemDesign.Disabled` как проверка прав
```js
// ПЛОХО
items: [{ id: 'delete', title: 'Удалить', design: MenuItemDesign.Disabled, onClick: remove }]
```
**Почему плохо:** оформление не отменяет `onClick`, поэтому пункт продолжит выполнять действие.
**Как надо:** не передавать обработчик и проверять право на сервере.

### ❌ Пункт без `sectionCode` рядом с секциями
```js
// ПЛОХО
sections: [{ code: 'main', title: 'Основные' }],
items: [{ id: 'open', title: 'Открыть', sectionCode: 'main2' }],
```
**Почему плохо:** пункт ссылается на несуществующую секцию и не попадает в ожидаемую группу.
**Как надо:** следить, чтобы `sectionCode` совпадал с `code` объявленной секции.

### ❌ Строковые значения оформления
```js
// ПЛОХО
design: 'alert'
```
**Почему плохо:** компонент принимает только константы `MenuItemDesign`.
**Как надо:** передавать `MenuItemDesign.Alert`.

## Связанные разделы

- @docs/ui/system/menu.md — создание меню.
- @docs/ui/system/menu-extras.md — вложенные меню и дополнительная иконка.
- @docs/ui/system/menu-methods.md — методы меню.
