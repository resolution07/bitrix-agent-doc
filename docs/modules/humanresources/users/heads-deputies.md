---
title: "Руководители и заместители пользователя"
description: "Методы getUserHeads, getUserDeputies и getUsersManagers: результат NodeMemberCollection, пакетный поиск и обработка ошибок."
ai_summary: "getUserHeads и getUserDeputies возвращают NodeMemberCollection, при ошибке — пустую коллекцию. getUsersManagers принимает массив пользователей и возвращает array<int, NodeMemberCollection>, включая заместителей при includeDeputies."
tags: [bitrix, humanresources, users, managers, deputies, batch]
---

# Руководители и заместители пользователя

## Описание

Получите ближайших руководителей и заместителей, чтобы передать заявку на согласование или уведомить ответственных за сотрудника. Сервис начинает поиск от положения пользователя в выбранной иерархии.

Методы общего сервиса `getUserHeads()` и `getUserDeputies()` принимают идентификатор пользователя и тип узла: `NodeEntityType::DEPARTMENT` для подразделений или `NodeEntityType::TEAM` для команд. Оба метода возвращают `NodeMemberCollection`, а при ошибке — пустую коллекцию. Методы сервисов подразделений и команд не принимают тип узла, потому что каждый сервис уже зафиксировал свой тип.

`getUsersManagers()` выполняет пакетный поиск и связывает каждого пользователя со своей коллекцией руководителей. Параметры:

- `$userIds` — идентификаторы пользователей;
- `$nodeEntityTypes` — типы узлов для поиска;
- `$includeDeputies` — включать заместителей; по умолчанию нет.

Метод возвращает ассоциативный массив `array<int, NodeMemberCollection>`: ключ — идентификатор пользователя, значение — коллекция его руководителей. Пользователи с идентификатором меньше или равным нулю в результат не попадают; для каждого другого переданного идентификатора ключ добавляется, даже если коллекция пуста.

## Границы

- Покрывает: `getUserHeads()`, `getUserDeputies()`, `getUsersManagers()`, тип `NodeEntityType` и результат `NodeMemberCollection`.
- Не покрывает: получение подчиненных и проверку ролей пользователя.
- Подчиненные — `@docs/modules/humanresources/users/subordinates.md`; роли и узлы — `@docs/modules/humanresources/users/roles-and-nodes.md`.

## Как выбрать

- Нужны руководители одного пользователя — `getUserHeads()` или `getUserDeputies()`.
- Нужны руководители для списка пользователей — пакетный `getUsersManagers()`.
- Заместители должны попасть в результат — `includeDeputies: true`.
- Нужна одна иерархия — сервис подразделений или команд вместо общего.

## Параметры

- `userId` — идентификатор пользователя.
- `NodeEntityType` — тип узла для общего сервиса.
- `userIds` — массив пользователей для пакетного поиска.
- `nodeEntityTypes` — типы узлов пакетного поиска.
- `includeDeputies` — включить заместителей.

## Пример

```php
use Bitrix\HumanResources\Public\Service\Container;
use Bitrix\HumanResources\Type\NodeEntityType;

// Идентификатор пользователя
$userId = 25;

$userService = Container::getUserService();
$heads = $userService->getUserHeads(
    $userId,
    NodeEntityType::DEPARTMENT,
);

$deputies = $userService->getUserDeputies(
    $userId,
    NodeEntityType::DEPARTMENT,
);
```

```php
use Bitrix\HumanResources\Public\Service\Container;
use Bitrix\HumanResources\Type\NodeEntityType;

// Идентификаторы пользователей
$userIds = [10, 20, 30];

$userService = Container::getUserService();
$managersByUser = $userService->getUsersManagers(
    userIds: $userIds,
    nodeEntityTypes: [
        NodeEntityType::DEPARTMENT,
        NodeEntityType::TEAM,
    ],
    includeDeputies: true,
);

$managerIdsByUser = [];
foreach ($managersByUser as $userId => $managers)
{
    $managerIdsByUser[$userId] = $managers->getUniqueEntityIds();
}
```

## Антипаттерны

### ❌ Трактовка пустой коллекции как отсутствия руководителей
**Почему плохо:** методы перехватывают внутренние ошибки и возвращают пустую коллекцию, поэтому ошибка и отсутствие данных выглядят одинаково.
**Как надо:** журналировать контекст запроса на уровне приложения, если различие важно.

### ❌ Пакетный поиск отдельными вызовами в цикле
**Почему плохо:** для списка заявок это создает множество запросов к сервису.
**Как надо:** передавать массив `userIds` в `getUsersManagers()`.

### ❌ Ожидание ключа для пользователя с ID `0`
**Почему плохо:** идентификаторы меньше или равные нулю не попадают в результат.
**Как надо:** фильтровать входной список и обрабатывать отсутствие ключа.

## Чек-лист

- [ ] Передается ли тип узла `NodeEntityType` в методы общего сервиса?
- [ ] Используется ли `getUsersManagers()` вместо вызовов в цикле для списка пользователей?
- [ ] Включен ли `includeDeputies: true`, если заместители должны попасть в результат?
- [ ] Отфильтрованы ли идентификаторы меньше или равные нулю до пакетного вызова?
- [ ] Обрабатывается ли пустая коллекция без вывода «руководителей нет»?

## Связанные разделы

- @docs/modules/humanresources/users/subordinates.md — подчиненные.
- @docs/modules/humanresources/users/roles-and-nodes.md — управляемые узлы и цепочки команд.
