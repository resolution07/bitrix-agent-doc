---
title: "Работа со связью N:M: добавление и выборка"
description: "Работа со связью N:M: добавление через addToBooks(), выборка связанных объектов через select и getAuthors(), сохранение через save()."
ai_summary: "Связь N:M изменяют теми же методами, что 1:N: addToBooks() добавляет книгу автору, save() фиксирует. Чтение — select ['*','AUTHORS'] и обход getAuthors()."
tags: [bitrix, d7, orm, relations, manytomany, addto]
---

# Работа со связью N:M: добавление и выборка

## Описание

Работа с данными аналогична отношениям 1:N. Добавление связи выполняют методом
`addTo*`, а сохранение — методом `save`. Связь со стороны авторов и со стороны
книг работает одинаково: `addToBooks()` у автора и `addToAuthors()` у книги
создают одну и ту же запись в промежуточной таблице.

Для выборки данных отношение указывают в `select`. Конструкция
`'select' => ['*', 'AUTHORS']` выбирает все поля книги и связанных авторов, а
`getAuthors()` возвращает коллекцию авторов. Без выбора отношения коллекция
связанных объектов будет пустой.

Изменения связей необходимо выполнять через методы `addTo`, `removeFrom` и
`removeAll`, а не напрямую через объект коллекции, чтобы изменения были корректно
зафиксированы.

## Границы

- Покрывает: `addToBooks()`, `addToAuthors()`, `save()` и выборку связи N:M через `select` с `AUTHORS` и `getAuthors()`.
- Не покрывает: устройство промежуточной сущности и связь N:M с дополнительными полями.
- Смежное — `@docs/orm/entity-relations/many-to-many-mediator.md` — устройство посредника; `@docs/orm/objects/object-relations.md` — универсальные `addTo`, `removeFrom`, `removeAll`.

## Параметры

- `addToBooks($book)` — добавляет книгу в коллекцию книг автора.
- `addToAuthors($author)` — добавляет автора в коллекцию авторов книги.
- `'select' => ['*', 'AUTHORS']` — выбирает поля книги и связь.
- `getAuthors()` — возвращает коллекцию авторов.
- `save()` — сохраняет изменения в базе данных.

## Пример

Добавление связи:

```php
$author = \SomePartner\MyBooksCatalog\AuthorTable::getByPrimary(17)
    ->fetchObject() // Получаем объект автора с ID 17
;

$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(1)
    ->fetchObject() // Получаем объект книги с ID 1
;

$author->addToBooks($book); // Добавляем книгу к автору
$author->save(); // Сохраняем изменения
```

Выборка данных:

```php
$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(2, [
    'select' => ['*', 'AUTHORS'] // Выбираем все поля книги и связанных авторов
])->fetchObject();

foreach ($book->getAuthors() as $author)
{
    echo $author->getLastName(); // Выводим фамилию каждого автора
}
// Цикл выведет "Last name 17" и "Last name 18"
```

Связь со стороны авторов:

```php
$author = \SomePartner\MyBooksCatalog\AuthorTable::getByPrimary(17)
    ->fetchObject() // Получаем объект автора с ID 17
;

$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(1)
    ->fetchObject() // Получаем объект книги с ID 1
;

$author->addToBooks($book); // Добавляем книгу к автору
$author->save(); // Сохраняем изменения
```

Связь со стороны книг:

```php
$author = \SomePartner\MyBooksCatalog\AuthorTable::getByPrimary(17)
    ->fetchObject() // Получаем объект автора с ID 17
;

$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(1)
    ->fetchObject() // Получаем объект книги с ID 1
;

$book->addToAuthors($author); // Добавляем автора к книге
$book->save(); // Сохраняем изменения
```

## Антипаттерны

### ❌ Вызывать `addToBooks()` и не сохранять
**Почему плохо:** метод связывает объекты только в памяти; запись в
промежуточной таблице не появится.
**Как надо:** после добавления вызывать `save()` у измененного объекта.

### ❌ Менять связь напрямую через коллекцию
```php
// ПЛОХО
$author->getBooks()->add($book);
$author->save();
```
**Почему плохо:** изменения связей нужно выполнять через `addTo*`,
`removeFrom*` и `removeAll*`; прямое изменение коллекции не фиксируется
корректно.
**Как надо:** использовать `$author->addToBooks($book)` и затем `save()`.

### ❌ Не выбирать отношение в запросе
```php
// ПЛОХО
$book = BookTable::getByPrimary(2)->fetchObject();
foreach ($book->getAuthors() as $author) { /* пусто */ }
```
**Почему плохо:** без `'AUTHORS'` в `select` отношение не загружено, коллекция
авторов пуста.
**Как надо:** добавлять связь в `select` или дозагружать её через `fill()`.

## Чек-лист

- [ ] Связь добавлена через `addToBooks()` или `addToAuthors()`, а не через объект коллекции?
- [ ] После изменения связи вызывается `save()` у измененного объекта?
- [ ] В `select` указано отношение `AUTHORS`, если код читает `getAuthors()`?
- [ ] Изменение связи выполняется методами `addTo`, `removeFrom` и `removeAll`?

## Связанные разделы

- @docs/orm/entity-relations/many-to-many.md — описание связи.
- @docs/orm/entity-relations/many-to-many-mediator.md — промежуточная сущность.
- @docs/orm/objects/object-relations.md — `addTo`, `removeFrom`, `removeAll`.
