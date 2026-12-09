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

## Границы

- Покрывает: `setDefaultScope(Query $query)` для глобальных предустановленных выборок и методы `with*` на объекте `Query` для локальных условий.
- Не покрывает: базовые методы объектного фильтра `where*` и описание сущностей через `getMap()`.
- Смежное — `@docs/orm/querying-data/filter-where.md`, `@docs/orm/orm-concepts/orm-and-entities.md`.

## Как выбрать

- Если нужно описать одну таблицу несколькими сущностями с разными наборами записей — `setDefaultScope`.
- Если условие нужно только в одном запросе и может меняться — метод `with*` на объекте `Query`.
- Если метод принимает параметр фильтра — передавайте его аргументом `with*`, а не хардкодьте в `getMap()`.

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

## Чек-лист

- [ ] `setDefaultScope` объявлен как `public static function` и принимает объект `Query`?
- [ ] `getTableName()` у сегментированных сущностей возвращает одну и ту же таблицу?
- [ ] Сегмент задан условием по полю, которое однозначно отделяет записи?
- [ ] Локальные методы `with*` не дублируют условия из `setDefaultScope`?
- [ ] Сегментированная сущность не используется там, где нужны записи всей таблицы?

## Связанные разделы

- @docs/orm/querying-data/filter-where.md — объектный фильтр.
- @docs/orm/orm-concepts/orm-and-entities.md — описание сущностей и `getMap()`.
