---
title: "Класс Entity в Dialog"
description: "JS-класс Entity: id типа объекта, getOptions для провайдера, searchFields, dynamicLoad, dynamicSearch, filters и itemOptions."
ai_summary: "new Entity(entityOptions) создает тип объекта; параметр id обязателен. getOptions() возвращает параметры, которые получит PHP-провайдер, itemOptions и tagOptions задают общие настройки элементов и тегов. Методы hasDynamicLoad и hasDynamicSearch показывают режим загрузки, addFilter и getFilters управляют фильтрами."
tags: [bitrix, ui, entity-selector, dialog, entity, javascript]
---

# Класс Entity в Dialog

## Описание

`new Entity(entityOptions)` создает тип объекта. Параметр `id` обязателен. Обычно типы объектов передают в `DialogOptions.entities`, и диалог создает их сам; класс нужен, когда тип добавляют методом `Dialog.addEntity()` или настраивают после создания.

`Entity` объединяет элементы одного типа и хранит общие параметры отображения, поиска и загрузки. Параметры `options` получает PHP-провайдер.

## Границы

- Покрывает: JS-класс `Entity` — `getId()`, `getOptions()`, `getItemOptions()`, `hasDynamicLoad()`, `hasDynamicSearch()`, `getFilters()`, `addFilter()`.
- Не покрывает: структуру `EntityOptions`, загрузку элементов и клиентский поиск.
- Смежное — `@docs/ui/entity-selector/dialog-entity-options.md`: параметры `EntityOptions`.
- Смежное — `@docs/ui/entity-selector/dialog-entities.md`: загрузка элементов.

## Как выбрать

- Если тип нужен при создании диалога — передавайте его в `DialogOptions.entities`.
- Если тип добавляется позже — используйте `Dialog.addEntity(new Entity(...))`.

## Параметры

**Идентификация и параметры**

| Метод | Что делает |
| --- | --- |
| `getId()` | Возвращает идентификатор типа объекта |
| `getOptions()` | Возвращает параметры для PHP-провайдера |
| `getItemOptions()` | Возвращает общие параметры элементов типа |
| `getItemOption(option, entityType)` | Возвращает один общий параметр элемента |
| `getTagOptions()` | Возвращает общие параметры тегов |
| `getTagOption(option, entityType)` | Возвращает один общий параметр тега |
| `getBadges(item)` | Возвращает бейджи для элемента |
| `Entity.getItemOption(entityId, option, entityType)` | Возвращает параметр без создания экземпляра |
| `Entity.getTagOption(entityId, option, entityType)` | Возвращает параметр тега без экземпляра |

**Поиск и загрузка**

| Метод | Что делает |
| --- | --- |
| `isSearchable()` / `setSearchable(flag)` | Участие типа в поиске |
| `getSearchFields()` / `setSearchFields(searchFields)` | Поля клиентского поиска |
| `setSearchCacheLimits(limits)` / `getSearchCacheLimits()` | Ограничения кеша поиска |
| `hasDynamicLoad()` / `setDynamicLoad(flag)` | Серверная загрузка элементов |
| `hasDynamicSearch()` / `setDynamicSearch(flag)` | Серверный поиск |
| `getDynamicSearchMatchMode()` / `setDynamicSearchMatchMode(mode)` | Режим сопоставления |
| `getFilters()` / `addFilter(filterOptions)` / `addFilters(filtersOptions)` / `getFilter(id)` | Фильтры типа объекта |
| `getSubstituteEntityId()` | Идентификатор типа-замены для провайдера |
| `shouldFillRecentItems()` | Может ли провайдер заполнять недавние |

## Пример

```js
const entity = dialog.addEntity(new Entity({
    id: 'project',
    dynamicLoad: true,
    dynamicSearch: true,
    searchFields: [
        { name: 'code', type: 'string' },
    ],
}));

if (entity.hasDynamicSearch())
{
    dialog.search('внедрение');
}
```

## Антипаттерны

### ❌ Изменение `dynamicSearch` после загрузки диалога
```js
// ПЛОХО: поиск уже настроен по прежнему режиму
dialog.getEntity('project').setDynamicSearch(true);
dialog.search('внедрение');
```
**Почему плохо:** тип объекта и провайдер уже инициализированы для исходного режима. Переключение после загрузки не гарантирует серверный поиск.
**Как надо:** задавать `dynamicLoad` и `dynamicSearch` в `DialogOptions.entities` до открытия диалога.

### ❌ `addFilter()` с незарегистрированным идентификатором

```js
entity.addFilter({ id: 'activeProjects' });
```
**Почему плохо:** сервер не найдет класс фильтра, и ограничение не применится.
**Как надо:** регистрировать фильтр в настройках модуля и передавать его `id`.

## Чек-лист

- [ ] Тип объекта создается с обязательным `id`?
- [ ] `dynamicLoad` и `dynamicSearch` заданы до открытия диалога?
- [ ] `addFilter()` получает `id` фильтра, зарегистрированного в модуле?
- [ ] `getOptions()` возвращает параметры, которые ожидает PHP-провайдер?

## Связанные разделы

- @docs/ui/entity-selector/dialog-entity-options.md — параметры `EntityOptions`.
- @docs/ui/entity-selector/data-providers-filters.md — фильтры типа объекта.
- @docs/ui/entity-selector/dialog-entities.md — загрузка элементов.
