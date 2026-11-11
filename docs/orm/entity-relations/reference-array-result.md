---
title: "Reference в массивах: имена полей и алиасы"
description: "Как выглядят поля связанной сущности в fetch(): длинные имена с пространством имён, дублирование данных и короткие алиасы через select."
ai_summary: "В массиве поля связанной сущности получают уникальные имена из пространства имён и класса, например SOMEPARTNER_MYBOOKSCATALOG_BOOK_PUBLISHER_TITLE. Алиас в select ('PUB_' => 'PUBLISHER') сокращает их до PUB_TITLE."
tags: [bitrix, d7, orm, relations, reference, fetch, alias]
---

# Reference в массивах: имена полей и алиасы

## Описание

Если требуется получить данные в виде массива, результат будет содержать все
поля книги и связанные данные издательства. По умолчанию поля связанной
сущности получают уникальные имена, основанные на пространстве имен и имени
класса.

Чтобы сделать имена более короткими и удобными, можно использовать алиасы.
Например, вместо `SOMEPARTNER_MYBOOKSCATALOG_BOOK_PUBLISHER_TITLE` можно
использовать `PUB_TITLE`. Алиас задают в `select` в форме
`'ПРЕФИКС_' => 'ИМЯ_СВЯЗИ'`, и все поля связи получают этот префикс.

Такой подход важен, когда в результате встречаются одноимённые поля: `TITLE`
книги и `TITLE` издательства. Алиас снимает неоднозначность и делает код
устойчивее к переименованию пространства имен.

## Параметры

- `'select' => ['*', 'PUBLISHER']` — поля связи с автоматическими именами.
- `'select' => ['*', 'PUB_' => 'PUBLISHER']` — поля связи с префиксом `PUB_`.
- Ключ массива `select` — префикс, значение — имя связи в карте сущности.

## Пример

```php
$result = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(1, [
    'select' => ['*', 'PUBLISHER'], // Выбор всех полей книги и связанных данных издательства
]);

print_r($result->fetch());
/* Выведет:
Array (
    [ID] => 1
    [ISBN] => 9780321127426
    [TITLE] => Title 1
    [PUBLISH_DATE] => Bitrix\Main\Type\Date Object (...)
    [PUBLISHER_ID] => 253
    [IS_ARCHIVED] => Y
    [EDITIONS_ISBN] => Array ()
    [READERS_COUNT] => 0
    [SOMEPARTNER_MYBOOKSCATALOG_BOOK_PUBLISHER_ID] => 253
    [SOMEPARTNER_MYBOOKSCATALOG_BOOK_PUBLISHER_TITLE] => Publisher Title 253
)
*/
```

По умолчанию поля связанной сущности получают уникальные имена, основанные на
пространстве имен и имени класса. Чтобы сделать имена более короткими и
удобными, можно использовать алиасы.

```php
$result = \SomePartner\MyBooksCatalog\BookTable::getByPrimary(1, [
    'select' => ['*', 'PUB_' => 'PUBLISHER'], // Поля издательства будут представлены в виде алиасов с префиксом PUB_
]);

print_r($result->fetch());
/* Выведет:
Array (
    [ID] => 1
    [ISBN] => 9780321127426
    [TITLE] => Title 1
    [PUBLISH_DATE] => Bitrix\Main\Type\Date Object (...)
    [PUBLISHER_ID] => 253
    [IS_ARCHIVED] => Y
    [EDITIONS_ISBN] => Array ()
    [READERS_COUNT] => 0
    [PUB_ID] => 253
    [PUB_TITLE] => Publisher Title 253
)
*/
```

## Антипаттерны

### ❌ Обращаться к связанному полю по короткому имени
```php
// ПЛОХО
$row = $result->fetch();
echo $row['TITLE']; // это TITLE книги, а не издательства
```
**Почему плохо:** `TITLE` уже занят полем текущей сущности; связанное значение
приходит под длинным именем или под алиасом, и данные легко перепутать.
**Как надо:** задавать алиас в `select` и читать `PUB_TITLE`.

### ❌ Завязываться на автоматические длинные имена
```php
// ПЛОХО
$title = $row['SOMEPARTNER_MYBOOKSCATALOG_BOOK_PUBLISHER_TITLE'];
```
**Почему плохо:** имя собрано из пространства имен и класса; при переносе
сущности в другой namespace или переименовании класса код сломается.
**Как надо:** использовать алиас `'PUB_' => 'PUBLISHER'`, который задаёт
стабильный контракт результата.

## Связанные разделы

- @docs/orm/entity-relations/reference-read-write.md — чтение связи объектом.
- @docs/orm/querying-data/select-and-filter.md — параметры `select`.
- @docs/orm/querying-data/relations-and-decompose.md — выборки с отношениями.
