---
title: "Подготовка сервисов пользователей"
description: "Выбор сервиса пользователей модуля humanresources, получение через контейнер и различия между общим сервисом и сервисами подразделений и команд."
ai_summary: "Node\\UserService работает с подразделениями и командами, Department\\UserService и Team\\UserService фиксируют тип узла. AccessService ищет пользователей с правом увольнения. Сервисы получают через Container."
tags: [bitrix, humanresources, users, services, hierarchy]
---

# Подготовка сервисов пользователей

## Описание

Сервисы пользователей определяют место пользователя в структуре по его идентификатору: проверяют роль, находят руководителей и подчиненных, возвращают управляемые подразделения и команды.

Выберите сервис по задаче:

- `Bitrix\HumanResources\Public\Service\Node\UserService` — для подразделений и команд в одном сценарии;
- `Bitrix\HumanResources\Public\Service\Department\UserService` — только для подразделений;
- `Bitrix\HumanResources\Public\Service\Team\UserService` — только для команд;
- `Bitrix\HumanResources\Public\Service\AccessService` — для поиска пользователей, которым роль дает право увольнения.

Затем подключите модуль `humanresources` и получите сервисы через `Bitrix\HumanResources\Public\Service\Container`.

Сервисы подразделений и команд повторяют часть операций общего сервиса, но сами выбирают тип узла. Например, `Department\UserService::getUserHeads()` соответствует вызову `Node\UserService::getUserHeads()` с типом `DEPARTMENT`. Поэтому методы сервисов подразделений и команд часто не принимают `nodeTypes`.

Если сценарий начинается с известного узла, используйте сервис участников. Если сначала нужно найти подразделение или команду, используйте сервис узлов.

## Границы

- Покрывает: выбор сервиса пользователей — `Node\UserService`, `Department\UserService`, `Team\UserService`, `AccessService` и получение через `Container`.
- Не покрывает: конкретные проверки ролей и операции с узлами структуры.
- Проверка ролей — `@docs/modules/humanresources/users/roles-and-nodes.md`; отношение руководитель — сотрудник — `@docs/modules/humanresources/users/manager-employee.md`.

## Как выбрать

- Нужны подразделения и команды в одном сценарии — `Node\UserService`.
- Нужны только подразделения — `Department\UserService`; только команды — `Team\UserService`.
- Нужен поиск пользователей с правом увольнения — `AccessService`.
- Сценарий начинается от узла — сервис участников; от пользователя — сервис пользователей.

## Параметры

- `Container::getUserService()` — общий `Node\UserService`.
- `Container::getUserDepartmentService()` — `Department\UserService`.
- `Container::getUserTeamService()` — `Team\UserService`.
- `Container::getAccessService()` — `AccessService`.
- `nodeTypes` — типы узлов для методов общего сервиса.

## Пример

```php
use Bitrix\HumanResources\Public\Service\Container;
use Bitrix\Main\Loader;

// Подключение модуля перед получением сервисов
if (!Loader::includeModule('humanresources'))
{
    throw new \RuntimeException('Модуль humanresources не установлен');
}

$userService = Container::getUserService();
$departmentUserService = Container::getUserDepartmentService();
$teamUserService = Container::getUserTeamService();
$accessService = Container::getAccessService();
```

## Антипаттерны

### ❌ Смешивание иерархий в одном вызове сервиса подразделений
```php
// ПЛОХО: сервис команд не проверяет подразделения
$isHead = $teamUserService->isHeadOfTeam($userId);
// вывод «пользователь не руководитель» для руководителя отдела
```
**Почему плохо:** каждый сервис ограничен своим типом узла, поэтому проверка не охватывает вторую иерархию.
**Как надо:** выполнять отдельные проверки для подразделений и команд либо использовать общий сервис с `nodeTypes`.

### ❌ Замена проверки права проверкой роли
**Почему плохо:** роль описывает положение в структуре, но не разрешение на конкретное действие.
**Как надо:** перед защищенной операцией отдельно проверять право доступа.

## Чек-лист

- [ ] Подключен ли модуль `humanresources` через `Loader::includeModule()` до получения сервисов?
- [ ] Выбран ли сервис по типу узла, с которым работает сценарий?
- [ ] Используется ли общий сервис с `nodeTypes`, если нужны обе иерархии?
- [ ] Не заменяется ли проверка права проверкой роли?

## Связанные разделы

- @docs/modules/humanresources/users/roles-and-nodes.md — проверка ролей и управляемые узлы.
- @docs/modules/humanresources/users/manager-employee.md — отношение руководитель — сотрудник.
