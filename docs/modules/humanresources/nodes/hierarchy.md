---
title: "Обход иерархии узлов"
description: "Методы findParentsByNodeId и findChildrenByNodeIds: направление и глубина обхода, типы узлов и различия типов результата."
ai_summary: "findParentsByNodeId возвращает коллекцию родителей или null при явных nodeTypes и отсутствующем узле. findChildrenByNodeIds возвращает коллекцию детей. Глубину задает depthLevel, по умолчанию FIRST."
tags: [bitrix, humanresources, nodes, hierarchy, parents, children]
---

# Обход иерархии узлов

## Описание

Сервис позволяет найти родителей одного узла и дочерние элементы одного или нескольких узлов. Параметр `depthLevel` определяет, остановится ли поиск на ближайшем уровне или пройдет по всей ветви.

`findParentsByNodeId()` получает родителей узла с учетом типов, глубины и прав текущего пользователя. При `nodeTypes: null` действует автоматический выбор: для команды сервис использует подразделения и команды, для подразделения — только подразделения. По умолчанию глубина `FIRST` выбирает ближайшего родителя.

Тип результата при отсутствии исходного узла зависит от `nodeTypes`. При `nodeTypes: null` метод возвращает пустую коллекцию, а при явно заданном массиве типов может вернуть `null`. Проверяйте оба варианта перед обращением к коллекции.

`findChildrenByNodeIds()` получает дочерние узлы одного или нескольких родителей с учетом структуры, типов, глубины, прав и активности. По умолчанию возвращает подразделения и команды ближайшего уровня. Пустой массив идентификаторов возвращает пустую коллекцию.

## Границы

- Покрывает: `findParentsByNodeId()`, `findChildrenByNodeIds()`, `depthLevel` и различия типов результата.
- Не покрывает: обход через `NodeDataBuilder` и общие параметры выборки.
- Смежное — `@docs/modules/humanresources/builders/hierarchy.md`: обход через билдер; `@docs/modules/humanresources/nodes/configure-query.md`: значения `depthLevel`.

## Как выбрать

- Нужны родители узла — `findParentsByNodeId()`.
- Нужны потомки одного или нескольких узлов — `findChildrenByNodeIds()`.
- Нужен только ближайший уровень — `depthLevel: FIRST`.
- Нужна вся ветвь — `depthLevel: FULL`.

## Параметры

`findParentsByNodeId()`:

- `nodeId` — идентификатор исходного узла, обязателен;
- `nodeTypes` — типы родителей; `null` включает автоматический выбор;
- `depthLevel` — глубина поиска, по умолчанию `FIRST`;
- `structureAction` — проверяемое действие.

`findChildrenByNodeIds()`:

- `nodeIds` — идентификаторы родителей, обязательны;
- `structureId` — идентификатор структуры;
- `nodeTypes` — типы детей, по умолчанию `DEPARTMENT` и `TEAM`;
- `depthLevel` — глубина, по умолчанию `FIRST`;
- `structureAction`, `activeFilter` — доступ и активность.

## Пример

```php
$nodeId = 15;

$parents = $nodeService->findParentsByNodeId(
    // Внутренний идентификатор исходного узла
    nodeId: $nodeId,
    nodeTypes: [
        \Bitrix\HumanResources\Type\NodeEntityType::DEPARTMENT,
        \Bitrix\HumanResources\Type\NodeEntityType::TEAM,
    ],
    depthLevel: \Bitrix\HumanResources\Enum\DepthLevel::FULL,
    structureAction: \Bitrix\HumanResources\Type\StructureAction::ViewAction,
);
```

```php
if ($parents === null || $parents->empty())
{
    return;
}
```

```php
$nodeId = 15;
$structureId = 2;

$children = $nodeService->findChildrenByNodeIds(
    // Идентификаторы родительских узлов
    nodeIds: [$nodeId],
    // Идентификатор структуры компании
    structureId: $structureId,
    nodeTypes: [
        \Bitrix\HumanResources\Type\NodeEntityType::DEPARTMENT,
        \Bitrix\HumanResources\Type\NodeEntityType::TEAM,
    ],
    depthLevel: \Bitrix\HumanResources\Enum\DepthLevel::FULL,
    structureAction: \Bitrix\HumanResources\Type\StructureAction::ViewAction,
    activeFilter: \Bitrix\HumanResources\Enum\NodeActiveFilter::ONLY_GLOBAL_ACTIVE,
);
```

## Антипаттерны

### ❌ Вызов `empty()` без проверки `null`
```php
// ПЛОХО
if ($parents->empty())
{
    return;
}
```
**Почему плохо:** при явно заданном `nodeTypes` и отсутствующем исходном узле метод возвращает `null`, и вызов метода коллекции завершится ошибкой.
**Как надо:** проверять `$parents === null || $parents->empty()`.

### ❌ Обход всей ветви по умолчанию
**Почему плохо:** `depthLevel: FULL` на большом дереве читает и преобразует лишние узлы.
**Как надо:** выбирать минимальную достаточную глубину, например `FIRST`.

## Чек-лист

- [ ] Результат `findParentsByNodeId()` проверяется на `null` и `empty()`?
- [ ] `nodeTypes: null` используется осознанно?
- [ ] `depthLevel` не шире, чем нужно сценарию?
- [ ] Пустой массив `nodeIds` обрабатывается до вызова?
- [ ] `structureAction` передан, если нужна проверка доступа?

## Связанные разделы

- @docs/modules/humanresources/nodes/configure-query.md — значения `depthLevel` и фильтры.
- @docs/modules/humanresources/builders/hierarchy.md — обход через билдер.
