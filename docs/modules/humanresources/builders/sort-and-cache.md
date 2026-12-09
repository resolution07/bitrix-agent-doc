---
title: "Сортировка, выбор полей и кеш билдеров"
description: "NodeSort и NodeMemberSort, условия First и Last, метод setSelect с обязательными полями и время жизни кеша запроса."
ai_summary: "NodeSort сортирует по depth, sort и type, NodeMemberSort — по идентификатору связи. setSelect заменяет набор ORM-полей, для NodeMember обязательны ENTITY_TYPE, ENTITY_ID и NODE_ID. Кеш по умолчанию 86400 секунд."
tags: [bitrix, humanresources, builders, sorting, cache, select]
---

# Сортировка, выбор полей и кеш билдеров

## Описание

Сортировка делает результат предсказуемым и нужна для корректной постраничной выборки. Для узлов используют `NodeSort`, для связей — `NodeMemberSort`; направление задает `SortDirection`.

`NodeSort` сортирует по глубине иерархии, значению `SORT` и типу узла; порядок аргументов конструктора задает порядок полей. `NodeMemberSort` сортирует связи по идентификатору. Для стабильной пагинации `NodeMemberSort` удобнее: в `NodeSort` значения `depth`, `sort` и `type` могут совпадать, а дополнительное поле идентификатора не поддерживается.

`NodeMemberDataBuilder::setSelectionCondition()` применяет `First` или `Last` после выполнения запроса и оставляет один элемент. Условие `Last` не меняет ORM-запрос и не уменьшает объем чтения; для первого элемента проще вызвать `get()`.

`setSelect()` полностью заменяет стандартный набор ORM-полей. Без него `NodeDataBuilder` запрашивает `ID`, `TYPE`, `PARENT_ID`, `STRUCTURE_ID`, `ACTIVE`, `GLOBAL_ACTIVE`, `NAME`, `DESCRIPTION`, `ACCESS_CODE`, `COLOR_NAME`, `SORT`, а `NodeMemberDataBuilder` — `ID`, `ENTITY_TYPE`, `ENTITY_ID`, `NODE_ID`, `ACTIVE`, `ADDED_BY`, `CREATED_AT`, `UPDATED_AT`, `ROLE`.

Оба класса используют кеш на `86400` секунд. Значение `0` отключает кеш запроса.

## Границы

- Покрывает: `NodeSort`, `NodeMemberSort`, условия `First` и `Last`, `setSelect()`, `setCacheTtl()`.
- Не покрывает: общие методы билдера и ограничение выборки фильтрами.
- Смежное — `@docs/modules/humanresources/builders/overview.md`: общие методы; `@docs/modules/humanresources/performance/optimization.md`: кеш и пагинация.

## Как выбрать

- Нужна стабильная пагинация связей — `NodeMemberSort` по идентификатору.
- Нужна сортировка узлов по дереву — `NodeSort` по `depth`, `sort` и `type`.
- Нужен первый элемент — `get()`, а не условие `Last`.

## Параметры

- `NodeSort(depth:, sort:, type:)` — поля и направления сортировки.
- `NodeMemberSort(id:)` — сортировка связей по идентификатору.
- `setSelectionCondition(new First())` / `new Last()` — один элемент коллекции.
- `setSelect(array $select)` — список ORM-полей.
- `setCacheTtl(int $seconds)` — время жизни кеша.

## Пример

```php
use Bitrix\HumanResources\Builder\Structure\Filter\Column\IdFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\NodeFilter;
use Bitrix\HumanResources\Builder\Structure\NodeDataBuilder;
use Bitrix\HumanResources\Builder\Structure\Sort\NodeSort;
use Bitrix\HumanResources\Enum\DepthLevel;
use Bitrix\HumanResources\Enum\Direction;
use Bitrix\HumanResources\Enum\SortDirection;

// Идентификатор исходного узла и структуры компании
$parentId = 42;
$structureId = 1;

$nodes = (new NodeDataBuilder())
    ->setFilter(new NodeFilter(
        idFilter: IdFilter::fromId($parentId),
        direction: Direction::CHILD,
        depthLevel: DepthLevel::FULL,
        structureId: $structureId,
    ))
    ->setSort(new NodeSort(
        depth: SortDirection::Asc,
        sort: SortDirection::Asc,
    ))
    ->getAll();
```

```php
use Bitrix\HumanResources\Builder\Structure\Filter\Column\EntityIdFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\NodeMemberFilter;
use Bitrix\HumanResources\Builder\Structure\NodeMemberDataBuilder;

// Идентификатор пользователя
$userId = 123;

$members = (new NodeMemberDataBuilder())
    ->setFilter(new NodeMemberFilter(
        entityIdFilter: EntityIdFilter::fromEntityId($userId),
    ))
    ->setSelect([
        'ID',
        'ENTITY_TYPE',
        'ENTITY_ID',
        'NODE_ID',
        'ACTIVE',
        'ROLE',
    ])
    ->getAll();
```

## Антипаттерны

### ❌ `setSelect()` без обязательных полей `NodeMember`
```php
// ПЛОХО: конструктор NodeMember не получит нужные значения
->setSelect(['ID', 'ROLE'])
```
**Почему плохо:** конструктор объекта `NodeMember` требует `ENTITY_TYPE`, `ENTITY_ID` и `NODE_ID`.
**Как надо:** всегда оставлять эти поля; для ролей добавлять `ROLE`.

### ❌ Пагинация без однозначной сортировки
**Почему плохо:** при совпадающих значениях `depth`, `sort` и `type` строки между страницами пропускаются или повторяются.
**Как надо:** сортировать по идентификатору связи через `NodeMemberSort`.

### ❌ `Last` вместо `get()` для первого элемента
**Почему плохо:** `Last` выбирает элемент уже загруженной коллекции и не уменьшает чтение.
**Как надо:** вызывать `get()`, который устанавливает лимит до запроса.

### ❌ Кеш `86400` для быстро меняющихся данных
**Почему плохо:** изменения структуры не видны почти сутки.
**Как надо:** уменьшать `setCacheTtl()` по допустимому сроку устаревания.

## Чек-лист

- [ ] При пагинации сортировка однозначна?
- [ ] В `setSelect()` для `NodeMember` оставлены `ENTITY_TYPE`, `ENTITY_ID`, `NODE_ID`?
- [ ] `setCacheTtl()` соответствует допустимому устареванию данных?
- [ ] `Last` не используется вместо `get()`?
- [ ] `NodeSort` не применяется там, где `depth`, `sort` и `type` совпадают?

## Связанные разделы

- @docs/modules/humanresources/builders/overview.md — общие методы настройки.
- @docs/modules/humanresources/performance/optimization.md — кеш и пагинация.
