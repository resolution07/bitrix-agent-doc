---
title: "Провайдер im-bot"
description: "Провайдер im-bot: чат-боты установки, searchableBotTypes H, B и S, fillDialog, fillDialogWithDefaultValues и customData imBot."
ai_summary: "BotProvider ищет и возвращает чат-ботов установки и недоступен внешним пользователям. searchableBotTypes ограничивает поиск типами H, B и S. fillDialog управляет автозаполнением, fillDialogWithDefaultValues подгружает ботов для вкладки «Последние». Данные бота лежат в customData.imBot, imUser и imChat."
tags: [bitrix, ui, entity-selector, providers, im-bot, chatbots]
---

# Провайдер im-bot

## Описание

Провайдер `Bitrix\Im\Integration\UI\EntitySelector\BotProvider` ищет и возвращает чат-ботов текущей установки. Модуль: `im`. `entityId`: `im-bot`. Провайдер недоступен для внешних (экстранет) пользователей.

Провайдер автоматически заполняет вкладку «Последние» ботами. В поиске и среди уже сохраненных недавних ботов выше показываются те, кому пользователь отправил больше сообщений. Остальные боты во вкладке добираются в порядке новизны регистрации.

Каждый элемент содержит в `customData` ключи `imBot`, `imUser` и `imChat` с данными бота. `imBot` относится к боту, `imUser` — к связанному пользователю, `imChat` — к чату бота.

## Границы

- Покрывает: `BotProvider` — `entityId` `im-bot`, `searchableBotTypes`, `fillDialog`, `fillDialogWithDefaultValues` и `customData` `imBot`, `imUser`, `imChat`.
- Не покрывает: чаты `im-chat`, провайдер `im-recent` и фильтр `im.userDataFilter`.
- Смежное — `@docs/ui/entity-selector/standard-providers.md`: обзор провайдеров.
- Смежное — `@docs/ui/entity-selector/standard-providers-im-chat.md`: провайдер `im-chat`.

## Параметры

| Параметр | Тип | Что делает |
| --- | --- | --- |
| `searchableBotTypes` | `string[]` | Ограничивает поиск типами ботов: `H` — бот с задержкой ответа, `B` — бот с мгновенным ответом, `S` — привилегированный бот |
| `fillDialog` | `boolean` | Разрешает автоматически заполнять диалог ботами. По умолчанию `true` |
| `fillDialogWithDefaultValues` | `boolean` | Разрешает подгружать ботов для вкладки «Последние». По умолчанию `true` |

Передавайте только те типы ботов, которые нужны сценарию.

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    enableSearch: true,
    context: 'MY_MODULE_RESPONSIBLE',
    entities: [
        {
            id: 'im-bot',
            options: {
                searchableBotTypes: ['H', 'B', 'S'],
            },
        },
    ],
});
```

## Антипаттерны

### ❌ `im-bot` для внешних пользователей
```js
// ПЛОХО: провайдер недоступен экстранет-пользователям
entities: [{ id: 'im-bot' }]
```
**Почему плохо:** для внешних пользователей провайдер недоступен, и вкладка ботов останется пустой.
**Как надо:** проверять тип пользователя и не включать `im-bot` в сценарии для экстранета.

### ❌ `searchableBotTypes` только с одним типом
```js
// ПЛОХО: боты с мгновенным ответом не найдутся
options: { searchableBotTypes: ['H'] }
```
**Почему плохо:** поиск ограничен одним типом, и остальные боты выпадают из выдачи.
**Как надо:** перечислять все типы, которые должны участвовать в сценарии.

### ❌ Чтение `imUser` как данных бота

```js
const bot = item.getCustomData().imUser;
```
**Почему плохо:** `imUser` описывает связанного пользователя, а не бота; сценарий получит не те поля.
**Как надо:** использовать `customData.imBot` для бота, `customData.imChat` — для чата.

## Чек-лист

- [ ] `im-bot` не включен в сценарии для экстранет-пользователей?
- [ ] `searchableBotTypes` перечисляет все нужные типы `H`, `B`, `S`?
- [ ] Данные бота читаются из `customData.imBot`, а не `imUser`?
- [ ] Модуль `im` установлен до включения типа?

## Связанные разделы

- @docs/ui/entity-selector/standard-providers.md — обзор провайдеров.
- @docs/ui/entity-selector/standard-providers-im-chat.md — провайдер `im-chat`.
- @docs/ui/entity-selector/standard-providers-im-recent.md — последние чаты и фильтр `im.userDataFilter`.
