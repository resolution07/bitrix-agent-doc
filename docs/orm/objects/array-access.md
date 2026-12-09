---
title: "Интерфейс ArrayAccess и его ограничения"
description: "ArrayAccess в объектах ORM: доступ к полям через $author['NAME'], ограничения для runtime-полей и правильный способ чтения вычисляемых значений."
ai_summary: "ArrayAccess позволяет читать и писать поля объекта синтаксисом массива: $author['NAME'] равно getName(). С runtime-полями интерфейс не работает: чтение даёт ArgumentException, запись — SystemException, значение читают через get()."
tags: [bitrix, d7, orm, object, arrayaccess, runtime]
---

# Интерфейс ArrayAccess и его ограничения

## Описание

Интерфейс `ArrayAccess` позволяет работать с объектами так, как если бы они были
массивами. Это упрощает переход от использования массивов к объектам, сохраняя
привычный синтаксис. Обращение `$author['NAME']` эквивалентно вызову
`$author->getName()`, а запись `$author['NAME'] = 'New name'` — вызову
`$author->setName('New name')`.

Интерфейс `ArrayAccess` не работает с `runtime` полями. Чтение
`$author['FULL_NAME']` выбрасывает исключение `Bitrix\Main\ArgumentException`:
поля нет в карте сущности. Запись выбрасывает
`Bitrix\Main\SystemException`: `runtime` поле доступно только для чтения.
Значение `runtime` поля получайте методом `get()`.

## Границы

- Покрывает: `ArrayAccess` — чтение и запись `$author['NAME']`, ограничения для `runtime`-полей и исключения `ArgumentException` и `SystemException`.
- Не покрывает: именованные методы доступа к полям и чтение `runtime`-полей запросом.
- Смежное — `@docs/orm/objects/named-methods.md` — именованные методы; `@docs/orm/objects/object-runtime-fields.md` — `runtime`-поля.

## Как выбрать

- Постепенный переход с массивов — синтаксис `$author['NAME']` допустим.
- Новый код — именованные методы `getName()` и `setName()`.

## Параметры

- `$author['NAME']` — чтение поля, аналог `getName()`.
- `$author['NAME'] = 'New name'` — запись поля, аналог `setName()`.
- `$author['FULL_NAME']` — не поддерживается для `runtime`-поля.
- `get('FULL_NAME')` — корректное чтение `runtime`-значения.

## Пример

```php
$author = \SomePartner\MyBooksCatalog\AuthorTable::getByPrimary(17)->fetchObject();

echo $author['NAME'];
// Аналогично вызову метода $author->getName()

$author['NAME'] = 'New name';
// Аналогично вызову метода $author->setName('New name')
```

Код получает значение `runtime` поля методом `get()`:

```php
$author = \SomePartner\MyBooksCatalog\AuthorTable::query()
    ->registerRuntimeField(
        new \Bitrix\Main\ORM\Fields\ExpressionField('FULL_NAME', "CONCAT(%s, ' ', %s)", ['NAME', 'LAST_NAME'])
    )
    ->addSelect('ID')
    ->addSelect('FULL_NAME')
    ->where('ID', 17)
    ->fetchObject()
;

echo $author->get('FULL_NAME'); // 'Name 17 Last name 17'

$author['FULL_NAME']; // Выбросит ArgumentException
```

## Антипаттерны

### ❌ Читать `runtime`-поле через `ArrayAccess`
```php
// ПЛОХО
echo $author['FULL_NAME'];
```
**Почему плохо:** интерфейс ищет поле в карте сущности, а `runtime`-поле там не
описано, поэтому выбрасывается `ArgumentException`.
**Как надо:** читать значение методом `get('FULL_NAME')`.

### ❌ Записывать значение в `runtime`-поле
```php
// ПЛОХО
$author['FULL_NAME'] = 'Другое имя';
```
**Почему плохо:** `runtime`-поле вычисляется запросом и доступно только для
чтения; запись выбрасывает `SystemException`.
**Как надо:** менять поля-источники (`NAME`, `LAST_NAME`) и получать выражение
заново.

### ❌ Использовать синтаксис массива как основной способ доступа
```php
// ПЛОХО
$title = $book['TITLE'];
```
**Почему плохо:** теряются подсказки IDE и статический анализ, а опечатка в имени
поля выясняется только во время выполнения.
**Как надо:** применять именованные методы `getTitle()` и `setTitle()`; `ArrayAccess`
оставлять для постепенного перехода с массивов.

## Чек-лист

- [ ] `runtime`-поля читаются методом `get()`, а не через `ArrayAccess`?
- [ ] Запись в `runtime`-поле отсутствует в коде?
- [ ] Новый код использует именованные методы, а не синтаксис массива?
- [ ] Синтаксис массива применяется только к полям из карты сущности?
- [ ] Код не ловит `ArgumentException` как штатный сценарий?

## Связанные разделы

- @docs/orm/objects/read-object-values.md — чтение значений.
- @docs/orm/objects/object-runtime-fields.md — `runtime`-поля.
- @docs/orm/objects/named-methods.md — именованные методы.
