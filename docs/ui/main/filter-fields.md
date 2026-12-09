---
title: "Поля фильтра main.ui.filter: типы"
description: "Типы полей фильтра main.ui.filter: string, textarea, list с multiple, number с диапазоном, date и custom_date, entity_selector, dest_selector и custom_entity."
ai_summary: "Поле фильтра описывают ключами id, name, type, items, params и exclude. Список поддерживает множественный выбор через params.multiple, число и дата возвращают служебные ключи _from и _to, entity_selector подключает ui.entity-selector через params.dialogOptions."
tags: [bitrix, ui, filter, fields, php]
---

# Поля фильтра main.ui.filter: типы

## Описание

Основные ключи поля: `id` — обязательный идентификатор, по которому значение возвращается в массиве фильтра; `name` — обязательная подпись в интерфейсе; `type` — тип поля (по умолчанию строковое, значение в нижнем регистре); `default` — показывает поле по умолчанию; `items` — варианты для списков; `params` — дополнительные параметры; `exclude` — подтипы даты, которые нужно убрать; `sectionId` — секция при группировке через `HEADERS_SECTIONS`.

Типы полей: `string`, `textarea`, `list`, `number`, `date`, `custom_date`, `entity_selector`, `dest_selector`, `custom_entity`.

## Границы

- Покрывает: типы полей `main.ui.filter` — `string`, `textarea`, `list`, `number`, `date`, `custom_date`, `entity_selector`, `dest_selector`, `custom_entity` и ключи `id`, `name`, `type`, `items`, `params`, `exclude`.
- Не покрывает: вывод компонента фильтра, получение значений и пресеты.
- Смежное — `@docs/ui/main/filter.md` — вывод фильтра и параметры компонента; `@docs/ui/main/filter-values.md` — получение значений.

## Как выбрать

- Нужен выбор из готового списка — `list`, для нескольких значений добавьте `params.multiple`.
- Нужен выбор пользователя или другого объекта — `entity_selector` через `params.dialogOptions`.
- Нужны диапазоны — `number` с ключами `_from` и `_to` либо `date` с `exclude`.

## Параметры

- `string` и `textarea` возвращают значение по ключу поля.
- `list` возвращает выбранное значение; для множественного выбора передайте `params.multiple = 'Y'`, и значение обрабатывайте как набор вариантов.
- `number` поддерживает диапазон и возвращает ключи `_from`, `_to`, `_numsel`.
- `date` показывает готовые периоды и ручной диапазон; при `time: true` выбирается и время; подтипы определены в `Bitrix\Main\UI\Filter\DateType`.
- `custom_date` возвращает ключи `_days`, `_months`, `_years`.
- `entity_selector` подключает `ui.entity-selector`, настройки диалога передают в `params.dialogOptions`; `addEntityIdToResult = 'Y'` сохраняет тип объекта вместе с идентификатором.
- `dest_selector` — прежний селектор адресатов для существующих интерфейсов.
- `custom_entity` — поле обрабатывает выбор своим JavaScript-кодом.

## Пример

```php
<?php

$field = [
    'id' => 'STATUS',
    'name' => 'Статус',
    'type' => 'list',
    'params' => [
        'multiple' => 'Y',
    ],
    'items' => [
        'new' => 'Новый',
        'progress' => 'В работе',
        'done' => 'Выполнен',
    ],
];
```

```php
<?php

use Bitrix\Main\UI\Filter\DateType;

$field = [
    'id' => 'DATE_CREATE',
    'name' => 'Дата создания',
    'type' => 'date',
    'exclude' => [
        DateType::LAST_60_DAYS,
        DateType::LAST_90_DAYS,
    ],
];
```

```php
<?php

$field = [
    'id' => 'RESPONSIBLE_ID',
    'name' => 'Ответственный',
    'type' => 'entity_selector',
    'params' => [
        'multiple' => 'Y',
        'dialogOptions' => [
            'context' => 'orders_filter',
            'entities' => [
                [
                    'id' => 'user',
                ],
            ],
        ],
    ],
];
```

## Антипаттерны

### ❌ Тип поля в верхнем регистре
```php
// ПЛОХО
'type' => 'LIST',
```
**Почему плохо:** тип передается в нижнем регистре; значение в другом регистре не распознается и поле станет строковым.
**Как надо:** писать `'type' => 'list'`.

### ❌ `dest_selector` в новом интерфейсе
```php
// ПЛОХО
'type' => 'dest_selector',
```
**Почему плохо:** это прежний селектор, он остается для существующих страниц и не получает новых возможностей.
**Как надо:** использовать `entity_selector` с `ui.entity-selector`.

### ❌ Множественный список без обработки массива
```php
// ПЛОХО
$ormFilter['=STATUS'] = $filter['STATUS'];
```
**Почему плохо:** при `multiple` в значении приходит массив, и сравнение с одним значением не сработает.
**Как надо:** проверять тип значения и передавать массив в `@STATUS` или `=STATUS` в зависимости от логики.

## Исключения и legacy

- `dest_selector` оставлен для существующих интерфейсов: в новом фильтре используйте `entity_selector`, старый тип не получает новых возможностей.

## Чек-лист

- [ ] У каждого поля заданы обязательные `id` и `name`?
- [ ] `type` записан в нижнем регистре?
- [ ] Для `list` с `params.multiple` значение обрабатывается как массив?
- [ ] `entity_selector` получает `dialogOptions` с `context` и `entities`?
- [ ] `dest_selector` не используется в новом интерфейсе?

## Связанные разделы

- @docs/ui/main/filter.md — вывод фильтра и параметры компонента.
- @docs/ui/main/filter-values.md — получение значений.
- @docs/ui/controls/select.md — селектор объектов.
