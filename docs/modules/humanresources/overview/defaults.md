---
title: "Значения по умолчанию в методах humanresources"
description: "Справочник значений по умолчанию для типов узлов, активности, глубины обхода и структуры в методах сервисов и билдеров."
ai_summary: "Большинство методов NodeService по умолчанию возвращает только подразделения и только глобально активные узлы. Глубина обхода по умолчанию FIRST, кроме findAllByName. Значения по умолчанию сужают результат без ошибки."
tags: [bitrix, humanresources, defaults, nodes, reference]
---

# Значения по умолчанию в методах humanresources

## Описание

Значения по умолчанию могут сузить результат без ошибки. Задавайте параметры явно, если стандартное поведение не соответствует сценарию. В таблицах методы без имени класса относятся к `NodeService`.

### Типы узлов

| Метод | Значение по умолчанию | Когда задать явно |
|---|---|---|
| `findAll()` и `findAllByMemberEntityId()` | `[NodeEntityType::DEPARTMENT]` | Когда нужны команды или оба типа узлов |
| `findChildrenByNodeIds()` | `[NodeEntityType::DEPARTMENT, NodeEntityType::TEAM]` | Когда нужен только один тип узла |
| `findParentsByNodeId()` | `null` | Когда автоматический выбор типов по исходному узлу не подходит |
| `findAllByAccessCodes()` | `null` | Когда выборку нужно ограничить подразделениями или командами |

### Активность

| Метод | Значение по умолчанию | Когда задать явно |
|---|---|---|
| `findAll()`, `findAllByAccessCodes()` и `findChildrenByNodeIds()` | `NodeActiveFilter::ONLY_GLOBAL_ACTIVE` | Когда нужны узлы с другим состоянием активности |
| `findAllByMemberEntityId()` | `NodeActiveFilter::ONLY_GLOBAL_ACTIVE` | Когда нужны узлы с другим состоянием активности |
| `NodeMemberFilter` | `true` | Передайте `null`, чтобы отключить фильтр активности связей |

### Глубина обхода и структура

| Метод | Значение по умолчанию | Когда задать явно |
|---|---|---|
| `findParentsByNodeId()` и `findChildrenByNodeIds()` | `DepthLevel::FIRST` | Когда нужна цепочка глубже ближайшего уровня |
| `findAllByName()` | `DepthLevel::FULL` | Когда поиск нужно ограничить частью ветви |
| `NodeFilter` | `null` | Передайте идентификатор, если запрос должен работать с конкретной структурой |

## Границы

- Покрывает: значения по умолчанию для `nodeTypes`, активности, `depthLevel` и `structureId` в методах сервисов и билдеров.
- Не покрывает: параметры выборки отдельных методов и диагностику пустых результатов.
- Смежное — `@docs/modules/humanresources/nodes/configure-query.md`: параметры выборки; `@docs/modules/humanresources/performance/optimization.md`: ограничение объема.

## Параметры

- `nodeTypes` — массив значений `NodeEntityType`.
- `activeFilter` / `nodeActiveFilter` — значение `NodeActiveFilter`.
- `depthLevel` — `DepthLevel` или положительное целое число.
- `structureId` — идентификатор структуры; в части методов `null` означает структуру по умолчанию.

## Пример

```php
$nodes = $nodeService->findAllByMemberEntityId(
    memberEntityId: $userId,
    nodeTypes: [\Bitrix\HumanResources\Type\NodeEntityType::TEAM],
    nodeActiveFilter: \Bitrix\HumanResources\Enum\NodeActiveFilter::ALL,
);
```

## Антипаттерны

### ❌ Ожидание команд при вызове `findAllByMemberEntityId()`
```php
// ПЛОХО: команды не попадут в результат
$nodes = $nodeService->findAllByMemberEntityId(memberEntityId: $userId);
```
**Почему плохо:** по умолчанию метод ищет только подразделения, поэтому команды пользователя молча исключаются.
**Как надо:** передать `nodeTypes: [NodeEntityType::TEAM]` или оба типа явно.

### ❌ Отключение всех фильтров для поиска одной записи
**Почему плохо:** широкий запрос увеличивает объем результата, и одинаковый идентификатор из другого сценария выглядит как нужная запись.
**Как надо:** передавать структуру, тип и активность явно.

## Чек-лист

- [ ] `nodeTypes` содержит `TEAM`, если нужны команды?
- [ ] `depthLevel` задан явно для `findAllByName()`, где по умолчанию `FULL`?
- [ ] `activeFilter` не оставлен по умолчанию, если нужны неактивные узлы?
- [ ] `structureId` передан там, где `null` означает структуру по умолчанию?
- [ ] Явные параметры сверены со значениями по умолчанию метода?

## Связанные разделы

- @docs/modules/humanresources/nodes/configure-query.md — параметры выборки узлов.
- @docs/modules/humanresources/performance/optimization.md — ограничение объема выборки.
