---
title: "ORM D7: вложенные фильтры, OR и выражения"
description: "ConditionTree для вложенных условий: логика OR, цепочки вызовов, ExpressionField и хелпер Query::expr(), условия JOIN через Join::on и цепочки переходов по полям."
ai_summary: "Вложенные условия строятся через Query::filter() с logic('or'); where принимает ConditionTree. ExpressionField регистрируется в фильтре как runtime-поле, Query::expr() дает SQL-функции count/sum/length. Join::on задает условия соединения."
tags: [bitrix, d7, orm, filter, conditiontree, join, expression]
---

# ORM D7: вложенные фильтры, OR и выражения

## Описание

Для хранения условий фильтра используется контейнер
`\Bitrix\Main\ORM\Query\Filter\ConditionTree`. Он позволяет добавлять другие
экземпляры `ConditionTree`, создавая вложенные условия. Логика объединения
меняется методом `logic('or')`, отрицание — через `negative()`.

В фильтре можно использовать `ExpressionField`: он автоматически регистрируется
как runtime-поле. Для типовых SQL-функций есть хелпер `Query::expr()` с методами
`count`, `countDistinct`, `sum`, `min`, `avg`, `max`, `length`, `lower`, `upper`,
`concat`.

Условия JOIN описываются через `Join::on` — сокращенную запись
`Query::filter()` с предустановленным условием по колонкам. Везде, где
указывается имя поля, можно указать цепочку переходов.

## Границы

- Покрывает: `ConditionTree`, `Query::filter()` с `logic('or')` и `negative()`, `ExpressionField`, `Query::expr()` и условия `Join::on`.
- Не покрывает: базовые методы `where*`, фильтр в формате массива и описание связей сущностей. Смежное: `@docs/orm/querying-data/filter-where.md`, `@docs/orm/entity-relations/overview.md`.

## Пример

```php
use Bitrix\Main\ORM\Query\Query;

\Bitrix\Main\UserTable::query()
    ->where(Query::filter()->where([
        ["ID", '>', 1],
        ['ACTIVE', true]
    ]))->exec()
;
// WHERE `main_user`.`ID` > 1 AND `main_user`.`ACTIVE` = 'Y'
```

```php
use Bitrix\Main\ORM\Query\Query;

\Bitrix\Main\UserTable::query()
    ->where('ACTIVE', true)
    ->where(Query::filter()
        ->logic('or')
        ->where([
            ['ID', 1],
            ['LOGIN', 'admin']
        ])
    )->exec()
;
// WHERE `main_user`.`ACTIVE` = 'Y' AND (`main_user`.`ID` = 1 OR `main_user`.`LOGIN` = 'admin')
```

```php
use Bitrix\Main\ORM\Query\Query;

\Bitrix\Main\UserTable::query()
    ->where('ACTIVE', true)
    ->where(Query::filter()
        ->logic('or')
        ->where('ID', 1)
        ->where('LOGIN', 'admin')
    )
    ->exec()
;
// WHERE `main_user`.`ACTIVE` = 'Y' AND (`main_user`.`ID` = 1 OR `main_user`.`LOGIN` = 'admin')
```

```php
use Bitrix\Main\ORM\Fields\ExpressionField;

\Bitrix\Main\UserTable::query()
    ->where(new ExpressionField('LNG', 'LENGTH(%s)', 'LAST_NAME'), '>', 10)
    ->exec()
;
// WHERE LENGTH(`main_user`.`LAST_NAME`) > '10'
```

```php
use Bitrix\Main\ORM\Query\Query;
\Bitrix\Main\UserTable::query()
    ->where(Query::expr()->length("LAST_NAME"), '>', 10)
    ->exec()
;
// WHERE LENGTH(`main_user`.`LAST_NAME`) > '10'

\Bitrix\Main\UserTable::query()
    ->addSelect(Query::expr()->count("ID"), 'CNT')
    ->exec()
;
// SELECT COUNT(`main_user`.`ID`) AS `CNT` FROM `b_user` `main_user`
```

```php
use Bitrix\Main\GroupTable;
use Bitrix\Main\ORM\Fields\Relations\Reference;
use Bitrix\Main\ORM\Query\Join;

new Reference('GROUP', GroupTable::class,
    Join::on('this.GROUP_ID', 'ref.ID')
)
```

```php
use Bitrix\Main\GroupTable;
use Bitrix\Main\ORM\Fields\Relations\Reference;
use Bitrix\Main\ORM\Query\Filter\Expressions\ColumnExpression;
use Bitrix\Main\ORM\Query\Join;

new Reference('GROUP', GroupTable::class,
    Join::on('this.GROUP_ID', 'ref.ID')
        ->where('ref.ACTIVE', 'Y')
        ->where('ref.STRING_ID', new ColumnExpression('this.GROUP_CODE'))
)
```

```php
->whereColumn('this.AUTHOR.UserGroup:USER.GROUP.OWNER.ID', 'ref.ID')
;
```

## Чек-лист

- [ ] Вложенный фильтр создан через `Query::filter()`, а не массивом со смешанной логикой?
- [ ] Для группы OR логика задана явно через `logic('or')`?
- [ ] `ExpressionField` в фильтре зарегистрирован как runtime-поле?
- [ ] SQL-функции в `Query::expr()` переносимы между MySQL и PostgreSQL?
- [ ] Условия в `Join::on` ссылаются на алиасы `this.` и `ref.`?

## Связанные разделы

- @docs/orm/querying-data/filter-where.md — базовые методы `where*`.
- @docs/orm/entity-relations/overview.md — `Reference` и связи.
