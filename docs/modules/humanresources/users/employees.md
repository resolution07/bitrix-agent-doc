---
title: "Проверка сотрудников административной структуры"
description: "Методы isEmployee, filterEmployeeIds и getTotalEmployeeCount: участие в подразделениях, фильтрация списка и подсчет уникальных сотрудников."
ai_summary: "isEmployee возвращает true при связи хотя бы с одним существующим подразделением. filterEmployeeIds оставляет такие идентификаторы, не гарантируя порядок и ключи. getTotalEmployeeCount считает уникальных участников структуры по умолчанию."
tags: [bitrix, humanresources, users, employees, departments]
---

# Проверка сотрудников административной структуры

## Описание

Сервис пользователей подразделений помогает отделить сотрудников административной структуры от остальных пользователей: проверяет одного пользователя, фильтрует массив идентификаторов и считает сотрудников в структуре по умолчанию. Командные связи не влияют на эти результаты.

`isEmployee()` принимает идентификатор пользователя и возвращает `true`, если пользователь связан хотя бы с одним существующим подразделением. Отсутствие связи возвращает `false`; метод не проверяет участие в командах.

`filterEmployeeIds()` принимает массив идентификаторов и оставляет пользователей, связанных хотя бы с одним существующим подразделением. Нечисловые значения и числа меньше или равные нулю не попадают в результат. Пустой входной массив возвращает пустой массив. Метод не гарантирует порядок элементов и сохранение исходных ключей — сравнивайте идентификаторы по значениям.

`getTotalEmployeeCount()` начинает с корневого узла структуры по умолчанию и учитывает уникальных участников всех дочерних узлов. Метод возвращает одно число без разбивки по подразделениям и `0`, если структура или ее корневой узел не найдены.

## Границы

- Покрывает: `isEmployee()`, `filterEmployeeIds()` и `getTotalEmployeeCount()` сервиса пользователей подразделений.
- Не покрывает: назначение в подразделения и проверку участия в командах.
- Назначение — `@docs/modules/humanresources/users/assign-departments.md`; выбор сервиса — `@docs/modules/humanresources/users/services.md`.

## Как выбрать

- Нужна проверка одного пользователя — `isEmployee()`.
- Нужно отфильтровать массив идентификаторов — `filterEmployeeIds()`.
- Нужно число уникальных сотрудников структуры по умолчанию — `getTotalEmployeeCount()`.
- Нужны участники команд — сервис участников и узлы `TEAM`, а не `isEmployee()`.

## Параметры

- `userId` — идентификатор пользователя для `isEmployee()`.
- `userIds` — массив идентификаторов для `filterEmployeeIds()`.
- Результат `getTotalEmployeeCount()` — целое число сотрудников.

## Пример

```php
use Bitrix\HumanResources\Public\Service\Container;

// Идентификатор пользователя
$userId = 25;

$departmentUserService = Container::getUserDepartmentService();
$isEmployee = $departmentUserService->isEmployee($userId);

if (!$isEmployee)
{
    echo 'Пользователь не входит в административную структуру';
}
```

```php
use Bitrix\HumanResources\Public\Service\Container;

// Идентификаторы пользователей
$userIds = [1, 2, 3, 100500];

$departmentUserService = Container::getUserDepartmentService();
$employeeIds = $departmentUserService->filterEmployeeIds($userIds);
```

```php
use Bitrix\HumanResources\Public\Service\Container;

$departmentUserService = Container::getUserDepartmentService();
$employeeCount = $departmentUserService->getTotalEmployeeCount();
```

## Антипаттерны

### ❌ Сравнение результата `filterEmployeeIds()` по ключам
```php
// ПЛОХО: ключи исходного массива не сохраняются
$employeeIds = $departmentUserService->filterEmployeeIds($userIds);
foreach ($userIds as $index => $userId)
{
    if ($employeeIds[$index] !== $userId) { /* ... */ }
}
```
**Почему плохо:** метод не гарантирует порядок и исходные ключи результата.
**Как надо:** сравнивать идентификаторы по значениям, например через `in_array()`.

### ❌ Подсчет сотрудников команды через `isEmployee()`
**Почему плохо:** метод проверяет только подразделения и возвращает `false` для участника команды без подразделения.
**Как надо:** использовать сервис участников и связи с узлами типа `TEAM`.

### ❌ Трактовка `0` как ошибки
**Почему плохо:** `0` означает, что структура по умолчанию или ее корневой узел не найдены, и это отдельный случай диагностики.
**Как надо:** проверять существование структуры и только затем показывать показатель.

## Чек-лист

- [ ] Сравниваются ли результаты `filterEmployeeIds()` по значениям, а не по исходным ключам?
- [ ] Учитывается ли, что `isEmployee()` не проверяет участие в командах?
- [ ] Трактуется ли `0` от `getTotalEmployeeCount()` как отсутствие структуры, а не как сбой?
- [ ] Обрабатывается ли пустой массив `filterEmployeeIds()` без обращения к элементам?

## Связанные разделы

- @docs/modules/humanresources/users/assign-departments.md — назначение в подразделения.
- @docs/modules/humanresources/users/services.md — сервисы подразделений.
