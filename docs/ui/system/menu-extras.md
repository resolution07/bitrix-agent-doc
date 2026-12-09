---
title: "Пункты системного меню: вложенность и дополнительные элементы"
description: "Параметры пункта ui.system.menu: subtitle, badgeText, isSelected, isLocked, counter, extraIcon, subMenu и uiButtonOptions для кнопки в меню."
ai_summary: "Пункт меню принимает subtitle, design, sectionCode, icon, svg, badgeText, isSelected, isLocked, counter из ui.cnt, extraIcon и subMenu. Клик по extraIcon не вызывает onClick пункта. uiButtonOptions заменяет стандартный пункт кнопкой ui.buttons."
tags: [bitrix, ui, menu, javascript, submenu]
---

# Пункты системного меню: вложенность и дополнительные элементы

## Описание

Пункт меню задается объектом внутри массива `items`. Кроме текста и обработчика пункт поддерживает подзаголовок, бейдж, счетчик, состояние выбора, замок и дополнительную иконку.

Чтобы открыть вложенное меню при наведении, передайте в пункт параметр `subMenu`. Если у пункта есть `subMenu`, клик по нему не закрывает родительское меню — параметр `closeOnItemClick` его не затрагивает. Закрытие при клике по пункту вложенного меню управляется параметром `closeOnSubItemClick` у родительского пункта.

Если нужно встроить кнопку из `ui.buttons`, передайте параметры кнопки в `uiButtonOptions`. В этом режиме стандартные параметры пункта `title`, `subtitle`, `icon`, `counter` и `onClick` не используются.

## Границы

- Покрывает: параметры пункта — `subtitle`, `badgeText`, `isSelected`, `isLocked`, `counter`, `extraIcon`, `subMenu`, `uiButtonOptions`.
- Не покрывает: создание меню, значения оформления, методы меню.
- Смежное — `@docs/ui/system/menu.md`; кнопки — `@docs/ui/controls/buttons-overview.md`.

## Как выбрать

- Если нужен вложенный список — `subMenu` у пункта.
- Если вместо пункта нужна кнопка — `uiButtonOptions`.
- Если меню должно остаться открытым после выбора — `closeOnSubItemClick: false`.

## Параметры

- `id` — идентификатор пункта для обновления списка.
- `title`, `subtitle` — основной и дополнительный текст.
- `onClick` — обработчик клика.
- `design` — оформление из `MenuItemDesign`.
- `sectionCode` — код секции.
- `icon` — иконка справа, например из `Outline`; `svg` — SVG-элемент вместо иконки.
- `badgeText` — бейдж рядом с названием: объект с `title` и необязательным `color`.
- `isSelected` — `true` показывает галочку, `false` оставляет место пустым.
- `isLocked` — значок замка перед названием.
- `counter` — параметры счетчика из `ui.cnt`; для простого счетчика достаточно `value`.
- `extraIcon` — дополнительная иконка: `icon`, `onClick`, `isSelected`.
- `subMenu` — параметры вложенного меню, те же, что у `Menu`.
- `closeOnSubItemClick` — закрывать родительское меню после клика во вложенном. По умолчанию `true`.
- `uiButtonOptions` — параметры кнопки из `ui.buttons`.

## Пример

```js
import { Menu } from 'ui.system.menu';

const menu = new Menu({
    items: [
        {
            id: 'move',
            title: 'Переместить',
            subMenu: {
                items: [
                    {
                        id: 'move-to-active',
                        title: 'В активные',
                        onClick: () => {},
                    },
                    {
                        id: 'move-to-archive',
                        title: 'В архив',
                        onClick: () => {},
                    },
                ],
            },
        },
    ],
});
```

```js
import { Menu } from 'ui.system.menu';
import { Outline } from 'ui.icon-set.api.core';

const menu = new Menu({
    items: [
        {
            id: 'filter',
            title: 'Фильтр',
            extraIcon: {
                icon: Outline.CHEVRON_RIGHT_L,
                isSelected: true,
                onClick: () => {
                    console.log('Настроить фильтр');
                },
            },
            onClick: () => {
                console.log('Выбрать фильтр');
            },
        },
    ],
});
```

```js
import { Menu } from 'ui.system.menu';

const menu = new Menu({
    items: [
        {
            id: 'create',
            uiButtonOptions: {
                text: 'Создать',
                onclick: () => {
                    console.log('Создать объект');
                },
            },
        },
    ],
});
```

## Антипаттерны

### ❌ Смешивание `uiButtonOptions` и обычных параметров
```js
// ПЛОХО
items: [{ id: 'create', title: 'Создать', icon: Outline.PLUS, uiButtonOptions: { text: 'Создать' } }]
```
**Почему плохо:** в режиме кнопки `title`, `subtitle`, `icon`, `counter` и `onClick` не используются — часть настроек молча теряется.
**Как надо:** задавать текст и обработчик внутри `uiButtonOptions`.

### ❌ `extraIcon` без `onClick` и без `isSelected`
```js
// ПЛОХО
extraIcon: { icon: Outline.CHEVRON_RIGHT_L }
```
**Почему плохо:** по умолчанию иконка появляется только при наведении и не имеет обработчика, поэтому пользователь может ее не заметить.
**Как надо:** передавать `isSelected: true` для постоянного показа и `onClick` для действия.

### ❌ Вложенное меню без `closeOnSubItemClick`
```js
// ПЛОХО
{ id: 'move', title: 'Переместить', subMenu: { items: [...] } }
```
**Почему плохо:** после выбора вложенного пункта родительское меню закроется по умолчанию, что не всегда нужно при массовых действиях.
**Как надо:** явно задавать `closeOnSubItemClick: false`, если меню должно оставаться открытым.

## Чек-лист

- [ ] Не смешиваются ли `uiButtonOptions` и параметры обычного пункта?
- [ ] Задан ли `isSelected: true` для постоянно видимой `extraIcon`?
- [ ] Задан ли `onClick` у `extraIcon`, если иконка выполняет действие?
- [ ] Выставлен ли `closeOnSubItemClick` осознанно?
- [ ] Передается ли `counter` параметрами `ui.cnt`, а не готовым узлом?

## Связанные разделы

- @docs/ui/system/menu.md — создание меню.
- @docs/ui/system/menu-design.md — оформление пунктов и секций.
- @docs/ui/controls/buttons-overview.md — кнопки `ui.buttons`.
