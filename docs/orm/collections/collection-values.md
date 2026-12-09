---
title: "Значения полей коллекции: get*List и get*Collection"
description: "Методы значений коллекции ORM: get*List() для скалярного поля и get*Collection() для отношений Reference, OneToMany и ManyToMany."
ai_summary: "Для скалярного поля ORM генерирует get*List() — список значений из объектов коллекции; незагруженное поле даёт null. Для отношения — get*Collection() с уникальными связанными объектами; поле нужно выбрать в запросе."
tags: [bitrix, d7, orm, collection, gettitlelist, relations]
---

# Значения полей коллекции: get*List и get*Collection

## Описание

Когда нужны не сами объекты, а значения одного поля по всей коллекции, удобно
использовать сгенерированные методы. Для скалярного поля ORM генерирует метод
`get*List()`, где `*` — имя поля в формате `CamelCase` с заглавной буквы. Метод
возвращает список значений этого поля из объектов коллекции.

Метод собирает загруженные или заданные значения поля. Укажите поле в
`addSelect()` или `setSelect()` при запросе. Если у объекта поле не загружено и
не задано, на его месте в списке будет `null`.

Для поля отношения ORM генерирует метод `get*Collection()`. Метод возвращает
коллекцию уникальных связанных объектов. Отношение тоже должно быть выбрано через
`addSelect()` или `setSelect()`: если отношение не загружено, метод вернёт пустую
коллекцию.

Метод `get*Collection()` доступен для отношений `Reference`, `OneToMany` и
`ManyToMany`.

## Границы

- Покрывает: `get*List()` для скалярного поля и `get*Collection()` для отношений `Reference`, `OneToMany`, `ManyToMany`.
- Не покрывает: дозагрузку полей методом `fill()`, все значения массивом через `collectValues()`.
- Смежное — `@docs/orm/collections/collection-fill.md`, `@docs/orm/collections/collection-collect-values.md`.

## Как выбрать

- Если нужны значения скалярного поля по коллекции — `get*List()`.
- Если нужны связанные объекты — `get*Collection()` с выбором отношения в запросе.

## Параметры

- `get*List()` — список значений скалярного поля по объектам коллекции.
- `get*Collection()` — коллекция уникальных связанных объектов.
- Поле или отношение должно быть выбрано в запросе (`addSelect`, `setSelect`).

## Пример

```php
use SomePartner\MyBooksCatalog\BookTable;

$books = BookTable::query()
    ->whereIn('ID', [1, 2])
    ->fetchCollection()
;

$titles = $books->getTitleList();
```

```php
use SomePartner\MyBooksCatalog\AuthorTable;

$authors = AuthorTable::query()
    ->addSelect('BOOKS')
    ->fetchCollection()
;

$books = $authors->getBooksCollection();
```

## Антипаттерны

### ❌ Ждать значения поля, не включённого в выборку
```php
// ПЛОХО
$books = BookTable::query()
    ->setSelect(['ID'])
    ->fetchCollection()
;

$titles = $books->getTitleList(); // [null, null, ...]
```
**Почему плохо:** `get*List()` собирает только загруженные или заданные
значения; незагруженное поле даёт `null` без ошибки.
**Как надо:** добавлять поле в `select` запроса или дозагружать его методом
`fill('TITLE')`.

### ❌ Ждать связанные объекты без выбора отношения
```php
// ПЛОХО
$authors = AuthorTable::query()->fetchCollection();
$books = $authors->getBooksCollection(); // пустая коллекция
```
**Почему плохо:** `get*Collection()` работает по загруженному отношению, а без
`addSelect('BOOKS')` оно не выбрано.
**Как надо:** выбирать отношение в запросе или вызывать
`fill(FieldTypeMask::RELATION)` у коллекции.

## Чек-лист

- [ ] Поле выбрано в запросе через `addSelect()` или `setSelect()`?
- [ ] Отношение выбрано до вызова `get*Collection()`?
- [ ] `null` в `get*List()` трактуется как незагруженное поле?
- [ ] Для незагруженного отношения не ожидается непустая коллекция?

## Связанные разделы

- @docs/orm/collections/collection-fill.md — дозагрузка полей и отношений.
- @docs/orm/collections/collection-collect-values.md — все значения массивом.
- @docs/orm/querying-data/select-and-filter.md — параметры `select`.
