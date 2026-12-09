---
title: "ORM D7: runtime и вычисляемые поля"
description: "Временные поля запроса в runtime: ExpressionField, подсчет записей, фильтрация по вычисляемым полям, вложенные выражения и совместимость с PostgreSQL."
ai_summary: "runtime добавляет поля к сущности в рамках одного запроса: ExpressionField('CNT', 'COUNT(*)') доступен в select и filter, но требует повторной регистрации в следующем вызове. Вложенные выражения можно указывать прямо в select."
tags: [bitrix, d7, orm, runtime, expression, sql]
---

# ORM D7: runtime и вычисляемые поля

## Описание

Параметр `runtime` добавляет временные поля, которые вычисляются во время
выполнения запроса. Это механизм регистрации полей разных типов: поле добавляется
к сущности так, как если бы оно было описано в `getMap()`, но доступно только в
рамках одного запроса. В следующем вызове `getList` его нужно регистрировать
повторно.

Если вычисляемое поле нужно только в `select`, `runtime` можно не использовать:
система поддерживает вложенные выражения, которые разворачиваются в финальном SQL
последовательно.

## Границы

- Покрывает: параметр `runtime`, `ExpressionField`, фильтрацию и сортировку по вычисляемым полям, вложенные выражения в `select`.
- Не покрывает: параметры `group`, `order`, `limit` и выборку связанных данных.
- Смежное — `@docs/orm/querying-data/group-order-limit.md`, `@docs/database/sql-helper-and-expression/sqlhelper-escaping.md`.

## Как выбрать

- Если вычисляемое поле нужно в `filter` или `order` — регистрируйте его в `runtime`.
- Если выражение нужно только в `select` — достаточно вложенного `ExpressionField`.

## Пример

Подсчет количества записей через `ExpressionField`:

```php
use Bitrix\Main\ORM;

BookTable::getList([
    'select' => ['CNT'],
    'runtime' => [
        new ORM\Fields\ExpressionField('CNT', 'COUNT(*)')
    ]
]);
// посчитать общее количество записей в таблице
// SELECT COUNT(*) AS CNT FROM my_book
```

После регистрации вычисляемое поле можно использовать в фильтрах:

```php
use Bitrix\Main\ORM;

BookTable::getList([
    'select' => ['PUBLISH_DATE'],
    'filter' => ['>CNT' => 5],
    'runtime' => [
        new ORM\Fields\ExpressionField('CNT', 'COUNT(*)')
    ]
]);
// посчитать общее количество записей в таблице
// выбрать те дни, когда выпущено более 5 книг
// SELECT PUBLISH_DATE, COUNT(*) AS CNT FROM my_book GROUP BY PUBLISH_DATE HAVING COUNT(*) > 5
```

Система автоматически группирует по `PUBLISH_DATE`.

Вычисляемое поле без `runtime`, во вложенном выражении:

```php
use Bitrix\Main\ORM;

BookTable::getList([
    'select' => [
        new ORM\Fields\ExpressionField('MAX_AGE', 'MAX(%s)', ['AGE_DAYS'])
    ]
]);
// SELECT MAX(DATEDIFF(NOW(), PUBLISH_DATE)) AS MAX_AGE FROM my_book
```

Здесь `MAX_AGE` создается через `ExpressionField`, `%s` заменяется на
`AGE_DAYS`, а `AGE_DAYS` автоматически разворачивается в
`DATEDIFF(NOW(), PUBLISH_DATE)`.

## Антипаттерны

### ❌ MySQL-специфичные функции в выражениях
**Почему плохо:** функция `DATEDIFF()` есть только в MySQL. ORM подставляет
текст выражения в SQL без изменений, поэтому на PostgreSQL такой запрос
завершится ошибкой.
**Как надо:** если модуль должен работать с обеими СУБД, замените функции MySQL
по правилам статьи «Как писать код, совместимый с PostgreSQL»; класс `SqlHelper`
возвращает функции текущей даты и арифметику дат для текущей СУБД.

## Чек-лист

- [ ] Вычисляемое поле зарегистрировано в `runtime` того же вызова, где используется в фильтре?
- [ ] Вложенное выражение разворачивается в SQL без ошибок на целевой СУБД?
- [ ] SQL-функции в выражении переносимы между MySQL и PostgreSQL?
- [ ] Агрегат в `select` сопровождается ожидаемой группировкой?
- [ ] `runtime` не используется для постоянных полей, которым место в `getMap()`?

## Связанные разделы

- @docs/orm/querying-data/group-order-limit.md — `count_total`.
- @docs/database/sql-helper-and-expression/sqlhelper-escaping.md — `SqlHelper`.
