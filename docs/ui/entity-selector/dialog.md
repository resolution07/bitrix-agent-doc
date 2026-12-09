---
title: "Dialog: создание и локальные элементы"
description: "Dialog в ui.entity-selector: создание окна выбора, локальные элементы items, пара entityId и id, методы addItem и getSelectedItems."
ai_summary: "Dialog создает всплывающее окно со списком элементов. Локальные элементы передают в items или добавляют методом addItem(). Каждый элемент идентифицируется парой entityId и id, поэтому элементы разных типов не конфликтуют. После выбора обработчик Item:onSelect получает item, у которого доступны getEntityId() и getId()."
tags: [bitrix, ui, entity-selector, dialog, items, javascript]
---

# Dialog: создание и локальные элементы

## Описание

`Dialog` создает всплывающее окно со списком элементов. Элементы можно передать сразу в `items` или загрузить с сервера через типы объектов из `entities`.

Диалог подходит для кнопок «Выбрать», полей поиска и действий в формах, где пользователь должен выбрать один или несколько объектов. В диалоге можно включить поиск, создать элемент из поисковой строки, показать недавние элементы и добавить футер.

Используйте локальные элементы, когда список небольшой и уже известен на странице. Если элементы нужно получать с сервера, настройте типы объектов в `entities` и используйте провайдер данных.

## Границы

- Покрывает: создание `Dialog`, локальные `items`, пару `entityId` и `id`, `addItem()`, `getSelectedItems()` и базовые параметры окна.
- Не покрывает: серверные провайдеры, вкладки и полный список `DialogOptions`.
- Смежное — `@docs/ui/entity-selector/dialog-tabs.md`: вкладки и заглушки.
- Смежное — `@docs/ui/entity-selector/dialog-item-options.md`: параметры элемента.

## Как выбрать

- Если список небольшой и известен на странице — используйте локальные `items`.
- Если данные нужно получать с сервера — настройте `entities` и провайдер.

## Параметры

- `targetNode` — существующий DOM-элемент, рядом с которым открывается диалог.
- `items` — массив локальных элементов `ItemOptions`.
- `entities` — типы объектов для серверной загрузки и поиска.
- `tabs` — вкладки диалога.
- `multiple` — разрешает множественный выбор, по умолчанию `true`.
- `enableSearch` — включает строку поиска, по умолчанию `false`.
- `dropdownMode` — показывает диалог как выпадающий список.
- `context` — ключ сценария для истории недавних элементов.
- `events` — обработчики событий диалога.

Каждый элемент идентифицируется парой `entityId` и `id`:

- `entityId` — строковый идентификатор типа объекта: `user`, `department`, `project` или собственный тип модуля;
- `id` — числовой или строковый идентификатор элемента внутри этого типа.

Один диалог может показывать элементы разных типов. Элемент с `entityId: 'user'` и `id: 1` не конфликтует с элементом `entityId: 'project'` и `id: 1`.

## Пример

```js
import { Dialog } from 'ui.entity-selector';

const button = document.getElementById('responsible-button');

if (button)
{
    const dialog = new Dialog({
        id: 'responsible-dialog',
        targetNode: button,
        context: 'MY_MODULE_RESPONSIBLE',
        multiple: false,
        enableSearch: true,
        dropdownMode: true,
        tabs: [
            {
                id: 'users',
                title: 'Сотрудники',
            },
        ],
        items: [
            {
                id: 1,
                entityId: 'user',
                title: 'Иван Петров',
                subtitle: 'Руководитель проекта',
                tabs: 'users',
            },
            {
                id: 2,
                entityId: 'user',
                title: 'Мария Иванова',
                subtitle: 'Аналитик',
                tabs: 'users',
            },
        ],
        events: {
            'Item:onSelect': (event) => {
                const { item } = event.getData();

                console.log(item.getEntityId(), item.getId());
            },
        },
    });

    button.addEventListener('click', () => {
        dialog.show();
    });
}
```

После клика по кнопке откроется диалог с вкладкой «Сотрудники». При выборе элемента обработчик получит тип объекта через `item.getEntityId()` и идентификатор через `item.getId()`.

Добавление элемента после создания:

```js
const item = dialog.addItem({
    id: 7,
    entityId: 'project',
    title: 'Поддержка сайта',
});

item.select();
console.log(dialog.getSelectedItems());
```

Элементы разных типов объектов в одном диалоге:

```js
const dialog = new Dialog({
    targetNode: button,
    tabs: [
        {
            id: 'main',
            title: 'Элементы',
        },
    ],
    items: [
        {
            id: 1,
            entityId: 'project',
            title: 'Проект внедрения',
            tabs: 'main',
        },
        {
            id: 1,
            entityId: 'user',
            title: 'Иван Петров',
            tabs: 'main',
        },
        {
            id: 'USD',
            entityId: 'currency',
            title: 'Доллар США',
            tabs: 'main',
        },
    ],
    showAvatars: false,
    dropdownMode: true,
});

dialog.show();
```

## Антипаттерны

### ❌ Локальный элемент без `entityId`
```js
// ПЛОХО: элемент нельзя однозначно идентифицировать
dialog.addItem({ id: 1, title: 'Иван Петров' });
```
**Почему плохо:** пара `entityId` и `id` — обязательная идентификация элемента. Без типа объекта элемент не связывается с провайдером, тегом и историей выбора.
**Как надо:** всегда передавать `entityId`, совпадающий с `entities[].id` или идентификатором стандартного провайдера.

### ❌ Создание диалога до появления `targetNode`

```js
const dialog = new Dialog({
    targetNode: document.getElementById('responsible-button'),
});
```
**Почему плохо:** `getElementById()` вернет `null`, и диалог не сможет позиционироваться.
**Как надо:** проверять результат поиска и создавать диалог только при существующем узле.

## Чек-лист

- [ ] `targetNode` получен из существующего DOM-элемента и проверен?
- [ ] У каждого элемента заданы `entityId` и `id`?
- [ ] `entityId` совпадает с `entities[].id` или идентификатором стандартного провайдера?
- [ ] Локальные `items` используются только для небольшого известного списка?

## Связанные разделы

- @docs/ui/entity-selector/dialog-tabs.md — вкладки и заглушки.
- @docs/ui/entity-selector/dialog-item-options.md — параметры элемента.
- @docs/ui/entity-selector/dialog-events.md — события диалога.
- @docs/ui/entity-selector/dialog-item-class.md — методы `Item` и `ItemNode`.
