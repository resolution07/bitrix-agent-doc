---
title: "Проверка состава коллекции: has, count, isEmpty"
description: "Методы проверки коллекции ORM: has() и hasByPrimary() для наличия объекта, isEmpty() для пустой коллекции, count() для количества объектов."
ai_summary: "has() проверяет наличие объекта того же ORM-класса, hasByPrimary() — по первичному ключу. isEmpty() сообщает, что объектов нет, count() возвращает их количество."
tags: [bitrix, d7, orm, collection, count, isempty]
---

# Проверка состава коллекции: has, count, isEmpty

## Описание

После выборки часто нужно не прочитать данные, а ответить на вопрос: есть ли
объект в коллекции, сколько объектов получено, не пуста ли выборка. Для этого у
коллекции есть отдельные методы, и они не требуют перебора вручную.

Метод `has()` проверяет, есть ли в коллекции переданный объект. Объект должен
быть экземпляром того же ORM-класса, с которым работает коллекция. Метод
`hasByPrimary()` делает то же самое по первичному ключу и возвращает `true` или
`false`.

Метод `isEmpty()` возвращает `true`, если коллекция не содержит объектов, а
`count()` — количество объектов. Оба метода отражают только результат текущего
запроса: пустая коллекция говорит о том, что под условия фильтра ничего не
подошло, а не о том, что таблица пуста.

## Границы

- Покрывает: `has()`, `hasByPrimary()`, `isEmpty()`, `count()` и трактовку результата как состояния текущего запроса.
- Не покрывает: доступ к объектам по ключу и `getAll()`, поиск и отбор в памяти.
- Смежное — `@docs/orm/collections/collection-access.md`, `@docs/orm/collections/collection-search.md`.

## Как выбрать

- Если проверяется наличие загруженного объекта — `has()`.
- Если проверяется наличие по ключу — `hasByPrimary()`.

## Параметры

- `has($object)` — `true`, если объект есть в коллекции.
- `hasByPrimary($primary)` — `true`, если объект с таким ключом есть в коллекции.
- `isEmpty()` — `true` для коллекции без объектов.
- `count()` — число объектов в коллекции.

## Пример

```php
use SomePartner\MyBooksCatalog\BookTable;

$books = BookTable::query()
    ->whereIn('ID', [1, 2])
    ->fetchCollection()
;

$book = $books->getByPrimary(1);

if ($book !== null && $books->has($book))
{
    echo 'Book is in collection';
}
```

```php
use SomePartner\MyBooksCatalog\BookTable;

$books = BookTable::query()
    ->whereIn('ID', [1, 2])
    ->fetchCollection()
;

if ($books->hasByPrimary(1))
{
    echo 'Book is in collection';
}
```

```php
use SomePartner\MyBooksCatalog\BookTable;

$books = BookTable::query()
    ->where('PUBLISHER_ID', 999)
    ->fetchCollection()
;

if ($books->isEmpty())
{
    echo 'No books found';
}
```

```php
use SomePartner\MyBooksCatalog\BookTable;

$books = BookTable::query()
    ->where('PUBLISHER_ID', 253)
    ->fetchCollection()
;

$count = $books->count();
```

## Антипаттерны

### ❌ Считать `isEmpty()` признаком отсутствия записей в таблице
**Почему плохо:** коллекция отражает только результат конкретного запроса.
Пустая выборка по фильтру `PUBLISHER_ID = 999` не означает, что книг нет в
базе.
**Как надо:** формулировать вывод в терминах выборки, а для проверки данных в
таблице строить отдельный запрос.

### ❌ Проверять `has()` объектом, полученным вне коллекции
```php
// ПЛОХО
$book = BookTable::getByPrimary(1)->fetchObject();
$books = BookTable::query()->whereIn('ID', [1, 2])->fetchCollection();

if ($books->has($book)) { /* ... */ }
```
**Почему плохо:** `has()` сравнивает объекты внутри коллекции; отдельно
загруженный объект не совпадает с элементом коллекции.
**Как надо:** искать по ключу через `hasByPrimary(1)`.

## Чек-лист

- [ ] `isEmpty()` не трактуется как отсутствие записей в таблице?
- [ ] Для проверки по ключу используется `hasByPrimary()`, а не `has()`?
- [ ] `has()` получает объект из этой же коллекции?
- [ ] Количество объектов берётся через `count()`?

## Связанные разделы

- @docs/orm/collections/collection-access.md — `getAll()` и `getByPrimary()`.
- @docs/orm/collections/collection-search.md — `find()` и `filter()`.
- @docs/orm/querying-data/group-order-limit.md — ограничение выборки.
