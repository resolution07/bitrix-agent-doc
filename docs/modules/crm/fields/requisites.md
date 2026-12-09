---
title: "Реквизиты клиента: чтение и права"
description: "Различие полей элемента, реквизитов, банковских реквизитов и адресов, выбор шаблона и чтение реквизитов компании или контакта через EntityRequisite."
ai_summary: "Реквизиты есть только у контакта и компании и не входят в поля Item. Читают их методами EntityRequisite::getList, EntityBankDetail::getList и RequisiteAddress::getListByOwner. Методы записи права не проверяют."
tags: [bitrix, crm, requisites, address, bankdetail]
---

# Реквизиты клиента: чтение и права

## Описание

Реквизиты есть только у контакта и компании. Они не входят в поля `Item` и не сохраняются операцией фабрики. Сначала определите, какой объект хранит нужное значение, затем прочитайте текущие данные и меняйте их через API этого объекта.

Каждый вид данных имеет своего владельца и свой класс.

| Данные | Владелец | Класс | Что учесть |
|---|---|---|---|
| Поля элемента | Контакт, компания или другой элемент CRM | Фабрика и операция | Операция проверяет права и обязательные поля |
| Реквизит | Контакт или компания | `Bitrix\Crm\EntityRequisite` | Набор полей `RQ_*` задает шаблон реквизита. Методы записи не проверяют права пользователя |
| Банковский реквизит | Реквизит | `Bitrix\Crm\EntityBankDetail` | Владельца задают тип `CCrmOwnerType::Requisite` и ID реквизита |
| Адрес | Реквизит | `Bitrix\Crm\RequisiteAddress` | Тип адреса задают константы `Bitrix\Crm\EntityAddressType`, например `Primary` или `Registered` |

У реквизита и банковского реквизита обязательно поле `NAME`. Передайте для реквизита ID шаблона `PRESET_ID`: без него реквизит сохранится с шаблоном `0`, то есть без страны и состава полей.

Методы выборки и записи вызывайте у объекта класса, который возвращает `getSingleInstance()`, например `EntityRequisite::getSingleInstance()->add($fields)`. У лида нет реквизитов: его адрес хранит класс `Bitrix\Crm\LeadAddress`.

## Границы

- Покрывает: различие полей элемента, реквизитов, банковских реквизитов и адресов, чтение через `EntityRequisite`.
- Не покрывает: создание, изменение и удаление реквизитов, проверку доступа к элементу.
- Смежное — `@docs/modules/crm/fields/requisites-write.md`: запись реквизитов; `@docs/modules/crm/permissions/check-access.md`: проверка доступа.

## Параметры

- `EntityRequisite::getList()` — параметры ORM `filter`, `select`, `order`, `limit`; отбор по `ENTITY_TYPE_ID` и `ENTITY_ID`;
- `EntityBankDetail::getList()` — отбор по `CCrmOwnerType::Requisite` и ID реквизита;
- `RequisiteAddress::getListByOwner(\CCrmOwnerType::Requisite, $requisiteId)` — адреса по типам.

## Пример

Получите реквизиты компании с ID `321` вместе с банковскими реквизитами и адресами.

```php
$companyId = 321;
$permissions = \Bitrix\Crm\Service\Container::getInstance()->getUserPermissions($userId);
if (!$permissions->item()->canRead(\CCrmOwnerType::Company, $companyId))
{
    throw new \RuntimeException('Нет права читать компанию');
}

$requisite = \Bitrix\Crm\EntityRequisite::getSingleInstance();
$bankDetail = \Bitrix\Crm\EntityBankDetail::getSingleInstance();

$requisites = [];
$requisiteRows = $requisite->getList([
    'filter' => [
        '=ENTITY_TYPE_ID' => \CCrmOwnerType::Company,
        '=ENTITY_ID' => $companyId,
    ],
    'select' => ['ID', 'NAME', 'PRESET_ID'],
    'order' => ['ID' => 'ASC'],
]);
while ($requisiteRow = $requisiteRows->fetch())
{
    $requisiteId = (int)$requisiteRow['ID'];

    $bankDetails = [];
    $bankDetailRows = $bankDetail->getList([
        'filter' => [
            '=ENTITY_TYPE_ID' => \CCrmOwnerType::Requisite,
            '=ENTITY_ID' => $requisiteId,
        ],
        'select' => ['ID', 'NAME', 'RQ_BANK_NAME'],
        'order' => ['ID' => 'ASC'],
    ]);
    while ($bankDetailRow = $bankDetailRows->fetch())
    {
        $bankDetails[] = $bankDetailRow;
    }

    $requisites[$requisiteId] = [
        'name' => $requisiteRow['NAME'],
        'presetId' => (int)$requisiteRow['PRESET_ID'],
        'bankDetails' => $bankDetails,
        'addresses' => \Bitrix\Crm\RequisiteAddress::getListByOwner(\CCrmOwnerType::Requisite, $requisiteId),
    ];
}
```

## Антипаттерны

### ❌ Запись реквизита без `PRESET_ID`
**Почему плохо:** реквизит сохранится с шаблоном `0`, без страны и состава полей, поэтому поля `RQ_*` будут недоступны.
**Как надо:** получать шаблон через `EntityRequisite::getDefaultPresetId()` или `EntityPreset::getActiveItemList()`.

### ❌ Проверка прав только через `check*PermissionOwnerEntity()`
**Почему плохо:** эти методы проверяют текущего пользователя окружения, а в фоновом коде автора и последнего изменившего API запишет как `0`.
**Как надо:** проверять права по владельцу через объект прав и явно задавать пользователя сценария.

## Чек-лист

- [ ] Определено, что значение хранится в реквизите, а не в поле `Item`?
- [ ] Для реквизита учтен обязательный `PRESET_ID`?
- [ ] Банковский реквизит привязан типом `CCrmOwnerType::Requisite` и ID реквизита?
- [ ] Для лида используется `LeadAddress`, а не `EntityRequisite`?
- [ ] Права проверены отдельно, так как методы записи их не проверяют?

## Связанные разделы

- @docs/modules/crm/fields/requisites-write.md — создание, изменение и удаление реквизитов.
- @docs/modules/crm/relations/client-requisite-link.md — привязка реквизита к сделке.
- @docs/modules/crm/permissions/check-access.md — проверка доступа.
