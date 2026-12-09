---
title: "Управление контактами элемента CRM"
description: "bindContacts, unbindContacts и CONTACT_IDS: добавление контакта с сохранением остальных, смена основного контакта, полная замена набора и отвязка."
ai_summary: "bindContacts добавляет контакты к текущим и не дублирует уже привязанные. IS_PRIMARY задает основной контакт. CONTACT_IDS заменяет весь набор. Не записывайте один контакт в CONTACT_ID, если нужно сохранить остальные."
tags: [bitrix, crm, relations, contacts, bindcontacts]
---

# Управление контактами элемента CRM

## Описание

Связь меняйте на элементе-потомке через операцию изменения. Операция проверяет право изменить потомка. Если поле связи изменилось, она также проверяет право читать каждый элемент в этом поле, включая уже привязанные. После проверок операция сохраняет привязку, записывает привязку и отвязку в историю изменений CRM и отправляет события изменения элемента.

Загрузите потомка методом `getItem($id)` без второго аргумента `$fieldsToSelect`. Метод загрузит все поля, включая текущие привязки. Методы `bindContacts()` и `unbindContacts()` меняют набор относительно них.

Метод `bindContacts($contactBindings)` добавляет переданные контакты к текущим:

- новый контакт без `IS_PRIMARY` добавляется в набор, основной контакт не меняется;
- уже привязанный контакт не дублируется, а его привязка заменяется переданной;
- если передать уже привязанный основной контакт без `IS_PRIMARY`, основным станет другой контакт набора.

Чтобы сделать основным другой контакт, передайте в `bindContacts()` привязку с ключом `IS_PRIMARY`, равным `Y`. Если контакт еще не привязан, метод добавит его сразу основным.

Запись полного списка в `CONTACT_IDS` заменяет набор: контакты, которых нет в массиве, CRM отвяжет, а основным станет первый ID.

## Границы

- Покрывает: `bindContacts()`, `unbindContacts()`, `CONTACT_IDS`, `prepareEntityBindings()` и `IS_PRIMARY`.
- Не покрывает: чтение клиента элемента и компании контакта.
- Смежное — `@docs/modules/crm/relations/read-client.md`: чтение клиента; `@docs/modules/crm/relations/company-bindings.md`: компании контакта.

## Как выбрать

- Если контакт добавляется к текущим — `bindContacts()`; `CONTACT_IDS` только для полной замены набора.
- Если нужен другой основной контакт — передать привязку с `IS_PRIMARY => 'Y'`.

## Параметры

- `bindContacts($bindings)` — добавить или обновить привязки;
- `unbindContacts($bindings)` — отвязать переданные контакты;
- `CONTACT_IDS` — полная замена набора;
- `EntityBinding::prepareEntityBindings(\CCrmOwnerType::Contact, $ids)` — массив привязок из списка ID;
- `IS_PRIMARY => 'Y'` — основной контакт.

## Пример

Добавьте контакт с ID `456` к сделке с ID `123` от имени пользователя `$userId`.

```php
$deal = $dealFactory->getItem(123);
if ($deal === null)
{
    throw new \RuntimeException('Сделка не найдена');
}

$contactId = 456;
if (!in_array($contactId, $deal->getContactIds(), true))
{
    $deal->bindContacts(
        \Bitrix\Crm\Binding\EntityBinding::prepareEntityBindings(\CCrmOwnerType::Contact, [$contactId])
    );

    $context = (new \Bitrix\Crm\Service\Context())->setUserId($userId);
    $result = $dealFactory->getUpdateOperation($deal, $context)->launch();
    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }
}
```

Смена основного контакта:

```php
if ((int)$deal->getContactId() !== 456)
{
    $deal->bindContacts([
        ['CONTACT_ID' => 456, 'IS_PRIMARY' => 'Y'],
    ]);

    $context = (new \Bitrix\Crm\Service\Context())->setUserId($userId);
    $result = $dealFactory->getUpdateOperation($deal, $context)->launch();
}
```

## Антипаттерны

### ❌ Запись нового контакта в `CONTACT_ID`
**Почему плохо:** если контакт еще не привязан, запись `CONTACT_ID` заменит все привязки одним этим контактом.
**Как надо:** использовать `bindContacts()` для добавления и `CONTACT_IDS` только для полной замены.

### ❌ Передача пустого массива в `CONTACT_IDS` при неполных данных
**Почему плохо:** пустой массив отвяжет все контакты, даже если внешняя система просто не передала список.
**Как надо:** передавать пустой массив только как явный признак отсутствия контактов.

### ❌ Изменение привязок без полной загрузки элемента
**Почему плохо:** при ограниченном `select` набор привязок неполный, и операция может отвязать контакты, которых не было в объекте.
**Как надо:** загружать элемент через `getItem()` без ограничения полей.

## Чек-лист

- [ ] Элемент загружен через `getItem()` без ограничения полей?
- [ ] Для добавления используется `bindContacts()`, а не запись в `CONTACT_ID`?
- [ ] Пустой массив в `CONTACT_IDS` передан только как явный признак отсутствия контактов?
- [ ] Привязка сохранена операцией изменения с контекстом пользователя?
- [ ] Результат `launch()` проверен?

## Связанные разделы

- @docs/modules/crm/relations/read-client.md — чтение клиента элемента.
- @docs/modules/crm/relations/company-bindings.md — компании контакта.
- @docs/modules/crm/relations/relation-types.md — виды связей.
