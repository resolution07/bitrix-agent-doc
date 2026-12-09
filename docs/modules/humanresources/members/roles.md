---
title: "Участники узла и стандартные роли"
description: "Метод findAllByRoleIdAndNodeId и перечисление NodeMemberRole: роли подразделений и команд, поиск связей по внешним идентификаторам."
ai_summary: "findAllByRoleIdAndNodeId возвращает участников узла с заданной ролью. Стандартные роли задает NodeMemberRole: Head, DeputyHead, Employee и командные аналоги. Поиск по ролям выполняют методы Node\\UserService."
tags: [bitrix, humanresources, roles, members, nodememberrole]
---

# Участники узла и стандартные роли

## Описание

`findAllByRoleIdAndNodeId()` возвращает участников одного узла с заданной ролью. Параметры метода: `roleId` — числовой идентификатор роли из массива `roles` объекта `NodeMember`, `nodeId` — идентификатор узла, `limit` и `offset` — пагинация, `ascendingSort` — порядок сортировки по идентификатору связи.

Метод возвращает `NodeMemberCollection`. Пустая коллекция означает отсутствие совпадений, а также возвращается, если `roleId` или `nodeId` равен `0`, узел не найден либо роль не связана с указанным узлом.

Для поиска узлов пользователя по стандартным ролям используйте методы сервиса `Bitrix\HumanResources\Public\Service\Node\UserService`: `findByUserIdAndRoleXmlIds()` возвращает одну связь или `null`, `findAllByUserIdAndRoleXmlIds()` — все подходящие связи в коллекции. Идентификатор пользователя передают в `userId`, внешние идентификаторы ролей — в `roleXmlIds`.

Роли подразделений:

- `NodeMemberRole::Head` — руководитель, `MEMBER_HEAD`;
- `NodeMemberRole::DeputyHead` — заместитель, `MEMBER_DEPUTY_HEAD`;
- `NodeMemberRole::Employee` — сотрудник, `MEMBER_EMPLOYEE`.

Роли команд:

- `NodeMemberRole::TeamHead` — руководитель команды, `MEMBER_TEAM_HEAD`;
- `NodeMemberRole::TeamDeputyHead` — заместитель руководителя команды, `MEMBER_TEAM_DEPUTY_HEAD`;
- `NodeMemberRole::TeamEmployee` — участник команды, `MEMBER_TEAM_EMPLOYEE`.

## Границы

- Покрывает: `findAllByRoleIdAndNodeId()`, перечисление `NodeMemberRole`, поиск по `roleXmlIds` в `Node\UserService`.
- Не покрывает: состав связей участников и фильтр ролей в билдере.
- Смежное — `@docs/modules/humanresources/builders/member-filter.md`: `RoleFilter`; `@docs/modules/humanresources/users/roles-and-nodes.md`: проверка ролей пользователя.

## Как выбрать

- Нужны участники узла с известной ролью — `findAllByRoleIdAndNodeId()` с числовым `roleId`.
- Нужны узлы пользователя по стандартным ролям — `findAllByUserIdAndRoleXmlIds()` с `roleXmlIds`.
- Нужна одна связь — `findByUserIdAndRoleXmlIds()`.

## Параметры

- `roleId` — числовой идентификатор роли из `$member->roles`.
- `nodeId` — идентификатор узла.
- `limit`, `offset` — размер и смещение результата.
- `ascendingSort` — `true` по возрастанию, `false` по убыванию.
- `userId`, `roleXmlIds` — параметры поиска по стандартным ролям.

## Пример

```php
// Сервис участников получен в первом примере
$roleId = null;
$nodeId = null;

foreach ($memberService->findAllByEntityIds(entityIds: [25]) as $member)
{
    $roleId = $member->roles[0] ?? null;
    if ($roleId !== null)
    {
        $nodeId = $member->nodeId;
        break;
    }
}

if ($roleId === null || $nodeId === null)
{
    throw new \RuntimeException('У пользователя нет связи с ролью');
}

$members = $memberService->findAllByRoleIdAndNodeId(
    roleId: $roleId, // ID роли из массива roles объекта NodeMember
    nodeId: $nodeId, // узел, в котором нужно найти участников
    limit: 50, // максимум 50 участников
    offset: 0, // начать с первого участника
    ascendingSort: true, // сортировать по возрастанию
);
```

```php
use Bitrix\HumanResources\Public\Service\Container;
use Bitrix\HumanResources\Type\NodeMemberRole;

$userId = 25;
$userService = Container::getUserService();
$managedNodes = $userService->findAllByUserIdAndRoleXmlIds(
    userId: $userId,
    roleXmlIds: [
        NodeMemberRole::Head->value, // руководитель подразделения
        NodeMemberRole::TeamHead->value, // руководитель команды
    ],
);
```

## Антипаттерны

### ❌ Использование внешнего идентификатора роли как `roleId`
```php
// ПЛОХО: роль передается строкой MEMBER_HEAD вместо числа
$members = $memberService->findAllByRoleIdAndNodeId(
    roleId: 'MEMBER_HEAD',
    nodeId: 15,
);
```
**Почему плохо:** метод ожидает числовой идентификатор из массива `roles`; строка не совпадет ни с одной ролью.
**Как надо:** брать число из `$member->roles`, а для стандартных ролей использовать методы с `roleXmlIds`.

### ❌ Игнорирование пустой коллекции как корректного результата
**Почему плохо:** пустая коллекция не различает отсутствие роли и ошибку, поэтому сценарий может выбрать неверную ветку.
**Как надо:** проверять входные `roleId` и `nodeId` и обрабатывать пустой результат отдельно.

## Чек-лист

- [ ] В `roleId` передано число из `$member->roles`, а не строка `MEMBER_HEAD`?
- [ ] Входные `roleId` и `nodeId` проверены на `0`?
- [ ] Пустая коллекция обрабатывается отдельно от ошибки?
- [ ] Для стандартных ролей используются методы с `roleXmlIds`?
- [ ] `limit` и `offset` заданы при большой выборке?

## Связанные разделы

- @docs/modules/humanresources/users/roles-and-nodes.md — проверка ролей пользователя.
- @docs/modules/humanresources/builders/member-filter.md — фильтр по ролям в билдере.
