---
title: "Сопоставление записей CRM и внешней системы"
description: "Поиск по ORIGINATOR_ID и ORIGIN_ID через getItems, ограничение выборки для поиска дублей, проверка дубля по email и XML_ID у смарт-процесса."
ai_summary: "Основной способ связи — внешний ключ в самом элементе. Поиск ведут через getItems без фильтра прав, иначе запись может быть не найдена и создан дубль. По email связывают только единственный контакт без ключа."
tags: [bitrix, crm, integration, originid, dedupe]
---

# Сопоставление записей CRM и внешней системы

## Описание

Перед записью код ищет элемент CRM, который уже соответствует записи учетной системы. Основной способ — внешний ключ, сохраненный в самом элементе. Поиск по email нужен только для контакта, который появился в CRM раньше обмена и еще не получил ключ.

У контакта и сделки есть строковые поля для связи с внешней системой: `ORIGINATOR_ID` — код внешней системы, которой принадлежит запись, и `ORIGIN_ID` — ID записи во внешней системе. Поля не показываются в карточке и принимают строку длиной до 255 символов. Более длинное значение обрезается без ошибки, и разные ключи с общим началом совпадут. Проверяйте длину ключа в коде приложения до записи.

CRM не проверяет уникальность пары `ORIGINATOR_ID` и `ORIGIN_ID`. Если два процесса одновременно не найдут запись и создадут ее, появится дубль. Запускайте импорт только из агента. Если нужна защита на уровне базы данных, храните соответствие ключей в собственной ORM-таблице с уникальным индексом.

Для поиска используйте метод фабрики `getItems()`, а не `getItemsFilteredByPermissions()`: выборка с учетом прав не вернет запись, которую пользователь обмена не может читать, и код создаст дубль. Операция все равно проверит права на запись при `launch()`.

## Параметры

- `ORIGINATOR_ID` — код внешней системы;
- `ORIGIN_ID` — ID записи во внешней системе;
- `XML_ID` — внешний ключ для смарт-процесса;
- `limit => 2` — достаточно, чтобы обнаружить дубль;
- `DuplicateCommunicationCriterion` — поиск по email.

## Пример

Функция `findByOrigin()` возвращает элемент с внешним ключом или `null`. Если ключ нашелся у нескольких элементов, функция останавливает обработку.

```php
function findByOrigin(Factory $factory, string $originId): ?Item
{
    $items = $factory->getItems([
        'filter' => [
            '=' . Item::FIELD_NAME_ORIGINATOR_ID => ORIGINATOR,
            '=' . Item::FIELD_NAME_ORIGIN_ID => $originId,
        ],
        'limit' => 2,
    ]);

    if (count($items) > 1)
    {
        throw new \DomainException('Несколько элементов с внешним ключом ' . $originId);
    }

    return $items[0] ?? null;
}
```

Поиск свободного контакта по email связывает запись автоматически, только если найден ровно один контакт и у него еще нет внешнего ключа:

```php
function findFreeContactIdByEmail(Factory $contactFactory, string $email): ?int
{
    $criterion = new DuplicateCommunicationCriterion(CommunicationType::EMAIL_NAME, $email);
    $duplicate = $criterion->find(CCrmOwnerType::Contact, 20);
    $candidateIds = $duplicate === null ? [] : $duplicate->getEntityIDsByType(CCrmOwnerType::Contact);
    if ($candidateIds === [])
    {
        return null;
    }

    $candidates = $contactFactory->getItems([
        'select' => [Item::FIELD_NAME_ID, Item::FIELD_NAME_ORIGIN_ID],
        'filter' => ['@ID' => $candidateIds],
    ]);

    if (count($candidates) !== 1 || (string)$candidates[0]->get(Item::FIELD_NAME_ORIGIN_ID) !== '')
    {
        throw new \DomainException('Нужна ручная проверка дубля контакта');
    }

    return $candidates[0]->getId();
}
```

## Антипаттерны

### ❌ Поиск внешнего ключа через выборку с учетом прав
**Почему плохо:** запись, недоступная пользователю обмена, не найдется, и импорт создаст дубль.
**Как надо:** искать через `getItems()` без фильтра прав, а права проверять операцией.

### ❌ Связывание по email при нескольких совпадениях
**Почему плохо:** один адрес может принадлежать нескольким людям или быть общим адресом отдела.
**Как надо:** связывать только единственный контакт без внешнего ключа, остальные случаи отправлять на ручной разбор.

### ❌ Ключ длиннее 255 символов
**Почему плохо:** значение обрежется без ошибки, и разные ключи с общим началом совпадут.
**Как надо:** проверять длину ключа до записи.

## Связанные разделы

- @docs/modules/crm/fields/communication-duplicates.md — поиск дублей.
- @docs/modules/crm/smart-processes/dynamic-items.md — внешний ключ смарт-процесса.
- @docs/modules/crm/integration/import-contact-deal.md — импорт записей.
