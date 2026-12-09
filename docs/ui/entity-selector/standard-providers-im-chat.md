---
title: "Провайдер im-chat"
description: "Провайдер im-chat: поиск чатов, searchableChatTypes C, L и O, fillDialog, fillDialogWithDefaultValues и customData imChat."
ai_summary: "ChatProvider ищет и возвращает чаты текущего пользователя. searchableChatTypes ограничивает поиск и автозаполнение типами C, L и O и не имеет значения по умолчанию. fillDialog управляет заполнением диалога, fillDialogWithDefaultValues разрешает подгружать чаты для вкладки «Последние». Данные чата лежат в customData.imChat."
tags: [bitrix, ui, entity-selector, providers, im-chat, chats]
---

# Провайдер im-chat

## Описание

Провайдер `Bitrix\Im\Integration\UI\EntitySelector\ChatProvider` ищет и возвращает чаты текущего пользователя. Модуль: `im`. `entityId`: `im-chat`.

Провайдер автоматически заполняет вкладку «Последние» недавними чатами. При открытии выше показываются новые чаты, а при поиске — чаты с более поздними сообщениями.

Каждый элемент содержит в `customData` ключ `imChat` с данными чата. Используйте этот ключ в обработчике выбора, если сценарию нужен идентификатор или параметры чата из модуля `im`.

## Границы

- Покрывает: `ChatProvider` — `entityId` `im-chat`, `searchableChatTypes` (`C`, `L`, `O`), `fillDialog`, `fillDialogWithDefaultValues`, `customData.imChat`.
- Не покрывает: чат-ботов `im-bot`, последние чаты `im-recent` и провайдер `user`.
- Смежное — `@docs/ui/entity-selector/standard-providers.md`: обзор провайдеров.
- Смежное — `@docs/ui/entity-selector/standard-providers-im-recent.md`: последние чаты.

## Параметры

| Параметр | Тип | Что делает |
| --- | --- | --- |
| `searchableChatTypes` | `string[]` | Ограничивает поиск и автозаполнение типами чатов: `C` — групповые чаты, `L` — открытые линии, `O` — открытые каналы |
| `fillDialog` | `boolean` | Разрешает автоматически заполнять диалог чатами. По умолчанию `true` |
| `fillDialogWithDefaultValues` | `boolean` | Разрешает подгружать чаты для вкладки «Последние», а не только сохраненные записи истории. По умолчанию `true` |

У `searchableChatTypes` нет значения по умолчанию. Без этого параметра провайдер не найдет новых чатов ни в поиске, ни при автозаполнении вкладки «Последние» — передавайте параметр явно.

Для интранет-пользователей поиск идет среди групповых чатов и открытых линий, где участвует пользователь, и среди всех открытых каналов. Для экстранет-пользователей поиск ограничен групповыми чатами.

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    enableSearch: true,
    context: 'MY_MODULE_RESPONSIBLE',
    entities: [
        {
            id: 'im-chat',
            options: {
                searchableChatTypes: ['C', 'L', 'O'],
            },
        },
    ],
});
```

## Антипаттерны

### ❌ `im-chat` без `searchableChatTypes`
```js
// ПЛОХО: новые чаты не найдутся
entities: [{ id: 'im-chat', dynamicSearch: true }]
```
**Почему плохо:** у параметра нет значения по умолчанию. Без него провайдер не вернет новые чаты ни в поиске, ни при автозаполнении.
**Как надо:** явно передавать нужные типы, например `['C', 'L', 'O']`.

### ❌ Передача всех типов чатов без необходимости

```js
searchableChatTypes: ['C', 'L', 'O']
```
**Почему плохо:** в выбор попадают открытые линии и каналы, которые сценарий не должен показывать.
**Как надо:** перечислять только те типы, которые относятся к задаче.

### ❌ Чтение параметров чата из `id`

```js
const chatId = item.getId();
```
**Почему плохо:** идентификатор элемента не содержит данных чата; сценарию нужны поля из `customData`.
**Как надо:** читать `customData.imChat`.

## Чек-лист

- [ ] `searchableChatTypes` передан явно, а не оставлен пустым?
- [ ] В списке только типы чатов, нужные сценарию?
- [ ] Данные чата читаются из `customData.imChat`, а не из `id`?
- [ ] Учтено различие поиска для интранет- и экстранет-пользователей?

## Связанные разделы

- @docs/ui/entity-selector/standard-providers.md — обзор провайдеров.
- @docs/ui/entity-selector/standard-providers-im-bot.md — провайдер `im-bot`.
- @docs/ui/entity-selector/standard-providers-im-recent.md — последние чаты.
