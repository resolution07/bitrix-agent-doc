---
title: "Поиск узлов по названию, xmlId и пользователю"
description: "Методы findAllByName, findAllByXmlId и findAllByMemberEntityId: параметры поиска, глубина обхода, режим strict и типы узлов."
ai_summary: "findAllByName ищет по подстроке или полному названию, ограничивает ветвь через parentIds и глубину. findAllByXmlId возвращает коллекцию, так как xmlId может повторяться. findAllByMemberEntityId получает узлы пользователя."
tags: [bitrix, humanresources, nodes, search, xmlid, members]
---

# Поиск узлов по названию, xmlId и пользователю

## Описание

`findAllByName()` ищет узлы по названию. Значение `name: null` выбирает узлы с учетом `parentIds`. Параметр `strict` управляет сравнением: `true` требует полного совпадения, `false` ищет вхождение строки. По умолчанию глубина обхода — `DepthLevel::FULL`, лимит — `100`. При `name: null` и заданном `parentIds` метод выбирает дочерние узлы, а при `parentIds: null` — все узлы. Методы `findChildrenByNodeIds()` и `findAll()` точнее выражают эти задачи в коде.

`findAllByXmlId()` связывает узлы с данными внешней системы по внешнему идентификатору. Метод возвращает коллекцию, потому что один `xmlId` может соответствовать нескольким узлам. При `structureId: null` используется структура по умолчанию.

`findAllByMemberEntityId()` получает узлы пользователя с учетом типа участника, структуры, типов узлов, прав и активности. По умолчанию ищет только подразделения; чтобы получить команды, передайте `nodeTypes` с `TEAM`. Результат содержит узлы, с которыми связан участник указанного типа; роли доступны через сервисы участников.

## Параметры

- `name` — строка поиска; `null` выбирает узлы по `parentIds`.
- `parentIds` — идентификаторы корневых узлов ветви поиска.
- `structureId` — идентификатор структуры.
- `nodeTypes` — типы узлов; по умолчанию `DEPARTMENT`.
- `depthLevel` — глубина обхода; по умолчанию `FULL`.
- `strict` — полное совпадение названия; по умолчанию `false`.
- `structureAction`, `activeFilter`, `limit` — доступ, активность и размер результата.
- `xmlId` — внешний идентификатор узла, обязателен.
- `memberEntityId` — идентификатор пользователя, обязателен.
- `memberEntityType` — тип участника, по умолчанию `USER`.

## Пример

```php
$structureId = 2;
$parentNodeId = 15;

$nodes = $nodeService->findAllByName(
    // Строка для поиска внутри названия
    name: 'Продажи',
    // Идентификатор структуры компании
    structureId: $structureId,
    // Корень ветви поиска
    parentIds: [$parentNodeId],
    nodeTypes: [
        \Bitrix\HumanResources\Type\NodeEntityType::DEPARTMENT,
        \Bitrix\HumanResources\Type\NodeEntityType::TEAM,
    ],
    depthLevel: \Bitrix\HumanResources\Enum\DepthLevel::FULL,
    strict: false,
    structureAction: \Bitrix\HumanResources\Type\StructureAction::ViewAction,
    activeFilter: \Bitrix\HumanResources\Enum\NodeActiveFilter::ONLY_GLOBAL_ACTIVE,
    limit: 50,
);
```

```php
$structureId = 2;

$nodes = $nodeService->findAllByXmlId(
    // Внешний идентификатор узла
    xmlId: 'sales-department',
    // Идентификатор структуры компании
    structureId: $structureId,
    structureAction: \Bitrix\HumanResources\Type\StructureAction::ViewAction,
);
```

```php
$userId = 25;
$structureId = 2;

$nodes = $nodeService->findAllByMemberEntityId(
    // Идентификатор пользователя
    memberEntityId: $userId,
    memberEntityType: \Bitrix\HumanResources\Type\MemberEntityType::USER,
    // Идентификатор структуры компании
    structureId: $structureId,
    nodeTypes: [\Bitrix\HumanResources\Type\NodeEntityType::DEPARTMENT],
    structureAction: \Bitrix\HumanResources\Type\StructureAction::ViewAction,
);
```

## Антипаттерны

### ❌ Получение одного узла по xmlId
```php
// ПЛОХО: xmlId не уникален
$node = $nodeService->findAllByXmlId(xmlId: 'sales-department')->getFirst();
```
**Почему плохо:** один внешний идентификатор может соответствовать нескольким узлам, поэтому первый элемент не гарантирует нужный узел.
**Как надо:** обрабатывать всю коллекцию или уточнять выборку структурой и типом.

### ❌ Ожидание команд от `findAllByMemberEntityId()`
**Почему плохо:** по умолчанию метод ищет только подразделения.
**Как надо:** передавать `nodeTypes: [NodeEntityType::TEAM]`.

## Связанные разделы

- @docs/modules/humanresources/nodes/configure-query.md — фильтры структуры, типа и активности.
- @docs/modules/humanresources/members/service.md — роли участников в найденных узлах.
