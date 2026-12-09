---
title: "Сохранение коллекции методом save"
description: "Сохранение коллекции ORM: save() для новых и изменённых объектов, групповое добавление и обновление, параметр ignoreEvents и проверка результата."
ai_summary: "save($ignoreEvents = false) сохраняет новые и изменённые объекты коллекции и возвращает Data\\Result. Новые записи добавляются группой; изменённые с одинаковым набором значений обновляются группой. ignoreEvents отключает события."
tags: [bitrix, d7, orm, collection, save, ignoreevents]
---

# Сохранение коллекции методом save

## Описание

Метод `save($ignoreEvents = false)` сохраняет новые и изменённые объекты
коллекции и возвращает объект `Bitrix\Main\ORM\Data\Result`. Это единственный
способ перенести накопленные в памяти изменения в базу данных.

Новые объекты ORM сохраняет через групповое добавление. Если изменённые объекты
содержат одинаковый набор новых значений, ORM может сохранить их через групповое
обновление. Если изменения различаются, ORM сохраняет объекты по отдельности.
Поэтому выгоднее менять однотипные поля у всех объектов и сохранять коллекцию
целиком.

Параметр `$ignoreEvents` передаётся в операции добавления и группового
обновления. Значение по умолчанию — `false`: события ORM не отключаются. Если
передать `true`, обработчики событий не выполнятся, и все побочные эффекты,
завязанные на них, будут пропущены.

## Границы

- Покрывает: `save($ignoreEvents = false)`, групповое добавление и обновление, возврат `Data\Result`, параметр `$ignoreEvents`.
- Не покрывает: изменение состава коллекции, регистрацию обработчиков событий.
- Смежное — `@docs/orm/collections/collection-modify.md`, `@docs/orm/entity-operations/events-and-handlers.md`.

## Как выбрать

- Если сохранение обычное — `save()` со значением по умолчанию.
- Если это осознанная массовая операция — `save(true)` с отключением событий.

## Параметры

- `save($ignoreEvents = false)` — сохраняет новые и изменённые объекты.
- `$ignoreEvents` — `true` отключает события добавления и обновления.
- Возвращает `Bitrix\Main\ORM\Data\Result`; результат нужно проверять.

## Пример

```php
use SomePartner\MyBooksCatalog\Book;
use SomePartner\MyBooksCatalog\Books;

$books = new Books();

$books[] = (new Book())
    ->setTitle('Title 3')
    ->setIsbn('9780321127426')
;

$books[] = (new Book())
    ->setTitle('Title 4')
    ->setIsbn('9780134757599')
;

$result = $books->save();
```

```php
use SomePartner\MyBooksCatalog\BookTable;
use SomePartner\MyBooksCatalog\PublisherTable;

$books = BookTable::query()
    ->whereIn('ID', [1, 2])
    ->fetchCollection()
;

$publisher = PublisherTable::wakeUpObject(['ID' => 254]);

foreach ($books as $book)
{
    $book->setPublisher($publisher);
}

$result = $books->save();
```

```php
use SomePartner\MyBooksCatalog\Book;
use SomePartner\MyBooksCatalog\Books;

$books = new Books();

$books[] = (new Book())
    ->setTitle('Title 5')
    ->setIsbn('9780321127426')
;

$result = $books->save(true);
```

## Антипаттерны

### ❌ Игнорировать результат `save()`
**Почему плохо:** при ошибке валидатора или обработчика данные не сохранятся, а
без проверки `isSuccess()` проблема останется незамеченной.
**Как надо:** проверять `isSuccess()` и выводить `getErrorMessages()` при ошибке.

### ❌ Сохранять каждый объект отдельным вызовом
```php
// ПЛОХО
foreach ($books as $book)
{
    $book->save();
}
```
**Почему плохо:** теряется групповое добавление и обновление, каждый объект даёт
свой запрос.
**Как надо:** изменить объекты и вызвать `save()` один раз у коллекции.

### ❌ Отключать события без необходимости
**Почему плохо:** `save(true)` пропускает обработчики `onBeforeAdd`,
`onAfterAdd` и другие; побочные эффекты, включая проверки и уведомления, не
сработают.
**Как надо:** оставлять значение по умолчанию `false`, а `true` передавать
только в осознанных массовых операциях.

## Чек-лист

- [ ] Результат `save()` проверяется через `isSuccess()`?
- [ ] `save()` вызывается один раз у коллекции, а не в цикле по объектам?
- [ ] `$ignoreEvents = true` передаётся только в осознанных массовых операциях?
- [ ] При ошибке выводятся `getErrorMessages()`?

## Связанные разделы

- @docs/orm/collections/collection-modify.md — изменение состава коллекции.
- @docs/orm/collections/iterate-collection.md — перебор и `walk()`.
- @docs/orm/entity-operations/crud-add.md — добавление записей.
- @docs/orm/entity-operations/events-and-handlers.md — события ORM.
