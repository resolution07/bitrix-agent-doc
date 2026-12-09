---
title: "Системное меню ui.system.menu: создание"
description: "Класс Menu расширения ui.system.menu: создание меню с items и sections, открытие методом show(bindElement), параметры richHeader и closeOnItemClick."
ai_summary: "ui.system.menu экспортирует класс Menu и константы оформления. Меню создают с массивом items и открывают методом show(bindElement). Параметры меню включают sections, richHeader и closeOnItemClick, по умолчанию меню закрывается по клику вне, по Esc и после клика по пункту."
tags: [bitrix, ui, menu, javascript, system]
---

# Системное меню ui.system.menu: создание

## Описание

Системное меню — всплывающий список пунктов, который открывается рядом с кнопкой или другим элементом страницы. В меню можно добавить секции, заголовок с иконкой и вложенные меню. Пункты поддерживают счетчики, дополнительные иконки и разные варианты оформления.

Компонент используют для контекстных действий над объектом или выбора одного варианта из короткого списка. Меню закрывается по клику вне области, по `Esc` и после клика по пункту, если это не переопределено в параметрах.

В Bitrix Framework за системное меню отвечает расширение `ui.system.menu`. В нем доступны класс `Menu` и константы для оформления пунктов, секций и заголовка. Для Vue-компонента используется отдельное расширение `ui.system.menu.vue`.

## Границы

- Покрывает: `Menu` из `ui.system.menu` — `items`, `sections`, `richHeader`, `closeOnItemClick`, `bindElement` и `show()`.
- Не покрывает: оформление пунктов, вложенные меню, методы меню и Vue-компонент.
- Смежное — `@docs/ui/system/menu-design.md`; меню `main.popup` — `@docs/ui/main/popup-menu.md`.

## Как выбрать

- Если меню новое и собирается по дизайн-системе — `ui.system.menu` с `title` и `onClick`.
- Если код уже написан под `main.popup` — оставить `main.popup` с `text` и `onclick`.

## Параметры

- `items` — массив пунктов меню.
- `sections` — массив секций; секция группирует пункты по значению `sectionCode`.
- `richHeader` — крупный заголовок в верхней части меню: `design`, `title`, `subtitle`, `icon`, `onClick`.
- `closeOnItemClick` — закрывать меню после клика по пункту без вложенного меню. По умолчанию `true`.
- `bindElement` — DOM-элемент, рядом с которым открывается меню; `show()` без аргумента использует его.

`show(bindElement)` открывает меню рядом с переданным элементом или рядом с `bindElement` из параметров.

## Пример

```js
import { Menu, MenuItemDesign } from 'ui.system.menu';

const button = document.getElementById('actions-button');

const menu = new Menu({
    items: [
        {
            id: 'edit',
            title: 'Редактировать',
            onClick: () => {
                console.log('Редактировать объект');
            },
        },
        {
            id: 'delete',
            title: 'Удалить',
            design: MenuItemDesign.Alert,
            onClick: () => {
                console.log('Удалить объект');
            },
        },
    ],
});

menu.show(button);
```

Подключение и иконки:

```php
\Bitrix\Main\UI\Extension::load('ui.system.menu');
```

```js
import { Menu, MenuItemDesign } from 'ui.system.menu';
import { Outline } from 'ui.icon-set.api.core';
```

## Антипаттерны

### ❌ Параметры пунктов из `main.popup`
```js
// ПЛОХО
items: [{ id: 'edit', text: 'Редактировать', onclick: () => {} }]
```
**Почему плохо:** системное меню использует `title` и `onClick`, поэтому пункт останется без подписи и обработчика.
**Как надо:** передавать `title` и `onClick` либо использовать `main.popup`, если код уже написан под него.

### ❌ Меню без проверки элемента привязки
```js
// ПЛОХО
menu.show(document.getElementById('missing-button'));
```
**Почему плохо:** при `null` меню откроется не рядом с кнопкой, а в позиции по умолчанию.
**Как надо:** проверять, что элемент найден, до вызова `show()`.

## Исключения и legacy

- `main.popup` с параметрами `text` и `onclick` допустим в существующем коде; новое меню собирают на `ui.system.menu`.

## Чек-лист

- [ ] Используются ли в пунктах `title` и `onClick`, а не `text` и `onclick`?
- [ ] Проверено ли, что элемент привязки найден до вызова `show()`?
- [ ] Передается ли элемент в `bindElement` или аргументом `show()`?
- [ ] Задается ли `closeOnItemClick` осознанно?
- [ ] Подключено ли расширение `ui.system.menu`?

## Связанные разделы

- @docs/ui/system/menu-design.md — оформление пунктов, секции и заголовок.
- @docs/ui/system/menu-extras.md — вложенные меню, дополнительная иконка и кнопки.
- @docs/ui/system/menu-methods.md — методы меню и Vue-компонент.
- @docs/ui/main/popup-menu.md — меню `main.popup` для существующего кода.
