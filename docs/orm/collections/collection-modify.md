---
title: "Изменение состава коллекции: add и remove"
description: "Изменение состава коллекции ORM: add() и $collection[] для новых объектов, remove() и removeByPrimary() для удаления из памяти до save()."
ai_summary: "add() добавляет объект того же ORM-класса, $collection[] = $object — короткая запись добавления. remove() и removeByPrimary() убирают объекты из коллекции в памяти; запись в базе удаляется только после save()."
tags: [bitrix, d7, orm, collection, add, remove]
---

# Изменение состава коллекции: add и remove

## Описание

Состав коллекции можно менять в памяти: добавлять новые объекты и убирать
существующие. Эти операции не выполняют запросов к базе данных сами по себе —
они лишь готовят изменения, которые затем фиксирует `save()`.

Метод `add()` добавляет объект в коллекцию. Объект должен принадлежать тому же
ORM-классу, иначе метод выбросит исключение `Bitrix\Main\ArgumentException`.
Пока коллекция не сохранена через `save()`, объект остаётся только в коллекции и
не попадает в базу данных.

Коллекция поддерживает синтаксис `$collection[] = $object` только для добавления
объекта. Доступ по индексу, проверка индекса и удаление по индексу через
`ArrayAccess` не доступны.

Метод `remove()` удаляет из коллекции переданный объект, `removeByPrimary()` —
объект по первичному ключу. Удаление меняет состав коллекции в памяти и само по
себе не удаляет запись из базы данных.

## Границы

- Покрывает: `add()` и `$collection[]`, `remove()` и `removeByPrimary()`, изменение состава коллекции в памяти до `save()`.
- Не покрывает: объединение коллекций, удаление объекта из базы данных.
- Смежное — `@docs/orm/collections/collection-save.md`, `@docs/orm/objects/delete-object.md`.

## Как выбрать

- Если добавляется новый объект — `add()` или `$collection[] = $object`.
- Если объект убирается из коллекции — `remove()` или `removeByPrimary()`.
- Если запись удаляется из базы — `delete()` у объекта, а не `remove()`.

## Параметры

- `add($object)` — добавляет объект того же ORM-класса.
- `$collection[] = $object` — короткая запись добавления.
- `remove($object)` — убирает объект из коллекции.
- `removeByPrimary($primary)` — убирает объект по первичному ключу.

## Пример

```php
use SomePartner\MyBooksCatalog\Book;
use SomePartner\MyBooksCatalog\Books;

$books = new Books();

$book = (new Book())
    ->setTitle('Title 3')
    ->setIsbn('9780321127426')
;

$books->add($book);

$saveResult = $books->save();
```

```php
use SomePartner\MyBooksCatalog\Book;
use SomePartner\MyBooksCatalog\Books;

$books = new Books();
$books[] = (new Book())->setTitle('Title 4')->setIsbn('9780134757599');

$saveResult = $books->save();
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
    $books->remove($book);
}

$books->removeByPrimary(2);

$saveResult = $books->save();
```

## Антипаттерны

### ❌ Удалять объекты по индексу через `ArrayAccess`
```php
// ПЛОХО
unset($books[0]);
```
**Почему плохо:** коллекция поддерживает `ArrayAccess` только для добавления
через `$books[] = $object`; доступ и удаление по индексу не реализованы.
**Как надо:** получать объект через `getAll()` или `getByPrimary()` и удалять его
методом `remove()`.

### ❌ Ожидать, что `remove()` сразу удалит запись из базы
**Почему плохо:** удаление меняет только состав коллекции в памяти; база
данных остаётся без изменений.
**Как надо:** фиксировать изменения через `save()`, а для удаления самой записи
использовать `delete()` у объекта или сущности.

### ❌ Добавлять в коллекцию объект другого класса
**Почему плохо:** `add()` требует объект того же ORM-класса и выбрасывает
`Bitrix\Main\ArgumentException`.
**Как надо:** создавать объект через фабрику нужной сущности, например
`BookTable::createObject()`.

## Чек-лист

- [ ] Для добавления используется `add()` или `$collection[] = $object`?
- [ ] Удаление по индексу через `ArrayAccess` не используется?
- [ ] `remove()` не воспринимается как удаление записи из базы?
- [ ] Изменения фиксируются через `save()`?
- [ ] Добавляемый объект принадлежит тому же ORM-классу?

## Связанные разделы

- @docs/orm/collections/collection-save.md — сохранение изменений.
- @docs/orm/collections/collection-merge.md — объединение коллекций.
- @docs/orm/objects/delete-object.md — удаление объекта.
