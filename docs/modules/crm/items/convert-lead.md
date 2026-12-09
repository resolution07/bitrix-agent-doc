---
title: "Конвертация лида"
description: "LeadConversionConfig и LeadConversionWizard: перенос данных лида в контакт, компанию и сделку, выбор схемы конвертации и проверка результата."
ai_summary: "Конвертация создает или связывает целевые объекты и переносит данные по карте преобразования. set() статуса лида эти действия не выполняет. Мастер проверяет права авторизованного пользователя и возвращает результат по типам."
tags: [bitrix, crm, lead, conversion, wizard]
---

# Конвертация лида

## Описание

Конвертация лида создает или связывает целевые объекты и переносит данные по конфигурации преобразования. Смена статуса лида через `set()` не выполняет эти действия. Для сценария с лидом используйте `LeadConversionConfig` и `LeadConversionWizard`. Конфигурация задает активные целевые типы, мастер выполняет конвертацию и возвращает ее результат.

Карта конвертации сопоставляет поля источника и результата. Например, она переносит `NAME` лида в `NAME` контакта, а `TITLE` лида — в `TITLE` сделки. Для пользовательских полей карта учитывает настроенные соответствия между типами. Перед автоматической конвертацией проверьте обязательные поля целевых объектов: если для них нужны дополнительные значения, автоматическое создание может завершиться ошибкой.

Мастер проверяет права текущего авторизованного пользователя. Если ID лида пришел из пользовательского запроса, проверьте право чтения до `resolveByEntityID()`: этот метод определяет тип лида без фильтра по правам. Для конвертации также нужны права на изменение лида и создание целевых объектов.

## Границы

- Покрывает: `LeadConversionConfig`, `LeadConversionWizard`, карту полей, выбор схемы через `resolveByEntityID()` и `getResultData()`.
- Не покрывает: повторный лид и привязку существующего контакта, чтение с учетом прав.
- Смежное — `@docs/modules/crm/items/convert-lead-scenarios.md`: повторный лид; `@docs/modules/crm/permissions/read-filtered.md`: выборка с правами.

## Как выбрать

- Если лид обычный (`GENERAL`) — конвертировать в контакт и сделку; для других схем нужен отдельный сценарий.
- Если компания не нужна — отключить целевой тип через `$config->getItem(...)->setActive(false)`.

## Параметры

- `LeadConversionType::resolveByEntityID($leadId)` — тип преобразования;
- `LeadConversionType::GENERAL` — обычный сценарий;
- `LeadConversionConfig::getDefault(['TYPE_ID' => $typeId])` — конфигурация целевых типов;
- `$config->getItem($entityTypeId)->setActive(false)` — отключение целевого типа;
- `LeadConversionWizard::execute($contextData)` — запуск конвертации;
- `getResultData()` — ID созданных объектов по типам.

## Пример

Конвертируйте обычный лид в контакт и сделку от авторизованного пользователя с нужными правами.

```php
$leadId = 123;
$leadFactory = \Bitrix\Crm\Service\Container::getInstance()->getFactory(\CCrmOwnerType::Lead);
if ($leadFactory === null || $leadFactory->getItemsFilteredByPermissions([
    'filter' => ['=ID' => $leadId],
], $userId) === [])
{
    throw new \RuntimeException('Лид не найден или недоступен');
}

$typeId = \Bitrix\Crm\Conversion\LeadConversionType::resolveByEntityID($leadId);
if ($typeId !== \Bitrix\Crm\Conversion\LeadConversionType::GENERAL)
{
    throw new \RuntimeException('Нужна другая схема конвертации лида');
}

$config = \Bitrix\Crm\Conversion\LeadConversionConfig::getDefault([
    'TYPE_ID' => $typeId,
]);
$config->getItem(\CCrmOwnerType::Company)->setActive(false);

$wizard = new \Bitrix\Crm\Conversion\LeadConversionWizard($leadId, $config);
if (!$wizard->execute())
{
    throw new \RuntimeException($wizard->getErrorText());
}

$resultIds = $wizard->getResultData();
$contactId = (int)($resultIds[\CCrmOwnerType::ContactName] ?? 0);
$dealId = (int)($resultIds[\CCrmOwnerType::DealName] ?? 0);
if ($contactId <= 0 || $dealId <= 0)
{
    throw new \RuntimeException('Конвертация не вернула ID контакта и сделки');
}
```

Массив `$resultIds` содержит результаты по типам. Код проверяет оба ID перед дальнейшей работой с ними.

## Антипаттерны

### ❌ Смена статуса лида вместо конвертации
**Почему плохо:** `set()` статуса не создает контакт, компанию или сделку и не переносит данные.
**Как надо:** использовать `LeadConversionConfig` и `LeadConversionWizard`.

### ❌ Запуск мастера на непроверенном ID лида
**Почему плохо:** `resolveByEntityID()` не фильтрует по правам, поэтому мастер может начать работу с недоступной записью.
**Как надо:** сначала отобрать лид через `getItemsFilteredByPermissions()`.

## Чек-лист

- [ ] ID лида отобран через `getItemsFilteredByPermissions()` до `resolveByEntityID()`?
- [ ] Схема из `resolveByEntityID()` проверена перед созданием конфигурации?
- [ ] Ненужные целевые типы отключены через `setActive(false)`?
- [ ] Результат `execute()` и `getResultData()` проверены по типам?
- [ ] Обязательные поля целевых объектов проверены до запуска?

## Связанные разделы

- @docs/modules/crm/items/convert-lead-scenarios.md — повторный лид и существующий контакт.
- @docs/modules/crm/relations/manage-contacts.md — привязка контактов.
- @docs/modules/crm/permissions/read-filtered.md — чтение с учетом прав.
