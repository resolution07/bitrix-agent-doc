---
title: "Приведение типов в объектах ORM"
description: "Приведение типов в объектах ORM: значения соответствуют типу поля, BooleanField с Y/N через configureValues и строгая установка boolean."
ai_summary: "В объектах значения строго приводятся к типу поля: числа остаются числами, строки — строками. BooleanField ожидает true/false, а хранимые Y/N задаются configureValues(); метод — синоним configureStorageValues()."
tags: [bitrix, d7, orm, object, types, booleanfield]
---

# Приведение типов в объектах ORM

## Описание

В объектах значения строго приводятся к типу поля. Это значит, что числа всегда
остаются числами, а строки — строками. Разработчик получает предсказуемые типы
без ручного преобразования и может сравнивать значения строго.

Поля типа `BooleanField` ожидают значения `true` или `false`. Если в базе данных
такие значения представлены как `Y` или `N`, они автоматически преобразуются.
Соответствие хранимых и объектных значений задает метод `configureValues()` —
короткий синоним `configureStorageValues()`.

При установке значений также ожидается boolean. Передача строки `'Y'` не
приводится к `true` автоматически: тип значения должен соответствовать полю.

## Границы

- Покрывает: приведение значений к типу поля, `BooleanField` со значениями `true` и `false`, метод `configureValues()`.
- Не покрывает: чтение и запись значений и описание полей в `getMap()`.
- Смежное — `@docs/orm/objects/read-object-values.md` — чтение значений; `@docs/orm/orm-concepts/entity-class-and-map.md` — описание полей.

## Параметры

- `BooleanField` — поле с значениями `true`/`false` в объекте.
- `configureValues($falseValue, $trueValue)` — хранимые значения для `false` и
  `true`.
- `configureStorageValues()` — полное имя того же метода.
- Геттеры возвращают значение приведённого типа.

## Пример

```php
$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(1)
    ->fetchObject()
;
var_dump($book->getId()); // int 1
var_dump($book->getTitle()); // string 'Title 1' (length=7)
```

```php
// (new BooleanField('IS_ARCHIVED'))
//     ->configureValues('N', 'Y'),

$book = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(1)
    ->fetchObject()
;
var_dump($book->getIsArchived()); // boolean true

// При установке значений также ожидается boolean
$book->setIsArchived(false);
```

## Антипаттерны

### ❌ Сравнивать булево поле со строкой `'Y'`
```php
// ПЛОХО
if ($book->getIsArchived() === 'Y') { /* ... */ }
```
**Почему плохо:** объект уже вернул `true`, поэтому строгое сравнение со строкой
всегда ложно, и логика молча не срабатывает.
**Как надо:** сравнивать с `true`/`false`: `if ($book->getIsArchived())`.

### ❌ Передавать `'Y'` в сеттер булева поля
```php
// ПЛОХО
$book->setIsArchived('Y');
```
**Почему плохо:** `BooleanField` ожидает `true` или `false`; строка не
соответствует типу поля.
**Как надо:** передавать `true`: `$book->setIsArchived(true)`.

### ❌ Приводить типы вручную после геттера
```php
// ПЛОХО
$id = (int)$book->getId();
```
**Почему плохо:** ORM уже привёл значение к типу поля; лишние преобразования
зашумляют код и скрывают настоящую проблему, если тип не совпал.
**Как надо:** доверять типу поля и проверять карту `getMap()`, если значение
неожиданного типа.

## Чек-лист

- [ ] Булево поле сравнивается с `true` или `false`, а не со строкой?
- [ ] В сеттер булева поля передается `true` или `false`?
- [ ] Хранимые `Y` и `N` заданы через `configureValues()`?
- [ ] Значения не приводятся вручную после геттера?
- [ ] Тип значения совпадает с типом поля в `getMap()`?

## Связанные разделы

- @docs/orm/objects/read-object-values.md — чтение значений.
- @docs/orm/objects/write-object-values.md — запись значений.
- @docs/orm/orm-concepts/entity-class-and-map.md — описание полей в `getMap()`.
