---
title: "Провайдер im-recent"
description: "Провайдер im-recent заполняет вкладку «Последние» недавними чатами, limit по умолчанию 50, saveable false и фильтр im.userDataFilter."
ai_summary: "RecentChatProvider использует динамическую загрузку и не выполняет поиск. limit ограничивает количество элементов из списка последних чатов, по умолчанию 50. Элементы получают entityId по типу: user, im-chat или im-bot, а saveable false не сохраняет их повторно. Для поиска подключают user, im-chat и im-bot с fillDialog: false."
tags: [bitrix, ui, entity-selector, providers, im-recent, chats]
---

# Провайдер im-recent

## Описание

Провайдер `Bitrix\Im\Integration\UI\EntitySelector\RecentChatProvider` заполняет вкладку «Последние» элементами из списка последних чатов пользователя. Модуль: `im`. `entityId`: `im-recent`.

Провайдер использует динамическую загрузку и не выполняет поиск. Для поиска подключайте вместе с ним провайдеры `user`, `im-chat` и `im-bot` с отключенным автозаполнением диалога.

Элементы, которые добавляет `im-recent`, получают `entityId` не от самого провайдера, а по типу элемента списка: `user`, `im-chat` или `im-bot`. Для чатов провайдер добавляет в `customData` ключ `imChat`, для пользователей — `imUser`, для чат-ботов — `imUser` и `imBot`.

## Границы

- Покрывает: `RecentChatProvider` — `entityId` `im-recent`, параметр `limit`, элементы с `entityId` `user`, `im-chat`, `im-bot`, фильтр `im.userDataFilter`.
- Не покрывает: поиск по чатам и провайдеры `im-chat`, `im-bot`, `user`.
- Смежное — `@docs/ui/entity-selector/standard-providers-im-chat.md`: провайдер `im-chat`.
- Смежное — `@docs/ui/entity-selector/standard-providers-user.md`: провайдер `user`.

## Как выбрать

- Если нужна вкладка последних чатов — `im-recent` с `dynamicLoad`.
- Если нужен поиск по чатам — провайдеры `user`, `im-chat`, `im-bot` с `fillDialog: false`.

## Параметры

| Параметр | Тип | Что делает |
| --- | --- | --- |
| `limit` | `int` | Ограничивает количество элементов из списка последних чатов. По умолчанию `50` |

Провайдер создает элементы с `saveable: false`, поэтому сам элемент из списка последних чатов не сохраняется повторно в недавние элементы `ui.entity-selector`.

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    enableSearch: true,
    entities: [
        {
            id: 'im-bot',
            options: {
                searchableBotTypes: ['H', 'B', 'S'],
                fillDialog: false,
            },
        },
        {
            id: 'im-chat',
            options: {
                searchableChatTypes: ['C', 'L', 'O'],
                fillDialog: false,
            },
        },
        {
            id: 'user',
            options: {
                fillDialog: false,
            },
            filters: [
                {
                    id: 'im.userDataFilter',
                },
            ],
        },
        {
            id: 'im-recent',
            dynamicLoad: true,
            options: {
                limit: 100,
            },
        },
    ],
});
```

### Фильтр im.userDataFilter

Фильтр `Bitrix\Im\Integration\UI\EntitySelector\UserDataFilter` дополняет элементы провайдера `user` данными модуля `im`. Он добавляет в `customData` ключ `imUser`, а для текущего пользователя — бейдж «Это вы». Фильтр доступен авторизованным пользователям.

## Антипаттерны

### ❌ Поиск только через `im-recent`
```js
// ПЛОХО: провайдер не выполняет поиск
entities: [{ id: 'im-recent', dynamicLoad: true }]
```
**Почему плохо:** `im-recent` заполняет только вкладку последних чатов. При вводе строки поиска результаты не появятся.
**Как надо:** подключать `user`, `im-chat` и `im-bot` с `dynamicSearch` и `fillDialog: false`.

### ❌ Автозаполнение всеми провайдерами одновременно
```js
// ПЛОХО: вкладка «Последние» заполняется несколькими источниками
options: { fillDialog: true }
```
**Почему плохо:** `im-recent` и провайдеры `user`, `im-chat`, `im-bot` начинают дублировать элементы в одной вкладке.
**Как надо:** отключать `fillDialog` у поисковых провайдеров, оставляя автозаполнение за `im-recent`.

### ❌ Ожидание сохранения элементов `im-recent` в истории

```js
const item = dialog.getSelectedItems()[0];
saveRecentItem(item);
```
**Почему плохо:** провайдер создает элементы с `saveable: false`, и они не попадут в недавние повторно.
**Как надо:** не рассчитывать на `im-recent` для формирования истории.

## Чек-лист

- [ ] Для поиска дополнительно подключены `user`, `im-chat` и `im-bot`?
- [ ] У поисковых провайдеров стоит `fillDialog: false`?
- [ ] `limit` соответствует ожидаемому размеру вкладки?
- [ ] Сценарий не рассчитывает на сохранение элементов `im-recent` в истории?

## Связанные разделы

- @docs/ui/entity-selector/standard-providers-im-chat.md — провайдер `im-chat`.
- @docs/ui/entity-selector/standard-providers-im-bot.md — провайдер `im-bot`.
- @docs/ui/entity-selector/standard-providers-user.md — провайдер `user`.
