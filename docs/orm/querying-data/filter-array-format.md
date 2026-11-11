---
title: "ORM D7: фильтр в формате массива"
description: "Конвертация фильтра из массива в ConditionTree::createFromArray: вложенная логика, negative, сравнение с колонкой, операторы in/between/like и риск SQL-инъекции."
ai_summary: "ConditionTree::createFromArray принимает массив вида ['FIELD', '>', 2], вложенные массивы с ключами logic/negative, ['column' => 'FIELD2'] для сравнения с колонкой. Сырые пользовательские данные в фильтр подставлять нельзя."
tags: [bitrix, d7, orm, filter, array, security]
---

# ORM D7: фильтр в формате массива

## Описание

Для использования фильтра в виде массива существует метод конвертации
`\Bitrix\Main\ORM\Query\Filter\ConditionTree::createFromArray`.

Сравнение значений: обычное — `['FIELD', '>', 2]`; с ключом `value` —
`['FIELD', '>', ['value' => 2]]`; с колонкой —
`['FIELD1', '>', ['column' => 'FIELD2']]`.

Вложенные фильтры передаются вложенными массивами. Для отрицания и изменения
логики используются ключи `negative` и `logic`. Остальные методы `where*`
заменяются операторами `in`, `between`, `like` и так далее.

## Пример

```php
$filter = [
    ['FIELD', '>', 2],
    [
        'logic' => 'or',
        ['FIELD', '<', 8],
        ['SOME', 9]
    ],
    ['FIELD', 'in', [5, 7, 11]],
    ['FIELD', '=', ['column' => 'FIELD2']],
    ['FIELD', 'in', [
        ['column' => 'FIELD1'],
        ['value' => 'FIELD2'],
        ['FIELD3']
    ]],
    [
        'negative' => true,
        ['FIELD', '>', 19]
    ],
];
```

```php
$filter = [
    ['FIELD', '>', 2],
    [
        'logic' => 'or',
        ['FIELD', '<', 8],
        ['SOME', 9]
    ],
    [
        'negative' => true,
        ['FIELD', '>', 19]
    ]
];
```

```php
['FIELD', 'in', [5, 7, 11]]
```

## Антипаттерны

### ❌ Сырые пользовательские данные в фильтре
**Почему плохо:** не подставляйте данные, переданные пользователем, в качестве
фильтра — они могут содержать опасные условия для раскрытия данных БД
(SQL-инъекция).
**Как надо:** проверять все входящие условия через белый список полей —
см. статью о SQL-инъекциях в разделе безопасности.

## Связанные разделы

- @docs/orm/querying-data/filter-where.md — объектный фильтр.
- @docs/orm/querying-data/filter-condition-tree.md — `ConditionTree` и OR.
