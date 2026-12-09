---
title: "Билдеры структуры: общие правила"
description: "NodeDataBuilder и NodeMemberDataBuilder: подключение классов, методы настройки, get и getAll, фабрика createWithFilter и prepareQuery."
ai_summary: "Билдеры собирают составные выборки узлов и связей. Методы setFilter, addFilter, setLimit, setOffset, setCacheTtl, setSelect и setSort возвращают текущий объект. get() возвращает первый элемент или null, getAll() — коллекцию."
tags: [bitrix, humanresources, builders, nodedatabuilder, queries]
---

# Билдеры структуры: общие правила

## Описание

Составные выборки получают данные, которые одновременно соответствуют нескольким условиям. Для таких запросов используют `Bitrix\HumanResources\Builder\Structure\NodeDataBuilder` для подразделений и команд и `Bitrix\HumanResources\Builder\Structure\NodeMemberDataBuilder` для связей пользователей с узлами. Оба класса только читают данные.

Запрос складывается из фильтров, ограничения результата, сортировки и параметров кеша:

| Метод | Что делает | Начальное значение |
|---|---|---|
| `setFilter($filter)` | Удаляет прежние фильтры и устанавливает один | Фильтров нет |
| `addFilter($filter)` | Добавляет условие и объединяет фильтры логикой `AND` | Фильтров нет |
| `setLimit(int $limit)` | Ограничивает количество строк | `0`, без ограничения |
| `setOffset(int $offset)` | Пропускает указанное количество строк | `0` |
| `setCacheTtl(int $seconds)` | Время жизни кеша ORM-запроса | `86400` |
| `setSelect(array $select)` | Заменяет стандартный список ORM-полей | Зависит от класса |
| `setSort(?SortInterface $sort)` | Задает сортировку или отключает ее | Сортировки нет |

Методы возвращают текущий объект, поэтому их можно объединять в цепочку. Статический `createWithFilter()` создает новый объект и сразу добавляет фильтр.

`get()` возвращает первый найденный объект или `null`; при `limit = 0` метод устанавливает лимит в один элемент. Последующий `getAll()` в том же объекте вернет не более одного элемента, поэтому для независимых запросов создавайте новый объект. `getAll()` возвращает `NodeCollection` или `NodeMemberCollection`.

`prepareQuery()` возвращает настроенный `Bitrix\Main\ORM\Query\Query` без загрузки данных — когда возможностей билдера недостаточно, но фильтры нужно сохранить.

## Границы

- Покрывает: `NodeDataBuilder`, `NodeMemberDataBuilder`, методы `setFilter()`, `setLimit()`, `setOffset()`, `setCacheTtl()`, `get()`, `getAll()`, `prepareQuery()`.
- Не покрывает: состав фильтров, сортировку, выбор полей и кеш.
- Смежное — `@docs/modules/humanresources/builders/node-filter.md`: фильтр узлов; `@docs/modules/humanresources/builders/sort-and-cache.md`: сортировка, поля и кеш.

## Как выбрать

- Нужна коллекция объектов API — `getAll()` или `get()`.
- Нужна дальнейшая настройка ORM — `prepareQuery()` и работа с `Query`.
- Нужен независимый второй запрос — новый объект билдера, а не повторный вызов.

## Параметры

- `new NodeDataBuilder()` / `new NodeMemberDataBuilder()` — создать билдер.
- `createWithFilter($filter)` — билдер с одним фильтром.
- `get()` — первый объект или `null`.
- `getAll()` — коллекция объектов.
- `prepareQuery()` — объект `Query` для дальнейшей настройки через ORM.

## Пример

```php
use Bitrix\HumanResources\Builder\Structure\Filter\Column\Node\NodeTypeFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\NodeFilter;
use Bitrix\HumanResources\Builder\Structure\NodeDataBuilder;

// Идентификатор структуры компании
$structureId = 1;

$nodes = (new NodeDataBuilder())
    ->setFilter(new NodeFilter(
        entityTypeFilter: NodeTypeFilter::createForDepartment(),
        structureId: $structureId,
    ))
    ->setLimit(20)
    ->setOffset(0)
    ->getAll();
```

```php
use Bitrix\HumanResources\Builder\Structure\Filter\Column\Node\NodeTypeFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\NodeFilter;
use Bitrix\HumanResources\Builder\Structure\NodeDataBuilder;

// Идентификатор структуры компании
$structureId = 1;

$query = (new NodeDataBuilder())
    ->setFilter(new NodeFilter(
        entityTypeFilter: NodeTypeFilter::createForDepartment(),
        structureId: $structureId,
    ))
    ->setLimit(50)
    ->prepareQuery();

$rows = $query->fetchAll();
```

## Антипаттерны

### ❌ Повторное использование билдера для `get()` и `getAll()`
```php
// ПЛОХО: после get() прежний лимит 1 сохраняется
$builder = NodeDataBuilder::createWithFilter($filter);
$first = $builder->get();
$all = $builder->getAll();
```
**Почему плохо:** `get()` подставляет лимит `1`, и следующий `getAll()` вернет не более одного элемента.
**Как надо:** создавать новый объект билдера для независимого запроса.

### ❌ Отрицательные `limit` и `offset`
**Почему плохо:** билдеры не проверяют значения на отрицательность.
**Как надо:** передавать только ноль или положительные целые числа.

### ❌ Ожидание объектов API от `prepareQuery()`
**Почему плохо:** `fetchAll()` возвращает массивы ORM, а не `Node` или `NodeMember`.
**Как надо:** вызывать `getAll()` или `get()` для результата в формате API модуля.

## Чек-лист

- [ ] Для независимого запроса создан новый билдер?
- [ ] `limit` и `offset` не отрицательные?
- [ ] `setFilter()` не смешан с ожиданием нескольких фильтров одновременно?
- [ ] Результат `prepareQuery()` обрабатывается как ORM-массивы?
- [ ] `get()` используется там, где нужен один элемент?

## Связанные разделы

- @docs/modules/humanresources/builders/node-filter.md — фильтр узлов.
- @docs/modules/humanresources/builders/member-filter.md — фильтр участников.
- @docs/modules/humanresources/builders/sort-and-cache.md — сортировка, поля и кеш.
