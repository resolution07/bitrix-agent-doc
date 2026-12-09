---
title: "Проверка роли и управляемые узлы"
description: "Методы isHeadOfDepartment, isDeputyOfTeam и другие проверки ролей, а также получение идентификаторов управляемых подразделений и команд."
ai_summary: "Сервисы подразделений и команд возвращают bool для проверок isHeadOf*, isDeputyOf*, isHeadOrDeputyOf*. Идентификаторы управляемых узлов дают методы getDepartmentIdsWhereUserIsHead и аналогичные. Проверка роли не заменяет проверку права."
tags: [bitrix, humanresources, users, roles, permissions, departments]
---

# Проверка роли и управляемые узлы

## Описание

Проверьте роль пользователя, прежде чем показывать ему действие руководителя или запускать связанную с ролью операцию. Сервисы подразделений и команд возвращают `bool` и не смешивают две иерархии:

| Проверка | Подразделения | Команды |
|---|---|---|
| Пользователь руководит хотя бы одним узлом | `isHeadOfDepartment()` | `isHeadOfTeam()` |
| Пользователь замещает руководителя хотя бы одного узла | `isDeputyOfDepartment()` | `isDeputyOfTeam()` |
| Пользователь руководит или замещает руководителя | `isHeadOrDeputyOfDepartment()` | `isHeadOrDeputyOfTeam()` |

Все методы принимают идентификатор пользователя. Чтобы разрешить действие руководителю или заместителю в любой из двух иерархий, выполните отдельную проверку для подразделений и команд.

Проверка роли не заменяет проверку права доступа. Перед защищенной операцией отдельно проверьте, разрешено ли пользователю выполнять нужное действие.

Получите управляемые узлы, чтобы ограничить выбор подразделений или команд зоной ответственности пользователя. Идентификаторов достаточно для следующего запроса к узлам; полные связи `NodeMember` нужны, если дальнейшая логика учитывает роль.

Методы идентификаторов:

- `getDepartmentIdsWhereUserIsHead()` — подразделения, где пользователь руководитель;
- `getDepartmentIdsWhereUserIsDeputy()` — подразделения, где пользователь заместитель;
- `getTeamIdsWhereUserIsHead()` — команды, где пользователь руководитель;
- `getTeamIdsWhereUserIsDeputy()` — команды, где пользователь заместитель.

Методы возвращают `array<int>` или пустой массив. Связи с узлами, где пользователь руководитель или заместитель, возвращает `getNodeMembersWhereUserIsHeadOrDeputy()`.

## Границы

- Покрывает: проверки `isHeadOf*`, `isDeputyOf*`, `isHeadOrDeputyOf*` и методы `getDepartmentIdsWhereUserIsHead()`, `getTeamIdsWhereUserIsDeputy()` и аналогичные.
- Не покрывает: проверку права доступа к действию и построение цепочек команд.
- Цепочки команд — `@docs/modules/humanresources/users/team-chains.md`; стандартные роли — `@docs/modules/humanresources/members/roles.md`.

## Как выбрать

- Нужна роль в подразделениях — методы `isHeadOfDepartment()`, `isDeputyOfDepartment()`.
- Нужна роль в командах — методы `isHeadOfTeam()`, `isDeputyOfTeam()`.
- Нужны идентификаторы управляемых узлов — `getDepartmentIdsWhereUserIsHead()` и аналоги.
- Нужны связи с ролями — `getNodeMembersWhereUserIsHeadOrDeputy()`.

## Параметры

- `userId` — идентификатор пользователя.
- `getNodeMembersWhereUserIsHeadOrDeputy($userId)` — `NodeMemberCollection`.
- `$members->getNodeIds()` — идентификаторы узлов из коллекции связей.

## Пример

```php
use Bitrix\HumanResources\Public\Service\Container;

// Идентификатор пользователя
$userId = 25;

$departmentUserService = Container::getUserDepartmentService();
$teamUserService = Container::getUserTeamService();

$isDepartmentManager = $departmentUserService
    ->isHeadOrDeputyOfDepartment($userId)
;

$isTeamManager = $teamUserService
    ->isHeadOrDeputyOfTeam($userId)
;
```

```php
use Bitrix\HumanResources\Public\Service\Container;

// Идентификатор пользователя
$userId = 25;

$departmentUserService = Container::getUserDepartmentService();
$teamUserService = Container::getUserTeamService();

$departmentIds = $departmentUserService
    ->getDepartmentIdsWhereUserIsHead($userId)
;

$managedTeamMembers = $teamUserService
    ->getNodeMembersWhereUserIsHeadOrDeputy($userId)
;
$teamIds = $managedTeamMembers->getNodeIds();
```

## Антипаттерны

### ❌ Использование проверки роли как авторизации
```php
// ПЛОХО: роль не подтверждает право на действие
if ($departmentUserService->isHeadOfDepartment($userId))
{
    deleteReport($reportId);
}
```
**Почему плохо:** роль описывает положение в структуре, а не разрешение на конкретную операцию с объектом.
**Как надо:** дополнительно проверять право доступа перед защищенным действием.

### ❌ Ожидание обеих иерархий от одной проверки
**Почему плохо:** `isHeadOfDepartment()` не учитывает командные роли.
**Как надо:** выполнять проверки для подразделений и команд отдельно.

## Чек-лист

- [ ] Выполнена ли отдельная проверка для подразделений и команд, если нужны обе иерархии?
- [ ] Проверяется ли право доступа отдельно от проверки роли?
- [ ] Выбраны ли методы `*OfDepartment` или `*OfTeam` по нужной иерархии?
- [ ] Используются ли `getNodeMembersWhereUserIsHeadOrDeputy()` там, где нужны полные связи, а не только идентификаторы?

## Связанные разделы

- @docs/modules/humanresources/users/team-chains.md — цепочки команд.
- @docs/modules/humanresources/members/roles.md — стандартные роли и поиск по ним.
