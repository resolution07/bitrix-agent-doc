---
title: "Привязка реквизита клиента к элементу"
description: "EntityLink: чтение привязки, проверка соответствия реквизита клиенту и запись через checkConsistence и register, а также снятие привязки."
ai_summary: "Сделка, предложение, счет и смарт-процесс хранят выбранный реквизит в отдельной привязке EntityLink. register не проверяет права и соответствие, поэтому перед записью вызывают checkConsistence. Клиент — компания элемента или основной контакт."
tags: [bitrix, crm, relations, requisite, entitylink]
---

# Привязка реквизита клиента к элементу

## Описание

Сделка, коммерческое предложение, счет и смарт-процесс хранят выбранный реквизит и банковский реквизит клиента и собственной компании в отдельной привязке. Класс `Bitrix\Crm\Requisite\EntityLink` читает и записывает эту привязку. Операция элемента ее не меняет.

Клиентом для привязки CRM считает компанию элемента. Если компании нет, клиентом становится основной контакт. Поэтому после смены компании или основного контакта прежний реквизит может перестать принадлежать клиенту.

Методы класса выполняют три действия:

- `getByEntity($entityTypeId, $entityId)` — возвращает массив с ключами `REQUISITE_ID`, `BANK_DETAIL_ID`, `MC_REQUISITE_ID`, `MC_BANK_DETAIL_ID` или `null`, если привязки нет;
- `checkConsistence($entityTypeId, $entityId, $requisiteId, $bankDetailId, $mcRequisiteId, $mcBankDetailId)` — проверяет, что реквизит принадлежит клиенту элемента, банковский реквизит — этому реквизиту, а реквизит своей компании — компании из `MYCOMPANY_ID`, и выбрасывает `Bitrix\Main\SystemException` при несовпадении;
- `register($entityTypeId, $entityId, $requisiteId, $bankDetailId, $mcRequisiteId, $mcBankDetailId)` — записывает привязку или заменяет существующую.

Метод `register()` не проверяет права и соответствие реквизита клиенту. Значение `0` в аргументе означает, что реквизит этого вида не выбран.

## Границы

- Покрывает: `EntityLink::getByEntity()`, `checkConsistence()`, `register()`, `unregister()` и определение клиента элемента.
- Не покрывает: чтение реквизитов и права на них, смену компании элемента.
- Смежное — `@docs/modules/crm/fields/requisites.md`: реквизиты и права; `@docs/modules/crm/relations/company-bindings.md`: смена компании.

## Как выбрать

- Если после смены клиента `checkConsistence()` вернул ошибку — привязывать реквизит нового клиента или снимать привязку.

## Параметры

- `getByEntity($entityTypeId, $entityId)` — текущая привязка;
- `checkConsistence(...)` — валидация принадлежности;
- `register(...)` — запись привязки;
- `unregister($entityTypeId, $entityId)` — удаление привязки.

## Пример

Привяжите к сделке с ID `123` реквизит клиента с ID `55` и его банковский реквизит с ID `66` от имени пользователя `$userId`. Реквизиты своей компании не выбраны.

```php
$dealId = 123;
$permissions = \Bitrix\Crm\Service\Container::getInstance()->getUserPermissions($userId);
if (!$permissions->item()->canUpdate(\CCrmOwnerType::Deal, $dealId))
{
    throw new \RuntimeException('Нет права изменить сделку');
}

try
{
    \Bitrix\Crm\Requisite\EntityLink::checkConsistence(\CCrmOwnerType::Deal, $dealId, 55, 66, 0, 0);
    \Bitrix\Crm\Requisite\EntityLink::register(\CCrmOwnerType::Deal, $dealId, 55, 66, 0, 0);
}
catch (\Bitrix\Main\SystemException $exception)
{
    throw new \RuntimeException('Реквизит не подходит для сделки: ' . $exception->getMessage());
}

$link = \Bitrix\Crm\Requisite\EntityLink::getByEntity(\CCrmOwnerType::Deal, $dealId);
```

Массив `$link` содержит `REQUISITE_ID`, равный `55`, и `BANK_DETAIL_ID`, равный `66`. Метод `getByEntity()` возвращает ID строками, поэтому перед сравнением приведите их к целому числу, например `(int)$link['REQUISITE_ID']`.

## Антипаттерны

### ❌ `register()` без `checkConsistence()`
**Почему плохо:** метод не проверяет ни права, ни принадлежность реквизита клиенту, поэтому к сделке можно привязать чужой реквизит.
**Как надо:** проверять право изменить элемент и вызывать `checkConsistence()` перед записью.

### ❌ Проверка привязки после смены клиента только по ID
**Почему плохо:** после смены компании или основного контакта прежний реквизит может принадлежать другому клиенту.
**Как надо:** получить текущие ID через `getByEntity()` и передать их в `checkConsistence()`, при ошибке зарегистрировать реквизит нового клиента или снять привязку.

## Чек-лист

- [ ] Право изменить элемент проверено до `register()`?
- [ ] `checkConsistence()` вызван перед записью?
- [ ] Невыбранный реквизит передан как `0`?
- [ ] ID из `getByEntity()` приведены к целому перед сравнением?
- [ ] Привязка проверена после смены компании или контакта?

## Связанные разделы

- @docs/modules/crm/fields/requisites.md — чтение реквизитов и права.
- @docs/modules/crm/relations/company-bindings.md — смена компании.
- @docs/modules/crm/permissions/check-access.md — проверка доступа.
