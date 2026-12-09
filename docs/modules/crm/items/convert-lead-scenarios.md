---
title: "Конвертация повторного лида и привязка контакта"
description: "Схемы RETURNING_CUSTOMER и SUPPLEMENT, привязка существующего контакта через MODE LINK, ENABLE_MERGE и проверка уже созданных связей."
ai_summary: "Для повторного и успешного лида getDefault активирует только сделку. Существующий контакт передают в массив параметров execute() с ключом CONTACT, режимом LINK и ENABLE_MERGE. Мастер может сохранить уже существующую привязку вместо переданной."
tags: [bitrix, crm, lead, conversion, contact, link]
---

# Конвертация повторного лида и привязка контакта

## Описание

Для повторного лида `RETURNING_CUSTOMER` и лида в успешном статусе `SUPPLEMENT` метод `LeadConversionConfig::getDefault()` активирует только сделку как целевой объект. Передайте полученный тип в `TYPE_ID`. Конфигурация обычного лида здесь не подходит. Если `resolveByEntityID()` вернул `UNDEFINED`, сначала проверьте ID и существование лида.

Если контакт уже найден, передайте его ID в массив параметров конвертации для `execute()`. Этот массив не является объектом `Service\Context`, который используют операции фабрики. Константа `CCrmOwnerType::ContactName` задает ключ `CONTACT`.

При `MODE => 'LINK'` и `ENABLE_MERGE => true` мастер может обновить поля этого контакта данными лида. До запуска сравните данные и проверьте право текущего пользователя на изменение контакта. Ключ `USER_ID` передается связанным действиям и не переключает пользователя, чьи права проверяет мастер.

## Границы

- Покрывает: схемы `RETURNING_CUSTOMER` и `SUPPLEMENT`, передачу контакта в `CONTACT`, `MODE => 'LINK'` и `ENABLE_MERGE`.
- Не покрывает: обычную конвертацию по схеме `GENERAL` и смену стадии лида.
- Смежное — `@docs/modules/crm/items/convert-lead.md`: обычная конвертация; `@docs/modules/crm/relations/manage-contacts.md`: контакты элемента.

## Как выбрать

- Если `resolveByEntityID()` вернул `RETURNING_CUSTOMER` или `SUPPLEMENT` — применять эту схему, а не `GENERAL`.
- Если контакт уже существует — передавать его ID в `CONTACT` с `MODE => 'LINK'`.
- Если допустимо обновление полей контакта — задавать `ENABLE_MERGE => true` после сравнения данных.

## Параметры

- `TYPE_ID` — схема конвертации из `resolveByEntityID()`;
- `\CCrmOwnerType::ContactName` — ключ `CONTACT` с ID существующего контакта;
- `MODE => 'LINK'` — привязка вместо создания;
- `ENABLE_MERGE => true` — разрешение обновить поля контакта;
- `USER_ID` — пользователь для связанных действий.

## Пример

Создайте сделку из лида возвращающегося клиента или уже успешного лида.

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
if (!in_array($typeId, [
    \Bitrix\Crm\Conversion\LeadConversionType::RETURNING_CUSTOMER,
    \Bitrix\Crm\Conversion\LeadConversionType::SUPPLEMENT,
], true))
{
    throw new \RuntimeException('Для этого лида нужна другая схема конвертации');
}

$config = \Bitrix\Crm\Conversion\LeadConversionConfig::getDefault([
    'TYPE_ID' => $typeId,
]);
$wizard = new \Bitrix\Crm\Conversion\LeadConversionWizard($leadId, $config);
if (!$wizard->execute())
{
    throw new \RuntimeException($wizard->getErrorText());
}

$resultIds = $wizard->getResultData();
$dealId = (int)($resultIds[\CCrmOwnerType::DealName] ?? 0);
if ($dealId <= 0)
{
    throw new \RuntimeException('Конвертация не вернула ID сделки');
}
```

Привязка существующего контакта передается отдельным массивом:

```php
$contextData = [
    \CCrmOwnerType::ContactName => $existingContactId,
    'ENABLE_MERGE' => true,
    'USER_ID' => $userId,
    'MODE' => 'LINK',
];

if (!$wizard->execute($contextData))
{
    throw new \RuntimeException($wizard->getErrorText());
}
```

## Антипаттерны

### ❌ Повторный `execute()` сначала без контекста, затем с ним
**Почему плохо:** первый вызов уже создает объекты и связи, второй работает с частично измененным состоянием лида.
**Как надо:** выполнять один запуск с полным набором параметров и при ошибке проверять `getResultData()` и созданные связи.

### ❌ Ожидание, что `USER_ID` переключит права мастера
**Почему плохо:** ключ передается только связанным действиям, а мастер проверяет права текущего авторизованного пользователя.
**Как надо:** запускать конвертацию от пользователя, у которого есть права на изменение лида и контакта.

## Чек-лист

- [ ] Схема из `resolveByEntityID()` проверена и относится к повторному или успешному лиду?
- [ ] `execute()` вызывается один раз с полным набором параметров конвертации?
- [ ] Право изменить контакт проверено до запуска мастера?
- [ ] Результат `getResultData()` проверен по нужному типу объекта?
- [ ] Понятно, что `USER_ID` не переключает права мастера?

## Связанные разделы

- @docs/modules/crm/items/convert-lead.md — обычная конвертация лида.
- @docs/modules/crm/relations/manage-contacts.md — управление контактами сделки.
- @docs/modules/crm/stages/change-stage.md — смена стадии лида.
