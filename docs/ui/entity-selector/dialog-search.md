---
title: "Поиск в Dialog и создание элемента"
description: "Настройка поиска Dialog: enableSearch, серверный dynamicSearch, кеширование запросов, searchCacheLimits и создание элемента через Search:onItemCreateAsync."
ai_summary: "enableSearch включает строку поиска; по умолчанию клиентский поиск идет по title и subtitle. dynamicSearch включает серверный поиск через doSearch(). Диалог кеширует запросы, если они кешируемы; searchCacheLimits и setCacheable(false) управляют исключениями. allowCreateItem разрешает создание элемента из строки в обработчике Search:onItemCreateAsync."
tags: [bitrix, ui, entity-selector, dialog, search, cache, javascript]
---

# Поиск в Dialog и создание элемента

## Описание

Параметр `enableSearch: true` включает строку поиска. По умолчанию клиентский поиск выполняется по заголовку и подзаголовку элемента. Для серверного поиска укажите `dynamicSearch: true` в настройках типа объекта и реализуйте метод `doSearch()` в провайдере.

Параметр `dynamicSearch` работает только вместе с доступным PHP-провайдером. Если провайдер не зарегистрирован или недоступен текущему пользователю, серверный поиск не вернет элементы.

Диалог кеширует поисковые запросы, если запрос можно кешировать и для него не нужен серверный поиск. При следующем уточнении уже загруженной строки диалог не отправляет повторный AJAX-запрос.

## Границы

- Покрывает: поиск в диалоге — `enableSearch`, `dynamicSearch`, кеширование запросов, `searchCacheLimits`, `allowCreateItem` и `Search:onItemCreateAsync`.
- Не покрывает: объект `SearchQuery` и полный список событий диалога.
- Смежное — `@docs/ui/entity-selector/dialog-options.md`: `DialogOptions` и `SearchOptions`.
- Смежное — `@docs/ui/entity-selector/data-providers-search-query.md`: объект `SearchQuery`.

## Как выбрать

- Если данные уже на клиенте — хватает `enableSearch` с поиском по `title` и `subtitle`.
- Если данные на сервере — включайте `dynamicSearch` и реализуйте `doSearch()`.

## Параметры

- `enableSearch` — включает строку поиска, по умолчанию `false`.
- `searchOptions.allowCreateItem` — разрешает создание элемента из строки, по умолчанию `false`.
- `searchOptions.footerOptions.label` — текст перед ссылкой создания элемента.
- `searchTabOptions` — настройки системной вкладки поиска, включая `stubOptions`.
- `entities[].searchCacheLimits` — регулярные выражения строк, которые не нужно кешировать.

Провайдер может отключить кеширование конкретного ответа методом `$searchQuery->setCacheable(false)`, если результат неполный и при уточнении строки нужно снова обратиться к серверу.

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    enableSearch: true,
    entities: [
        {
            id: 'project',
            dynamicSearch: true,
            searchCacheLimits: [
                '^\\d{1,3}$',
            ],
        },
    ],
});
```

```php
use Bitrix\UI\EntitySelector\Dialog;
use Bitrix\UI\EntitySelector\SearchQuery;

public function doSearch(SearchQuery $searchQuery, Dialog $dialog): void
{
    if (mb_strlen($searchQuery->getQuery()) < 3)
    {
        $searchQuery->setCacheable(false);
    }
}
```

Создание элемента из поисковой строки:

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
                });

                if (item)
                {
                    item.select();
                }

                resolve();
            });
        },
    },
});
```

## Антипаттерны

### ❌ `Date.now()` как постоянный идентификатор
```js
// ПЛОХО: после перезагрузки элемент не найдется
dialog.addItem({ id: Date.now(), entityId: 'project', title: 'Новый проект' });
```
**Почему плохо:** временный локальный `id` не связан с записью на сервере, и выбранный элемент нельзя восстановить.
**Как надо:** сначала создать запись во внешнем коде и передать в `id` ее постоянный идентификатор.

### ❌ `dynamicSearch` без `doSearch()` в провайдере

```js
entities: [{ id: 'project', dynamicSearch: true }]
```
**Почему плохо:** серверный поиск не вернет элементы, и строка поиска будет пустой при вводе.
**Как надо:** реализовать `doSearch()` и проверить `isAvailable()`.

## Чек-лист

- [ ] `dynamicSearch` включен только при доступном провайдере с `doSearch()`?
- [ ] Неполная выдача помечается через `setCacheable(false)`?
- [ ] `Date.now()` не используется как постоянный `id` элемента?
- [ ] `searchCacheLimits` заданы для строк, которые нельзя кешировать?

## Связанные разделы

- @docs/ui/entity-selector/dialog-options.md — `DialogOptions` и `SearchOptions`.
- @docs/ui/entity-selector/data-providers-search-query.md — объект `SearchQuery`.
- @docs/ui/entity-selector/dialog-events.md — событие `Search:onItemCreateAsync`.
