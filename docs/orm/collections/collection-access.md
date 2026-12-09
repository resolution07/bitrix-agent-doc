---
title: "Доступ к объектам коллекции: getAll и getByPrimary"
description: "Методы getAll() и getByPrimary() коллекции ORM: массив объектов, поиск по простому и составному первичному ключу, поведение при отсутствии."
ai_summary: "getAll() возвращает все объекты коллекции массивом. getByPrimary() ищет объект по первичному ключу и возвращает null, если его нет; для составного ключа передаётся массив с именами полей ключа."
tags: [bitrix, d7, orm, collection, getall, getbyprimary]
---

# Доступ к объектам коллекции: getAll и getByPrimary

## Описание

Коллекция хранит объекты в порядке, который задал запрос. Чтобы получить их все
одним массивом, используют `getAll()`. Это удобно, когда нужен доступ по
числовому индексу или передача набора объектов в функцию, ожидающую массив.

Метод `getByPrimary()` возвращает объект по первичному ключу или `null`, если
объекта нет в коллекции. Важно понимать: метод ищет только среди уже загруженных
объектов. Если запись не попала в выборку, `getByPrimary()` не сходит в базу и
вернёт `null`.

Для объекта с составным первичным ключом передайте массив, где ключи — имена
полей первичного ключа. Порядок полей не важен, важны имена: они должны совпадать
с картой сущности.

## Границы

- Покрывает: `getAll()` и `getByPrimary()`, поиск по простому и составному первичному ключу, поведение при отсутствии объекта.
- Не покрывает: проверку наличия и количества, поиск и отбор объектов в памяти.
- Смежное — `@docs/orm/collections/collection-presence.md`, `@docs/orm/collections/collection-search.md`.

## Как выбрать

- Если нужны все объекты массивом — `getAll()`.
- Если нужен один объект по ключу — `getByPrimary()` по загруженной коллекции.
- Если запись может не попасть в выборку — строить запрос с `filter` или `getById()`.

## Параметры

- `getAll()` — возвращает все объекты коллекции в виде массива.
- `getByPrimary($primary)` — объект по первичному ключу или `null`.
- `$primary` — скаляр для простого ключа, массив `['STORE_ID' => 33, 'BOOK_ID' => 1]`
  для составного.

## Пример

```php
use SomePartner\MyBooksCatalog\BookTable;

$books = BookTable::query()
    ->whereIn('ID', [1, 2])
    ->fetchCollection()
;

$bookList = $books->getAll();
echo $bookList[0]->getTitle();
```

```php
use SomePartner\MyBooksCatalog\BookTable;

$books = BookTable::query()
    ->whereIn('ID', [1, 2])
    ->fetchCollection()
;

$book = $books->getByPrimary(1);

if ($book !== null)
{
    echo $book->getTitle();
}
```

Для объекта с составным первичным ключом передайте массив, где ключи — имена
полей первичного ключа.

```php
use SomePartner\MyBooksCatalog\StoreBookTable;

$storeBooks = StoreBookTable::query()
    ->where('STORE_ID', 33)
    ->fetchCollection()
;

$storeBook = $storeBooks->getByPrimary([
    'STORE_ID' => 33,
    'BOOK_ID' => 1,
]);
```

## Антипаттерны

### ❌ Искать `getByPrimary()` запись, которой нет в выборке
```php
// ПЛОХО
$books = BookTable::query()
    ->where('PUBLISHER_ID', 253)
    ->fetchCollection()
;

$book = $books->getByPrimary(1); // null, если книги 1 нет у этого издательства
```
**Почему плохо:** метод работает только по загруженной коллекции и не заменяет
запрос к базе; `null` здесь означает «нет в коллекции», а не «нет в таблице».
**Как надо:** для поиска по базе строить запрос с `filter` или использовать
`getById()`/`getByPrimary()` у таблицы.

### ❌ Передавать скаляр для составного ключа
```php
// ПЛОХО
$storeBook = $storeBooks->getByPrimary(33);
```
**Почему плохо:** у сущности `StoreBook` ключ состоит из `STORE_ID` и `BOOK_ID`;
одного значения недостаточно, объект не будет найден.
**Как надо:** передавать массив со всеми полями ключа.

## Чек-лист

- [ ] `getByPrimary()` вызывается только для загруженной коллекции?
- [ ] Для составного ключа передан массив со всеми полями ключа?
- [ ] `null` от `getByPrimary()` трактуется как отсутствие в коллекции, а не в таблице?
- [ ] Для поиска в базе строится запрос, а не используется только `getAll()`?

## Связанные разделы

- @docs/orm/collections/collection-presence.md — `has()`, `count()`, `isEmpty()`.
- @docs/orm/collections/collection-search.md — `find()` и `filter()`.
- @docs/orm/querying-data/short-methods.md — выборка по первичному ключу.
