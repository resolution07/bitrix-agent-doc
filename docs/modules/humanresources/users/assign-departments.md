---
title: "Назначение пользователя в подразделения"
description: "Методы assignToDepartments и assignToSingleDepartment: добавление и замена подразделений, режим replaceExisting и обработка ошибок."
ai_summary: "assignToDepartments сохраняет текущие связи при replaceExisting: false и заменяет их при true. assignToSingleDepartment оставляет одно подразделение. Команды не изменяются. Методы ничего не возвращают."
tags: [bitrix, humanresources, users, departments, assignment]
---

# Назначение пользователя в подразделения

## Описание

Сервис пользователей подразделений `Department\UserService` назначает пользователя в одно или несколько подразделений. Такое назначение не изменяет связи с командами. Для новой связи сервис назначает роль сотрудника; при повторной активации существующей связи роль сохраняется, а в режиме замены исключенные связи удаляются вместе с ролями.

Перед вызовом подготовьте положительный идентификатор существующего пользователя, внутренние идентификаторы узлов типа `DEPARTMENT` (не идентификаторы подразделений классического API) и идентификатор структуры, если назначение относится не к структуре по умолчанию.

Методы назначения не принимают действие доступа и идентификатор текущего пользователя. Проверьте право на изменение состава подразделений на уровне вызывающего сценария до обращения к сервису.

`assignToDepartments()` сохраняет существующие связи и активирует неактивную связь, если пользователь уже был связан с целевым подразделением. Параметры: `userId`, непустой `departmentIds`, `replaceExisting` и `structureId`. Повторный вызов с теми же данными не создает еще одну связь.

`assignToSingleDepartment()` принимает идентификаторы пользователя, подразделения и структуры. Он удаляет остальные связи пользователя с подразделениями, но не изменяет команды.

## Границы

- Покрывает: `Department\UserService::assignToDepartments()` и `assignToSingleDepartment()` — параметры `userId`, `departmentIds`, `replaceExisting`, `structureId`, добавление и замена связей.
- Не покрывает: проверку назначения после вызова, получение `nodeId` и сервисы узлов.
- Проверка результата — `@docs/modules/humanresources/users/verify-assignment.md`; побочные эффекты — `@docs/modules/humanresources/performance/side-effects.md`.

## Как выбрать

- Нужно добавить подразделения и сохранить текущие — `replaceExisting: false` в `assignToDepartments()`.
- Нужно оставить ровно одно подразделение — `assignToSingleDepartment()`.
- Нужно заменить связи полным списком — `replaceExisting: true` с полным набором подразделений.

## Параметры

- `userId` — идентификатор пользователя.
- `departmentIds` — непустой массив внутренних идентификаторов подразделений.
- `replaceExisting` — `false` сохраняет текущие подразделения, `true` заменяет их.
- `structureId` — идентификатор структуры; `null` — структура по умолчанию.
- `departmentId` — одно подразделение для `assignToSingleDepartment()`.

## Пример

```php
use Bitrix\HumanResources\Public\Service\Container;

// Идентификатор пользователя, структуры и подразделений
$userId = 25;
$structureId = 2;
$departmentIds = [15, 27];

$departmentUserService = Container::getUserDepartmentService();
$departmentUserService->assignToDepartments(
    userId: $userId,
    departmentIds: $departmentIds,
    replaceExisting: false,
    structureId: $structureId,
);
```

```php
use Bitrix\HumanResources\Public\Service\Container;

// Идентификатор пользователя, структуры и подразделения
$userId = 25;
$structureId = 2;
$departmentId = 15;

$departmentUserService = Container::getUserDepartmentService();
$departmentUserService->assignToSingleDepartment(
    userId: $userId,
    departmentId: $departmentId,
    structureId: $structureId,
);
```

```php
use Bitrix\HumanResources\Public\Service\Container;

// Идентификатор пользователя, структуры и подразделений
$userId = 25;
$structureId = 2;
$departmentIds = [15, 27];

$departmentUserService = Container::getUserDepartmentService();

try
{
    $departmentUserService->assignToDepartments(
        userId: $userId,
        departmentIds: $departmentIds,
        structureId: $structureId,
    );
}
catch (\InvalidArgumentException $exception)
{
    throw new \RuntimeException(
        sprintf(
            'Не удалось назначить пользователя %d в подразделения [%s]',
            $userId,
            implode(', ', $departmentIds),
        ),
        previous: $exception,
    );
}
```

## Антипаттерны

### ❌ `replaceExisting: true` с неполным списком
```php
// ПЛОХО: удалит подразделения во всех структурах
$departmentUserService->assignToDepartments(
    userId: 25,
    departmentIds: [15],
    replaceExisting: true,
    structureId: 2,
);
```
**Почему плохо:** режим замены учитывает связи пользователя во всех структурах, а не только в `structureId`, и удаляет все подразделения, которых нет в списке.
**Как надо:** передавать полный набор связей, который нужно сохранить, и повторно читать связи после изменения.

### ❌ Передача идентификаторов классического API
**Почему плохо:** метод ожидает внутренние идентификаторы узлов `DEPARTMENT`; другой идентификатор приводит к `InvalidArgumentException` или неверной связи.
**Как надо:** получать `nodeId` через сервис узлов или `getNodeIdsByAccessCodes()`.

### ❌ Ожидание возвращаемого результата
**Почему плохо:** методы назначения ничего не возвращают, поэтому проверка результата вызова бессмысленна.
**Как надо:** проверять назначение чтением через API модуля.

## Чек-лист

- [ ] Передаются ли внутренние `nodeId` узлов типа `DEPARTMENT`, а не идентификаторы классического API?
- [ ] Задан ли `structureId`, если назначение не относится к структуре по умолчанию?
- [ ] Проверено ли право на изменение состава подразделений до вызова сервиса?
- [ ] При `replaceExisting: true` передан ли полный набор связей, который нужно сохранить?
- [ ] Проверяется ли результат назначения чтением через API модуля, а не возвращаемым значением?

## Связанные разделы

- @docs/modules/humanresources/users/verify-assignment.md — проверка назначения и `UF_DEPARTMENT`.
- @docs/modules/humanresources/performance/side-effects.md — побочные эффекты изменений.
