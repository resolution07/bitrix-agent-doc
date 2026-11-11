---
title: "ORM D7: кеширование выборки"
description: "Кеш запросов ORM: ключ cache с ttl, setCacheTtl у Query, кеширование JOIN через cache_joins, сброс через cleanCache и ограничения администратора."
ai_summary: "Кеш выборки включается ключом cache => ['ttl' => ...] в getList или setCacheTtl() у Query. Выборки с JOIN по умолчанию не кешируются — нужен cache_joins. Кеш сбрасывается при add/update/delete и вручную через cleanCache()."
tags: [bitrix, d7, orm, cache, performance]
---

# ORM D7: кеширование выборки

## Описание

Кеширование выборки сохраняет результаты запросов для повторного использования.
По умолчанию кеширование отключено.

Если данные найдены в кеше, в результате кешированной выборки возвращается
объект `ArrayResult`.

Выборки с `JOIN` по умолчанию не кешируются. Чтобы включить их кеширование,
используйте ключ `cache_joins`.

Кеш автоматически сбрасывается при вызове методов `add`, `update`, `delete`.
Для принудительного сброса используйте `cleanCache()`.

Администратор проекта может запретить кеширование или изменить время жизни
кеша TTL.

## Пример

```php
$res = \Bitrix\Main\GroupTable::getList([
    'filter' => ['=ID' => 1],
    'cache' => ['ttl' => 3600] // Время жизни кеша в секундах
]);
```

То же самое через объект `Query`:

```php
$query = \Bitrix\Main\GroupTable::query();
$query->setSelect(['*']);
$query->setFilter(['=ID' => 1]);
$query->setCacheTtl(150);
$res = $query->exec();
```

```php
$res = \Bitrix\Main\GroupTable::getList([
    'cache' => ['ttl' => 3600, 'cache_joins' => true]
]);

// или
$query = \Bitrix\Main\GroupTable::query();
$query->cacheJoins(true);
```

```php
/* Пример для таблицы пользователей */
\Bitrix\Main\UserTable::getEntity()->cleanCache();
```

## Антипаттерны

### ❌ Кеш пользовательских данных без учета пользователя
**Почему плохо:** если выборка зависит от текущего пользователя, но ключ кеша
не учитывает `USER_ID`, один пользователь увидит данные другого.
**Как надо:** включать идентификатор пользователя (или его группы) в фильтр
кешируемого запроса либо не кешировать такие выборки.

### ❌ Ожидание кеша для JOIN-выборок по умолчанию
**Почему плохо:** выборки с `JOIN` не кешируются, пока явно не включен
`cache_joins`; запрос будет выполняться каждый раз.
**Как надо:** включать `'cache' => ['ttl' => ..., 'cache_joins' => true]` или
`$query->cacheJoins(true)`.

## Связанные разделы

- @docs/orm/querying-data/getlist-basics.md — параметры `getList`.
- @docs/orm/querying-data/runtime-expressions.md — вычисляемые поля.
