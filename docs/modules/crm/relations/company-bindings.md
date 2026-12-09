---
title: "Компании контакта и компания элемента"
description: "Поле COMPANY_ID у сделки и набор COMPANY_BINDINGS у контакта: смена компании клиента, добавление компании без потери остальных и типичная ошибка с bindContacts."
ai_summary: "Сделка, лид, предложение, счет и смарт-процесс хранят одну компанию в COMPANY_ID. У контакта несколько компаний хранит COMPANY_BINDINGS. Связь «компания — контакт» меняют со стороны контакта."
tags: [bitrix, crm, relations, company, bindings]
---

# Компании контакта и компания элемента

## Описание

Сделка, лид, коммерческое предложение, счет и смарт-процесс с клиентом хранят одну компанию в поле `COMPANY_ID`. Новое значение заменяет прежнюю компанию, контакты при этом не меняются.

У контакта может быть несколько компаний. Их набор хранит поле `COMPANY_BINDINGS` с ключами `COMPANY_ID`, `SORT`, `ROLE_ID` и `IS_PRIMARY`. Связь «компания — контакт» меняйте со стороны контакта. Не привязывайте контакты методом `bindContacts()` компании: при сохранении компания записывает свой ID в поле `COMPANY_ID` своих контактов, а признак `IS_PRIMARY` в их привязках не меняет. У контакта с несколькими компаниями основная компания в `COMPANY_ID` и в `COMPANY_BINDINGS` перестанет совпадать.

Отдельных методов добавления компаний у `Item` нет. Прочитайте текущие привязки, добавьте новую и запишите полный набор обратно. Метод `EntityBinding::prepareEntityIDs(\CCrmOwnerType::Company, $bindings)` возвращает ID компаний из привязок и помогает проверить, не привязана ли компания уже. Если в наборе нет привязки с `IS_PRIMARY`, равным `Y`, основной станет первая компания.

Поле `COMPANY_IDS` принимает простой массив ID. Запись в него заменяет набор, и основной становится первая компания массива.

## Границы

- Покрывает: `COMPANY_ID` элемента, `COMPANY_BINDINGS` контакта, `COMPANY_IDS`, `prepareEntityIDs()` и смену компании.
- Не покрывает: привязку реквизита и управление контактами элемента.
- Смежное — `@docs/modules/crm/relations/client-requisite-link.md`: реквизит клиента; `@docs/modules/crm/relations/manage-contacts.md`: контакты элемента.

## Как выбрать

- Если у элемента одна компания — `COMPANY_ID`; если у контакта несколько — `COMPANY_BINDINGS`.
- Если компания добавляется без потери остальных — дополнять `COMPANY_BINDINGS`, а не писать `COMPANY_IDS`.

## Параметры

- `COMPANY_ID` — одна компания у элемента с клиентом;
- `COMPANY_BINDINGS` — набор компаний контакта;
- `COMPANY_IDS` — простой массив ID с заменой набора;
- `prepareEntityIDs(\CCrmOwnerType::Company, $bindings)` — ID компаний из привязок.

## Пример

Привяжите компанию с ID `321` к сделке `$deal`.

```php
if ((int)$deal->getCompanyId() !== 321)
{
    $deal->set(\Bitrix\Crm\Item::FIELD_NAME_COMPANY_ID, 321);

    $context = (new \Bitrix\Crm\Service\Context())->setUserId($userId);
    $result = $dealFactory->getUpdateOperation($deal, $context)->launch();
    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }
}
```

Добавьте компанию к контакту, сохранив прежние:

```php
$bindings = $contact->get(\Bitrix\Crm\Item\Contact::FIELD_NAME_COMPANY_BINDINGS);
$companyIds = \Bitrix\Crm\Binding\EntityBinding::prepareEntityIDs(\CCrmOwnerType::Company, $bindings);
if (!in_array(321, $companyIds, true))
{
    $bindings[] = ['COMPANY_ID' => 321];
    $contact->set(\Bitrix\Crm\Item\Contact::FIELD_NAME_COMPANY_BINDINGS, $bindings);

    $context = (new \Bitrix\Crm\Service\Context())->setUserId($userId);
    $result = $contactFactory->getUpdateOperation($contact, $context)->launch();
}
```

## Антипаттерны

### ❌ Привязка контактов через `bindContacts()` компании
**Почему плохо:** признак `IS_PRIMARY` в привязках контакта не меняется, и основная компания в `COMPANY_ID` расходится с `COMPANY_BINDINGS`.
**Как надо:** добавлять компанию в `COMPANY_BINDINGS` самого контакта.

### ❌ Запись в `COMPANY_IDS` при частичном обновлении
**Почему плохо:** поле заменяет весь набор, поэтому непереданные компании будут отвязаны.
**Как надо:** для добавления читать `COMPANY_BINDINGS` и дополнять набор.

### ❌ Смена компании без проверки привязки реквизита
**Почему плохо:** клиентом считается компания элемента, поэтому прежний реквизит может перестать принадлежать клиенту.
**Как надо:** после смены компании проверить привязку через `EntityLink::checkConsistence()`.

## Чек-лист

- [ ] Связь «компания — контакт» изменяется со стороны контакта?
- [ ] Перед добавлением прочитан текущий `COMPANY_BINDINGS`?
- [ ] `COMPANY_IDS` не используется при частичном обновлении?
- [ ] Признак `IS_PRIMARY` задан явно, если нужна основная компания?
- [ ] После смены компании проверена привязка реквизита?

## Связанные разделы

- @docs/modules/crm/relations/client-requisite-link.md — привязка реквизита клиента.
- @docs/modules/crm/relations/manage-contacts.md — контакты элемента.
- @docs/modules/crm/architecture/type-fields.md — поля контакта и компании.
