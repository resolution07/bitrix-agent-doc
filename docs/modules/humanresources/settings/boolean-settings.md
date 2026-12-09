---
title: "Настройки подразделений типа boolean"
description: "Настройки WelcomeBox, AutoCheckin, DayStartCheckinRequired и AiReports: чтение для узла, своих и управляемых подразделений."
ai_summary: "NodeSettingsService поддерживает четыре boolean-настройки. get...Setting читает один узел, ...ForNodes — карту узлов, ...ForMyDepartments — по ролям, ...ForManagedDepartments — управляемые подразделения. null означает отсутствие сохраненного значения."
tags: [bitrix, humanresources, settings, boolean, departments, autocheckin]
---

# Настройки подразделений типа boolean

## Описание

Настройки типа `boolean` включают и выключают отдельные возможности подразделений. `NodeSettingsService` поддерживает четыре настройки:

| Настройка | Назначение |
|---|---|
| `WelcomeBox` | Показывает приветственный блок |
| `AutoCheckin` | Включает автоматический чекин |
| `DayStartCheckinRequired` | Требует чекин в начале дня |
| `AiReports` | Включает AI-отчеты |

Для каждой настройки доступны методы:

- `get<Setting>SettingsForMyDepartments()` — настройки подразделений пользователя;
- `get<Setting>SettingsForManagedDepartments()` — настройки управляемых подразделений;
- `set<Setting>ForMyManagedDepartments()` — изменение настроек управляемых подразделений.

Вместо `<Setting>` подставляют название настройки, например `getAutoCheckinSettingsForMyDepartments()`. Сервис возвращает `true` для включенной настройки, `false` для выключенной и `null`, если сохраненного значения нет.

Методы с суффиксом `ForMyDepartments` группируют результат по роли пользователя: `MEMBER_HEAD`, `MEMBER_DEPUTY_HEAD`, `MEMBER_EMPLOYEE`. Ключ каждой группы — идентификатор подразделения, значение — `true`, `false` или `null`. Если для роли нет подразделений, ключ отсутствует.

Методы `ForManagedDepartments` возвращают настройки только непосредственно управляемых подразделений и не обходят дочерние узлы.

## Границы

- Покрывает: boolean-настройки `WelcomeBox`, `AutoCheckin`, `DayStartCheckinRequired`, `AiReports` и методы чтения по узлам и ролям.
- Не покрывает: изменение настроек управляемых подразделений и обработку ошибок сервисов.
- Смежное — `@docs/modules/humanresources/settings/update-settings.md`: изменение настроек; `@docs/modules/humanresources/settings/errors.md`: результаты и исключения.

## Как выбрать

- Нужна настройка одного узла — `get<Setting>Setting($nodeId)`.
- Нужна карта по набору узлов — `...ForNodes()`.
- Нужны подразделения пользователя по ролям — `...ForMyDepartments()`.
- Нужны непосредственно управляемые подразделения — `...ForManagedDepartments()`.

## Параметры

- `$nodeId` — идентификатор подразделения для чтения одной настройки.
- `$nodeIds` — массив подразделений для карты настроек.
- `$userId` — идентификатор пользователя.
- `$structureId` — ограничение структуры; `null` — структура по умолчанию.
- `value` — новое значение `true` или `false`.

## Пример

```php
use Bitrix\HumanResources\Public\Service\Container;

// Идентификатор подразделения
$nodeId = 10;
$nodeSettingsService = Container::getNodeSettingsService();
$autoCheckin = $nodeSettingsService->getAutoCheckinSetting($nodeId);

if ($autoCheckin === null)
{
    $nodeSettingsService->setAutoCheckinSetting($nodeId, true);
}
```

```php
use Bitrix\HumanResources\Public\Service\Container;

// Идентификатор пользователя
$userId = 25;
$nodeSettingsService = Container::getNodeSettingsService();
$settingsByRole = $nodeSettingsService
    ->getWelcomeBoxSettingsForMyDepartments($userId);

$headSettings = $settingsByRole['MEMBER_HEAD'] ?? [];

foreach ($headSettings as $nodeId => $value)
{
    if ($value === null)
    {
        // Для подразделения нет сохраненного значения
    }
}
```

```php
use Bitrix\HumanResources\Public\Service\Container;

// Идентификаторы пользователя и структуры
$userId = 25;
$structureId = 1;

$nodeSettingsService = Container::getNodeSettingsService();
$settingsByNode = $nodeSettingsService
    ->getAiReportsSettingsForManagedDepartments(
        userId: $userId,
        structureId: $structureId,
    );
```

## Антипаттерны

### ❌ Замена `null` на `false`
```php
// ПЛОХО: теряется отличие «не задавали» от «выключено»
$enabled = $nodeSettingsService->getAutoCheckinSetting(10) ?? false;
```
**Почему плохо:** `null` означает отсутствие сохраненного значения, а `false` — явно выключенную настройку; логика миграции или наследования ломается.
**Как надо:** сравнивать с `null` и обрабатывать три состояния отдельно.

### ❌ Ожидание обхода дочерних узлов от `ForManagedDepartments`
**Почему плохо:** методы возвращают только непосредственно управляемые подразделения.
**Как надо:** для ветки использовать методы изменения или отдельно собирать дочерние узлы.

## Чек-лист

- [ ] `null` отличается от `false` и обрабатывается отдельно?
- [ ] Для набора узлов используется `ForNodes()`, а не вызовы в цикле?
- [ ] `ForManagedDepartments` не используется в расчете на обход дочерних узлов?
- [ ] Группы результата `ForMyDepartments` читаются по ключам ролей?
- [ ] Отсутствующий ключ роли обрабатывается через `?? []`?

## Связанные разделы

- @docs/modules/humanresources/settings/update-settings.md — изменение настроек управляемых подразделений.
- @docs/modules/humanresources/settings/errors.md — результаты и исключения.
