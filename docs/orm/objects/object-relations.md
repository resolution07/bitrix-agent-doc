---
title: "Управление связями объекта: addTo, removeFrom, removeAll"
description: "Управление связями объекта ORM: addTo, removeFrom, removeAll, их именованные варианты, фиксация через save() и универсальные вызовы."
ai_summary: "addTo добавляет связь, removeFrom удаляет конкретную, removeAll очищает все связи по полю. Изменения происходят в памяти и фиксируются save(); для скалярных полей эти методы не применяются."
tags: [bitrix, d7, orm, object, relations, addto, removefrom]
---

# Управление связями объекта: addTo, removeFrom, removeAll

## Описание

Для управления связями между объектами используются специальные методы. Они
позволяют добавлять, удалять и очищать связи между объектами, такими как книги и
издатели. Для работы с отношениями предназначены методы `addTo`, `removeFrom` и
`removeAll`.

Изменения связей необходимо выполнять через эти методы, а не напрямую через
объект коллекции, чтобы изменения были корректно зафиксированы.

Метод `addTo` добавляет новую связь между объектами, например добавляет книгу к
издателю. Метод `removeFrom` удаляет конкретную связь, а `removeAll` — все связи
для указанного поля. Все три метода меняют состояние только в памяти: чтобы
изменения вступили в силу, необходимо вызвать метод `save`.

Для операции `removeAll` нужно знать исходные значения — какие книги у издателя
есть в данный момент. Если значение поля `BOOKS` не было выбрано изначально, оно
будет выбрано автоматически перед удалением.

## Границы

- Покрывает: `addTo`, `removeFrom`, `removeAll`, их именованные варианты и фиксацию изменений через `save()`.
- Не покрывает: управление конкретной связью 1:N и сохранение объекта.
- Смежное — `@docs/orm/entity-relations/one-to-many-manage.md` — управление связью 1:N; `@docs/orm/objects/save-object.md` — сохранение изменений.

## Параметры

- `addToBooks($book)` — добавляет книгу к издателю.
- `removeFromBooks($book)` — удаляет конкретную связь.
- `removeAllBooks()` — удаляет все связи по полю.
- `addTo($fieldName, $object)`, `removeFrom($fieldName, $object)`,
  `removeAll($fieldName)` — универсальные варианты.

## Пример

```php
// Инициализация издателя
$publisher = \SomePartner\MyBooksCatalog\PublisherTable::getByPrimary(253)
    ->fetchObject()
;
// Инициализация книги
$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(2)
    ->fetchObject()
;
// Добавление книги в коллекцию отношения
$publisher->addToBooks($book);
// Сохранение
$publisher->save();
```

```php
// Инициализация издателя
$publisher = \SomePartner\MyBooksCatalog\PublisherTable::getByPrimary(253)
    ->fetchObject()
;
// Инициализация книги
$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(2)
    ->fetchObject()
;
// Удаление одной конкретной книги издателя
$publisher->removeFromBooks($book);
// Сохранение
$publisher->save();
```

```php
// Инициализация издателя
$publisher = \SomePartner\MyBooksCatalog\PublisherTable::getByPrimary(253)
    ->fetchObject()
;

// Удаление всех книг издателя
$publisher->removeAllBooks();
// Сохранение
$publisher->save();
```

```php
$fieldName = 'BOOKS';
$publisher->addTo($fieldName, $book);
$publisher->removeFrom($fieldName, $book);
$publisher->removeAll($fieldName);
```

## Антипаттерны

### ❌ Менять коллекцию отношения напрямую
```php
// ПЛОХО
$publisher->getBooks()->add($book);
$publisher->save();
```
**Почему плохо:** изменения связей не проходят через `addTo`/`removeFrom`,
поэтому ORM не фиксирует их корректно.
**Как надо:** вызывать `$publisher->addToBooks($book)` и затем `save()`.

### ❌ Не вызывать `save()` после изменения связи
**Почему плохо:** `addTo`, `removeFrom` и `removeAll` работают только в памяти;
база данных останется без изменений.
**Как надо:** завершать операцию вызовом `save()` и проверять результат.

### ❌ Ждать, что `removeAll` удалит связанные записи
**Почему плохо:** метод удаляет только связи по полю; сами объекты книг остаются
в таблице.
**Как надо:** для удаления записей использовать `delete()` у объектов.

## Чек-лист

- [ ] Связи меняются через `addTo*`, `removeFrom*` и `removeAll*`, а не через коллекцию?
- [ ] После изменения связи вызывается `save()`?
- [ ] `removeAll` не используется, когда нужно удалить сами записи?
- [ ] Понятно, что `removeAll` сам догружает исходное значение поля, если оно не выбрано?
- [ ] Удаление записей выполняется через `delete()`, а не `removeAll()`?

## Связанные разделы

- @docs/orm/entity-relations/one-to-many-manage.md — управление связью 1:N.
- @docs/orm/objects/save-object.md — сохранение изменений.
- @docs/orm/entity-relations/many-to-many-data.md — связь N:M.
