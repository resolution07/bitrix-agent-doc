---
title: "Типы объектов и загрузка элементов Dialog"
description: "Параметр entities в Dialog: серверная загрузка через dynamicLoad, поиск через dynamicSearch, itemOptions и проверка подключения провайдера."
ai_summary: "Тип объекта в entities объединяет элементы с общими параметрами загрузки, поиска и отображения. По id сервер находит зарегистрированный PHP-провайдер. dynamicLoad загружает элементы при открытии, dynamicSearch подключает серверный поиск, itemOptions задает общие параметры элементов типа. Без доступного провайдера серверная загрузка не работает."
tags: [bitrix, ui, entity-selector, dialog, entities, dynamic-load, javascript]
---

# Типы объектов и загрузка элементов Dialog

## Описание

Тип объекта соответствует настройке `entities` и классу `Entity` в API. Он объединяет элементы с общими параметрами загрузки, поиска и отображения.

В `entities` передайте `id` типа объекта и параметры, которые нужны для сценария. По `id` сервер находит зарегистрированный PHP-провайдер, если диалог загружает или ищет элементы на сервере.

Глобальные настройки типа объекта задаются в `config.php` JavaScript-расширения и применяются во всех диалогах. Локальные настройки из `entities` при создании `Dialog` уточняют сценарий конкретной формы.

## Границы

- Покрывает: параметр `entities` в `Dialog` — `id`, `dynamicLoad`, `dynamicSearch`, `itemOptions`, `tagOptions`, `filters`, `searchFields`, `searchCacheLimits`.
- Не покрывает: полный список `EntityOptions` и класс `Entity`.
- Смежное — `@docs/ui/entity-selector/dialog-entity-options.md`: все параметры `EntityOptions`.
- Смежное — `@docs/ui/entity-selector/data-providers.md`: регистрация провайдера.

## Как выбрать

- Если элементы известны на странице — передавайте их в `items`, без `entities`.
- Если элементы нужно получать с сервера — `entities` с `dynamicLoad: true`.
- Если нужен серверный поиск — `dynamicSearch: true` и `doSearch()` в провайдере.

## Параметры

- `entities[].id` — идентификатор типа объекта; должен совпадать с `entityId` провайдера.
- `entities[].dynamicLoad` — разрешает загружать элементы с сервера.
- `entities[].dynamicSearch` — разрешает искать элементы на сервере.
- `entities[].itemOptions` — общие параметры `ItemOptions` для элементов типа.
- `entities[].tagOptions` — общие параметры тегов в `TagSelector`.
- `entities[].filters` — фильтры, которые провайдер применяет при загрузке и поиске.
- `entities[].searchFields` — поля клиентского поиска.
- `entities[].searchCacheLimits` — регулярные выражения строк, которые не кешируются.

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    entities: [
        {
            id: 'project',
            dynamicLoad: true,
            dynamicSearch: true,
            itemOptions: {
                default: {
                    avatar: '/upload/project-default.svg',
                },
            },
        },
    ],
});
```

В примере тип объекта `project` использует серверную загрузку и поиск, а параметр `itemOptions.default.avatar` задает аватар по умолчанию для элементов этого типа.

Загрузка нескольких типов объектов:

```js
const dialog = new Dialog({
    targetNode: button,
    enableSearch: true,
    context: 'MY_MODULE_USERS',
    entities: [
        {
            id: 'user',
        },
        {
            id: 'department',
        },
    ],
});
```

### Если элементы не загружаются

- `entities[].id` совпадает с `entityId` зарегистрированного провайдера;
- модуль, который регистрирует провайдер, установлен;
- метод `isAvailable()` провайдера возвращает `true` для текущего пользователя;
- для серверного поиска включен `dynamicSearch`;
- ошибки загрузки обрабатываются через `onLoadError`, `Entity:onError` или `Entity:{entityId}:onError`.

## Антипаттерны

### ❌ `dynamicLoad` без зарегистрированного провайдера
```js
// ПЛОХО: провайдер project не зарегистрирован в настройках модуля
const dialog = new Dialog({
    targetNode: button,
    entities: [{ id: 'project', dynamicLoad: true }],
});
```
**Почему плохо:** серверная часть не найдет провайдер по `entityId`, и диалог останется без элементов.
**Как надо:** зарегистрировать провайдер в `ui.entity-selector` или использовать стандартный тип из @docs/ui/entity-selector/standard-providers.md.

### ❌ Разные идентификаторы в `entities[].id` и `items[].entityId`

```js
entities: [{ id: 'project' }],
items: [{ id: 1, entityId: 'projects', title: 'Проект' }]
```
**Почему плохо:** локальные и серверные элементы одного типа начинают считаться разными типами, ломаются выбор и история.
**Как надо:** использовать единый `entityId`.

## Чек-лист

- [ ] `entities[].id` совпадает с `entityId` зарегистрированного провайдера?
- [ ] `items[].entityId` совпадает с `entities[].id` для того же типа?
- [ ] `dynamicLoad` и `dynamicSearch` включены только при доступном провайдере?
- [ ] Ошибки загрузки обрабатываются через `onLoadError` или `Entity:onError`?

## Связанные разделы

- @docs/ui/entity-selector/dialog-entity-options.md — все параметры `EntityOptions`.
- @docs/ui/entity-selector/data-providers.md — регистрация провайдера.
- @docs/ui/entity-selector/dialog-search.md — поиск и кеширование.
