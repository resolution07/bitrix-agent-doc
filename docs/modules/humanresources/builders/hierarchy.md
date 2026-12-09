---
title: "Обход иерархии через NodeDataBuilder"
description: "Направления Direction::ROOT и Direction::CHILD, значения DepthLevel и примеры выборки потомков и цепочки родителей через билдер."
ai_summary: "Для обхода задают idFilter, direction и depthLevel. ROOT идет к родителям, CHILD — к потомкам. DepthLevel::FULL включает исходный узел, WITHOUT_PARENT исключает его. Без idFilter обход может начаться от корня."
tags: [bitrix, humanresources, builders, hierarchy, depthlevel, direction]
---

# Обход иерархии через NodeDataBuilder

## Описание

Для обхода передайте исходные узлы в `idFilter`, направление в `direction` и глубину в `depthLevel`. Направления: `Direction::ROOT` — к родителям, `Direction::CHILD` — к потомкам.

Значения глубины:

- `DepthLevel::NONE` или `0` — не обходить иерархию, а отобрать исходные узлы;
- `DepthLevel::FIRST` — непосредственные родители или потомки;
- `DepthLevel::FULL` — вся доступная ветвь вместе с исходным узлом;
- `DepthLevel::WITHOUT_PARENT` — подходящие уровни без узла, от которого начался обход;
- положительное целое число — ограничить обход указанным количеством уровней.

При поиске родителей `NodeDataBuilder` получает каждый исходный узел, чтобы вычислить допустимую глубину родительской ветки. Поэтому не передавайте несуществующие идентификаторы.

Если `idFilter` отсутствует, а `depthLevel` содержит целое число, класс может начать обход от корневого узла выбранной структуры. Для предсказуемого результата явно передавайте `structureId`, `direction` и нужный `idFilter`.

## Границы

- Покрывает: обход иерархии в `NodeDataBuilder` через `idFilter`, `direction` и `depthLevel`.
- Не покрывает: обход через `NodeService` и сортировку полученной ветви.
- Смежное — `@docs/modules/humanresources/nodes/hierarchy.md`: обход через сервис; `@docs/modules/humanresources/builders/sort-and-cache.md`: сортировка ветви.

## Как выбрать

- Нужны родители — `Direction::ROOT`.
- Нужны потомки — `Direction::CHILD`.
- Нужен ближайший уровень — `DepthLevel::FIRST` или число `1`.
- Нужна вся ветвь — `DepthLevel::FULL`.
- Нужны уровни без исходного узла — `DepthLevel::WITHOUT_PARENT`.

## Параметры

- `idFilter` — исходные узлы, например `IdFilter::fromId($parentId)`.
- `direction` — `Direction::ROOT` или `Direction::CHILD`.
- `depthLevel` — `DepthLevel` или положительное целое число.
- `structureId` — идентификатор структуры.

## Пример

```php
use Bitrix\HumanResources\Builder\Structure\Filter\Column\IdFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\NodeFilter;
use Bitrix\HumanResources\Builder\Structure\NodeDataBuilder;
use Bitrix\HumanResources\Enum\DepthLevel;
use Bitrix\HumanResources\Enum\Direction;

// Идентификатор исходного узла и структуры компании
$parentId = 42;
$structureId = 1;

$children = (new NodeDataBuilder())
    ->setFilter(new NodeFilter(
        idFilter: IdFilter::fromId($parentId),
        direction: Direction::CHILD,
        depthLevel: DepthLevel::FIRST,
        structureId: $structureId,
    ))
    ->getAll();
```

```php
use Bitrix\HumanResources\Builder\Structure\Filter\Column\IdFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\NodeFilter;
use Bitrix\HumanResources\Builder\Structure\NodeDataBuilder;
use Bitrix\HumanResources\Enum\DepthLevel;
use Bitrix\HumanResources\Enum\Direction;

// Идентификатор исходного узла и структуры компании
$nodeId = 42;
$structureId = 1;

$ancestors = (new NodeDataBuilder())
    ->setFilter(new NodeFilter(
        idFilter: IdFilter::fromId($nodeId),
        direction: Direction::ROOT,
        depthLevel: DepthLevel::FULL,
        structureId: $structureId,
    ))
    ->getAll();
```

## Антипаттерны

### ❌ `DepthLevel::FULL` для проверки одного уровня
**Почему плохо:** читается и преобразуется вся ветвь, хотя нужен только ближайший уровень.
**Как надо:** использовать `DepthLevel::FIRST` или число `1`.

### ❌ Обход без `idFilter`
**Почему плохо:** при целом `depthLevel` обход может начаться от корневого узла структуры, и результат окажется шире ожидаемого.
**Как надо:** передавать `idFilter`, `direction` и `structureId` явно.

### ❌ Несуществующий идентификатор при поиске родителей
**Почему плохо:** билдер получает каждый исходный узел для вычисления глубины; отсутствующий узел искажает результат.
**Как надо:** проверять существование узла до обхода.

## Чек-лист

- [ ] `idFilter` задан явно, обход не начинается от корня?
- [ ] `structureId` передан?
- [ ] `depthLevel` минимально достаточен для задачи?
- [ ] Исходные узлы существуют в структуре?
- [ ] `direction` соответствует нужному направлению обхода?

## Связанные разделы

- @docs/modules/humanresources/nodes/hierarchy.md — обход через `NodeService`.
- @docs/modules/humanresources/builders/sort-and-cache.md — сортировка ветви.
