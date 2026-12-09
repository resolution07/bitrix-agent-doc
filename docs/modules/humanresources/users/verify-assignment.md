---
title: "Проверка назначения в подразделения"
description: "Как проверить связи пользователя после назначения через findAllByMemberEntityId, фильтр активности и поле UF_DEPARTMENT."
ai_summary: "Методы назначения ничего не возвращают, поэтому результат читают через NodeService::findAllByMemberEntityId с NodeActiveFilter::ALL. UF_DEPARTMENT синхронизируется фоновым заданием и доступен не сразу."
tags: [bitrix, humanresources, users, departments, verification]
---

# Проверка назначения в подразделения

## Описание

Проверяйте назначение через API модуля `humanresources`, потому что методы назначения ничего не возвращают. Метод сервиса узлов `findAllByMemberEntityId()` принимает идентификатор пользователя, структуру, тип узлов и фильтр активности. Для проверки подразделений передайте тип `DEPARTMENT`.

Чтобы учесть активные и неактивные подразделения, передайте фильтр `NodeActiveFilter::ALL`. Затем сравните полученные идентификаторы с ожидаемым массивом. В режиме замены дополнительно сравните полный массив `$departments->getIds()` с ожидаемым набором.

Сервис не записывает пользовательское поле `UF_DEPARTMENT` напрямую. После изменения связей модуль синхронизирует поле в фоновом задании. До завершения задания проверяйте назначение через API модуля `humanresources`; поле `UF_DEPARTMENT` читайте после завершения задания.

## Границы

- Покрывает: проверку назначения через `NodeService::findAllByMemberEntityId()`, `NodeActiveFilter::ALL` и синхронизацию `UF_DEPARTMENT`.
- Не покрывает: сами методы назначения и поиск узлов по названию.
- Методы назначения — `@docs/modules/humanresources/users/assign-departments.md`; `findAllByMemberEntityId()` — `@docs/modules/humanresources/nodes/find-by-name-and-xmlid.md`.

## Как выбрать

- Нужна проверка сразу после назначения — `findAllByMemberEntityId()`.
- Нужны все подразделения, включая неактивные — `NodeActiveFilter::ALL`.
- Нужно значение `UF_DEPARTMENT` — читать его после завершения фонового задания.

## Параметры

- `memberEntityId` — идентификатор пользователя.
- `structureId` — идентификатор структуры.
- `nodeTypes` — `[NodeEntityType::DEPARTMENT]` для подразделений.
- `nodeActiveFilter` — `NodeActiveFilter::ALL`, чтобы учесть все подразделения.
- `$departments->getIds()` — фактические идентификаторы связанных узлов.

## Пример

```php
use Bitrix\HumanResources\Enum\NodeActiveFilter;
use Bitrix\HumanResources\Public\Service\Container;
use Bitrix\HumanResources\Type\NodeEntityType;

// Идентификатор пользователя, структуры и ожидаемых подразделений
$userId = 25;
$structureId = 2;
$departmentIds = [15, 27];

$nodeService = Container::getNodeService();
$departments = $nodeService->findAllByMemberEntityId(
    memberEntityId: $userId,
    structureId: $structureId,
    nodeTypes: [NodeEntityType::DEPARTMENT],
    nodeActiveFilter: NodeActiveFilter::ALL,
);

$missingDepartmentIds = array_diff(
    $departmentIds,
    $departments->getIds(),
);

if ($missingDepartmentIds !== [])
{
    throw new \RuntimeException('Не все подразделения назначены');
}
```

## Антипаттерны

### ❌ Проверка результата назначения сразу через `UF_DEPARTMENT`
```php
// ПЛОХО: поле синхронизируется фоновым заданием
$departmentUserService->assignToDepartments(userId: 25, departmentIds: [15]);
$user = \CUser::GetByID(25)->Fetch();
assert(in_array(15, $user['UF_DEPARTMENT']));
```
**Почему плохо:** поле обновляется не синхронно, и проверка даст ложный отрицательный результат.
**Как надо:** проверять связи через `findAllByMemberEntityId()`, а `UF_DEPARTMENT` читать после завершения фонового задания.

### ❌ Проверка только активных подразделений
**Почему плохо:** назначенное, но неактивное подразделение не попадет в результат с фильтром по умолчанию, и проверка покажет ошибку.
**Как надо:** передавать `NodeActiveFilter::ALL`.

### ❌ Сравнение количества вместо состава
**Почему плохо:** одинаковое число связей не гарантирует нужный набор подразделений.
**Как надо:** сравнивать идентификаторы через `array_diff()`.

## Чек-лист

- [ ] Проверяются ли связи через `findAllByMemberEntityId()` сразу после назначения?
- [ ] Передан ли `NodeActiveFilter::ALL`, если среди подразделений есть неактивные?
- [ ] Сравнивается ли состав идентификаторов через `array_diff()`, а не количество связей?
- [ ] Читается ли `UF_DEPARTMENT` только после завершения фонового задания?

## Связанные разделы

- @docs/modules/humanresources/users/assign-departments.md — методы назначения.
- @docs/modules/humanresources/nodes/find-by-name-and-xmlid.md — `findAllByMemberEntityId()`.
