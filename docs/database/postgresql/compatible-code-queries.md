---
title: "Замена конструкций запросов MySQL для PostgreSQL"
description: "Совместимые с PostgreSQL замены INSERT IGNORE, UPDATE IGNORE, REPLACE INTO и DELETE LIMIT, подготовка INSERT без автоинкремента и обработка часовых поясов."
ai_summary: "INSERT IGNORE заменяют getInsertIgnore(), REPLACE INTO — prepareMerge() или prepareMergeMultiple(), DELETE ... LIMIT — prepareDeleteLimit(). UPDATE IGNORE не имеет аналога: обновление ключей заменяют INSERT IGNORE + DELETE. Для таблиц без автоинкремента используют prepareInsert() и queryExecute(). SqlHelper не применяет поправку часового пояса автоматически."
tags: [bitrix, database, postgresql, insert, merge, delete-limit, timezone]
---

# Замена конструкций запросов MySQL для PostgreSQL

## Описание

Конструкции MySQL, у которых нет прямого аналога в PostgreSQL, переписывают на
методы `SqlHelper`. Это касается `INSERT IGNORE`, `UPDATE IGNORE`,
`REPLACE INTO` и `DELETE ... LIMIT`, а также вставки в таблицы без
автоинкремента.

## Границы

- Покрывает: `getInsertIgnore`, `prepareMerge`, `prepareMergeMultiple`, `prepareDeleteLimit`, `prepareInsert` и часовые пояса.
- Не покрывает: замену функций MySQL и совместимость схемы.
- Смежное — `@docs/database/postgresql/compatible-code-functions.md`, `@docs/advanced/datetime/date-class.md`.

## Как выбрать

- Нужен `INSERT IGNORE` — `getInsertIgnore()`.
- Нужен `REPLACE INTO` — `prepareMerge()` или `prepareMergeMultiple()`.
- Нужен `DELETE ... LIMIT` — `prepareDeleteLimit()`.
- Нужен `UPDATE IGNORE` — `INSERT IGNORE ... SELECT` плюс `DELETE`.

## Параметры

- `getInsertIgnore()` — замена `INSERT IGNORE`.
- `prepareMerge()`, `prepareMergeMultiple()` — замена `REPLACE INTO`.
- `prepareDeleteLimit()` — замена `DELETE ... LIMIT`.
- `prepareInsert()` — возвращает список колонок, значений и массив привязок.
- `DateTime::createFromUserTime()` — перевод пользовательской даты в серверную.

## Пример

`INSERT IGNORE`:

```php
$sql = 'INSERT IGNORE INTO b_user_group (USER_ID, GROUP_ID, DATE_ACTIVE_FROM, DATE_ACTIVE_TO) VALUES (...)';
$sql = 'INSERT IGNORE INTO b_user_access_check (USER_ID, PROVIDER_ID) SELECT ...';
```

```php
$connection = \Bitrix\Main\Application::getConnection();
$helper = $connection->getSqlHelper();

$sql = $helper->getInsertIgnore('b_user_group', '(USER_ID, GROUP_ID, DATE_ACTIVE_FROM, DATE_ACTIVE_TO)', 'VALUES (...)');
$sql = $helper->getInsertIgnore('b_user_access_check', '(USER_ID, PROVIDER_ID)', 'SELECT ...');
```

`REPLACE INTO`:

```php
$sql = 'REPLACE INTO b_module_table (KEY_ID, DATA) VALUES (...)';
```

```php
$connection = \Bitrix\Main\Application::getConnection();
$helper = $connection->getSqlHelper();

$update = [
    'KEY_ID' => 1,
    'DATA' => 'a',
];
$merge = $helper->prepareMerge('b_module_table', ['KEY_ID'], $update, $update);
if ($merge[0])
{
    $connection->queryExecute($merge[0]);
}
```

```php
$connection = \Bitrix\Main\Application::getConnection();
$helper = $connection->getSqlHelper();
$rows = [
    ['KEY_ID' => 1, 'DATA' => 'a'],
];

foreach ($helper->prepareMergeMultiple('b_module_table', ['KEY_ID'], $rows) as $sql)
{
    $connection->queryExecute($sql);
}
```

`DELETE ... LIMIT`:

```php
$sql = "DELETE FROM b_test WHERE ACTIVE = 'N' ORDER BY TIMESTAMP_X ASC LIMIT 50";
```

```php
$connection = \Bitrix\Main\Application::getConnection();
$helper = $connection->getSqlHelper();

$sql = $helper->prepareDeleteLimit('b_test', ['ID'], "ACTIVE = 'N'", ['TIMESTAMP_X' => 'ASC'], 50);
```

Вставка в таблицу без автоинкремента:

```php
$connection = \Bitrix\Main\Application::getConnection();
$helper = $connection->getSqlHelper();
$fields = [
    'KEY_ID' => 1,
    'DATA' => 'a',
];

[ $columns, $values, $binds ] = $helper->prepareInsert('b_module_table', $fields);
$sql = 'INSERT INTO ' . $helper->quote('b_module_table') . ' (' . $columns . ') VALUES (' . $values . ')';
$connection->queryExecute($sql, $binds);
```

Часовые пояса:

```php
use Bitrix\Main\Application;
use Bitrix\Main\Type\DateTime;

$connection = Application::getConnection();
$helper = $connection->getSqlHelper();

$fields = [
    'DATE_REGISTER' => DateTime::createFromUserTime('01.01.2023 00:00:00'),
];
[ $columns, $values, $binds ] = $helper->prepareInsert('b_user', $fields);
```

## Антипаттерны

### ❌ Использование `UPDATE IGNORE`

**Почему плохо:** в PostgreSQL нет запроса с аналогичной логикой выполнения.
**Как надо:** заменять обновление ключей двумя запросами
`INSERT IGNORE ... SELECT ... WHERE` и `DELETE FROM ... WHERE`.

### ❌ Прямой `REPLACE INTO` вместо `prepareMerge()`

**Почему плохо:** конструкция специфична для MySQL и не переносится.
**Как надо:** использовать `prepareMerge()` или `prepareMergeMultiple()`.

### ❌ Обычный `DateTime` для пользовательской даты

**Почему плохо:** `SqlHelper` не применяет поправку пользовательского часового
пояса автоматически, и дата сохранится со сдвигом.
**Как надо:** создавать дату через `DateTime::createFromUserTime()`.

## Чек-лист

- [ ] `UPDATE IGNORE` заменен парой `INSERT IGNORE` и `DELETE`?
- [ ] Для `REPLACE INTO` используется `prepareMerge()`?
- [ ] Для таблицы без автоинкремента применяется `prepareInsert()` с `queryExecute()`?
- [ ] Пользовательская дата создается через `DateTime::createFromUserTime()`?
- [ ] Массив привязок из `prepareInsert()` передается в `queryExecute()`?

## Связанные разделы

- @docs/database/sql-helper-and-expression/sqlhelper-batch-merge.md — методы `prepareMerge*`.
- @docs/database/postgresql/compatible-code-functions.md — замена функций.
- @docs/advanced/datetime/date-class.md — работа с датами и часовыми поясами.
