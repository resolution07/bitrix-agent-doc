---
title: "Настройки полномочий узлов"
description: "Чтение полномочий бизнес-процессов и отчетов через NodeSettingsService, значения NodeSettingsAuthorityType и различия значений по умолчанию."
ai_summary: "getBusinessProcAuthoritySettings возвращает роли согласования, при отсутствии настройки — пустую коллекцию. getReportsAuthoritySettings подставляет DepartmentHead. Для нескольких узлов есть методы ForNodes."
tags: [bitrix, humanresources, settings, authority, business-processes]
---

# Настройки полномочий узлов

## Описание

Настройки структуры определяют, кто согласует бизнес-процессы и получает отчеты сотрудников. Настройки читают по подразделению, команде или пользователю: для узла API возвращает роли участников и дополнительные настройки, для пользователя — подразделения, которые учитываются в бизнес-процессах и отчетах.

`NodeSettingsService` читает настройки полномочий и дополнительные настройки подразделений и команд, а также изменяет поддерживаемые настройки типа `boolean`.

`getBusinessProcAuthoritySettings($nodeId)` возвращает роли, которые согласуют бизнес-процессы узла; если настройки нет — пустую коллекцию. Для нескольких узлов используйте `getBusinessProcAuthoritySettingsForNodes($nodeIds)`: ключ результата — идентификатор узла, узел без настройки в массиве отсутствует.

`getReportsAuthoritySettings($nodeId)` возвращает роли получателей отчетов. Если настройки нет, сервис подставляет `NodeSettingsAuthorityType::DepartmentHead`; это значение по умолчанию, а не признак сохраненной настройки. Метод `getReportsAuthoritySettingsForNodes()` возвращает все переданные идентификаторы, добавляя для узлов без настройки коллекцию с `DepartmentHead`.

| Сценарий | Бизнес-процессы | Отчеты |
|---|---|---|
| Один узел без настройки | Пустая коллекция | Коллекция со значением `DepartmentHead` |
| Несколько узлов | Узел без настройки отсутствует в массиве | Узел присутствует со значением `DepartmentHead` |

## Границы

- Покрывает: чтение полномочий бизнес-процессов и отчетов через `NodeSettingsService` и значения `NodeSettingsAuthorityType`.
- Не покрывает: настройки пользователя с исключениями и boolean-настройки подразделений.
- Смежное — `@docs/modules/humanresources/settings/user-settings.md`: подразделения пользователя с исключениями; `@docs/modules/humanresources/settings/boolean-settings.md`: настройки типа `boolean`.

## Как выбрать

- Нужны полномочия одного узла — `getBusinessProcAuthoritySettings()` или `getReportsAuthoritySettings()`.
- Нужны полномочия нескольких узлов — методы `ForNodes()`.

## Параметры

- `$nodeId` — идентификатор подразделения или команды.
- `$nodeIds` — массив идентификаторов узлов.
- `NodeSettingsAuthorityType` — роль получателя или согласующего.

| Значение | Строковое значение | Роль |
|---|---|---|
| `DepartmentHead` | `HEAD` | Руководитель подразделения |
| `DepartmentDeputy` | `DEPUTY_HEAD` | Заместитель руководителя |
| `AllDepartmentHeads` | `ALL_DEPARTMENT_HEADS` | Все руководители подразделений |
| `DepartmentEmployee` | `EMPLOYEE` | Сотрудник подразделения |
| `TeamHead` | `TEAM_HEAD` | Руководитель команды |
| `TeamDeputy` | `TEAM_DEPUTY` | Заместитель руководителя команды |
| `TeamEmployee` | `TEAM_EMPLOYEE` | Участник команды |

## Пример

```php
use Bitrix\HumanResources\Public\Service\Container;

// Идентификатор подразделения или команды
$nodeId = 10;
$nodeSettingsService = Container::getNodeSettingsService();
$authorities = $nodeSettingsService->getBusinessProcAuthoritySettings($nodeId);

if ($authorities->count() === 0)
{
    // Для узла не сохранены полномочия для бизнес-процессов
}
```

```php
use Bitrix\HumanResources\Public\Service\Container;
use Bitrix\HumanResources\Type\NodeSettingsAuthorityType;

// Идентификатор подразделения или команды
$nodeId = 10;
$nodeSettingsService = Container::getNodeSettingsService();
$authorities = $nodeSettingsService->getReportsAuthoritySettings($nodeId);

if ($authorities->has(NodeSettingsAuthorityType::DepartmentHead))
{
    // Руководитель подразделения получает отчеты узла
}
```

## Антипаттерны

### ❌ Определение наличия настройки отчетов по непустой коллекции
```php
// ПЛОХО: DepartmentHead может быть значением по умолчанию
if (!$authorities->empty())
{
    echo 'Настройка сохранена';
}
```
**Почему плохо:** сервис возвращает `DepartmentHead` и для узлов без сохраненной настройки.
**Как надо:** учитывать разницу значений по умолчанию между бизнес-процессами и отчетами.

### ❌ Отдельные вызовы для каждого узла
**Почему плохо:** это создает лишние запросы к сервису.
**Как надо:** передавать массив в методы `ForNodes()`.

## Чек-лист

- [ ] Пустая коллекция бизнес-процессов не трактуется как сохраненная настройка?
- [ ] `DepartmentHead` в отчетах распознается как значение по умолчанию?
- [ ] Для нескольких узлов используются методы `ForNodes()`?
- [ ] Отсутствующий ключ узла проверяется перед чтением?
- [ ] Тип роли сверяется с `NodeSettingsAuthorityType`?

## Связанные разделы

- @docs/modules/humanresources/settings/user-settings.md — подразделения пользователя с исключениями.
- @docs/modules/humanresources/settings/boolean-settings.md — настройки типа `boolean`.
