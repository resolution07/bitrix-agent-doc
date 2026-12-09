---
title: "SqlHelper: пакетные операции prepareMerge"
description: "Методы SqlHelper для upsert в Bitrix: prepareMerge, prepareMergeValues, prepareMergeSelect и prepareMergeMultiple генерируют INSERT ... ON DUPLICATE KEY UPDATE и REPLACE."
ai_summary: "SqlHelper генерирует SQL для добавления или обновления записей. prepareMerge() работает с одной записью и возвращает SQL и привязки, prepareMergeValues() — с несколькими, prepareMergeSelect() — из подзапроса, prepareMergeMultiple() полностью заменяет записи через REPLACE. Первичные поля задаются в primaryFields."
tags: [bitrix, d7, database, sqlhelper, merge, upsert, batch]
---

# SqlHelper: пакетные операции prepareMerge

## Описание

Методы `prepareMerge*` формируют SQL для добавления или обновления записей
(upsert). Они избавляют от ручного построения `INSERT ... ON DUPLICATE KEY
UPDATE` и учитывают первичные поля таблицы.

- `prepareMerge()` — добавляет или обновляет одну запись.
- `prepareMergeValues()` — добавляет или обновляет несколько записей.
- `prepareMergeSelect()` — добавляет или обновляет из подзапроса.
- `prepareMergeMultiple()` — полностью заменяет записи.

## Границы

- Покрывает: `prepareMerge()`, `prepareMergeValues()`, `prepareMergeSelect()`, `prepareMergeMultiple()`, параметры `primaryFields`, `insertFields`, `insertRows`, `updateFields`.
- Не покрывает: одиночную вставку через `add()`/`addMulti()` и плейсхолдеры `SqlExpression`.
- Смежное — `@docs/database/query-execution/insert-queries.md` — вставка; `@docs/database/sql-helper-and-expression/sqlexpression-placeholders.md` — выражения.

## Как выбрать

- Если строка одна — `prepareMerge()`, если несколько — `prepareMergeValues()`.
- Если данные приходят из подзапроса — `prepareMergeSelect()`.
- Если записи нужно полностью заменить, а не обновить — `prepareMergeMultiple()`.
- Если поле обновляется вычислением — оборачивать его в `SqlExpression`.

## Параметры

- `tableName` — имя таблицы.
- `primaryFields` — массив первичных полей.
- `insertFields` — значения для вставки одной строки.
- `insertRows` — массив строк для вставки.
- `updateFields` — поля обновления; для вычислений используется
  `\Bitrix\Main\DB\SqlExpression`.
- `selectFields`, `select` — поля и подзапрос для `prepareMergeSelect()`.

## Пример

```php
[ $sql ] = $helper->prepareMerge(
    tableName: 'b_user_counter',
    primaryFields: ['USER_ID', 'SITE_ID', 'CODE'],
    insertFields: [
        'USER_ID' => 1,
        'SITE_ID' => 's1',
        'CODE' => 'counter_name',
        'CNT' => 10,
    ],
    updateFields: [
        'CNT' => new \Bitrix\Main\DB\SqlExpression('?# + ?i', 'CNT', 10),
    ],
);
```

Генерирует запрос:

```sql
INSERT INTO `b_user_counter` (`USER_ID`, `SITE_ID`, `CODE`, `CNT`)
VALUES (1, 's1', 'counter_name', 10)
ON DUPLICATE KEY UPDATE `CNT` = `CNT` + 10
```

```php
$sql = $helper->prepareMergeValues(
    tableName: 'b_user_counter',
    primaryFields: ['USER_ID', 'SITE_ID', 'CODE'],
    insertRows: [
        ['USER_ID' => 1, 'SITE_ID' => 's1', 'CODE' => 'counter_name', 'CNT' => 1],
        ['USER_ID' => 2, 'SITE_ID' => 's1', 'CODE' => 'counter_name', 'CNT' => 1],
        ['USER_ID' => 2, 'SITE_ID' => 's1', 'CODE' => 'another_counter', 'CNT' => 1],
    ],
    updateFields: [
        'CNT' => new \Bitrix\Main\DB\SqlExpression('?# + ?i', 'CNT', 1),
    ],
);
```

```php
$sql = $helper->prepareMergeSelect(
    tableName: 'b_user_counter',
    primaryFields: ['USER_ID', 'SITE_ID', 'CODE'],
    selectFields: ['USER_ID', 'SITE_ID', 'CODE', 'CNT'],
    select: '(SELECT * FROM my_counters)',
    updateFields: [
        'CNT' => new \Bitrix\Main\DB\SqlExpression('?# + ?i', 'CNT', 10),
    ],
);
```

```php
$sqlQueries = $helper->prepareMergeMultiple(
    tableName: 'b_user_counter',
    primaryFields: ['USER_ID', 'SITE_ID', 'CODE'],
    insertRows: [
        ['USER_ID' => 1, 'SITE_ID' => 's1', 'CODE' => 'counter_name', 'CNT' => 5],
        ['USER_ID' => 2, 'SITE_ID' => 's1', 'CODE' => 'counter_name', 'CNT' => 10],
        ['USER_ID' => 2, 'SITE_ID' => 's1', 'CODE' => 'another_counter', 'CNT' => 15],
    ],
);
```

`prepareMergeMultiple()` может разделить большой объем данных на несколько
запросов `REPLACE INTO`.

## Антипаттерны

### ❌ Ручной `ON DUPLICATE KEY UPDATE` вместо `prepareMerge()`

**Почему плохо:** ручной SQL теряет переносимость между СУБД и легко
рассинхронизируется с набором первичных полей.
**Как надо:** использовать `prepareMerge*()` и передавать `primaryFields`.

### ❌ Подстановка значений в `updateFields` без `SqlExpression`

**Почему плохо:** вычисления вида `CNT + 10` должны попасть в SQL как выражение;
обычное значение заменит столбец константой.
**Как надо:** оборачивать выражение в `\Bitrix\Main\DB\SqlExpression` с
плейсхолдерами.

## Чек-лист

- [ ] В `primaryFields` перечислены все первичные поля таблицы?
- [ ] Вычисляемые поля в `updateFields` обернуты в `SqlExpression`, а не переданы константой?
- [ ] Выбран подходящий метод: одна строка, набор строк, подзапрос или полная замена?
- [ ] Запрос выполняется через соединение, а не собирается вручную строкой?
- [ ] Большой объем строк отправлен через `prepareMergeMultiple()` с разбиением на пакеты?

## Связанные разделы

- @docs/database/sql-helper-and-expression/sqlexpression-placeholders.md — плейсхолдеры `SqlExpression`.
- @docs/database/sql-helper-and-expression/sqlhelper-escaping.md — экранирование значений.
- @docs/database/query-execution/insert-queries.md — вставка через `add()` и `addMulti()`.
