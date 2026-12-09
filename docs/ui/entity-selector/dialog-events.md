---
title: "События Dialog"
description: "События Dialog: onBeforeSearch, Search:onItemCreateAsync, onLoad, Item:onSelect, Item:onBeforeDeselect, Tab:onSelect и Entity:onError."
ai_summary: "Обработчики событий Dialog передают в параметр events; данные доступны через event.getData(). События onBefore* отменяются методом preventDefault(). Search:onItemCreateAsync должен вернуть Promise при асинхронном создании элемента. События типов объектов приходят как Entity:onError и Entity:{entityId}:onError."
tags: [bitrix, ui, entity-selector, dialog, events, javascript]
---

# События Dialog

## Описание

Передайте обработчики в параметр `events`. События приходят через объект `BaseEvent`, данные доступны через `event.getData()`.

События с префиксом `onBefore...` можно отменять через `event.preventDefault()`. Обработчик `Search:onItemCreateAsync` должен вернуть `Promise`, если создание элемента выполняется асинхронно.

## Границы

- Покрывает: события `Dialog` — `onBeforeSearch`, `onLoad`, `onShow`, `Item:*`, `Tab:*`, `Search:onItemCreateAsync`, `Entity:onError`.
- Не покрывает: события `TagSelector` и методы диалога.
- Смежное — `@docs/ui/entity-selector/dialog.md`: создание диалога.
- Смежное — `@docs/ui/entity-selector/dialog-search.md`: поиск и создание элемента.

## Как выбрать

- Если нужно отменить действие до его применения — обрабатывайте событие `onBefore...` с `preventDefault()`.
- Если нужно отреагировать на уже случившееся действие — обрабатывайте событие без префикса `onBefore`.

## Параметры

| Событие | Данные события | Когда происходит |
| --- | --- | --- |
| `onBeforeSearch` | `query` | При запуске поиска, до выполнения поиска |
| `onSearch` | `query` | При запуске поиска |
| `Search:onItemCreateAsync` | `searchQuery` | При создании элемента из поисковой строки |
| `onLoad` | Нет | При успешной загрузке данных |
| `onLoadError` | `error` | При ошибке загрузки |
| `onShow` | Нет | При открытии диалога |
| `onFirstShow` | Нет | При первом открытии диалога |
| `onHide` | Нет | При закрытии диалога |
| `onDestroy` | Нет | При уничтожении диалога |
| `Item:onBeforeSelect` | `item`, `node` | При выборе элемента, до подтверждения |
| `Item:onSelect` | `item`, `node` | При выборе элемента |
| `Item:onBeforeDeselect` | `item`, `node` | При снятии выбора, до подтверждения |
| `Item:onDeselect` | `item`, `node` | При снятии выбора |
| `Item:onBeforeLock` | `item` | При блокировке элемента, до подтверждения |
| `Item:onLock` | `item` | При блокировке элемента |
| `Item:onBeforeUnlock` | `item` | При разблокировке, до подтверждения |
| `Item:onUnlock` | `item` | При разблокировке элемента |
| `ItemNode:onFocus` | `node` | При получении фокуса узлом |
| `ItemNode:onUnfocus` | `node` | При снятии фокуса с узла |
| `ItemNode:onLinkClick` | `node`, `event` | При клике по ссылке элемента |
| `Tab:onSelect` | `tab` | При выборе вкладки |
| `Tab:onDeselect` | `tab` | При снятии выбора с вкладки |
| `SearchTab:onLoad` | `searchTab` | При загрузке вкладки поиска |
| `Entity:onError` | `errors` | При ошибках типов объектов |
| `Entity:{entityId}:onError` | `errors` | При ошибках конкретного типа объекта |

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    events: {
        'Item:onBeforeDeselect': (event) => {
            const { item } = event.getData();

            if (!item.isDeselectable())
            {
                event.preventDefault();
            }
        },
        'Item:onSelect': (event) => {
            const { item } = event.getData();

            console.log(item.getEntityId(), item.getId());
        },
    },
});
```

Создание элемента из поиска:

```js
const dialog = new Dialog({
    targetNode: button,
    enableSearch: true,
    searchOptions: {
        allowCreateItem: true,
        footerOptions: {
            label: 'Создать проект:',
        },
    },
    events: {
        'Search:onItemCreateAsync': (event) => {
            return new Promise((resolve) => {
                const { searchQuery } = event.getData();
                const dialog = event.getTarget();

                const item = dialog.addItem({
                    id: Date.now(),
                    entityId: 'project',
                    title: searchQuery.getQuery(),
                    tabs: 'projects',
                });

                if (item)
                {
                    item.select();
                }

                dialog.selectTab('projects');
                resolve();
            });
        },
    },
});
```

## Антипаттерны

### ❌ Отмена действия в событии без префикса `onBefore`
```js
// ПЛОХО: Item:onSelect уже произошел
'Item:onSelect': (event) => {
    event.preventDefault();
}
```
**Почему плохо:** отменять можно только события `onBefore...`. В `Item:onSelect` выбор уже применен, и `preventDefault()` не вернет предыдущее состояние.
**Как надо:** проверять условие в `Item:onBeforeSelect` или `Item:onBeforeDeselect`.

### ❌ Синхронный обработчик для `Search:onItemCreateAsync`

```js
'Search:onItemCreateAsync': (event) => {
    dialog.addItem({ id: Date.now(), entityId: 'project', title: 'Новый' });
}
```
**Почему плохо:** диалог ожидает `Promise`, и без него не узнает, когда создание элемента завершено.
**Как надо:** возвращать `new Promise(...)` и вызывать `resolve()` после создания.

### ❌ Игнорирование `onLoadError`

```js
events: {
    'Item:onSelect': (event) => {
        console.log(event.getData().item.getId());
    },
}
```
**Почему плохо:** ошибка провайдера остается незамеченной, а пользователь видит пустой диалог.
**Как надо:** обрабатывать `onLoadError` и `Entity:onError`, показывать понятное сообщение.

## Чек-лист

- [ ] Отмена действия выполняется в событии с префиксом `onBefore`?
- [ ] `Search:onItemCreateAsync` возвращает `Promise` и вызывает `resolve()`?
- [ ] `onLoadError` и `Entity:onError` обрабатываются и показывают сообщение?
- [ ] Обработчики получают данные через `event.getData()`?

## Связанные разделы

- @docs/ui/entity-selector/dialog.md — создание диалога.
- @docs/ui/entity-selector/dialog-search.md — поиск и создание элемента.
- @docs/ui/entity-selector/dialog-entities.md — ошибки загрузки типов объектов.
