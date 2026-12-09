---
title: "Записи связи с дополнительными данными: CRUD"
description: "Записи связи с дополнительными данными: создание через createObject и сеттеры, обновление QUANTITY, delete() и операции add/update/delete для массивов."
ai_summary: "Связь-посредник ведут как обычную сущность: createObject() с setBook/setStore/setQuantity, затем save(); обновление — setQuantity(), удаление — delete(). Для массивов есть add(), update() и delete() по составному ключу."
tags: [bitrix, d7, orm, relations, crud, mediator]
---

# Записи связи с дополнительными данными: CRUD

## Описание

Для работы с вспомогательными данными используйте отдельную сущность-посредник.
Она ведёт себя как обычная сущность ORM: запись можно создать объектом, изменить
сеттерами и удалить методом `delete()`. Значения первичных ключей при этом
заполняются через сеттеры связей `setBook()` и `setStore()`.

Объектный подход удобен, когда связи и дополнительные поля меняются вместе.
Массивный подход короче для пакетных операций и миграций: используются
стандартные `add()`, `update()` и `delete()` сущности. В `update()` и `delete()`
передаётся массив с обоими полями составного ключа, иначе операция затронет не ту
запись.

## Границы

- Покрывает: CRUD записей `StoreBookTable` — `createObject()`, `setBook()`, `setStore()`, `setQuantity()`, `save()`, `delete()`, `add()`, `update()`.
- Не покрывает: описание сущности-посредника и общие правила добавления и изменения записей.
- Смежное — `@docs/orm/entity-relations/many-to-many-extra-data.md` — описание сущности связи; `@docs/orm/entity-operations/crud-update-delete.md` — `update` и `delete`.

## Как выбрать

- Связи и дополнительные поля меняются вместе — объектный подход `createObject()` и `save()`.
- Нужны пакетные операции или миграции — массивы `add()`, `update()` и `delete()`.

## Параметры

- `createObject()` — новый объект записи связи.
- `setBook($book)`, `setStore($store)` — заполняют `BOOK_ID` и `STORE_ID`.
- `setQuantity($value)` — устанавливает количество.
- `save()` — сохраняет новую или изменённую запись.
- `delete()` — удаляет запись.
- `add()`, `update($primary, $fields)`, `delete($primary)` — операции для
  массивов.

## Пример

```php
// Объект книги
$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(1)
    ->fetchObject()
;
// Объект магазина
$store = \SomePartner\MyBooksCatalog\StoreTable::getByPrimary(34)
    ->fetchObject()
;
// Новый объект связи книги с магазином
$item = \SomePartner\MyBooksCatalog\StoreBookTable::createObject()
    ->setBook($book)
    ->setStore($store)
    ->setQuantity(5)
;
// Сохранение
$item->save();
```

Обновить количество книг:

```php
// Объект существующей связи
$item = \SomePartner\MyBooksCatalog\StoreBookTable::getByPrimary([
    'STORE_ID' => 33,
    'BOOK_ID' => 2,
])->fetchObject();
// Обновление количества
$item->setQuantity(12);
// Сохранение
$item->save();
```

Удалить связи:

```php
// Объект существующей связи
$item = \SomePartner\MyBooksCatalog\StoreBookTable::getByPrimary([
    'STORE_ID' => 33,
    'BOOK_ID' => 2,
])->fetchObject();
// Удаление
$item->delete();
```

Для массивов используйте стандартные подходы по работе с данными:

```php
// Добавление записи
\SomePartner\MyBooksCatalog\StoreBookTable::add([
    'STORE_ID' => 34,
    'BOOK_ID' => 1,
    'QUANTITY' => 5,
]);
// Обновление записи
\SomePartner\MyBooksCatalog\StoreBookTable::update(
    ['STORE_ID' => 34, 'BOOK_ID' => 1],
    ['QUANTITY' => 12]
);
// Удаление записи
\SomePartner\MyBooksCatalog\StoreBookTable::delete(
    ['STORE_ID' => 34, 'BOOK_ID' => 1]
);
```

## Антипаттерны

### ❌ Обновлять `QUANTITY` через `addTo*()` связи `ManyToMany`
**Почему плохо:** `addTo*()` записывает только значение по умолчанию и не даёт
изменить вспомогательное поле; количество останется прежним.
**Как надо:** работать с записью `StoreBook` напрямую: загрузить её, вызвать
`setQuantity()` и `save()`.

### ❌ Передавать в `update()` только часть составного ключа
```php
// ПЛОХО
StoreBookTable::update(['STORE_ID' => 34], ['QUANTITY' => 12]);
```
**Почему плохо:** ключ `StoreBook` состоит из `STORE_ID` и `BOOK_ID`; неполный
ключ не идентифицирует запись.
**Как надо:** передавать оба поля: `['STORE_ID' => 34, 'BOOK_ID' => 1]`.

### ❌ Забывать `save()` после сеттеров
**Почему плохо:** `setBook()`, `setStore()` и `setQuantity()` меняют объект
только в памяти; запись в промежуточной таблице не появится.
**Как надо:** завершать создание или изменение вызовом `save()` и проверять
результат.

## Чек-лист

- [ ] В `update()` и `delete()` переданы оба поля составного ключа `STORE_ID` и `BOOK_ID`?
- [ ] После сеттеров `setBook()`, `setStore()` и `setQuantity()` вызывается `save()`?
- [ ] `QUANTITY` меняется через `setQuantity()` у записи `StoreBook`, а не через `addTo*()`?
- [ ] Результат `save()` проверяется, а не игнорируется?
- [ ] Удаление выполняется у записи с полным составным ключом?

## Связанные разделы

- @docs/orm/entity-relations/many-to-many-extra-data.md — описание сущности
  связи.
- @docs/orm/entity-operations/crud-add.md — добавление записей.
- @docs/orm/entity-operations/crud-update-delete.md — обновление и удаление.
