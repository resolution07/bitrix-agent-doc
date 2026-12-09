---
title: "Замена функций MySQL для PostgreSQL"
description: "Замена функций MySQL на совместимые аналоги PostgreSQL и методы SqlHelper: ifnull, mid, if, YEAR, MONTH, DAY, LOCATE, get_lock, date_add, date_format, concat, date, rand, sha1."
ai_summary: "Функции MySQL заменяют стандартными SQL-конструкциями или методами Bitrix. ifnull → coalesce, mid → substr, if → case when, YEAR/MONTH/DAY → extract, LOCATE → position, get_lock/release_lock → lock()/unlock(), date_add/date_sub → addSecondsToDateTime/addDaysToDateTime, date_format → formatDate, concat → getConcatFunction. group_concat не используют из-за обрезки данных."
tags: [bitrix, database, postgresql, functions, sqlhelper, compatibility]
---

# Замена функций MySQL для PostgreSQL

## Описание

Замените функции MySQL на стандартные SQL-конструкции или методы Bitrix
Framework. Если функция используется в прямом SQL-запросе, перепишите запрос
перед миграцией. Для большинства функций есть методы `SqlHelper`.

## Границы

- Покрывает: замены `ifnull`, `mid`, `if`, `YEAR`, `LOCATE`, `get_lock`, `date_add`, `date_format`, `concat`, `rand`, `sha1` и методы `SqlHelper`.
- Не покрывает: замену конструкций запросов и совместимость схемы.
- Смежное — `@docs/database/postgresql/compatible-code-queries.md`, `@docs/database/sql-helper-and-expression/sqlhelper-dates-and-functions.md`.

## Как выбрать

- Функция есть в прямом SQL — заменить стандартной конструкцией (`coalesce`, `case when`, `extract`).
- Нужна дата, случайное значение или хеш — метод `SqlHelper`.

## Параметры

- `ifnull()` → `coalesce()`.
- `mid()` → `substr()`.
- `if()` → `case when`.
- `YEAR()`, `MONTH()`, `DAY()` → `extract(... from ...)`.
- `LOCATE()` → `position(... in ...)`.
- `get_lock()`, `release_lock()` → `lock()`, `unlock()` соединения.
- `date_add()`, `date_sub()` → `addSecondsToDateTime()`, `addDaysToDateTime()`.
- `date_format()` → `formatDate()`.
- `concat()` → `getConcatFunction()`.
- `date()` → `getDatetimeToDateFunction()`.
- `rand()` → `getRandomFunction()`.
- `sha1()` → `getSha1Function()`.

## Пример

```sql
SELECT ID,ifnull(NAME, '') AS NAME FROM b_user
```

```sql
SELECT ID,coalesce(NAME, '') AS NAME FROM b_user
```

```sql
SELECT ID, if(TIMESTAMP_X > now() , 'red', 'green') AS STATUS FROM b_user
```

```sql
SELECT ID, case when TIMESTAMP_X > now() then 'red' else 'green' end AS STATUS FROM b_user
```

```sql
SELECT ID, YEAR(TIMESTAMP_X) AS A_YEAR FROM b_user
```

```sql
SELECT ID, extract(YEAR FROM TIMESTAMP_X) AS A_YEAR FROM b_user
```

```sql
SELECT ID, LOCATE(',',NAME) AS A_POS FROM b_user
```

```sql
SELECT ID, POSITION(',' IN NAME) AS A_POS FROM b_user
```

Блокировки:

```php
$lockName = 'mylock';
$connection = \Bitrix\Main\Application::getConnection();
if ($connection->lock($lockName))
{
    // ...
    $connection->unlock($lockName);
}
```

Даты:

```php
$sql = 'SELECT ID, date_add(TIMESTAMP_X, interval 60 second) AS EXPIRATION_TIME FROM b_user';
```

```php
$connection = \Bitrix\Main\Application::getConnection();
$helper = $connection->getSqlHelper();

$sql = 'SELECT ID, ' . $helper->addSecondsToDateTime(60, 'TIMESTAMP_X') . ' AS EXPIRATION_TIME FROM b_user';
```

Для `date_sub` вызовите метод с отрицательным значением. Для
`date_add(..., interval day)` используйте `addDaysToDateTime`. Для `date()`
используйте `getDatetimeToDateFunction()`; `getCurrentDateFunction()` возвращает
текущую дату и не заменяет `date(значение)`.

## Антипаттерны

### ❌ `group_concat()` в запросах

**Почему плохо:** функция может вернуть обрезанные данные.
**Как надо:** не использовать `group_concat()`; агрегировать значения на PHP
или другим запросом.

### ❌ Специфичные функции MySQL в прямых запросах

**Почему плохо:** в PostgreSQL таких функций нет, запрос завершится ошибкой.
**Как надо:** переписать запрос на стандартный SQL или метод `SqlHelper`.

## Чек-лист

- [ ] В прямых запросах не осталось функций MySQL?
- [ ] Для `date_add` используется `addSecondsToDateTime()`, для интервала в днях — `addDaysToDateTime()`?
- [ ] `date_sub` вызывается с отрицательным значением?
- [ ] `group_concat()` не используется?
- [ ] Для `date()` применяется `getDatetimeToDateFunction()`, а не `getCurrentDateFunction()`?

## Связанные разделы

- @docs/database/sql-helper-and-expression/sqlhelper-dates-and-functions.md — методы дат и функций.
- @docs/database/postgresql/compatible-code-schema.md — схема и квотирование.
- @docs/database/postgresql/compatible-code-queries.md — конструкции запросов.
