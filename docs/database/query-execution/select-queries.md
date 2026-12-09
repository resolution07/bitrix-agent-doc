---
title: "Выполнение SELECT-запросов через соединение"
description: "Как выполнять SELECT-запросы в Bitrix Framework через объект соединения: query, queryScalar, queryExecute, ограничение выборки и смещение."
ai_summary: "Соединение получают через Application::getConnection(). Метод query() выполняет SELECT и возвращает Result, queryScalar() — первое значение, queryExecute() — запрос без результата. Количество строк ограничивают вторым аргументом, смещение задают третьим."
tags: [bitrix, d7, database, sql, select, connection]
---

# Выполнение SELECT-запросов через соединение

## Описание

Для начала работы с базой данных получите объект соединения:

```php
/** @var \Bitrix\Main\DB\Connection $db */
$db = \Bitrix\Main\Application::getConnection();
```

Базовый запрос выполняет метод `query()` и возвращает объект результата. Метод
`queryScalar()` возвращает значение первого столбца первой строки, а
`queryExecute()` выполняет запрос без возврата результата.

Строковые значения в SQL заключайте в одинарные кавычки. Это соответствует
правилам совместимости с PostgreSQL.

## Границы

- Покрывает: `Application::getConnection()`, `query()`, `queryScalar()`, `queryExecute()`, `$limit`, `$offset` и `$binds`.
- Не покрывает: работу с объектом `Result` и экранирование значений.
- Смежное — `@docs/database/query-execution/result-iteration.md`, `@docs/database/sql-helper-and-expression/sqlhelper-escaping.md`.

## Как выбрать

- Нужны строки — `query()`.
- Нужно одно значение — `queryScalar()`.
- Нужен запрос без результата — `queryExecute()`.

## Параметры

- `$sql` — текст SQL-запроса.
- `$limit` — максимальное количество строк (второй аргумент `query()`).
- `$offset` — смещение выборки (третий аргумент `query()`).
- `$binds` — необязательный массив привязок, передаваемый драйверу.

Методы `query()`, `queryScalar()` и `queryExecute()` принимают необязательный
массив `$binds` после SQL-строки. Обработка массива зависит от драйвера.

## Пример

Сделать базовый запрос:

```php
$result = $db->query('SELECT `ID`, `NAME` FROM b_user');
```

Ограничить количество результатов:

```php
// Вернет первые 10 записей
$result = $db->query('SELECT `ID`, `NAME` FROM b_user', 10);
// SQL: SELECT `ID`, `NAME` FROM b_user LIMIT 0,10
```

Ограничить количество результатов со смещением:

```php
// Вернет 10 записей, начиная с 5-й
$result = $db->query('SELECT `ID`, `NAME` FROM b_user', 5, 10);
// SQL: SELECT `ID`, `NAME` FROM b_user LIMIT 5,10
```

Получить скалярное значение:

```php
// Вернет значение первого столбца первой строки
$id = $db->queryScalar('SELECT `ID`, `NAME` FROM b_user');
// SQL: SELECT `ID`, `NAME` FROM b_user LIMIT 0,1
```

Выполнить запрос без возврата результата:

```php
$db->queryExecute("UPDATE b_user SET ACTIVE = 'Y' WHERE DATE_REGISTER > '2024-01-01'");
```

## Антипаттерны

### ❌ Двойные кавычки для строковых литералов

```php
// ПЛОХО: в PostgreSQL двойные кавычки означают идентификатор
$db->query('SELECT * FROM b_user WHERE NAME = "admin"');
```

**Почему плохо:** в PostgreSQL двойные кавычки обозначают идентификатор, а не
строку. Запрос либо упадет, либо обратится не к тому объекту.
**Как надо:** использовать одинарные кавычки: `NAME = 'admin'`.

### ❌ Выборка без ограничения на больших таблицах

**Почему плохо:** `query()` без `$limit` выгружает все строки, что приводит к
росту памяти и таймаутам PHP.
**Как надо:** передавать лимит вторым аргументом и использовать смещение для
пагинации.

## Чек-лист

- [ ] Строковые литералы записаны в одинарных кавычках?
- [ ] Для больших таблиц передан `$limit` и при необходимости `$offset`?
- [ ] Для одного значения используется `queryScalar()`, а не `query()`?
- [ ] Соединение получено через `Application::getConnection()`?
- [ ] `$binds` не используется как защита от инъекций?

## Связанные разделы

- @docs/database/query-execution/query-binds.md — параметр `$binds` и его ограничения.
- @docs/database/query-execution/result-iteration.md — работа с объектом `Result`.
- @docs/database/sql-helper-and-expression/sqlhelper-escaping.md — экранирование и построение SQL.
