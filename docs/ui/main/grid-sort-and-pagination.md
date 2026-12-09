---
title: "Сортировка и пагинация в main.ui.grid"
description: "Сортировка и постраничная навигация таблицы main.ui.grid: Options::getSorting, ALLOW_SORT, PageNavigation, getNavParams, PAGE_SIZES и SHOW_PAGINATION."
ai_summary: "Сортируемую колонку помечают ключом sort и включают ALLOW_SORT, направление передают в SORT. Пагинацию строят на PageNavigation: getNavParams дает размер страницы, setRecordCount — число записей. Компонент выводит навигацию, но не ограничивает выборку."
tags: [bitrix, ui, grid, sorting, pagination, php]
---

# Сортировка и пагинация в main.ui.grid

## Описание

Чтобы колонка стала сортируемой, передайте ей ключ `sort` и включите `ALLOW_SORT`. Текущее направление сортировки передайте в `SORT`.

Компонент показывает состояние сортировки в заголовке, но данные должны прийти уже отсортированными. Если источник данных — ORM, передайте полученный массив в параметр `order` метода `getList()`.

Для постраничной навигации подготовьте объект `Bitrix\Main\UI\PageNavigation`, задайте количество записей и передайте объект в `NAV_OBJECT`. Компонент выводит навигацию, но не ограничивает исходные данные сам: примените к выборке `$nav->getLimit()` и `$nav->getOffset()`.

Если передан `ROW_LAYOUT`, компонент отключает сортировку колонок и строк.

## Границы

- Покрывает: `ALLOW_SORT`, `SORT`, `Options::getSorting()`, `PageNavigation`, `getNavParams()`, `NAV_OBJECT`, `PAGE_SIZES`, `SHOW_PAGINATION` и `TOTAL_ROWS_COUNT`.
- Не покрывает: описание колонок и строк, действия строк.
- Смежное — `@docs/ui/main/grid.md` — вывод таблицы; `@docs/ui/main/grid-columns-and-rows.md` — ключи колонок и строк.

## Как выбрать

- Нужна сортировка — задайте `sort` у колонки, включите `ALLOW_SORT` и передайте `SORT`.
- Нужна пагинация — используйте `PageNavigation` с `setRecordCount()` и `NAV_OBJECT`.
- Нужен выбор размера страницы — берите значение из `getNavParams()`.

## Параметры

- `ALLOW_SORT` — включает сортировку по колонкам с ключом `sort`.
- `SORT` — текущая сортировка, например `['ID' => 'desc']`.
- `NAV_OBJECT` — объект `PageNavigation`.
- `TOTAL_ROWS_COUNT` — общее количество записей.
- `SHOW_PAGINATION` — показ постраничной навигации.
- `SHOW_TOTAL_COUNTER` — показ общего количества.
- `PAGE_SIZES` — варианты размера страницы (`NAME`, `VALUE`).
- `SHOW_PAGESIZE` — переключатель размера страницы.

Методы `Bitrix\Main\Grid\Options`: `getSorting(['sort' => [...], 'vars' => [...]])` возвращает текущую сортировку, `getNavParams(['nPageSize' => 20])` — параметры навигации.

## Пример

```php
<?php

use Bitrix\Main\Grid\Options;

$gridOptions = new Options($gridId);
$sorting = $gridOptions->getSorting([
    'sort' => [
        'ID' => 'desc',
    ],
    'vars' => [
        'by' => 'by',
        'order' => 'order',
    ],
]);

$sort = $sorting['sort'];
```

```php
<?php

$APPLICATION->IncludeComponent(
    'bitrix:main.ui.grid',
    '',
    [
        'GRID_ID' => $gridId,
        'COLUMNS' => $columns,
        'ROWS' => $rows,
        'SORT' => $sort,
        'ALLOW_SORT' => true,
    ]
);
```

```php
<?php

use Bitrix\Main\Grid\Options;
use Bitrix\Main\UI\PageNavigation;

$gridOptions = new Options($gridId);
$navParams = $gridOptions->getNavParams([
    'nPageSize' => 20,
]);

$nav = new PageNavigation('orders');
$nav->allowAllRecords(false)
    ->setPageSize((int)$navParams['nPageSize'])
    ->initFromUri()
;

$nav->setRecordCount($totalCount);

$APPLICATION->IncludeComponent(
    'bitrix:main.ui.grid',
    '',
    [
        'GRID_ID' => $gridId,
        'COLUMNS' => $columns,
        'ROWS' => $rows,
        'NAV_OBJECT' => $nav,
        'TOTAL_ROWS_COUNT' => $totalCount,
        'SHOW_PAGINATION' => true,
        'SHOW_TOTAL_COUNTER' => true,
        'PAGE_SIZES' => [
            ['NAME' => '10', 'VALUE' => '10'],
            ['NAME' => '20', 'VALUE' => '20'],
            ['NAME' => '50', 'VALUE' => '50'],
        ],
        'SHOW_PAGESIZE' => true,
    ]
);
```

## Антипаттерны

### ❌ Сортировка только на клиенте
```php
// ПЛОХО
'ALLOW_SORT' => true,
// выборка без order
```
**Почему плохо:** компонент лишь показывает стрелку в заголовке, а строки остаются в исходном порядке — сортировка «не работает».
**Как надо:** передавать `$sort` в выборку данных, например в `order` метода `getList()`.

### ❌ Пагинация без ограничения выборки
```php
// ПЛОХО
'NAV_OBJECT' => $nav,
// getList без limit и offset
```
**Почему плохо:** на страницу попадают все записи, а навигация показывает только часть — нагрузка и неверные счетчики.
**Как надо:** применять `$nav->getLimit()` и `$nav->getOffset()` к запросу.

### ❌ Ручной `nPageSize` мимо `Grid\Options`
```php
// ПЛОХО
$nav->setPageSize(20);
```
**Почему плохо:** пользовательский выбор размера страницы из интерфейса игнорируется и теряется между запросами.
**Как надо:** брать размер через `$gridOptions->getNavParams()`.

## Чек-лист

- [ ] Колонки с `sort` сопровождены `ALLOW_SORT`?
- [ ] `SORT` передается в `order` выборки `getList()`?
- [ ] К выборке применены `$nav->getLimit()` и `$nav->getOffset()`?
- [ ] Размер страницы берется из `$gridOptions->getNavParams()`?
- [ ] `setRecordCount()` вызван с общим количеством записей?

## Связанные разделы

- @docs/ui/main/grid.md — вывод таблицы.
- @docs/ui/main/grid-columns-and-rows.md — ключи колонок и строк.
- @docs/orm/querying-data/group-order-limit.md — параметры `order`, `limit` и `offset` в ORM.
