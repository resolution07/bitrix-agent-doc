---
title: "Чтение runtime-полей объекта"
description: "runtime-поля объекта ORM: чтение вычисляемого значения через get(), проверка has() и запрет на изменение через set()."
ai_summary: "Значение runtime-поля читают универсальным методом get('FULL_NAME'); has() проверяет, есть ли поле среди полученных runtime-значений. Изменить runtime-поле нельзя: оно доступно только для чтения."
tags: [bitrix, d7, orm, object, runtime, expressionfield]
---

# Чтение runtime-полей объекта

## Описание

Вычисляемые поля, зарегистрированные через `registerRuntimeField`, не входят в
карту сущности и не хранятся в таблице. Значение такого поля рассчитывается в
SQL-запросе, например через `ExpressionField`, и приходит в результат вместе с
обычными полями.

Значение `runtime`-поля можно прочитать универсальным методом `get`. Именованного
геттера для него нет, потому что поле не описано в `getMap()`.

Метод `has($fieldName)` позволяет проверить, есть ли поле среди полученных
`runtime`-значений. Изменить его через `set` нельзя: `runtime`-поле доступно
только для чтения. Если нужно другое значение, меняйте исходные поля, по которым
строится выражение, или регистрируйте новое выражение в запросе.

## Границы

- Покрывает: чтение `runtime`-поля через `get('FULL_NAME')`, проверку `has()` и запрет изменения через `set()`.
- Не покрывает: ограничения `ArrayAccess` и регистрацию выражений в запросе.
- Смежное — `@docs/orm/objects/array-access.md` — ограничения `ArrayAccess`; `@docs/orm/querying-data/runtime-expressions.md` — вычисляемые поля запроса.

## Как выбрать

- Нужно значение в объекте — `registerRuntimeField()` в запросе и чтение через `get()`.
- Нужно другое значение — менять поля-источники или регистрировать новое выражение.

## Параметры

- `registerRuntimeField($field)` — добавляет вычисляемое поле в запрос.
- `get('FULL_NAME')` — читает значение `runtime`-поля.
- `has('FULL_NAME')` — проверяет наличие значения в объекте.
- `set('FULL_NAME', ...)` — не поддерживается для `runtime`-полей.

## Пример

```php
$author = \SomePartner\MyBooksCatalog\AuthorTable::query()
    ->registerRuntimeField(
        new \Bitrix\Main\ORM\Fields\ExpressionField(
            'FULL_NAME', "CONCAT(%s, ' ', %s)", ['NAME', 'LAST_NAME']
        )
    )
    ->addSelect('ID')
    ->addSelect('FULL_NAME')
    ->where('ID', 17)
    ->fetchObject()
;
echo $author->get('FULL_NAME'); // 'Name 17 Last name 17'
```

## Антипаттерны

### ❌ Изменять `runtime`-поле через `set()`
```php
// ПЛОХО
$author->set('FULL_NAME', 'Другое имя');
```
**Почему плохо:** вычисляемое поле доступно только для чтения; ORM выбросит
исключение, потому что значение рассчитывается в запросе.
**Как надо:** менять исходные поля `NAME` и `LAST_NAME`, а `FULL_NAME` получать
заново запросом.

### ❌ Искать `runtime`-поле в `getMap()`
```php
// ПЛОХО
$field = AuthorTable::getMap()['FULL_NAME'];
```
**Почему плохо:** `runtime`-поле регистрируется в конкретном запросе и в карту
сущности не попадает, поэтому в `getMap()` его нет.
**Как надо:** проверять наличие значения методом `has('FULL_NAME')` у объекта.

### ❌ Обращаться к `runtime`-полю через `ArrayAccess`
```php
// ПЛОХО
echo $author['FULL_NAME'];
```
**Почему плохо:** `ArrayAccess` ищет поле в карте сущности и для `runtime`-поля
выбрасывает `ArgumentException`.
**Как надо:** читать значение методом `get('FULL_NAME')`.

## Чек-лист

- [ ] `runtime`-поле читается через `get()`, а не через `ArrayAccess`?
- [ ] `runtime`-поле не устанавливается через `set()`?
- [ ] Наличие значения проверяется через `has('FULL_NAME')`?
- [ ] Поле не ищется в `getMap()`?
- [ ] Выражение зарегистрировано в том запросе, где нужно поле?

## Связанные разделы

- @docs/orm/objects/array-access.md — ограничения `ArrayAccess`.
- @docs/orm/querying-data/runtime-expressions.md — вычисляемые поля запроса.
- @docs/orm/objects/read-object-values.md — чтение значений.
