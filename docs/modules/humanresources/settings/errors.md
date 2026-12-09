---
title: "Результаты и ошибки сервисов настроек"
description: "Как читать пустые результаты методов настроек, какие исключения возможны и как добавить контекст ошибки на уровне приложения."
ai_summary: "Пустая коллекция полномочий, коллекция с DepartmentHead, null в boolean-настройке и пустой массив означают разные состояния. Методы выбрасывают WrongStructureItemException, ArgumentException, ObjectPropertyException и SystemException."
tags: [bitrix, humanresources, settings, errors, exceptions]
---

# Результаты и ошибки сервисов настроек

## Описание

Перед использованием результата определите, какое пустое значение возвращает выбранный метод. Это позволяет отличить отсутствие настройки от значения по умолчанию и от ситуации, когда сервис не нашел подходящие узлы или пользователей.

| Результат | Что означает |
|---|---|
| Пустая `NodeSettingsAuthorityTypeCollection` | Полномочия бизнес-процессов для узла не найдены |
| Коллекция с `DepartmentHead` | Для отчетов узла действует значение по умолчанию |
| `null` в настройке типа `boolean` | Значение для подразделения не сохраняли |
| Пустой массив | Нет подходящих узлов, пользователей или сохраненных значений; точный смысл зависит от метода |
| Массив идентификаторов после изменения | Подразделения, которые изменил сервис |

Методы не возвращают объект результата с ошибкой. При выполнении возможны исключения слоя данных: `Bitrix\HumanResources\Exception\WrongStructureItemException`, `Bitrix\Main\ArgumentException`, `Bitrix\Main\ObjectPropertyException`, `Bitrix\Main\SystemException`.

| Сервис | Методы | Когда возможно исключение |
|---|---|---|
| `NodeSettingsService` | `getBusinessProcAuthoritySettings()`, `getReportsAuthoritySettings()`, `getTeamReportExceptionsSettingsForNodes()` и их варианты `ForNodes` | При чтении настроек и связанных данных узлов |
| `UserSettingsService` | `getBusinessProcAuthoritySettings()`, `getReportsAuthoritySettings()` | При поиске подразделений пользователя и применении исключений |
| `NodeSettingsService` | Методы AI-отчетов и `getUsersByMaxRoleWithAiReportsEnabled()` | При поиске управляемых узлов, настроек и ролей |

## Границы

- Покрывает: смысл пустых результатов методов настроек, исключения слоя данных и добавление контекста ошибки.
- Не покрывает: значения настроек по умолчанию и три состояния boolean-настройки.
- Смежное — `@docs/modules/humanresources/settings/overview.md`: значения по умолчанию; `@docs/modules/humanresources/settings/boolean-settings.md`: три состояния настройки.

## Параметры

- `$authorities->count()` — количество ролей в коллекции.
- `$authorities->has($type)` — строгая проверка конкретной роли.
- `$authorities->getItems()` — массив всех ролей.
- `isset($map[$nodeId])` — наличие ключа в результате `ForNodes`.

## Пример

```php
use Bitrix\HumanResources\Public\Service\Container;

// Идентификаторы подразделений или команд
$nodeIds = [10, 20, 30];

$nodeSettingsService = Container::getNodeSettingsService();
$authoritiesByNode = $nodeSettingsService
    ->getBusinessProcAuthoritySettingsForNodes($nodeIds);

if (!isset($authoritiesByNode[20]))
{
    // Для узла 20 не сохранены полномочия для бизнес-процессов
}
```

```php
use Bitrix\HumanResources\Public\Service\Container;

// Идентификаторы пользователя и структуры
$userId = 25;
$structureId = 1;

$nodeSettingsService = Container::getNodeSettingsService();

try
{
    $affected = $nodeSettingsService->setAiReportsForMyManagedDepartments(
        userId: $userId,
        value: true,
        structureId: $structureId,
    );
}
catch (\Bitrix\Main\SystemException $exception)
{
    throw new \RuntimeException(
        sprintf('Не удалось изменить настройки пользователя %d', $userId),
        previous: $exception,
    );
}
```

## Антипаттерны

### ❌ Проверка ключа без `isset()` для `ForNodes`
```php
// ПЛОХО: отсутствующий ключ даст null и предупреждение
$authorities = $authoritiesByNode[$nodeId];
```
**Почему плохо:** для узла без настройки ключа нет, а непустая коллекция не гарантирует наличие записи.
**Как надо:** проверять `isset($authoritiesByNode[$nodeId])`.

### ❌ Перехват всех исключений без контекста
**Почему плохо:** сообщение без идентификаторов пользователя, узлов и структуры не позволяет воспроизвести сбой.
**Как надо:** добавлять входные данные в сообщение или журнал, а необработанные исключения передавать выше.

## Чек-лист

- [ ] Ключ результата `ForNodes` проверяется через `isset()`?
- [ ] Пустая коллекция полномочий отличается от коллекции с `DepartmentHead`?
- [ ] Исключения перехватываются с идентификаторами пользователя, узлов и структуры?
- [ ] Необработанные исключения передаются выше?
- [ ] `null` в boolean-настройке не превращается в `false`?

## Связанные разделы

- @docs/modules/humanresources/settings/overview.md — значения по умолчанию.
- @docs/modules/humanresources/settings/boolean-settings.md — три состояния настройки.
