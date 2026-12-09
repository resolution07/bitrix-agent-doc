---
title: "Настройка выборки узлов"
description: "Параметры NodeService: ограничение структурой и типами узлов, фильтр доступного действия, активность, глубина обхода и пагинация."
ai_summary: "structureId ограничивает структуру, nodeTypes задает типы узлов, structureAction проверяет права, activeFilter фильтрует активность, depthLevel задает глубину, limit и offset — страницу. Значения по умолчанию сужают результат."
tags: [bitrix, humanresources, nodes, filters, pagination, depthlevel]
---

# Настройка выборки узлов

## Описание

Перед вызовом метода определите, из какой структуры получить узлы, какие типы включить и насколько глубоко пройти по дереву. Передавайте только те параметры, которые меняют результат сценария.

Параметр `structureId` позволяет получить узлы заданной структуры компании. `findAll()` требует идентификатор структуры и не принимает `null`. Методы `getRootNode()` и `findAllByXmlId()` при значении `null` обращаются к структуре по умолчанию. В остальных методах `null` не ограничивает поиск структурой.

Параметр `nodeTypes` принимает одно или оба значения `NodeEntityType`: `DEPARTMENT` или `TEAM`. Если не передать `nodeTypes`, большинство методов вернет только подразделения; `findChildrenByNodeIds()` по умолчанию возвращает оба типа.

Параметр `structureAction` фильтрует узлы по доступному текущему пользователю действию. Значение `null` отключает фильтр. Доступность действия зависит от типа узла.

## Границы

- Покрывает: параметры выборки `NodeService` — `structureId`, `nodeTypes`, `structureAction`, `activeFilter`, `depthLevel`, `limit`, `offset`.
- Не покрывает: обход иерархии и значения по умолчанию всех методов.
- Смежное — `@docs/modules/humanresources/nodes/hierarchy.md`: обход родителей и потомков; `@docs/modules/humanresources/overview/defaults.md`: значения по умолчанию.

## Как выбрать

- Нужны активные узлы с активными родителями — `ONLY_GLOBAL_ACTIVE`.
- Нужна собственная активность узла — `ONLY_ACTIVE`.
- Нужны все узлы — `ALL`.
- Нужен ближайший уровень — `FIRST`, вся ветвь — `FULL`.

## Параметры

| Действие | Операция |
|---|---|
| `ViewAction` | Просмотреть узел |
| `CreateAction` | Создать узел |
| `UpdateAction` | Изменить узел |
| `DeleteAction` | Удалить узел |
| `AddMemberAction` | Добавить участника |
| `RemoveMemberAction` | Удалить участника |
| `InviteUserAction` | Пригласить пользователя |
| `EditSettingsAction` | Изменить настройки узла |
| `EditChatAction` | Изменить чат |
| `EditChannelAction` | Изменить канал |
| `EditCollabAction` | Изменить совместное рабочее пространство |

Активность задает `NodeActiveFilter`:

- `ONLY_GLOBAL_ACTIVE` — активные узлы с активными родителями, значение по умолчанию;
- `ONLY_ACTIVE` — только собственная активность узла;
- `ALL` — активные и неактивные узлы.

Глубина `depthLevel`: `FIRST` — ближайший уровень, `FULL` — вся ветвь, `NONE` — остановка на исходном уровне, `WITHOUT_PARENT` — все уровни без исходного узла, положительное число — максимум уровней.

## Пример

```php
$structureId = 2;
$parentNodeId = 15;

$nodes = $nodeService->findChildrenByNodeIds(
    nodeIds: [$parentNodeId],
    structureId: $structureId,
    nodeTypes: [
        \Bitrix\HumanResources\Type\NodeEntityType::DEPARTMENT,
        \Bitrix\HumanResources\Type\NodeEntityType::TEAM,
    ],
);
```

```php
$nodes = $nodeService->findAllByIds(
    nodeIds: [15, 27],
    structureAction: \Bitrix\HumanResources\Type\StructureAction::ViewAction,
);
```

```php
$structureId = 2;

$nodes = $nodeService->findAll(
    structureId: $structureId,
    limit: 50,
    offset: 100,
);
```

`findAllByName()` поддерживает только `limit`, смещение результатов задать нельзя.

## Антипаттерны

### ❌ Передача `null` в обязательный `structureId`
**Почему плохо:** `findAll()` требует идентификатор структуры и не принимает `null`; запрос завершится ошибкой аргумента.
**Как надо:** передавать известный `structureId` явно.

### ❌ Фильтр по действию без учета типа узла
**Почему плохо:** доступность действия зависит от типа узла, и для неподходящей комбинации возникает `NodeAccessFilterException`.
**Как надо:** передавать согласованные `nodeTypes` и `structureAction`.

## Чек-лист

- [ ] `structureId` передан явно в методах, где он обязателен?
- [ ] `nodeTypes` содержит `TEAM`, если нужны команды?
- [ ] `structureAction` согласован с типами узлов?
- [ ] `activeFilter` выбран по нужному состоянию активности?
- [ ] `limit` и `offset` заданы для большой выборки?
- [ ] `depthLevel` минимально достаточен?

## Связанные разделы

- @docs/modules/humanresources/overview/defaults.md — полные значения по умолчанию.
- @docs/modules/humanresources/nodes/hierarchy.md — обход родителей и потомков.
- @docs/modules/humanresources/performance/optimization.md — ограничение объема выборки.
