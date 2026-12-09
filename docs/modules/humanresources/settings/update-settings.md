---
title: "Изменение настроек управляемых подразделений"
description: "Методы set...ForMyManagedDepartments: каскад на дочерние узлы, возвращаемые идентификаторы и участники AI-отчетов."
ai_summary: "Методы set изменяют корневые управляемые подразделения и все дочерние узлы DEPARTMENT, возвращая затронутые идентификаторы. Повторная запись AiReports = true вызывает OnAiReportsEnabled. getUsersByMaxRoleWithAiReportsEnabled группирует пользователей по приоритетной роли."
tags: [bitrix, humanresources, settings, update, aireports, cascade]
---

# Изменение настроек управляемых подразделений

## Описание

Методы с префиксом `set` используют, когда новое значение должно распространиться на всю управляемую ветку. Сервис изменяет корневые подразделения, где пользователь работает руководителем или заместителем, и все их дочерние узлы типа `DEPARTMENT`.

Метод возвращает идентификаторы корневых управляемых подразделений и дочерних подразделений, которые он изменил. Пустой массив означает, что пользователь не управляет подразделениями в выбранной структуре, поэтому сервис ничего не изменил. Возвращенные идентификаторы используют, чтобы обновить кеш или запустить последующую обработку только для нужных узлов.

Повторная запись `AiReports = true` вызывает событие `OnAiReportsEnabled` для каждой записи. Учитывайте этот побочный эффект, если обработчик события запускает внешние действия.

`getUsersByMaxRoleWithAiReportsEnabled()` выбирает активных участников узлов, где `AiReports` имеет значение `true`, и относит каждого пользователя к группе с наиболее приоритетной ролью. Приоритет: руководитель, заместитель руководителя, сотрудник. Каждый пользователь попадает только в одну группу: `MEMBER_HEAD`, `MEMBER_DEPUTY_HEAD` или `MEMBER_EMPLOYEE`.

## Границы

- Покрывает: методы `set...ForMyManagedDepartments()`, каскад на дочерние узлы `DEPARTMENT`, `$affectedNodeIds` и `getUsersByMaxRoleWithAiReportsEnabled()`.
- Не покрывает: чтение boolean-настроек и общие побочные эффекты изменений.
- Смежное — `@docs/modules/humanresources/settings/boolean-settings.md`: чтение настроек; `@docs/modules/humanresources/performance/side-effects.md`: каскад и побочные эффекты.

## Как выбрать

- Нужно изменить всю управляемую ветку — `set...ForMyManagedDepartments()`.
- Нужно изменить одно подразделение — `set<Setting>Setting($nodeId, $value)`.

## Параметры

- `userId` — идентификатор пользователя.
- `value` — `true` или `false`.
- `structureId` — ограничение структуры; `null` — структура по умолчанию.
- `$affectedNodeIds` — возвращенные идентификаторы измененных узлов.
- `$usersByRole` — массив групп ролей с идентификаторами пользователей.

## Пример

```php
use Bitrix\HumanResources\Public\Service\Container;

// Идентификаторы пользователя и структуры
$userId = 25;
$structureId = 1;

$nodeSettingsService = Container::getNodeSettingsService();
$affectedNodeIds = $nodeSettingsService
    ->setDayStartCheckinRequiredForMyManagedDepartments(
        userId: $userId,
        value: true,
        structureId: $structureId,
    );
```

```php
use Bitrix\HumanResources\Public\Service\Container;

$nodeSettingsService = Container::getNodeSettingsService();
$usersByRole = $nodeSettingsService
    ->getUsersByMaxRoleWithAiReportsEnabled();

$headUserIds = $usersByRole['MEMBER_HEAD'] ?? [];
$deputyUserIds = $usersByRole['MEMBER_DEPUTY_HEAD'] ?? [];
$employeeUserIds = $usersByRole['MEMBER_EMPLOYEE'] ?? [];
```

## Антипаттерны

### ❌ Предположение, что изменился только один узел
```php
// ПЛОХО: метод затрагивает корневые и все дочерние подразделения
$nodeSettingsService->setAiReportsForMyManagedDepartments(
    userId: 25,
    value: true,
    structureId: 1,
);
clearCacheForNode($nodeId);
```
**Почему плохо:** значение распространяется на всю ветку, поэтому кеш одного узла останется устаревшим.
**Как надо:** использовать возвращенный массив `$affectedNodeIds` и обновлять кеш для всех измененных узлов.

### ❌ Повторная запись `AiReports = true` без учета события
**Почему плохо:** каждое повторение вызывает `OnAiReportsEnabled`, и внешние действия могут выполниться несколько раз.
**Как надо:** проверять текущее значение перед записью и учитывать побочные эффекты обработчика.

### ❌ Ожидание участников без AI-отчетов
**Почему плохо:** метод возвращает только активных участников узлов с `AiReports = true` и стандартными ролями.
**Как надо:** проверять включение настройки и пустой массив как корректный результат.

## Чек-лист

- [ ] Кеш обновлен для всех идентификаторов из `$affectedNodeIds`?
- [ ] Пустой массив результата трактуется как отсутствие управляемых подразделений?
- [ ] Перед повторной записью `AiReports = true` проверено текущее значение?
- [ ] `getUsersByMaxRoleWithAiReportsEnabled()` относит пользователя только в одну группу?
- [ ] `structureId` передан, если структура не по умолчанию?

## Связанные разделы

- @docs/modules/humanresources/settings/boolean-settings.md — чтение настроек.
- @docs/modules/humanresources/performance/side-effects.md — каскад и побочные эффекты.
