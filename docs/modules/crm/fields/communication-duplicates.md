---
title: "Поиск дублей по телефону и email"
description: "DuplicateCommunicationCriterion: нормализация значения, поиск по индексу дубликатов среди лидов, контактов и компаний и отбор доступных записей."
ai_summary: "Критерий ищет элементы с тем же телефоном или email по индексу дубликатов. Значение нормализуется: телефон приводится к цифрам, email — к нижнему регистру. Поиск не учитывает права пользователя."
tags: [bitrix, crm, duplicates, email, phone, integrity]
---

# Поиск дублей по телефону и email

## Описание

Класс `Bitrix\Crm\Integrity\DuplicateCommunicationCriterion` ищет элементы с тем же телефоном или email по индексу дубликатов. Тот же поиск находит клиента по входящему телефону или email. Операции создания и изменения обновляют этот индекс.

Перед поиском класс нормализует значение. Номер телефона класс приводит к цифрам в международном формате без добавочного номера. У email класс убирает пробелы по краям и приводит его к нижнему регистру.

Конструктор принимает тип способа связи и значение. Для типа используйте константы `Bitrix\Crm\CommunicationType::PHONE_NAME` и `CommunicationType::EMAIL_NAME`. Метод `find($entityTypeId, $limit)` возвращает объект `Duplicate` или `null`, если совпадений нет. Чтобы искать сразу среди лидов, контактов и компаний, передайте тип `\CCrmOwnerType::Undefined`. Метод `getEntityIDsByType()` объекта `Duplicate` возвращает ID найденных элементов одного типа.

Поиск не учитывает права пользователя. Перед показом совпадений отберите из найденных ID доступные элементы.

## Границы

- Покрывает: `DuplicateCommunicationCriterion`, нормализацию телефона и email, поиск по индексу дублей, `getEntityIDsByType()`.
- Не покрывает: изменение способов связи и сопоставление записей при обмене.
- Смежное — `@docs/modules/crm/fields/fm-modify.md`: добавление способов связи; `@docs/modules/crm/permissions/read-filtered.md`: отбор доступных записей.

## Как выбрать

- Если нужны дубли одного типа — передать `entityTypeId` в `find()`.
- Если нужны дубли среди лидов, контактов и компаний — `\CCrmOwnerType::Undefined`.

## Параметры

- тип способа связи — `CommunicationType::EMAIL_NAME` или `CommunicationType::PHONE_NAME`;
- `$value` — телефон или email для поиска;
- `$entityTypeId` — тип поиска или `\CCrmOwnerType::Undefined`;
- `$limit` — максимальное число совпадений;
- `getEntityIDsByType($entityTypeId)` — ID найденных элементов.

## Пример

Найдите другие контакты с адресом `$newEmail`, доступные пользователю `$userId`.

```php
$criterion = new \Bitrix\Crm\Integrity\DuplicateCommunicationCriterion(
    \Bitrix\Crm\CommunicationType::EMAIL_NAME,
    $newEmail
);
$duplicate = $criterion->find(\CCrmOwnerType::Contact, 20);

$duplicateIds = $duplicate === null ? [] : $duplicate->getEntityIDsByType(\CCrmOwnerType::Contact);
$duplicateIds = array_values(array_diff($duplicateIds, [$contactId]));

$duplicateContacts = $duplicateIds === [] ? [] : $contactFactory->getItemsFilteredByPermissions([
    'select' => [\Bitrix\Crm\Item::FIELD_NAME_ID],
    'filter' => ['@ID' => $duplicateIds],
], $userId);
```

Массив `$duplicateContacts` содержит доступные пользователю контакты с тем же email, кроме текущего. Поиск возвращает не больше 20 совпадений, включая текущий контакт.

## Антипаттерны

### ❌ Автоматическое слияние по совпадению способа связи
**Почему плохо:** совпадение email или телефона не доказывает, что это тот же клиент: адрес может быть общим для отдела.
**Как надо:** принимать решение о слиянии по правилам приложения или по внешнему ключу записи.

### ❌ Показ совпадений без проверки прав
**Почему плохо:** поиск по индексу не фильтрует записи по правам, поэтому пользователь увидит недоступные элементы.
**Как надо:** отбирать найденные ID через `getItemsFilteredByPermissions()`.

## Чек-лист

- [ ] Значение нормализовано до поиска?
- [ ] Для показа совпадений применен `getItemsFilteredByPermissions()`?
- [ ] Поиск ограничен параметром `$limit`?
- [ ] Совпадение email не трактуется как доказательство одного клиента?

## Связанные разделы

- @docs/modules/crm/fields/fm-modify.md — добавление способов связи.
- @docs/modules/crm/integration/match-records.md — сопоставление записей при обмене.
- @docs/modules/crm/permissions/read-filtered.md — отбор доступных записей.
