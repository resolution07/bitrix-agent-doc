---
title: "ORM D7: короткие методы выборки"
description: "Сокращенные методы ORM: getById, getByPrimary, getRowById и getRow — выборка по первичному ключу и по произвольным параметрам без ручного getList."
ai_summary: "getById/getByPrimary выбирают по первичному ключу, getRowById возвращает массив, getRow — одну запись по произвольным параметрам. Все они эквивалентны getList с соответствующим фильтром и limit 1."
tags: [bitrix, d7, orm, getbyid, getrow, database]
---

# ORM D7: короткие методы выборки

## Описание

Помимо `getList`, ORM предоставляет короткие методы для типовых выборок:

- `getById($id)` — выборка по первичному ключу.
- `getByPrimary($primary, array $parameters)` — выборка по первичному ключу с
  дополнительными параметрами.
- `getRowById($id)` — выборка по первичному ключу, возвращает массив данных.
- `getRow(array $parameters)` — выборка по другим параметрам, возвращает одну
  запись.

В `getById` и `getByPrimary` идентификатор можно передавать как число или массив.
Массив используется, если первичных полей несколько. Если элемент массива не
является первичным ключом, возникнет ошибка.

## Пример

```php
BookTable::getById(1);
BookTable::getByPrimary(['ID' => 1]);

// Эти вызовы аналогичны следующему вызову getList:
BookTable::getList([
    'filter' => ['=ID' => 1]
]);
```

```php
$row = BookTable::getRowById($id);
// Аналогичный результат можно получить так:
$result = BookTable::getById($id);
$row = $result->fetch();
// Или так:
$result = BookTable::getList([
    'filter' => ['=ID' => $id]
]);
$row = $result->fetch();
```

```php
$row = BookTable::getRow([
    'filter' => ['%=TITLE' => 'Patterns%'],
    'order' => ['ID']
]);

// Аналогичный результат можно получить так:
$result = BookTable::getList([
    'filter' => ['%=TITLE' => 'Patterns%'],
    'order' => ['ID'],
    'limit' => 1
]);
$row = $result->fetch();
```

## Антипаттерны

### ❌ Передача в getByPrimary полей, не входящих в первичный ключ
**Почему плохо:** метод ожидает только первичные поля; лишний элемент массива
вызывает ошибку.
**Как надо:** передавать ровно первичный ключ (`['ID' => 1]`), а
дополнительные условия — во втором аргументе `$parameters`.

## Связанные разделы

- @docs/orm/querying-data/getlist-basics.md — `getList`.
- @docs/orm/orm-concepts/orm-and-entities.md — описание первичных ключей сущности.
