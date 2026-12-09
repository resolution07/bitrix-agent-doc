---
title: "Настройки пользователя при работе в нескольких подразделениях"
description: "UserSettingsService: подразделения для бизнес-процессов и отчетов с учетом исключений, а также исключения команд из отчетов."
ai_summary: "getBusinessProcAuthoritySettings и getReportsAuthoritySettings сервиса пользователя возвращают подразделения после исключения BusinessProcExcludeNodes и ReportsExcludeNodes. Исключения команд читает getTeamReportExceptionsSettingsForNodes."
tags: [bitrix, humanresources, settings, users, exclusions, reports]
---

# Настройки пользователя при работе в нескольких подразделениях

## Описание

`UserSettingsService` используют, когда сотрудник состоит в нескольких подразделениях и не все руководители должны участвовать в его бизнес-процессах или получать отчеты. Сервис находит глобально активные узлы типа `DEPARTMENT`, где состоит пользователь, а затем исключает подразделения из соответствующей пользовательской настройки.

`getBusinessProcAuthoritySettings($userId)` возвращает массив идентификаторов подразделений после применения настройки `BusinessProcExcludeNodes`. Результат показывает, руководителей каких подразделений нужно учитывать при согласовании. Если пользователь состоит в подразделениях `10`, `20` и `30`, а `30` добавлено в исключения, метод вернет `[10, 20]`.

`getReportsAuthoritySettings($userId)` возвращает идентификаторы подразделений, руководители которых должны получить отчеты, и не включает узлы из `ReportsExcludeNodes`. Для подразделений `10` и `30` с исключением `30` результат — `[10]`.

`getTeamReportExceptionsSettingsForNodes($teamIds)` сервиса узлов возвращает массив, где каждой команде соответствует список исключенных пользователей. Если у команды нет исключений, ее ключ отсутствует, поэтому список получают через `?? []`.

## Границы

- Покрывает: `getBusinessProcAuthoritySettings()` и `getReportsAuthoritySettings()` сервиса пользователя с исключениями `BusinessProcExcludeNodes` и `ReportsExcludeNodes`.
- Не покрывает: настройки полномочий узла и полный список связей пользователя.
- Смежное — `@docs/modules/humanresources/settings/overview.md`: настройки полномочий узлов; `@docs/modules/humanresources/members/find-links.md`: все связи пользователя.

## Как выбрать

- Нужны подразделения для бизнес-процессов — `getBusinessProcAuthoritySettings()`.
- Нужны подразделения для отчетов — `getReportsAuthoritySettings()`.

## Параметры

- `$userId` — идентификатор пользователя.
- `$teamIds` — идентификаторы команд.
- `BusinessProcExcludeNodes` — исключения для бизнес-процессов.
- `ReportsExcludeNodes` — исключения для отчетов.

## Пример

```php
use Bitrix\HumanResources\Public\Service\Container;

// Идентификатор пользователя
$userId = 25;
$userSettingsService = Container::getUserSettingsService();
$businessProcNodeIds = $userSettingsService
    ->getBusinessProcAuthoritySettings($userId);
```

```php
use Bitrix\HumanResources\Public\Service\Container;

// Идентификатор пользователя
$userId = 25;
$userSettingsService = Container::getUserSettingsService();
$reportNodeIds = $userSettingsService
    ->getReportsAuthoritySettings($userId);
```

```php
use Bitrix\HumanResources\Public\Service\Container;

// Идентификаторы команд
$teamIds = [40, 50];

$nodeSettingsService = Container::getNodeSettingsService();
$exceptionsByTeam = $nodeSettingsService
    ->getTeamReportExceptionsSettingsForNodes($teamIds);

$excludedUserIds = $exceptionsByTeam[40] ?? [];
```

## Антипаттерны

### ❌ Обращение к отсутствующему ключу команды
```php
// ПЛОХО: у команды может не быть исключений
$excludedUserIds = $exceptionsByTeam[40];
foreach ($excludedUserIds as $userId) { /* ... */ }
```
**Почему плохо:** ключ отсутствует, если у команды нет исключений, и обращение вызовет предупреждение.
**Как надо:** получать значение через `?? []`.

### ❌ Использование подразделений пользователя без учета исключений
**Почему плохо:** руководители исключенных подразделений смогут участвовать в процессе или получить отчет, хотя настройка это запрещает.
**Как надо:** использовать `UserSettingsService`, а не полный список связей пользователя.

## Чек-лист

- [ ] Исключения `BusinessProcExcludeNodes` учтены при согласовании?
- [ ] Исключения `ReportsExcludeNodes` учтены при отчетах?
- [ ] Отсутствующий ключ команды читается через `?? []`?
- [ ] Используется `UserSettingsService`, а не полный список связей?
- [ ] Глобально активные узлы `DEPARTMENT` учитываются при поиске?

## Связанные разделы

- @docs/modules/humanresources/settings/overview.md — настройки полномочий узлов.
- @docs/modules/humanresources/members/find-links.md — все связи пользователя.
