---
title: "Операции со схемой таблиц через соединение"
description: "Создание, изменение и удаление таблиц и индексов через объект соединения Bitrix: createTable, dropTable, createIndex, renameTable и проверка существования."
ai_summary: "Объект соединения Bitrix предоставляет методы управления схемой: createTable() создает таблицу через CREATE TABLE IF NOT EXISTS, createIndex() и createPrimaryIndex() создают индексы, dropTable(), dropColumn(), renameTable() и truncateTable() изменяют схему. Первичный ключ и автоинкремент задаются аргументами метода, а не параметрами ORM-поля."
tags: [bitrix, d7, database, schema, create-table, index]
---

# Операции со схемой таблиц через соединение

## Описание

Объект соединения предоставляет методы для создания таблиц, изменения их
структуры и проверки существования. Эти методы выполняют DDL-операции
напрямую и не заменяют миграции модулей.

`createTable()` создает таблицу, если ее еще нет, через
`CREATE TABLE IF NOT EXISTS`. Структуру существующей таблицы метод не меняет.

## Границы

- Покрывает: `createTable()`, `createIndex()`, `createPrimaryIndex()`, `dropTable()`, `dropColumn()`, `renameTable()`, `truncateTable()`, `isTableExists()` и `getTableFields()`.
- Не покрывает: INSERT-запросы и миграции модулей.
- Смежное — `@docs/database/query-execution/insert-queries.md`, `@docs/orm/orm-concepts/entity-class-and-map.md`.

## Как выбрать

- Нужно создать таблицу, только если ее нет — `createTable()`.
- Нужно изменить существующую таблицу — `dropColumn()`, `renameTable()`, `createIndex()`.

## Параметры

- `$tableName` — имя таблицы.
- `$fields` — массив ORM-полей в формате `'FIELD_NAME' => FieldObject`. Каждый
  объект должен наследовать `\Bitrix\Main\ORM\Fields\ScalarField`.
- `$primary` — массив ключей из `$fields`, образующих первичный ключ.
- `$autoincrement` — массив ключей из `$fields` для столбцов с автоинкрементом.
- `$indexName`, `$columnNames`, `$columnLengths`, `$indexType` — параметры
  `createIndex()`; для уникального индекса передайте
  `\Bitrix\Main\DB\Connection::INDEX_UNIQUE`.

## Пример

Создание таблицы с первичным ключом и автоинкрементом:

```php
$db->createTable('my_table', [
    'ID' => new \Bitrix\Main\ORM\Fields\IntegerField('ID'),
    'NAME' => new \Bitrix\Main\ORM\Fields\StringField('NAME', [
        'size' => 255,
    ]),
], ['ID'], ['ID']);
```

Удаление таблицы с предварительной проверкой:

```php
if ($db->isTableExists('my_table'))
{
    $db->dropTable('my_table');
}
```

Создание уникального индекса по столбцу `NAME`:

```php
$db->createIndex('my_table', 'idx_name', ['NAME'], null, \Bitrix\Main\DB\Connection::INDEX_UNIQUE);
```

```php
$db->createPrimaryIndex('my_table', ['ID']);
$db->dropColumn('my_table', 'DESCRIPTION');
$db->renameTable('old_table', 'new_table');
$db->truncateTable('my_table');
$fields = $db->getTableFields('my_table');
```

## Антипаттерны

### ❌ `dropTable()` без проверки существования

**Почему плохо:** метод выполняет `DROP TABLE` без `IF EXISTS` и выбрасывает
`\Bitrix\Main\DB\SqlQueryException`, если таблицы нет.
**Как надо:** проверять `isTableExists()` перед удалением.

### ❌ Расчет на `default_value` и `primary` из ORM-полей при `createTable()`

**Почему плохо:** метод берет первичный ключ и автоинкремент только из
аргументов `$primary` и `$autoincrement`; параметры поля `primary` и
`autocomplete` их не заменяют. Значение `default_value` не попадает в
`DEFAULT` колонки, а поля без `nullable => true` создаются как `NOT NULL`.
**Как надо:** явно передавать ключи в аргументах метода и задавать значения
таких столбцов при прямой вставке через SQL.

## Чек-лист

- [ ] Перед `dropTable()` вызван `isTableExists()`?
- [ ] Первичный ключ и автоинкремент переданы аргументами `$primary` и `$autoincrement`?
- [ ] Значение по умолчанию задается при вставке, а не через `default_value` поля?
- [ ] Поля, которые могут быть пустыми, помечены `nullable => true`?
- [ ] Для уникального индекса передан `Connection::INDEX_UNIQUE`?

## Связанные разделы

- @docs/database/query-execution/insert-queries.md — методы `add()` и `addMulti()`.
- @docs/database/query-execution/result-iteration.md — работа с объектом `Result`.
- @docs/orm/orm-concepts/entity-class-and-map.md — описание полей сущности.
