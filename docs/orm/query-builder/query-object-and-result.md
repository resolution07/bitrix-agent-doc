---
title: "Объект Query и результат exec"
description: "Как объект Query соотносится с getList, что возвращает exec и какие короткие псевдонимы выборки есть у построителя."
ai_summary: "Query — основа любой выборки ORM: getList создаёт такой же объект и заполняет его массивом. exec возвращает Result с методами fetch и fetchAll; псевдонимы fetch, fetchAll, fetchObject и fetchCollection выполняют запрос сразу."
tags: [bitrix, d7, orm, query, result, fetch]
---

# Объект Query и результат exec

## Описание

Объект `Query` — основа выборки данных. Метод `getList` создает такой же объект и заполняет его переданным массивом параметров. О составе этого массива рассказывает статья [Выборка данных](../querying-data.md).

Метод `exec` возвращает объект `Bitrix\Main\ORM\Query\Result` — у него вызывают `fetch` для одной строки или `fetchAll` для всех. У построителя есть короткие псевдонимы `fetch`, `fetchAll`, `fetchObject` и `fetchCollection`: каждый выполняет запрос и сразу возвращает данные, поэтому вызывать `exec` отдельно не нужно.

Таким образом, `Query` — это не отдельный API, а та же выборка ORM в объектной форме. Массив `getList` и цепочка методов `Query` приводят к одному и тому же SQL-запросу.

## Границы

- Покрывает: объект `Query`, `exec()`, `Result`, `fetch()`, `fetchAll()`, `fetchObject()` и `fetchCollection()`.
- Не покрывает: способы сборки запроса и работу с полученной коллекцией.
- Смежное — `@docs/orm/query-builder/three-ways-to-build-query.md` — способы сборки запроса; `@docs/orm/objects/read-object-values.md` — чтение данных объекта.

## Как выбрать

- Нужен полный контроль над выполнением — `exec()`, затем `fetch()`.
- Нужен результат сразу — псевдоним `fetchAll()` или `fetchObject()`.

## Параметры

- `exec()` — выполняет запрос, возвращает `Result`.
- `fetch()` — одна строка в виде массива (псевдоним `exec()->fetch()`).
- `fetchAll()` — все строки массивом.
- `fetchObject()` — одна строка в виде ORM-объекта.
- `fetchCollection()` — набор строк в виде коллекции ORM-объектов.

## Пример

```php
$query = BookTable::query()
    ->setSelect(['ISBN', 'TITLE', 'PUBLISH_DATE'])
    ->where('ID', 1)
;

// Полный вариант: сначала выполнить, затем прочитать
$result = $query->exec();
$book = $result->fetch();

// Короткий вариант: запрос выполняется сразу
$books = BookTable::query()
    ->setSelect(['ISBN', 'TITLE'])
    ->fetchAll()
;
```

## Антипаттерны

### ❌ Вызывать `exec()` и затем `fetchAll()`, когда нужен только массив
**Почему плохо:** появляется лишняя переменная и промежуточный объект `Result`; код менее выразителен, хотя запрос всё равно один.
**Как надо:** использовать псевдоним `fetchAll()` или `fetchObject()` — они выполняют запрос и сразу возвращают данные.

### ❌ Ожидать от `fetch()` всех строк
**Почему плохо:** `fetch()` возвращает только одну строку (или `false`), остальные теряются без ошибки.
**Как надо:** для полного набора использовать `fetchAll()`, для обхода — цикл `while ($row = $result->fetch())`.

## Чек-лист

- [ ] `fetch()` не используется, когда нужны все строки?
- [ ] Псевдонимы применяются там, где промежуточный `Result` не нужен?
- [ ] Для одной строки используется `fetch()` или `fetchObject()`?
- [ ] Для набора объектов используется `fetchCollection()`?
- [ ] `getList()` и `Query` не смешиваются в одном запросе без необходимости?

## Связанные разделы

- @docs/orm/query-builder/three-ways-to-build-query.md — сравнение способов сборки запроса.
- @docs/orm/query-builder/three-ways-to-build-query.md — создание `Query` методом `query()`.
- @docs/orm/objects/read-object-values.md — чтение данных полученного объекта.
- @docs/orm/collections/collections-overview.md — работа с `fetchCollection()`.
