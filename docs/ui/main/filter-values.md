---
title: "Значения фильтра, пресеты и связка с гридом"
description: "Значения main.ui.filter: Options::getFilter, служебные ключи диапазонов _from и _to, пресеты FILTER_PRESETS и связка фильтра с таблицей main.ui.grid."
ai_summary: "Options::getFilter($fields) возвращает выбранные значения, для диапазонов добавляются ключи _from, _to, _datesel и _numsel. Пресет задает name, default и fields. Один идентификатор в FILTER_ID и GRID_ID связывает фильтр с таблицей."
tags: [bitrix, ui, filter, presets, php]
---

# Значения фильтра, пресеты и связка с гридом

## Описание

После отправки формы получите значения фильтра на сервере и примените их к выборке. Метод `Options::getFilter()` возвращает значения, которые пользователь выбрал в интерфейсе.

Для полей с диапазоном компонент добавляет служебные ключи, например `_from`, `_to`, `_datesel` и `_numsel`. Используйте только те ключи, которые нужны вашему запросу.

Метод `getValue()` класса `Bitrix\Main\Filter\Filter` удаляет служебные поля интерфейса и вызывает подготовку значений у провайдера. Используйте его, если страница уже построена на серверном слое `Bitrix\Main\Filter\Filter`. Для объекта фильтра нужен провайдер данных, поэтому не создавайте его только ради чтения значений из обычного компонента.

Пресет задает сохраненный набор значений фильтра. Пользовательские настройки фильтра сохраняются по `FILTER_ID`: если изменить идентификатор, ранее сохраненные пресеты и выбранные поля не применятся к новому фильтру.

## Границы

- Покрывает: `Options::getFilter()`, `Filter::getValue()`, служебные ключи `_from`, `_to`, `_datesel`, `_numsel`, пресеты `FILTER_PRESETS` и связку фильтра с гридом.
- Не покрывает: типы полей фильтра и вывод компонента.
- Смежное — `@docs/ui/main/filter.md` — вывод фильтра; `@docs/ui/main/filter-fields.md` — типы полей.

## Как выбрать

- Страница построена на обычном компоненте — читайте значения через `Options::getFilter($filterFields)`.
- Страница уже использует серверный слой `Bitrix\Main\Filter\Filter` — вызывайте `Filter::getValue()`.
- Нужен сохраненный набор условий — опишите пресет в `FILTER_PRESETS` с точными `fields`.

## Параметры

- `Options::getFilter($filterFields)` — значения фильтра.
- `Filter::getValue()` — значения без служебных полей интерфейса.
- `FILTER_PRESETS` — массив пресетов, где ключ — идентификатор пресета.
- `name` — обязательное название в меню пресетов.
- `default` — `true` делает пресет выбранным по умолчанию.
- `fields` — обязательные значения полей; ключи совпадают с `id` полей или служебными ключами диапазонов.
- `disallow_for_all` — запрещает применять пресет для всех пользователей.

## Пример

```php
<?php

use Bitrix\Main\UI\Filter\Options;

$filterId = 'orders_filter';
$filterFields = [
    ['id' => 'FIND', 'name' => 'Поиск'],
    ['id' => 'STATUS', 'name' => 'Статус', 'type' => 'list'],
    ['id' => 'DATE_CREATE', 'name' => 'Дата создания', 'type' => 'date'],
];

$filterOptions = new Options($filterId);
$filter = $filterOptions->getFilter($filterFields);

if (!empty($filter['STATUS']))
{
    $ormFilter['=STATUS'] = $filter['STATUS'];
}

if (!empty($filter['DATE_CREATE_from']))
{
    $ormFilter['>=DATE_CREATE'] = $filter['DATE_CREATE_from'];
}

if (!empty($filter['DATE_CREATE_to']))
{
    $ormFilter['<=DATE_CREATE'] = $filter['DATE_CREATE_to'];
}

if (!empty($filter['FIND']))
{
    $ormFilter['%TITLE'] = $filter['FIND'];
}
```

```php
<?php

$presets = [
    'active_orders' => [
        'name' => 'Активные заказы',
        'default' => true,
        'fields' => [
            'STATUS' => 'new',
            'DATE_CREATE_datesel' => 'CURRENT_MONTH',
        ],
    ],
];
```

## Антипаттерны

### ❌ Условия по всем ключам фильтра подряд
```php
// ПЛОХО
foreach ($filter as $key => $value)
{
    $ormFilter[$key] = $value;
}
```
**Почему плохо:** в массив попадают служебные ключи вроде `_datesel` и `_numsel`, и ORM вернет ошибку «Unknown field».
**Как надо:** явно перечислять поля и преобразовывать диапазоны в `>=` и `<=`.

### ❌ Пресет без ключей, совпадающих с полями
```php
// ПЛОХО
'fields' => ['STATUSES' => 'new'],
```
**Почему плохо:** ключ не совпадает с `id` поля, поэтому пресет не применит условие.
**Как надо:** использовать точные идентификаторы полей и служебные ключи диапазонов.

### ❌ Фильтрация по `_datesel` напрямую в ORM
```php
// ПЛОХО
$ormFilter['=DATE_CREATE'] = $filter['DATE_CREATE_datesel'];
```
**Почему плохо:** `_datesel` — код периода (`CURRENT_MONTH`), а не дата; сравнение даты с кодом не работает.
**Как надо:** преобразовывать код периода в конкретные границы и передавать их в `>=` и `<=`.

## Чек-лист

- [ ] В ORM не попадают служебные ключи `_datesel` и `_numsel`?
- [ ] Диапазон преобразован в `>=` и `<=` по `_from` и `_to`?
- [ ] `FILTER_ID` не менялся, чтобы сохраненные пресеты применились?
- [ ] Ключи `fields` пресета совпадают с `id` полей?
- [ ] `Filter::getValue()` вызывается только при наличии провайдера данных?

## Связанные разделы

- @docs/ui/main/filter.md — вывод фильтра.
- @docs/ui/main/filter-fields.md — типы полей.
- @docs/ui/main/grid-filter-and-server-layer.md — связка фильтра и таблицы.
