---
title: "Выпадающее меню Menu из main.popup"
description: "Класс Menu расширения main.popup: создание меню с bindElement и items, параметры пунктов text и onclick, вложенные меню, разделители и disabled."
ai_summary: "Menu строит выпадающий список на основе Popup. В main.popup пункт использует text для текста и onclick для обработчика. Пункт принимает html, href, disabled, delimiter, dataset, attrs и вложенный массив items. По умолчанию меню закрывается по клику вне и по Esc."
tags: [bitrix, ui, popup, menu, javascript]
---

# Выпадающее меню Menu из main.popup

## Описание

`Menu` строит выпадающий список пунктов на основе `Popup`. Класс подходит для контекстного меню, вложенных пунктов и динамического изменения списка после создания.

Для новых интерфейсов используйте системное меню на расширении `ui.system.menu`. Если пользователь должен сам задать состав и порядок пунктов, применяйте настраиваемое меню `ui.menu-configurable`.

По умолчанию меню использует `autoHide: true`, `closeByEsc: true`, `angle: false`, `offsetTop: 1`, `offsetLeft: 0` и `animation: 'fading'`. Эти значения можно переопределить через параметры меню.

## Границы

- Покрывает: класс `Menu` из `main.popup`, `bindElement`, `items`, поля пункта `text`, `onclick`, `href`, `disabled`, `delimiter`, вложенные `items` и значения по умолчанию.
- Не покрывает: методы меню и `MenuItem`, окно `Popup`.
- Смежное — `@docs/ui/main/popup-menu-manage.md` — методы меню; `@docs/ui/main/popup-create.md` — окно.

## Как выбрать

- Нужно системное меню — используйте `ui.system.menu`.
- Пользователь сам задает состав и порядок пунктов — `ui.menu-configurable`.
- Нужно контекстное меню с ручным набором пунктов — `Menu` из `main.popup`.

## Параметры

Параметры конструктора `Menu`:

- `id` — идентификатор меню; без него класс создаст служебный.
- `bindElement` — DOM-элемент, объект с координатами или событие мыши.
- `items` — массив объектов с параметрами пунктов.
- `subMenuOptions` — параметры `Popup` для вложенных меню.

Пункт меню:

- `id`, `text`, `html`, `title`, `disabled`, `delimiter`.
- `href`, `target`, `onclick`, `events`.
- `className`, `dataset`, `focusable`, `attrs`.
- `items`, `menuShowDelay` (по умолчанию `300`), `subMenuOffsetX` (по умолчанию `4`), `cacheable`.

В `main.popup` пункт меню использует `text` для текста и `onclick` для обработчика клика. HTML-теги в `text` экранируются; `html` — только для доверенной разметки.

## Пример

```js
import { Menu } from 'main.popup';

const button = document.getElementById('actions-button');

const menu = new Menu({
    id: 'actions-menu',
    bindElement: button,
    items: [
        {
            id: 'edit',
            text: 'Редактировать',
            onclick: () => {
                console.log('Редактировать объект');
            },
        },
        {
            id: 'delete',
            text: 'Удалить',
            onclick: () => {
                console.log('Удалить объект');
            },
        },
    ],
});

menu.show();
```

Вложенное меню:

```js
import { Menu } from 'main.popup';

const menu = new Menu({
    id: 'status-menu',
    bindElement: document.getElementById('status-button'),
    items: [
        {
            id: 'move',
            text: 'Переместить',
            items: [
                {
                    id: 'move-active',
                    text: 'В активные',
                    onclick: () => {
                        console.log('Переместить в активные');
                    },
                },
                {
                    id: 'move-archive',
                    text: 'В архив',
                    onclick: () => {
                        console.log('Переместить в архив');
                    },
                },
            ],
        },
    ],
});

menu.show();
```

## Антипаттерны

### ❌ Параметры `title` и `onClick` у пункта `main.popup`
```js
// ПЛОХО
items: [{ id: 'edit', title: 'Редактировать', onClick: () => {} }]
```
**Почему плохо:** у пункта `main.popup` нет `title` и `onClick` из системного меню — пункт останется без подписи и обработчика.
**Как надо:** использовать `text` и `onclick` либо перейти на `ui.system.menu`.

### ❌ Неконтролируемый HTML в пункте
```js
// ПЛОХО
items: [{ id: 'user', html: `<b>${userName}</b>` }]
```
**Почему плохо:** `html` вставляется в пункт как разметка без экранирования.
**Как надо:** передавать имя в `text` или экранировать его перед подстановкой.

## Чек-лист

- [ ] Пункт использует `text` и `onclick`, а не `title` и `onClick`?
- [ ] `html` применен только для доверенной разметки?
- [ ] `id` меню задан и стабилен?
- [ ] Вложенные пункты описаны массивом `items`?
- [ ] Меню создано на нужном расширении: `ui.system.menu` или `main.popup`?

## Связанные разделы

- @docs/ui/main/popup-menu-manage.md — методы меню, `MenuItem` и `MenuManager`.
- @docs/ui/main/popup-create.md — окно, на котором строится меню.
- @docs/ui/system/menu.md — системное меню `ui.system.menu`.
