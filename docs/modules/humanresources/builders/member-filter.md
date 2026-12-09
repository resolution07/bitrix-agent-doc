---
title: "Фильтр участников NodeMemberFilter"
description: "Условия пользователя, узла, активности и роли в NodeMemberFilter: связи пользователей, команды, роли, связанные узлы и исключения."
ai_summary: "NodeMemberFilter объединяет entityIdFilter, entityType, nodeFilter, findRelatedMembers, active и roleFilter. Пустой массив в EntityIdFilter::fromEntityIds() приводит к Error. Exclusion добавляет NOT IN."
tags: [bitrix, humanresources, builders, nodememberfilter, roles, exclusion]
---

# Фильтр участников NodeMemberFilter

## Описание

Объект `NodeMemberFilter` объединяет условия пользователя, узла, активности и роли. Конструктор принимает:

- `entityIdFilter` — идентификаторы пользователей;
- `entityType` — тип участника;
- `nodeFilter` — условия узлов, применяемые к связям;
- `findRelatedMembers` — поиск связей относительно узлов пользователя;
- `active` — фильтр активности связей;
- `roleFilter` — выбор связей с нужными ролями.

Передайте один объект `NodeMemberFilter` в `setFilter()`, чтобы все условия применились к одной выборке. `NodeMemberDataBuilder` возвращает объекты `NodeMember`; при нескольких ролях в одном узле появляется отдельный элемент для каждой роли.

`EntityIdFilter::fromEntityId()` принимает одного пользователя, `fromEntityIds()` — массив. Не передавайте пустой массив: при выполнении запроса такой фильтр приводит к ошибке `Error`, потому что не содержит коллекцию идентификаторов. Если входной список пуст, завершите сценарий до построения запроса.

`findRelatedMembers: true` ищет связи в родительских узлах пользователя. Условие работает только при наличии `entityIdFilter` и `nodeFilter`; билдер берет первый идентификатор пользователя. Для нескольких пользователей выполняйте отдельные запросы или используйте сервис иерархии.

`IdFilter::fromIds()` с `ConditionMode::Exclusion` добавляет условие `NOT IN` и не обходит иерархию. Режим может работать не во всех сочетаниях фильтров.

## Границы

- Покрывает: `NodeMemberFilter` — `entityIdFilter`, `entityType`, `nodeFilter`, `findRelatedMembers`, `active`, `roleFilter`.
- Не покрывает: фабрики отдельных фильтров и поиск подчиненных через сервис.
- Смежное — `@docs/modules/humanresources/builders/factories.md`: готовые фильтры; `@docs/modules/humanresources/users/subordinates.md`: подчиненные через сервис.

## Как выбрать

- Нужны связи одного пользователя — `EntityIdFilter::fromEntityId()`.
- Нужны связи нескольких пользователей — `fromEntityIds()`, но без `findRelatedMembers`.
- Нужны связи в родительских узлах — `findRelatedMembers: true` с `entityIdFilter` и `nodeFilter`.
- Нужны подчиненные — сервис `getSubordinateUserIds()`, а не `findRelatedMembers`.

## Параметры

- `entityIdFilter` — `EntityIdFilter::fromEntityId()` или `fromEntityIds()`.
- `nodeFilter` — объект `NodeFilter`.
- `roleFilter` — `RoleFilter::fromRole()` или `fromRoles()`.
- `findRelatedMembers` — `true` включает поиск в родительских узлах.
- `active` — `true`, `false` или `null`.

## Пример

```php
use Bitrix\HumanResources\Builder\Structure\Filter\Column\EntityIdFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\NodeMemberFilter;
use Bitrix\HumanResources\Builder\Structure\NodeMemberDataBuilder;

// Идентификатор пользователя
$userId = 123;

$filter = new NodeMemberFilter(
    entityIdFilter: EntityIdFilter::fromEntityId($userId),
    active: true,
);

$members = NodeMemberDataBuilder::createWithFilter($filter)->getAll();
```

```php
use Bitrix\HumanResources\Builder\Structure\Filter\Column\Node\NodeTypeFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\Column\RoleFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\NodeFilter;
use Bitrix\HumanResources\Builder\Structure\Filter\NodeMemberFilter;
use Bitrix\HumanResources\Builder\Structure\NodeMemberDataBuilder;
use Bitrix\HumanResources\Type\NodeMemberRole;

// Идентификатор структуры компании
$structureId = 1;

$heads = (new NodeMemberDataBuilder())
    ->setFilter(new NodeMemberFilter(
        nodeFilter: new NodeFilter(
            entityTypeFilter: NodeTypeFilter::createForDepartment(),
            structureId: $structureId,
        ),
        roleFilter: RoleFilter::fromRoles(
            NodeMemberRole::Head,
            NodeMemberRole::DeputyHead,
        ),
    ))
    ->setLimit(100)
    ->getAll();
```

## Антипаттерны

### ❌ Пустой массив в `EntityIdFilter::fromEntityIds()`
```php
// ПЛОХО: приводит к Error при выполнении
$filter = new NodeMemberFilter(
    entityIdFilter: EntityIdFilter::fromEntityIds([]),
);
```
**Почему плохо:** фильтр не содержит коллекцию идентификаторов, и запрос завершается ошибкой вместо пустого результата.
**Как надо:** проверять список до построения запроса и возвращать пустой результат на уровне приложения.

### ❌ Массив пользователей с `findRelatedMembers`
**Почему плохо:** в условии связанных узлов участвует только первый идентификатор, остальные игнорируются.
**Как надо:** выполнять отдельные запросы или использовать сервис управленческой иерархии.

### ❌ `Direction::CHILD` для поиска подчиненных через `findRelatedMembers`
**Почему плохо:** режим не реализует отдельное условие связанных участников для потомков.
**Как надо:** использовать сервисы `getSubordinateUserIds()`.

## Чек-лист

- [ ] `EntityIdFilter::fromEntityIds()` получает непустой массив?
- [ ] `findRelatedMembers` используется только с `entityIdFilter` и `nodeFilter`?
- [ ] При нескольких пользователях запросы разделены?
- [ ] `Exclusion` применен в проверенном сочетании фильтров?
- [ ] Все условия собраны в одном объекте `NodeMemberFilter`?

## Связанные разделы

- @docs/modules/humanresources/builders/factories.md — готовые фильтры идентификаторов и ролей.
- @docs/modules/humanresources/users/subordinates.md — подчиненные через сервис.
