---
title: "Поиск и отбор объектов в коллекции"
description: "Методы find() и filter() коллекции ORM: поиск первого объекта по callback, отбор в новую коллекцию и исключение CollectionFilterException."
ai_summary: "find(callable) возвращает первый объект, для которого callback вернул true, или null. filter(callable) возвращает новую коллекцию подходящих объектов; при зафиксированных добавлениях или удалениях выбрасывается CollectionFilterException."
tags: [bitrix, d7, orm, collection, find, filter]
---

# Поиск и отбор объектов в коллекции

## Описание

Когда коллекция уже загружена, а нужен один объект или подмножество по условию,
используют методы `find()` и `filter()`. Они работают в памяти и не выполняют
новых запросов к базе данных.

Метод `find()` возвращает первый объект, для которого callback вернул `true`.
Если подходящего объекта нет, метод возвращает `null`. Callback получает объект
коллекции первым аргументом и ключ элемента вторым аргументом.

Метод `filter()` возвращает новую коллекцию с объектами, для которых callback
вернул `true`. Исходная коллекция не меняется. Если в коллекции зафиксировано
добавление или удаление объектов, ORM выбросит
`Bitrix\Main\ORM\Exception\CollectionFilterException`: отбор по изменённому
составу неоднозначен.

## Границы

- Покрывает: `find(callable)` и `filter(callable)`, работу в памяти и `CollectionFilterException` при изменённом составе.
- Не покрывает: проверку наличия и количества объектов, доступ по первичному ключу.
- Смежное — `@docs/orm/collections/collection-presence.md`, `@docs/orm/collections/collection-access.md`.

## Как выбрать

- Если нужен первый подходящий объект — `find()`.
- Если нужно подмножество объектов — `filter()`.
- Если нужных данных может не быть в выборке — перенести условие в `where`.

## Параметры

- `find(callable $callback)` — первый подходящий объект или `null`.
- `filter(callable $callback)` — новая коллекция подходящих объектов.
- callback получает `$object` и `$key` и должен вернуть `true` для включения
  объекта в результат.

## Пример

```php
use SomePartner\MyBooksCatalog\BookTable;

$books = BookTable::query()
    ->where('PUBLISHER_ID', 253)
    ->fetchCollection()
;

$book = $books->find(static function($book, $key)
{
    return $book->getIsbn() === '9780321127426';
});
```

```php
use SomePartner\MyBooksCatalog\BookTable;

$books = BookTable::query()
    ->where('PUBLISHER_ID', 253)
    ->fetchCollection()
;

$archivedBooks = $books->filter(static function ($book, $key)
{
    return $book->getIsArchived();
});
```

## Антипаттерны

### ❌ Вызывать `filter()` после добавления или удаления объектов
```php
// ПЛОХО
$books->removeByPrimary(2);
$active = $books->filter(static function ($book) {
    return !$book->getIsArchived();
});
```
**Почему плохо:** в коллекции зафиксировано удаление, поэтому ORM выбрасывает
`CollectionFilterException` — состав коллекции уже изменён.
**Как надо:** сначала сохранить изменения через `save()`, затем строить новый
запрос или отбирать объекты до изменения состава.

### ❌ Искать `find()` данные, которых нет в выборке
**Почему плохо:** `find()` перебирает только загруженные объекты и не заменяет
условие `where`; нужная запись может просто не попасть в коллекцию.
**Как надо:** переносить условие в запрос (`where`, `filter`) и выбирать только
нужные записи.

## Чек-лист

- [ ] `find()` и `filter()` применяются только к загруженной коллекции?
- [ ] `filter()` не вызывается после `remove()` или добавления без `save()`?
- [ ] Условие отбора, отсутствующее в выборке, перенесено в `where`?
- [ ] Callback возвращает `true` для включаемых объектов?

## Связанные разделы

- @docs/orm/collections/collection-presence.md — проверка наличия объектов.
- @docs/orm/collections/collection-access.md — доступ по первичному ключу.
- @docs/orm/querying-data/filter-array-format.md — фильтры запроса.
