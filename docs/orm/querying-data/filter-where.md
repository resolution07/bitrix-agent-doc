---
title: "ORM D7: фильтр через методы where*"
description: "Объектный фильтр ORM: where с операторами, whereIn, whereBetween, whereLike, whereNull, whereColumn, whereExpr, множественные условия и совместимость с getList."
ai_summary: "Query::where('FIELD', '>', 10) принимает операторы =, <>, !=, <, <=, >, >=, in, between, like, exists; есть whereIn, whereBetween, whereLike, whereNull, whereExists и whereNot*. whereExpr подставляет произвольный SQL, whereColumn сравнивает поля."
tags: [bitrix, d7, orm, filter, where, sql]
---

# ORM D7: фильтр через методы where*

## Описание

Фильтр ORM задает условия выборки из базы. Одиночное условие задается методом
`where`. В
`\Bitrix\Main\ORM\Query\Filter\Operator::$operators` доступны операторы `=`,
`<>`, `!=`, `<`, `<=`, `>`, `>=`, `in`, `between`, `like`, `exists`.

Дополнительные методы:

- `whereNull($column)` — является ли значение `NULL`.
- `whereIn($column, $values|Query|SqlExpression)` — входит ли значение в список.
- `whereBetween($column, $valueMin, $valueMax)` — попадает ли в диапазон.
- `whereLike($column, $value)` — соответствует ли шаблону.
- `whereExists($query|SqlExpression)` — проверяет существование подзапроса.

Для каждого метода `where*` существует аналог `whereNot*`: `whereNotNull`,
`whereNotIn` и так далее. Несколько условий добавляются повторными вызовами
`where` или одним вызовом с массивом условий. Для boolean полей со значениями
`Y/N`, `1/0` можно использовать `true` и `false`.

`whereExpr` задает произвольное SQL-выражение; аргументы аналогичны конструктору
`ExpressionField` и подставляются через `sprintf`. `whereColumn` упрощает
сравнение полей. В `whereIn` можно передавать `ColumnExpression`.

Фильтр совместим с `getList`: вместо массива в ключ `filter` можно передать
`Query::filter()`.

## Границы

- Покрывает: `where` с операторами из `Operator::$operators`, `whereIn`, `whereBetween`, `whereLike`, `whereNull`, `whereExists`, `whereNot*`, `whereExpr`, `whereColumn`.
- Не покрывает: вложенные `ConditionTree`, фильтр в формате массива и кеширование выборок.
- Смежное — `@docs/orm/querying-data/filter-condition-tree.md`, `@docs/orm/querying-data/filter-array-format.md`.

## Как выбрать

- Если сравниваются два поля одной строки — `whereColumn`.
- Если условие требует SQL-функции — `whereExpr` с аргументами через `sprintf`.

## Пример

```php
\Bitrix\Main\UserTable::query()
    ->where("ID", 1)
    ->exec()
;
// WHERE `main_user`.`ID` = 1
```

```php
\Bitrix\Main\UserTable::query()
    ->where("ID", "<", 10)
    ->exec()
;
// WHERE `main_user`.`ID` < 10
```

```php
\Bitrix\Main\UserTable::query()
    ->whereNull("ID")
    ->exec()
;
// WHERE `main_user`.`ID` IS NULL

\Bitrix\Main\UserTable::query()
    ->whereNotNull("ID")
    ->exec()
;
// WHERE `main_user`.`ID` IS NOT NULL
```

```php
\Bitrix\Main\UserTable::query()
    ->whereExpr('JSON_CONTAINS(%s, 4)', ['SOME_JSON_FIELD'])
    ->exec()
;
// WHERE JSON_CONTAINS(`main_user`.`SOME_JSON_FIELD`, 4)
```

```php
\Bitrix\Main\UserTable::query()
    ->whereColumn('NAME', 'LOGIN')
    ->exec()
;
// WHERE `main_user`.`NAME` = `main_user`.`LOGIN`
```

```php
\Bitrix\Main\UserTable::query()
    ->where('ID', '>', 1)
    ->where('ACTIVE', true)
    ->whereNotNull('PERSONAL_BIRTHDAY')
    ->whereLike('NAME', 'A%')
    ->exec()
;
// WHERE `main_user`.`ID` > 1 AND `main_user`.`ACTIVE` = 'Y' AND `main_user`.`PERSONAL_BIRTHDAY` IS NOT NULL AND `main_user`.`NAME` LIKE 'A%'
```

```php
\Bitrix\Main\UserTable::query()
    ->where([
        ['ID', '>', 1],
        ['ACTIVE', true],
        ['PERSONAL_BIRTHDAY', '<>', null],
        ['NAME', 'like', 'A%']
    ])
    ->exec()
;
// WHERE `main_user`.`ID` > 1 AND `main_user`.`ACTIVE` = 'Y' AND `main_user`.`PERSONAL_BIRTHDAY` IS NOT NULL AND `main_user`.`NAME` LIKE 'A%'
```

```php
use Bitrix\Main\ORM\Query\Query;
\Bitrix\Main\UserTable::getList([
    'filter' => ['=ID' => 1]
]);

\Bitrix\Main\UserTable::getList([
    'filter' => Query::filter()
        ->where('ID', 1)
]);
// WHERE `main_user`.`ID` = 1
```

## Антипаттерны

### ❌ MySQL-функции внутри whereExpr
**Почему плохо:** текст выражения попадает в SQL без изменений; функция
`JSON_CONTAINS()` есть только в MySQL, на PostgreSQL запрос завершится ошибкой.
**Как надо:** для кода, работающего с обеими СУБД, использовать конструкции из
статьи «Как писать код, совместимый с PostgreSQL».

## Чек-лист

- [ ] Для булевых полей `Y/N` используется `true`/`false`, а не строка?
- [ ] Для проверки `NULL` вызван `whereNull` или `whereNotNull`, а не сравнение с пустой строкой?
- [ ] `whereExpr` не содержит MySQL-специфичных функций, если поддерживается PostgreSQL?
- [ ] Фильтр передан в `getList` через `Query::filter()`, а не смешан с массивом?
- [ ] Названия полей в `where*` взяты из `getMap()`?

## Связанные разделы

- @docs/orm/querying-data/filter-condition-tree.md — вложенные условия, OR, JOIN.
- @docs/orm/querying-data/filter-array-format.md — фильтр в виде массива.
