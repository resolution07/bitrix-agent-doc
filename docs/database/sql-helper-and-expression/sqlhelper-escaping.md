---
title: "SqlHelper: экранирование и конвертация данных"
description: "SqlHelper в Bitrix Framework: получение объекта, quote и forSql для экранирования, convertToDb, convertToDbString, convertToDbInteger и другие конвертеры."
ai_summary: "SqlHelper отвечает за экранирование данных и форматирование SQL-выражений. Получают через getConnection()->getSqlHelper(). quote() экранирует идентификаторы, forSql() — значения, convertToDb() и семейство convertToDb* приводят данные к виду, пригодному для SQL."
tags: [bitrix, d7, database, sqlhelper, escaping, sql]
---

# SqlHelper: экранирование и конвертация данных

## Описание

В Bitrix Framework есть два инструмента для работы с SQL-запросами: `SqlHelper`
отвечает за экранирование данных и форматирование SQL-выражений, а
`SqlExpression` позволяет строить безопасные запросы через плейсхолдеры и
автоматически защищает от инъекций.

ORM автоматически использует SqlHelper для стандартных операций. Обращайтесь к
SqlHelper напрямую, если нужно выполнить сложный SQL-запрос или оптимизировать
производительность запросов.

## Границы

- Покрывает: получение `SqlHelper` через `getConnection()->getSqlHelper()`, методы `quote()`, `forSql()`, `convertToDb()`, `convertToDbString()`, `convertToDbInteger()`, `convertToDbFloat()`.
- Не покрывает: построение запросов через плейсхолдеры `SqlExpression` и методы дат.
- Смежное — `@docs/database/sql-helper-and-expression/sqlexpression-placeholders.md` — плейсхолдеры; `@docs/database/sql-helper-and-expression/sqlhelper-dates-and-functions.md` — даты.

## Как выбрать

- Если экранируется имя таблицы или столбца — `quote()`, если значение — `forSql()`.
- Если в запросе несколько значений — `SqlExpression` с плейсхолдерами вместо ручного `forSql()`.
- Если данные типизированы полем ORM — `convertToDb()` с объектом поля.
- Если нужно привести значение к числу — `convertToDbInteger()` или `convertToDbFloat()`.

## Параметры

- `quote()` — экранирует названия столбцов и таблиц.
- `forSql()` — экранирует значение для подстановки в SQL.
- `convertToDb()` — обрамляет строки в кавычки, `NULL` преобразует в `'NULL'`.
- `convertToDbString()`, `convertToDbText()`, `convertToDbBinary()`,
  `convertToDbInteger()`, `convertToDbFloat()` — конвертеры по типу данных.
- `convertToDbDate()`, `convertToDbDateTime()` — принимают `null` или объекты
  `Date`/`DateTime`; при других типах выбрасывают исключение.

## Пример

```php
$helper = \Bitrix\Main\Application::getConnection()->getSqlHelper();
```

```php
$helper->quote('id'); // `id`
$helper->quote('table_name.id'); // `table_name`.`id`
$helper->quote('не ` безопасная " строка'); // `не  безопасная " строка`
```

```php
$safeValue = $helper->forSql('не " безопасная \' строка'); // не \" безопасная \' строка
```

```php
$helper->convertToDb('не " безопасная \' строка'); // 'не \" безопасная \' строка'
$helper->convertToDb(null); // 'NULL'
$helper->convertToDb(123); // '123'
```

```php
$helper->convertToDb('строка', new \Bitrix\Main\ORM\Fields\FloatField('column_name')); // 0
$helper->convertToDb(123, new \Bitrix\Main\ORM\Fields\TextField('column_name')); // '123'
```

```php
$helper->convertToDbString('строка'); // 'строка'
$helper->convertToDbString(null); // ''
$helper->convertToDbString(123); // '123'
$helper->convertToDbString('Длинная строка', 10); // 'Длинная ст'
```

```php
$binaryData = base64_decode('iVBORw0KGgoAAA==');
$helper->convertToDbBinary($binaryData); // 'PNG\r\n\Z\n\0\0'

$helper->convertToDbInteger('строка'); // 0
$helper->convertToDbInteger(null); // 0
$helper->convertToDbInteger(123); // 123
$helper->convertToDbInteger(123.456); // 123
$helper->convertToDbInteger(10_000_000_000, 2); // 32767 (макс. для 2 байт)
$helper->convertToDbInteger(10_000_000_000, 4); // 2147483647 (макс. для 4 байт)

$helper->convertToDbFloat('строка'); // '0'
$helper->convertToDbFloat(123.456); // '123.456'
$helper->convertToDbFloat(123.456789, 1); // '123.5'
```

## Антипаттерны

### ❌ Подстановка пользовательских значений в SQL без `forSql()`

**Почему плохо:** неэкранированное значение позволяет провести SQL-инъекцию.
**Как надо:** экранировать значения через `forSql()` или использовать
`SqlExpression` с плейсхолдерами.

### ❌ Экранирование идентификаторов через `forSql()`

**Почему плохо:** `forSql()` предназначен для значений, а не для имен таблиц и
столбцов; обратные кавычки и точки в имени останутся неэкранированными.
**Как надо:** экранировать идентификаторы через `quote()`.

## Чек-лист

- [ ] Имена таблиц и столбцов экранированы `quote()`, а не `forSql()`?
- [ ] Пользовательские значения экранированы `forSql()` или переданы через `SqlExpression`?
- [ ] Для числовых полей используется `convertToDbInteger()` или `convertToDbFloat()`?
- [ ] Объект `SqlHelper` получен через `getConnection()->getSqlHelper()`?
- [ ] Даты переданы объектами `Date`/`DateTime` в `convertToDbDate()`?

## Связанные разделы

- @docs/database/sql-helper-and-expression/sqlexpression-placeholders.md — безопасное построение запросов.
- @docs/database/sql-helper-and-expression/sqlhelper-dates-and-functions.md — даты и SQL-функции.
- @docs/database/query-execution/select-queries.md — выполнение запросов.
