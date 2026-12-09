---
title: "Окно каталога и обновление данных"
description: "Окно каталога ui.entity-catalog: popupOptions, title и customTitleBar, getPopup, обновление данных методами setItems и updateItemById, close."
ai_summary: "Окно каталога — main.popup; popupOptions накладывается поверх значений по умолчанию (881 на 621, фон #edeef0). title экранируется, customTitleBar принимает разметку. getPopup() отдает окно, но close() удаляет его вместе с подписками. setItems() не перерисовывает открытую группу, updateItemById() перерисовывает карточку сразу."
tags: [bitrix, ui, entity-catalog, javascript, popup, events]
---

# Окно каталога и обновление данных

## Описание

Окно каталога — это всплывающее окно расширения `main.popup`. Параметр `popupOptions` принимает те же настройки и накладывает их поверх значений каталога. Данные каталога меняют и после создания: элементы приходят с сервера, счетчики растут, состав групп зависит от действий пользователя.

## Границы

- Покрывает: `popupOptions`, `title` и `customTitleBar`, `getPopup()`, `setGroups()`, `setItems()`, `updateItemById()`, `updateGroupCounter()`, `selectGroup()`, `close()`.
- Не покрывает: слоты и состояние каталога, поля групп и элементов.
- Смежное — `@docs/ui/data/entity-catalog.md`; слоты — `@docs/ui/data/entity-catalog-slots.md`.

## Как выбрать

- Данные готовы до открытия — загружать их до `show()`; данные приходят позже — менять поштучно через `updateItemById()`.
- Нужно поймать закрытие окна — обработчик в `popupOptions.events`; подписка на `getPopup()` теряется после `close()`.

## Параметры

| Настройка | По умолчанию | Что задает |
| --- | --- | --- |
| `width` и `minWidth` | `881` | Ширину окна в пикселях |
| `height` и `minHeight` | `621` | Высоту окна в пикселях |
| `contentBackground` | `#edeef0` | Цвет фона содержимого |
| `closeByEsc` | `true` | Закрытие окна клавишей Esc |
| `draggable` | `true` | Перетаскивание окна мышью |
| `autoHide` | `false` | Закрытие по нажатию вне границ окна |

Размер окна каталог всегда разрешает менять мышью, а `minWidth` и `minHeight` не дают уменьшить его сверх предела.

Заголовок задают `title` (экранируется) или `customTitleBar` — разметка строкой либо готовый DOM-узел; поле поиска, кнопка фильтра и кнопка закрытия остаются на местах. `getPopup()` возвращает объект окна для подписки на события.

Методы обновления: `setGroups(groups)` заменяет группы (если набор идентификаторов и порядок не изменились, обновятся только счетчики); `setItems(items)` заменяет элементы, но не перерисовывает список открытой группы; `getItems()` возвращает массив элементов; `updateItemById(id, patch)` меняет поля одного элемента и сразу перерисовывает карточку, а при отсутствии элемента добавляет новый; `updateGroupCounter(groupId, counterValue)` меняет счетчик группы; `selectGroup(groupId)` выбирает группу у открытого каталога.

`close()` закрывает окно и удаляет содержимое каталога; `isShown()` сообщает, открыто ли окно. Событие `onItemsRendered` срабатывает после отрисовки нового набора элементов при выборе группы, вводе запроса и применении фильтра.

## Пример

```js
const catalog = new EntityCatalog({
    title: 'Шаблоны документов',
    groups: documentGroups,
    items: documentTemplates,
    popupOptions: {
        overlay: true,
        width: 900,
        events: {
            onPopupClose: () => {
                saveCatalogState();
            },
        },
    },
});
```

```js
catalog.getPopup().subscribe('onAfterShow', () => {
    sendOpenAnalytics();
});
```

```js
loadTemplates().then((templates) => {
    catalog.setItems(templates);
    catalog.show();
});
```

```js
catalog.updateItemById('act-writeoff', {
    customData: { archived: true },
});
```

## Антипаттерны

### ❌ setItems() в расчете на немедленную перерисовку
```js
// ПЛОХО: getItems() вернет новый набор, на экране останется прежний
catalog.setItems(newTemplates);
```
**Почему плохо:** метод меняет данные, но не перерисовывает список открытой группы; новые элементы появятся только при переходе в другую группу или повторном открытии.
**Как надо:** менять элементы поштучно через `updateItemById()` или загружать данные до `show()`.

### ❌ Подписка на getPopup() до каждого show() без повторной подписки
```js
// ПЛОХО: после close() обработчик не работает
catalog.getPopup().subscribe('onAfterShow', sendAnalytics);
```
**Почему плохо:** `close()` удаляет объект окна вместе с подписками, а после закрытия `getPopup()` вернет новое окно.
**Как надо:** подписываться заново после каждого `show()` или задавать обработчики в `popupOptions.events`.

### ❌ Разметка пользователя в customTitleBar
```js
// ПЛОХО: XSS
new EntityCatalog({ customTitleBar: userTitle });
```
**Почему плохо:** строка `customTitleBar` разбирается как разметка, а DOM-узел вставляется как есть; данные пользователя в этом поле небезопасны.
**Как надо:** передавать доверенную разметку или заранее собранный DOM-узел с экранированным текстом.

## Чек-лист

- [ ] `popupOptions` не дублирует размеры каталога без необходимости?
- [ ] `customTitleBar` получает только доверенную разметку, без данных пользователя?
- [ ] Обновление элементов идет через `updateItemById()`, а не `setItems()` у открытой группы?
- [ ] Подписки на окно восстанавливаются после каждого `show()`?
- [ ] После `close()` код не обращается к прежнему объекту окна?

## Связанные разделы

- @docs/ui/data/entity-catalog.md — создание каталога.
- @docs/ui/data/entity-catalog-slots.md — слоты и состояние.
- @docs/ui/data/entity-catalog-groups.md — группы и счетчики.
