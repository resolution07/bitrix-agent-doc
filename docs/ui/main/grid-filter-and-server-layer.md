---
title: "Связка main.ui.grid с фильтром и серверный слой"
description: "Совместная работа таблицы и фильтра на одном GRID_ID, получение строк через ORM и серверный слой Bitrix\\Main\\Grid с ComponentParams::get."
ai_summary: "Фильтр и грид связывают одинаковым идентификатором: FilterOptions::getFilter дает значения, GridOptions::getSorting — сортировку, затем строки готовят по выборке. Для сложных списков используют серверный слой Bitrix\\Main\\Grid и ComponentParams::get($grid)."
tags: [bitrix, ui, grid, filter, php, orm]
---

# Связка main.ui.grid с фильтром и серверный слой

## Описание

Используйте один идентификатор для фильтра и грида. Сначала получите значения фильтра, затем выберите строки с учетом условий и передайте эти строки в грид.

После применения фильтра компонент обновляет связанную таблицу, а серверный код страницы каждый раз получает значения фильтра, применяет их к выборке и готовит новый набор строк.

Для сложных списков используйте серверный слой `Bitrix\Main\Grid`, если в модуле уже есть класс грида и провайдеры данных. Класс `Bitrix\Main\Grid\Component\ComponentParams` преобразует объект грида в параметры компонента.

## Границы

- Покрывает: связку `FILTER_ID` и `GRID_ID`, `FilterOptions::getFilter()`, `GridOptions::getSorting()`, серверный слой `Bitrix\Main\Grid` и `ComponentParams::get($grid)`.
- Не покрывает: параметры самого компонента таблицы и типы полей фильтра.
- Смежное — `@docs/ui/main/grid.md` — вывод таблицы; `@docs/ui/main/filter.md` — компонент фильтра.

## Как выбрать

- Список простой — соберите `ROWS` вручную и передайте в `main.ui.grid`.
- В модуле есть класс грида и провайдеры данных — используйте `Bitrix\Main\Grid` и `ComponentParams::get($grid)`.

## Параметры

- `FilterOptions::getFilter($filterFields)` — значения, выбранные пользователем.
- `GridOptions::getSorting([...])` — текущая сортировка.
- `Grid::processRequest()` — обработка запроса грида.
- `Grid::setRawRows($items)` — исходные строки.
- `Grid::getPagination()->setRecordCount($totalCount)` — количество записей.
- `ComponentParams::get($grid)` — параметры для `bitrix:main.ui.grid`.

`ComponentParams::get()` подготавливает `GRID_ID`, `ROWS`, `COLUMNS`, параметры пагинации, панель действий, сортировку, AJAX-настройки и меню настроек грида.

## Пример

```php
<?php

use Bitrix\Main\UI\Filter\Options as FilterOptions;
use Bitrix\Main\Grid\Options as GridOptions;

$gridId = 'orders_grid';
$filterFields = [
    ['id' => 'FIND', 'name' => 'Поиск'],
    ['id' => 'STATUS', 'name' => 'Статус', 'type' => 'list'],
];

$filterOptions = new FilterOptions($gridId);
$filter = $filterOptions->getFilter($filterFields);

$ormFilter = [];
if (!empty($filter['FIND']))
{
    $ormFilter['%TITLE'] = $filter['FIND'];
}
if (!empty($filter['STATUS']))
{
    $ormFilter['=STATUS'] = $filter['STATUS'];
}

$gridOptions = new GridOptions($gridId);
$sorting = $gridOptions->getSorting([
    'sort' => [
        'ID' => 'desc',
    ],
]);

$items = getOrders($ormFilter, $sorting['sort']);
$rows = prepareGridRows($items);

$APPLICATION->IncludeComponent(
    'bitrix:main.ui.filter',
    '',
    [
        'FILTER_ID' => $gridId,
        'GRID_ID' => $gridId,
        'FILTER' => $filterFields,
        'ENABLE_LABEL' => true,
    ]
);

$APPLICATION->IncludeComponent(
    'bitrix:main.ui.grid',
    '',
    [
        'GRID_ID' => $gridId,
        'COLUMNS' => $columns,
        'ROWS' => $rows,
        'SORT' => $sorting['sort'],
        'AJAX_MODE' => 'Y',
        'AJAX_OPTION_JUMP' => 'N',
        'AJAX_OPTION_HISTORY' => 'N',
    ]
);
```

Серверный слой:

```php
<?php

use Bitrix\Main\Grid\Component\ComponentParams;

$grid->processRequest();
$grid->getPagination()->setRecordCount($totalCount);
$grid->setRawRows($items);

$APPLICATION->IncludeComponent(
    'bitrix:main.ui.grid',
    '',
    ComponentParams::get($grid)
);
```

## Антипаттерны

### ❌ Разные идентификаторы фильтра и грида
```php
// ПЛОХО
'FILTER_ID' => 'orders_filter',
'GRID_ID' => 'orders_grid',
```
**Почему плохо:** фильтр не знает, какую таблицу обновлять, и после применения условий страница не перерисовывает список.
**Как надо:** передавать один идентификатор в `FILTER_ID` и `GRID_ID`.

### ❌ Фильтрация массива строк вместо выборки
```php
// ПЛОХО
$rows = array_filter($rows, fn($row) => $row['STATUS'] === $filter['STATUS']);
```
**Почему плохо:** в память загружаются все записи, а пагинация и общее количество становятся неверными.
**Как надо:** строить `$ormFilter` и применять его в запросе `getList()`.

### ❌ Копирование параметров грида вручную при серверном слое
```php
// ПЛОХО
'GRID_ID' => $gridId, 'ROWS' => $rows, 'COLUMNS' => $columns,
```
**Почему плохо:** теряются пагинация, панель действий, сортировка и AJAX-настройки, которые готовит `ComponentParams`.
**Как надо:** передавать результат `ComponentParams::get($grid)`.

## Чек-лист

- [ ] `FILTER_ID` и `GRID_ID` совпадают?
- [ ] Условия фильтра применяются в `getList()`, а не к массиву строк?
- [ ] Сортировка получена через `GridOptions::getSorting()`?
- [ ] `setRecordCount()` вызывается с общим числом записей?
- [ ] При серверном слое параметры берутся из `ComponentParams::get($grid)`?

## Связанные разделы

- @docs/ui/main/grid.md — вывод таблицы.
- @docs/ui/main/filter.md — компонент фильтра.
- @docs/ui/main/filter-values.md — получение значений фильтра.
