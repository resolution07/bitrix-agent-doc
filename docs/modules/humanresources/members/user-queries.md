---
title: "Связи узлов в запросах пользователей"
description: "Методы injectUserNodeSubquery и injectUserNodeSort: подзапрос по узлам, сортировка по подразделениям и ролям, setDistinct."
ai_summary: "injectUserNodeSubquery дополняет Query к UserTable связями с узлами и принимает nodeTypes, active и nodeIds. injectUserNodeSort ставит пользователей из тех же подразделений и руководителей выше. setDistinct убирает дубли строк."
tags: [bitrix, humanresources, members, usertable, orm, sorting]
---

# Связи узлов в запросах пользователей

## Описание

`injectUserNodeSubquery()` позволяет получить пользователей из определенных подразделений или команд одним ORM-запросом. Метод дополняет запрос `Bitrix\Main\UserTable` связями с узлами и возвращает измененный объект `Bitrix\Main\ORM\Query\Query`.

Параметры настройки:

- `query` — запрос к `UserTable`, который нужно дополнить;
- `nodeTypes` — типы узлов; по умолчанию подразделения, `null` включает все типы;
- `active` — состояние связей: `true` активные, `false` неактивные, `null` все;
- `nodeIds` — идентификаторы узлов; `null` или пустой массив включает все узлы выбранных типов.

`injectUserNodeSort()` сначала располагает пользователей из тех же подразделений, что и выбранный пользователь, затем остальных; в каждой части руководители выше сотрудников. Сначала вызовите `injectUserNodeSubquery()`: он регистрирует поле `USER_NODE_MEMBER`, которое использует сортировка.

Связи с несколькими узлами или ролями могут создать несколько строк для одного пользователя. `setDistinct()` формирует результат с уникальными строками; вызывайте его до выполнения или подсчета запроса.

## Границы

- Покрывает: `injectUserNodeSubquery()`, `injectUserNodeSort()`, `setDistinct()` в запросах к `UserTable`.
- Не покрывает: готовые методы поиска связей и общий обзор сервиса участников.
- Смежное — `@docs/modules/humanresources/members/service.md`: обзор сервиса; `@docs/modules/humanresources/performance/optimization.md`: ограничение подзапроса и дублей.

## Как выбрать

- Нужны пользователи из узлов — `injectUserNodeSubquery()` с `nodeTypes`, `active`, `nodeIds`.
- Нужна сортировка по узлам и ролям — сначала подзапрос, затем `injectUserNodeSort()`.
- Нужен уникальный список — `setDistinct()` до выполнения.

## Параметры

- `query` — объект `Query` к `UserTable`.
- `nodeTypes` — массив типов узлов или `null`.
- `active` — фильтр активности связей.
- `nodeIds` — ограничение выборки узлами.
- `userId` — пользователь, чьи подразделения должны быть первыми в сортировке.

## Пример

```php
use Bitrix\HumanResources\Type\NodeEntityType;
use Bitrix\Main\UserTable;

$query = UserTable::query()
    ->setSelect(['ID', 'NAME', 'LAST_NAME'])
;

// Сервис участников получен в первом примере
$query = $memberService->injectUserNodeSubquery(
    query: $query,
    nodeTypes: [NodeEntityType::DEPARTMENT], // только подразделения
    active: true, // только активные связи участников
    nodeIds: [10, 20], // подразделения, из которых нужны пользователи
);

$users = $query->exec();
```

```php
use Bitrix\Main\UserTable;

$currentUserId = 25;
$query = UserTable::query()
    ->setSelect(['ID', 'NAME', 'LAST_NAME'])
;

// Сервис участников получен в первом примере
$query = $memberService->injectUserNodeSubquery($query); // добавить связи с узлами
$query = $memberService->injectUserNodeSort(
    query: $query,
    userId: $currentUserId, // пользователь, чьи подразделения должны быть первыми
);

$query->setDistinct(); // по одной строке на пользователя
$users = $query->exec();
```

## Антипаттерны

### ❌ Вызов `injectUserNodeSort()` без `injectUserNodeSubquery()`
**Почему плохо:** сортировка использует поле `USER_NODE_MEMBER`, которое регистрирует подзапрос; без него запрос завершится ошибкой.
**Как надо:** сначала дополнить запрос связями, затем добавить сортировку.

### ❌ Отсутствие `setDistinct()` при подсчете пользователей
```php
// ПЛОХО: несколько ролей дают несколько строк
$users = $query->exec()->fetchAll();
echo count($users);
```
**Почему плохо:** пользователь с несколькими связями или ролями занимает несколько строк, и количество завышено.
**Как надо:** вызывать `setDistinct()` до выполнения запроса, если нужен уникальный список.

## Чек-лист

- [ ] `injectUserNodeSort()` вызывается после `injectUserNodeSubquery()`?
- [ ] `setDistinct()` вызван до `exec()` или подсчета?
- [ ] `nodeTypes: null` используется осознанно для всех типов?
- [ ] `nodeIds: null` или пустой массив не сужает выборку неожиданно?
- [ ] Подсчет пользователей не ведется по строкам с дублями?

## Связанные разделы

- @docs/modules/humanresources/members/service.md — обзор сервиса участников.
- @docs/modules/humanresources/performance/optimization.md — ограничение подзапроса и дублей.
