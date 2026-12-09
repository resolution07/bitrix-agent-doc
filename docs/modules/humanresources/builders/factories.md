---
title: "Фабричные методы фильтров"
description: "Готовые фильтры идентификаторов, типов, названий и ролей: IdFilter, EntityIdFilter, NodeTypeFilter, NodeNameFilter и RoleFilter."
ai_summary: "Фабрики создают объекты фильтров для повторяющихся условий. IdFilter::fromIds принимает ConditionMode, EntityIdFilter — одного или нескольких пользователей. Пустой список ролей не добавляет условие."
tags: [bitrix, humanresources, builders, filters, reference]
---

# Фабричные методы фильтров

## Описание

Фабричные методы создают готовые объекты фильтров для повторяющихся условий: одного или нескольких идентификаторов, типов узлов, названия и ролей. Такой объект передают в соответствующий параметр `NodeFilter` или `NodeMemberFilter`.

| Фабрика | Результат и особенность |
|---|---|
| `IdFilter::fromId(int $id)` | Включает один идентификатор узла |
| `IdFilter::fromIds(array $ids, ConditionMode $mode)` | Включает или исключает несколько узлов; режим по умолчанию `Inclusion` |
| `EntityIdFilter::fromEntityId(int $entityId)` | Включает одного пользователя |
| `EntityIdFilter::fromEntityIds(array $entityIds)` | Включает нескольких пользователей; массив должен быть непустым |
| `NodeTypeFilter::createForDepartment()` | Включает подразделения |
| `NodeTypeFilter::createForTeam()` | Включает команды |
| `NodeTypeFilter::fromNodeType(NodeEntityType $type)` | Включает один переданный тип |
| `NodeTypeFilter::fromNodeTypes(array $types)` | Включает несколько типов; массив должен быть непустым |
| `NodeNameFilter::fromName(string $name)` | Ищет узлы по подстроке названия |
| `RoleFilter::fromRole(NodeMemberRole $role)` | Включает одну стандартную роль |
| `RoleFilter::fromRoles(NodeMemberRole ...$roles)` | Включает несколько стандартных ролей |

`IdFilter::fromIds()` приводит числовые значения к `int` и выбрасывает `ArgumentException`, если хотя бы один элемент не является числом. Пустой массив не добавляет условие по идентификаторам. Пустой список в `RoleFilter::fromRoles()` также не добавляет условие по ролям.

Чтобы отфильтровать узлы по кодам доступа, получите идентификаторы методом `NodeService::getNodeIdsByAccessCodes()`, затем передайте результат в `IdFilter::fromIds()`.

## Границы

- Покрывает: `IdFilter`, `EntityIdFilter`, `NodeTypeFilter`, `NodeNameFilter`, `RoleFilter` и их фабричные методы.
- Не покрывает: компоновку условий в `NodeFilter` и `NodeMemberFilter`.
- Смежное — `@docs/modules/humanresources/builders/node-filter.md`: применение в `NodeFilter`; `@docs/modules/humanresources/builders/member-filter.md`: фильтр связей.

## Как выбрать

- Нужно включить узлы — `ConditionMode::Inclusion`, значение по умолчанию.
- Нужно исключить узлы — `ConditionMode::Exclusion`.
- Нужен один тип узла — `createForDepartment()`, `createForTeam()` или `fromNodeType()`.
- Нужны оба типа узлов — `fromNodeTypes()` с массивом `NodeEntityType`.

## Параметры

- `ids` — массив идентификаторов узлов.
- `mode` — `ConditionMode::Inclusion` или `ConditionMode::Exclusion`.
- `entityId`, `entityIds` — идентификаторы пользователей.
- `name` — подстрока названия.
- `role`, `roles` — значения `NodeMemberRole`.

## Пример

```php
use Bitrix\HumanResources\Builder\Structure\Filter\Column\IdFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\Column\Node\NodeTypeFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\Column\RoleFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\NodeFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\NodeMemberFilter;
use Bitrix\HumanResources\Builder\Structure\NodeMemberDataBuilder;
use Bitrix\HumanResources\Enum\ConditionMode;
use Bitrix\HumanResources\Type\NodeMemberRole;

// Идентификатор структуры компании
$structureId = 1;

// Идентификаторы узлов, которые нужно исключить
$excludedNodeIds = [10, 20];

$filter = new NodeMemberFilter(
    nodeFilter: new NodeFilter(
        idFilter: IdFilter::fromIds(
            $excludedNodeIds,
            ConditionMode::Exclusion,
        ),
        entityTypeFilter: NodeTypeFilter::createForDepartment(),
        structureId: $structureId,
    ),
    roleFilter: RoleFilter::fromRole(NodeMemberRole::Head),
);

$heads = NodeMemberDataBuilder::createWithFilter($filter)->getAll();
```

## Антипаттерны

### ❌ Пустой список ролей в ожидании пустого результата
```php
// ПЛОХО: условие по ролям не добавится
$roleFilter = RoleFilter::fromRoles();
```
**Почему плохо:** пустой список не добавляет условие, и выборка вернет больше данных, чем ожидалось.
**Как надо:** завершать сценарий до запроса, если список ролей пуст.

### ❌ Передача строковых идентификаторов в `IdFilter::fromIds()`
**Почему плохо:** нечисловые значения приводят к `ArgumentException` и прерывают выборку.
**Как надо:** приводить значения к `int` и валидировать массив.

### ❌ `Exclusion` в сложной комбинации без проверки
**Почему плохо:** режим исключения может работать не во всех сочетаниях фильтров.
**Как надо:** комбинировать осторожно и проверять итоговую коллекцию.

## Чек-лист

- [ ] В `IdFilter::fromIds()` переданы только числовые идентификаторы?
- [ ] Массив в `fromEntityIds()` и `fromNodeTypes()` непустой?
- [ ] Пустой список ролей обрабатывается до запроса?
- [ ] `Exclusion` применен в проверенном сочетании фильтров?
- [ ] `NodeTypeFilter` соответствует ожидаемому типу узла?

## Связанные разделы

- @docs/modules/humanresources/builders/node-filter.md — применение фабрик в `NodeFilter`.
- @docs/modules/humanresources/builders/member-filter.md — фильтр связей.
