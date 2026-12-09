---
title: "SqlHelper: даты и SQL-функции"
description: "Работа с датами и SQL-функциями через SqlHelper: convertToDbDate, formatDate, addDaysToDateTime, getCurrentDateTimeFunction, getConcatFunction и переносимость между MySQL и PostgreSQL."
ai_summary: "SqlHelper форматирует даты и генерирует переносимые SQL-функции. convertToDbDate и convertToDbDateTime принимают Date/DateTime. formatDate, addSecondsToDateTime и addDaysToDateTime строят выражения для текущей СУБД. getCharToDateFunction и getDateToCharFunction нужны для совместимости с PostgreSQL. Аргументы методов не экранируются автоматически."
tags: [bitrix, d7, database, sqlhelper, date, sql-functions]
---

# SqlHelper: даты и SQL-функции

## Описание

SqlHelper преобразует даты и строит SQL-функции, переносимые между MySQL и
PostgreSQL. Методы работы с датами и функциями принимают аргументы без
автоматического экранирования, чтобы сохранить возможность использовать
SQL-конструкции в качестве параметров.

## Границы

- Покрывает: `convertToDbDate()`, `convertToDbDateTime()`, `formatDate()`, `addSecondsToDateTime()`, `addDaysToDateTime()`, `getCurrentDateTimeFunction()`, `getConcatFunction()`, `getSubstrFunction()`.
- Не покрывает: экранирование значений и идентификаторов, сортировку и фильтры по датам в ORM.
- Смежное — `@docs/database/sql-helper-and-expression/sqlhelper-escaping.md` — `forSql()` и `convertToDb()`; `@docs/database/postgresql/compatible-code-schema.md` — переносимость.

## Как выбрать

- Если нужно значение даты для запроса — `convertToDbDate()` или `convertToDbDateTime()` с объектом `Date`/`DateTime`.
- Если нужен SQL-формат вывода — `formatDate()`, для сдвига даты — `addSecondsToDateTime()` или `addDaysToDateTime()`.
- Если проект работает с PostgreSQL — брать преобразования из `getCharToDateFunction()` и `getDateToCharFunction()`.
- Если аргумент приходит от пользователя — сначала `convertToDb()` или `forSql()`.

## Параметры

- `convertToDbDate()`, `convertToDbDateTime()` — принимают `null` или объекты
  `Date`/`DateTime`; при других типах выбрасывают исключение.
- `formatDate()` — возвращает формат даты для текущей БД или форматирует столбец.
- `addSecondsToDateTime()`, `addDaysToDateTime()` — добавляют интервал к текущей
  дате, столбцу или значению.
- `getCurrentDateFunction()`, `getCurrentDateTimeFunction()` — текущая дата/время.
- `getDatetimeToDateFunction()`, `getCharToDateFunction()`,
  `getDateToCharFunction()` — преобразования для совместимости с PostgreSQL.
- `getSubstrFunction()`, `getConcatFunction()`, `getIsNullFunction()`,
  `getLengthFunction()`, `getRandomFunction()`, `getSha1Function()`,
  `getMatchFunction()` — генерация SQL-функций.

## Пример

```php
$helper->convertToDbDate(new \Bitrix\Main\Type\Date('01.01.2015')); // '2015-01-01'
$helper->convertToDbDateTime(new \Bitrix\Main\Type\DateTime('01.01.2015 01:23:45')); // '2015-01-01 01:23:45'
```

```php
$helper->formatDate('DD.MM.YYYY HH:MI'); // %d.%m.%Y %H:%i

// Форматирование столбца
$helper->formatDate('DD.MM.YYYY HH:MI', $helper->quote('column_name'));
// DATE_FORMAT(`column_name`, '%d.%m.%Y %H:%i')

// Форматирование конкретного значения
$helper->formatDate('DD.MM.YYYY HH:MI', $helper->convertToDb('2024-01-01'));
// DATE_FORMAT('2024-01-01', '%d.%m.%Y %H:%i')
```

```php
// К текущей дате
$helper->addSecondsToDateTime(60); // DATE_ADD(NOW(), INTERVAL 60 SECOND)

// К значению столбца
$helper->addSecondsToDateTime(60, $helper->quote('column'));
// DATE_ADD(`column`, INTERVAL 60 SECOND)

// К конкретной дате
$helper->addSecondsToDateTime(60, $helper->convertToDb('2024-01-01'));
// DATE_ADD('2024-01-01', INTERVAL 60 SECOND)
```

```php
$helper->getCurrentDateFunction();      // CURDATE()
$helper->getCurrentDateTimeFunction(); // NOW()

$helper->getDatetimeToDateFunction($helper->quote('column_name'));  // DATE(`column_name`)
$helper->getSubstrFunction($helper->quote('column_name'), 1, 10); // SUBSTR(`column_name`, 1, 10)

$helper->getConcatFunction(
    $helper->quote('column_name'),
    $helper->convertToDb('delimiter'),
    $helper->quote('another_column')
); // CONCAT(`column_name`, 'delimiter', `another_column`)
```

```php
$helper->getCharToDateFunction(date('Y-m-d H:i:s')); // timestamp '2024-01-01 00:00:00'
$helper->getDateToCharFunction($helper->quote('column_name')); // TO_CHAR([column_name], 'YYYY-MM-DD HH24:MI:SS')
```

## Антипаттерны

### ❌ Передача неэкранированного значения в методы дат и функций

**Почему плохо:** методы не экранируют аргументы автоматически — это позволяет
передавать SQL-конструкции, но при пользовательских данных открывает инъекции.
**Как надо:** оборачивать значения через `convertToDb()` или `forSql()` перед
передачей в метод.

### ❌ Передача строки вместо `Date`/`DateTime`

**Почему плохо:** `convertToDbDate()` и `convertToDbDateTime()` выбрасывают
исключение при типах, отличных от `null`, `Date` и `DateTime`.
**Как надо:** создавать объекты `\Bitrix\Main\Type\Date` или
`\Bitrix\Main\Type\DateTime`.

## Чек-лист

- [ ] В методы дат передаются объекты `Date`/`DateTime`, а не строки?
- [ ] Пользовательские значения экранированы `forSql()` или `convertToDb()` до передачи в метод?
- [ ] Для формата даты используется `formatDate()`, а не конкатенация SQL-строк?
- [ ] Для PostgreSQL выбраны `getCharToDateFunction()` или `getDateToCharFunction()`?
- [ ] Имена столбцов передаются через `quote()`, а не сырой строкой?

## Связанные разделы

- @docs/database/sql-helper-and-expression/sqlhelper-escaping.md — экранирование и конвертация.
- @docs/database/postgresql/compatible-code-schema.md — совместимость кода с PostgreSQL.
- @docs/database/query-execution/select-queries.md — выполнение запросов.
