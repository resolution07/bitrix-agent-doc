---
title: "Параметры EntityOptions"
description: "EntityOptions Dialog: id типа объекта, options для провайдера, itemOptions, filters, searchFields, dynamicLoad, dynamicSearch и substituteEntityId."
ai_summary: "EntityOptions описывает тип объекта. id совпадает с entityId провайдера, options получает PHP-провайдер в конструкторе, itemOptions и tagOptions задают общие параметры элементов и тегов. filters принимает массив объектов id и options, searchFields добавляет поля клиентского поиска. dynamicLoad и dynamicSearch работают только с доступным провайдером."
tags: [bitrix, ui, entity-selector, dialog, entity-options, javascript]
---

# Параметры EntityOptions

## Описание

`EntityOptions` описывает тип объекта. Для стандартных типов используйте их `id`. Для типа объекта своего модуля зарегистрируйте PHP-провайдер.

Параметр `options` получает PHP-провайдер в конструкторе. Через него передаются настройки загрузки, поиска и отображения, которые провайдер читает методами `getOption()`.

## Границы

- Покрывает: `EntityOptions` — `id`, `options`, `itemOptions`, `tagOptions`, `badgeOptions`, `filters`, `searchFields`, `dynamicLoad`, `dynamicSearch`, `substituteEntityId`.
- Не покрывает: JS-класс `Entity`, регистрацию провайдера и фильтры `BaseFilter`.
- Смежное — `@docs/ui/entity-selector/dialog-entities.md`: загрузка элементов типа.
- Смежное — `@docs/ui/entity-selector/dialog-search.md`: клиентский и серверный поиск.

## Как выбрать

- Если достаточно клиентского поиска по `title` и `subtitle` — оставляйте `dynamicSearch: false`.
- Если нужен серверный поиск — `dynamicSearch: true` и `doSearch()` в провайдере.

## Параметры

| Параметр | Тип | Описание |
| --- | --- | --- |
| `id` | `string` | Идентификатор типа объекта |
| `options` | `Object` | Параметры, которые получит PHP-провайдер в конструкторе |
| `itemOptions` | `Object` | Общие параметры `ItemOptions` для элементов этого типа |
| `tagOptions` | `Object` | Общие параметры тегов этого типа в `TagSelector` |
| `badgeOptions` | `Object[]` | Общие параметры бейджей элементов типа |
| `filters` | `Object[]` | Фильтры, которые провайдер использует при загрузке и поиске |
| `searchable` | `boolean` | Включает тип объекта в поиск. По умолчанию `true` |
| `searchFields` | `Object[]` | Поля элемента, которые участвуют в клиентском поиске |
| `searchCacheLimits` | `string[]` | Регулярные выражения строк, которые не нужно кешировать |
| `dynamicLoad` | `boolean` | Разрешает загружать элементы типа с сервера. По умолчанию `false` |
| `dynamicSearch` | `boolean` | Разрешает искать элементы типа на сервере. По умолчанию `false` |
| `dynamicSearchMatchMode` | `'all'` или `'exact'` | Режим сопоставления при динамическом поиске. По умолчанию `exact` |
| `substituteEntityId` | `string` | Идентификатор типа объекта-замены для провайдера |
| `fillRecentItems` | `boolean` | Разрешает провайдеру заполнять недавние элементы. По умолчанию `true` |

`filters` принимает массив объектов вида `{ id, options }`. В `id` передайте идентификатор зарегистрированного фильтра, в `options` — параметры, которые получит PHP-класс фильтра.

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    enableSearch: true,
    entities: [
        {
            id: 'project',
            searchFields: [
                { name: 'code', type: 'string' },
                { name: 'title', system: true, searchable: false },
            ],
            filters: [
                {
                    id: 'my.module.activeProjects',
                    options: {
                        departmentId: 15,
                    },
                },
            ],
        },
    ],
});
```

По умолчанию клиентский поиск использует поля `title` и `subtitle`. Параметр `searchFields` добавляет поля для индексации. Чтобы исключить системное поле из поиска, передайте поле с тем же `name`, `system: true` и `searchable: false`.

## Антипаттерны

### ❌ `filters` без зарегистрированного класса
```js
// ПЛОХО: id фильтра не зарегистрирован в настройках модуля
filters: [{ id: 'activeUsers' }]
```
**Почему плохо:** сервер не найдет класс фильтра, и ограничение не применится. Пользователь увидит элементы, которые сценарий должен был исключить.
**Как надо:** регистрировать фильтр в `ui.entity-selector` и передавать полный идентификатор.

### ❌ `dynamicSearchMatchMode: 'all'` без необходимости

```js
dynamicSearchMatchMode: 'all'
```
**Почему плохо:** режим `all` расширяет совпадения и может вернуть лишние элементы в поиске.
**Как надо:** оставлять `exact`, если сценарий не требует поиска по всем словам.

## Чек-лист

- [ ] `id` совпадает с `entityId` провайдера, зарегистрированного в модуле?
- [ ] `filters[].id` указывает на зарегистрированный класс фильтра?
- [ ] `options` содержит параметры, которые провайдер читает через `getOption()`?
- [ ] `dynamicSearchMatchMode` меняется на `all` только при необходимости?
- [ ] Дополнительные поля поиска добавлены через `searchFields`, а не правкой ядра?

## Связанные разделы

- @docs/ui/entity-selector/dialog-entities.md — загрузка элементов типа.
- @docs/ui/entity-selector/data-providers-filters.md — фильтры типа объекта.
- @docs/ui/entity-selector/dialog-search.md — клиентский и серверный поиск.
