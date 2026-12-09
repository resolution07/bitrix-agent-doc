---
title: "ORM D7: метод getList и получение данных"
description: "Базовый метод выборки getList в ORM D7: параметры запроса, получение строк через fetch() и fetchAll(), модификаторы чтения полей и короткие методы getById/getRowById."
ai_summary: "getList принимает select, filter, group, order, limit, offset, runtime, count_total и возвращает DB\\Result с методами fetch()/fetchAll(). Для выборки по первичному ключу есть getById, getRowById, getByPrimary, getRow."
tags: [bitrix, d7, orm, getlist, fetch, database]
---

# ORM D7: метод getList и получение данных

## Описание

Для выборки данных с фильтрацией, группировкой и сортировкой в Bitrix Framework
используются метод `getList` и построитель запросов на объекте
`Bitrix\Main\ORM\Query\Query`. Метод `getList` универсален для всех сущностей и
работает по общим правилам: его нельзя изменить, но он дает гибкость для
выполнения запросов.

Примеры статьи используют сущность `BookTable` модуля
`somepartner.mybookscatalog`. Перед обращением к классу подключите модуль
вызовом `Loader::includeModule('somepartner.mybookscatalog')`.

## Границы

- Покрывает: `getList` с параметрами `select`, `filter`, `group`, `order`, `limit`, `offset`, `runtime`, `count_total` и чтение через `fetch()`/`fetchAll()`.
- Не покрывает: короткие методы `getById`/`getRow`, построитель `Query` и кеширование выборки.
- Смежное — `@docs/orm/querying-data/short-methods.md`, `@docs/orm/querying-data/select-and-filter.md`.

## Как выбрать

- Если строк много и нужна построчная обработка — `fetch()` в цикле.
- Если набор небольшой и нужен готовый массив — `fetchAll()`.

## Параметры

- `select` — поля для выборки.
- `filter` — условия фильтрации, аналог `WHERE`.
- `group` — группировка по указанным полям.
- `order` — сортировка.
- `limit` и `offset` — ограничение количества записей и смещение.
- `runtime` — временные вычисляемые поля.
- `count_total` — подсчет общего количества записей для `getCount()` без учета
  `limit` и `offset`.

## Пример

```php
use Bitrix\Main\ORM;

$result = BookTable::getList([
    'select' => ['ISBN', 'TITLE', 'PUBLISH_DATE', 'CNT'], // поля, которые нужно получить
    'filter' => ['=ID' => 1], // условия фильтрации
    'group' => ['PUBLISH_DATE'], // поля для группировки
    'order' => ['PUBLISH_DATE' => 'DESC'], // параметры сортировки
    'limit' => 10, // количество записей
    'offset' => 0, // смещение для limit
    'runtime' => [ // динамически определенные поля
        new ORM\Fields\ExpressionField('CNT', 'COUNT(*)')
    ],
    'count_total' => true // подсчитать общее количество записей для getCount()

]);
```

Метод возвращает объект `DB\Result`. Данные получают построчно через `fetch()`
или сразу через `fetchAll()`:

```php
// Получение данных построчно
$rows = [];
$result = BookTable::getList($parameters);
while ($row = $result->fetch())
{
    $rows[] = $row;
}

// Получение всех данных сразу
$rows = BookTable::getList($parameters)->fetchAll();
```

Формат данных меняют на уровне поля методом `addFetchDataModifier()`. Модификатор
получает значение после преобразования типов и возвращает новое значение:

```php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\Fields\DateField;

class BookTable extends DataManager
{
    public static function getMap(): array
    {
        return [
            // остальные поля — как в статье «Концепция ORM»
            (new DateField('PUBLISH_DATE'))
                ->addFetchDataModifier(static function ($value)
                {
                    return $value === null ? null : $value->format('d.m.Y');
                }),
        ];
    }
}

// Использование
$result = BookTable::getList($parameters);
$rows = $result->fetchAll();
```

## Антипаттерны

### ❌ Параметр `fetch_data_modification` в новом коде
**Почему плохо:** в старом коде модификатор задают параметром конструктора
поля `fetch_data_modification`, но этот способ оставлен только для
совместимости.
**Как надо:** использовать `addFetchDataModifier()`.

## Исключения и legacy

- Параметр `fetch_data_modification` оставлен только для совместимости; в новом коде используйте `addFetchDataModifier()`.

## Чек-лист

- [ ] Параметры `getList` переданы одним массивом, а поля `select` перечислены явно?
- [ ] Для изменения формата поля используется `addFetchDataModifier()`, а не `fetch_data_modification`?
- [ ] Модуль сущности подключен через `Loader::includeModule()`?
- [ ] Результат `getList` читается через `fetch()` или `fetchAll()`?
- [ ] `count_total` включен только там, где вызывается `getCount()`?

## Связанные разделы

- @docs/orm/querying-data/select-and-filter.md — параметры `select` и `filter`.
- @docs/orm/querying-data/group-order-limit.md — группировка, сортировка, пагинация.
- @docs/orm/querying-data/runtime-expressions.md — вычисляемые поля.
- @docs/orm/querying-data/short-methods.md — `getById`, `getRowById`, `getRow`.
