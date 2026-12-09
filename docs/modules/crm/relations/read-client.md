---
title: "Чтение клиента элемента CRM"
description: "getCompanyId, getContactIds, getContactBindings и основной контакт через EntityBinding::getPrimaryEntityID, а также права на связанные записи."
ai_summary: "Элемент, загруженный без select, содержит компанию и привязки контактов. Основной контакт определяют по IS_PRIMARY через EntityBinding::getPrimaryEntityID. Право читать сделку не дает права читать ее клиента."
tags: [bitrix, crm, relations, client, contacts, company]
---

# Чтение клиента элемента CRM

## Описание

Связанные элементы находят тремя способами. Поля элемента хранят его клиента и родителя. Фильтр фабрики находит потомков конкретного клиента или родителя. Объект `RelationManager` собирает связанные элементы всех типов.

Метод `getItemsFilteredByPermissions()` загружает элемент со всеми полями, если параметр `select` не задан. Такой элемент содержит компанию, привязки контактов и родительские поля. Методы элемента возвращают значения этих полей:

- `getCompanyId()` — ID компании, а если компания не выбрана — `0` или `null`;
- `getContactIds()` — массив ID всех контактов;
- `getContactBindings()` — массив привязок контактов с ключами `CONTACT_ID`, `SORT`, `ROLE_ID` и признаком `IS_PRIMARY`;
- `get(ParentFieldManager::getParentFieldName($parentEntityTypeId))` — ID родителя указанного типа или `null`.

Основным считается контакт с `IS_PRIMARY`, равным `Y`. Метод `EntityBinding::getPrimaryEntityID()` возвращает ID такого контакта. Если признак не задан, метод возвращает ID первой привязки, а для пустого набора — `0`.

Право читать сделку не дает права читать ее клиента. Перед выводом данных контакта или компании отберите их отдельной выборкой с учетом прав.

## Границы

- Покрывает: `getCompanyId()`, `getContactIds()`, `getContactBindings()`, `getPrimaryEntityID()` и чтение родителя.
- Не покрывает: изменение контактов элемента и виды связей.
- Смежное — `@docs/modules/crm/relations/manage-contacts.md`: изменение контактов; `@docs/modules/crm/relations/relation-types.md`: виды связей.

## Параметры

- `getCompanyId()` — ID компании клиента;
- `getContactIds()` — все контакты элемента;
- `getContactBindings()` — привязки с `IS_PRIMARY`;
- `EntityBinding::getPrimaryEntityID(\CCrmOwnerType::Contact, $bindings)` — основной контакт.

## Пример

Получите компанию, основной и все контакты сделки с ID `123`, доступной пользователю `$userId`, а затем подписи только доступных контактов.

```php
$container = \Bitrix\Crm\Service\Container::getInstance();
$dealFactory = $container->getFactory(\CCrmOwnerType::Deal);
$contactFactory = $container->getFactory(\CCrmOwnerType::Contact);
if ($dealFactory === null || $contactFactory === null)
{
    throw new \RuntimeException('Фабрики CRM недоступны');
}

$deals = $dealFactory->getItemsFilteredByPermissions([
    'filter' => ['=ID' => 123],
], $userId);
$deal = $deals[0] ?? null;
if ($deal === null)
{
    throw new \RuntimeException('Сделка не найдена или недоступна');
}

$companyId = (int)$deal->getCompanyId();
$contactIds = $deal->getContactIds();
$primaryContactId = \Bitrix\Crm\Binding\EntityBinding::getPrimaryEntityID(
    \CCrmOwnerType::Contact,
    $deal->getContactBindings()
);

$contactTitles = [];
if ($contactIds !== [])
{
    $contacts = $contactFactory->getItemsFilteredByPermissions([
        'filter' => ['@ID' => $contactIds],
    ], $userId);
    foreach ($contacts as $contact)
    {
        $contactTitles[$contact->getId()] = $contact->getHeading();
    }
}
```

Недоступные пользователю контакты не попадут в `$contactTitles`, хотя их ID есть в `$contactIds`. Подпись элемента возвращает метод `getHeading()`.

## Антипаттерны

### ❌ Вывод контактов сделки без отдельной проверки прав
**Почему плохо:** доступ к сделке не распространяется на связанный контакт, поэтому в интерфейс попадут чужие данные.
**Как надо:** отбирать связанные элементы через `getItemsFilteredByPermissions()`.

### ❌ Определение основного контакта по порядку массива
**Почему плохо:** порядок может измениться, а основной контакт задает признак `IS_PRIMARY`.
**Как надо:** использовать `getPrimaryEntityID()` или `getContactBindings()`.

## Чек-лист

- [ ] Элемент загружен без `select`, чтобы получить привязки?
- [ ] Основной контакт определен через `getPrimaryEntityID()`, а не по порядку массива?
- [ ] Связанные контакт и компания отобраны с учетом прав?
- [ ] Значение компании проверено на `0` и `null`?
- [ ] Подписи получены через `getHeading()` у доступных записей?

## Связанные разделы

- @docs/modules/crm/relations/manage-contacts.md — изменение контактов.
- @docs/modules/crm/relations/relation-types.md — виды связей.
- @docs/modules/crm/permissions/read-filtered.md — отбор доступных записей.
