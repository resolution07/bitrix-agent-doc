---
title: "ORM D7: предустановленные выборки (scope)"
description: "Глобальная и локальная области данных в ORM: setDefaultScope для сегментирования одной таблицы и методы with* на объекте Query для повторно используемых условий."
ai_summary: "setDefaultScope(Query $query) применяется к каждому запросу сущности и позволяет описать одну таблицу несколькими классами с разными сегментами. with* — локальный аналог: метод принимает Query и добавляет условия или поля в конкретный запрос."
tags: [bitrix, d7, orm, scope, query, architecture]
---

# ORM D7: предустановленные выборки (scope)

## Описание

Предустановленные выборки позволяют заранее задавать параметры данных: фильтры,
сортировки, выбор полей. Есть два уровня:

1. Глобальная область данных — настройки применяются ко всем запросам,
   связанным с определенной сущностью.
2. Локальная область данных — настройки применяются только к конкретному
   запросу и могут быть изменены.

Глобально одну таблицу можно описать несколькими сущностями, разделив записи на
сегменты. Метод `setDefaultScope` выполняется при каждом запросе, задавая фильтры
и другие параметры.

Локально предустановленные выборки задают методами `with*` — аналогом
`setDefaultScope`. Такой метод принимает объект `Bitrix\Main\ORM\Query\Query` и
может принимать собственные аргументы.

## Пример

```php
use Bitrix\Main\ORM\Query\Query;

class Element4Table extends \Bitrix\Iblock\ElementTable
{
    public static function getTableName()
    {
        return 'b_iblock_element';
    }
    public static function setDefaultScope(Query $query)
    {
        $query->where("IBLOCK_ID", 4);
    }
}

class Element5Table extends \Bitrix\Iblock\ElementTable
{
    public static function getTableName()
    {
        return 'b_iblock_element';
    }
    public static function setDefaultScope(Query $query)
    {
        $query->where("IBLOCK_ID", 5);
    }
}
```

`getTableName` указывает общую таблицу `b_iblock_element`, а `setDefaultScope`
определяет условия: `Element4Table` фильтрует записи с `IBLOCK_ID = 4`,
`Element5Table` — с `IBLOCK_ID = 5`. Обе сущности работают с одной таблицей, но
оперируют разными наборами данных.

```php
use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\Query\Query;

class UserTable extends DataManager
{
    // getTableName() и getMap() описаны в ORM-классе

    // Метод withActive добавляет условие фильтрации по полю ACTIVE
    public static function withActive(Query $query)
    {
        $query->where('ACTIVE', true); // Фильтр ACTIVE = true
    }
}

// Использование метода withActive
$activeUsers = UserTable::query()
    ->withActive() // Применяем фильтр для активных пользователей
    ->fetchCollection() // Выполняем запрос и получаем коллекцию
;
// WHERE `ACTIVE`='Y'
```

Метод может принимать собственные аргументы:

```php
use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\Query\Query;

class UserTable extends DataManager
{
    // getTableName() и getMap() описаны в ORM-классе

    // Метод withActive принимает значение для фильтрации и добавляет поле LOGIN в выборку
    public static function withActive(Query $query, $value)
    {
        $query
            ->addSelect('LOGIN') // Добавляем поле LOGIN в выборку
            ->where('ACTIVE', $value) // Фильтр ACTIVE = $value
        ;
    }
}

// Использование метода withActive
$activeUsers = UserTable::query()
    ->withActive(false) // Применяем фильтр для неактивных пользователей
    ->fetchCollection() // Выполняем запрос и получаем коллекцию
;

// SELECT `LOGIN` ... WHERE `ACTIVE`='N'
```

## Связанные разделы

- @docs/orm/querying-data/filter-where.md — объектный фильтр.
- @docs/orm/orm-concepts/orm-and-entities.md — описание сущностей и `getMap()`.
