---
title: "Перебор коллекции: foreach и walk"
description: "Как обойти коллекцию ORM через foreach и применить изменения к каждому объекту методом walk() с сохранением всей коллекции одним save()."
ai_summary: "Коллекция реализует Iterator, поэтому её перебирают через foreach. walk(callable) выполняет callback для каждого объекта и возвращает коллекцию, что позволяет изменить объекты и сразу вызвать save()."
tags: [bitrix, d7, orm, collection, foreach, walk]
---

# Перебор коллекции: foreach и walk

## Описание

Коллекция реализует `Iterator`, поэтому её можно передать в `foreach`. На каждой
итерации возвращается ORM-объект, а не строка массива: у него доступны
именованные геттеры и сеттеры.

Метод `walk()` выполняет callback для каждого объекта и возвращает текущую
коллекцию. Используйте его в цепочке, чтобы получить объекты, изменить их и сразу
сохранить. Первый аргумент callback — объект, второй — ключ элемента коллекции.

Разница между способами только в форме записи: `foreach` удобен для чтения и
ветвлений, `walk()` — для однотипной обработки всех объектов. В обоих случаях
изменения существуют лишь в памяти, пока не вызван `save()`.

## Границы

- Покрывает: перебор коллекции через `foreach`, метод `walk(callable)` и необходимость `save()` после изменений.
- Не покрывает: сохранение коллекции, поиск и отбор объектов в памяти.
- Смежное — `@docs/orm/collections/collection-save.md`, `@docs/orm/collections/collection-search.md`.

## Как выбрать

- Если нужны чтение и ветвления — `foreach`.
- Если нужна однотипная обработка всех объектов — `walk()` в цепочке с `save()`.

## Параметры

- `foreach ($collection as $key => $object)` — обход объектов коллекции.
- `walk(callable $callback)` — применяет callback к каждому объекту и возвращает
  текущую коллекцию для продолжения цепочки.
- callback получает `$object` и `$key`.

## Пример

```php
use SomePartner\MyBooksCatalog\BookTable;

$books = BookTable::query()
    ->whereIn('ID', [1, 2])
    ->fetchCollection()
;

foreach ($books as $book)
{
    echo $book->getTitle();
}
```

```php
use SomePartner\MyBooksCatalog\BookTable;

$processedKeys = [];

$result = BookTable::query()
    ->where('PUBLISHER_ID', 253)
    ->fetchCollection()
    ->walk(static function($book, $key) use (&$processedKeys)
    {
        $processedKeys[] = $key;
        $book->setIsArchived(true);
    })
    ->save()
;
```

## Антипаттерны

### ❌ Менять объекты в `foreach` без сохранения
```php
// ПЛОХО
foreach ($books as $book)
{
    $book->setIsArchived(true);
}
```
**Почему плохо:** сеттеры работают только с объектом в памяти; после завершения
запроса изменения исчезнут.
**Как надо:** после цикла вызвать `$books->save()` — коллекция сохранит новые и
изменённые объекты.

### ❌ Сохранять каждый объект внутри цикла
```php
// ПЛОХО
foreach ($books as $book)
{
    $book->setIsArchived(true);
    $book->save();
}
```
**Почему плохо:** каждый `save()` — отдельный запрос к базе; на большой выборке
это замедляет обработку.
**Как надо:** изменить все объекты и один раз вызвать `save()` у коллекции: она
сама выбирает групповое добавление или обновление.

## Чек-лист

- [ ] После изменения объектов в цикле вызывается `save()`?
- [ ] `save()` не вызывается внутри цикла по объектам?
- [ ] Коллекция перебирается через `foreach`, а не через `fetch()`?
- [ ] `walk()` используется для однотипной обработки?

## Связанные разделы

- @docs/orm/collections/collection-save.md — сохранение коллекции.
- @docs/orm/collections/collection-search.md — `find()` и `filter()`.
- @docs/orm/objects/write-object-values.md — установка значений полей.
