---
title: "Группы и свойства заказа"
description: "Создание группы свойств и свойств заказа для типа плательщика: e-mail, телефон, адрес, обязательность и служебные флаги."
ai_summary: "Свойства привязывают к группе через PROPS_GROUP_ID. Группу и свойство создают через OrderPropsGroupTable и OrderPropsTable, находя существующие записи по CODE внутри типа плательщика. Флаги IS_EMAIL, IS_PHONE, IS_ADDRESS задают роль."
tags: [bitrix, sale, settings, properties, orderprops, persontype]
---

# Группы и свойства заказа

## Описание

Свойства заказа нужно привязать к группе. Группа помогает разделить контактные данные, адрес доставки, реквизиты юридического лица и служебные поля.

Создайте группу через `\Bitrix\Sale\Internals\OrderPropsGroupTable::add()`. Перед созданием найдите группу по коду внутри нужного типа плательщика. В метод передайте `PERSON_TYPE_ID`, `NAME` и `CODE`.

Свойства заказа хранят контактные, адресные и служебные данные оформления: телефон, e-mail, адрес доставки, ИНН, комментарии. Набор свойств зависит от типа плательщика. Не смешивайте свойства заказа с товарными свойствами: первые относятся к оформлению в `sale`, вторые — к `iblock` и `catalog`.

## Границы

- Покрывает: `OrderPropsGroupTable::add()`, `OrderPropsTable::add()`, `PROPS_GROUP_ID` и флаги `IS_EMAIL`, `IS_PHONE`, `IS_ADDRESS`.
- Не покрывает: создание типа плательщика и заполнение значений свойств.
- Смежное — `@docs/modules/sale/settings/person-types.md`, `@docs/modules/sale/orders/update/change-customer.md`.

## Как выбрать

- Адрес проверяется службой доставки — задать `IS_ADDRESS` и `IS_ADDRESS_TO`.
- Адрес нужен как местоположение — использовать свойство типа `LOCATION`.
- Группа свойств уже есть — найти ее по `CODE` внутри типа плательщика.

## Параметры

Поля свойства заказа:

- `PERSON_TYPE_ID` — тип плательщика, для которого создается свойство.
- `PROPS_GROUP_ID` — группа свойств.
- `NAME` — название в форме заказа и интерфейсе.
- `CODE` — символьный код для поиска свойства в коде.
- `TYPE` — тип значения, в примерах `STRING`.
- `REQUIRED` — обязательность заполнения, `Y` делает свойство обязательным.
- `ENTITY_REGISTRY_TYPE` — область применения, для заказов `Registry::REGISTRY_TYPE_ORDER`.
- `IS_EMAIL`, `IS_PHONE`, `IS_ADDRESS`, `IS_ADDRESS_TO`, `IS_FILTERED` — служебные флаги роли свойства.

## Пример

```php
$propertyGroupCode = 'CONTACTS';
$propertyGroup = \Bitrix\Sale\Internals\OrderPropsGroupTable::getList([
    'select' => ['ID'],
    'filter' => [
        '=PERSON_TYPE_ID' => $personTypeId,
        '=CODE' => $propertyGroupCode,
    ],
    'limit' => 1,
])->fetch();

if ($propertyGroup)
{
    $propertyGroupId = (int)$propertyGroup['ID'];
}
else
{
    $result = \Bitrix\Sale\Internals\OrderPropsGroupTable::add([
        'PERSON_TYPE_ID' => $personTypeId,
        'NAME' => 'Контактные данные',
        'CODE' => $propertyGroupCode,
        'SORT' => 100,
    ]);

    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }

    $propertyGroupId = (int)$result->getId();
}
```

Свойство e-mail:

```php
$emailProperty = \Bitrix\Sale\Internals\OrderPropsTable::getList([
    'select' => ['ID'],
    'filter' => [
        '=PERSON_TYPE_ID' => $personTypeId,
        '=CODE' => 'EMAIL',
    ],
    'limit' => 1,
])->fetch();

if (!$emailProperty)
{
    $result = \Bitrix\Sale\Internals\OrderPropsTable::add([
        'PERSON_TYPE_ID' => $personTypeId,
        'PROPS_GROUP_ID' => $propertyGroupId,
        'NAME' => 'Email',
        'CODE' => 'EMAIL',
        'TYPE' => 'STRING',
        'REQUIRED' => 'Y',
        'ACTIVE' => 'Y',
        'SORT' => 100,
        'IS_EMAIL' => 'Y',
        'IS_FILTERED' => 'Y',
        'ENTITY_REGISTRY_TYPE' => \Bitrix\Sale\Registry::REGISTRY_TYPE_ORDER,
    ]);

    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }
}
```

Телефон создают отдельным свойством с флагом `IS_PHONE`, адрес — с `IS_ADDRESS` и `IS_ADDRESS_TO`. Для заказа юридического лица добавляют название компании, ИНН, адрес и контактное лицо.

## Антипаттерны

### ❌ Создание свойства без группы
**Почему плохо:** `PROPS_GROUP_ID` обязателен, и свойство не появится в форме оформления.
**Как надо:** сначала создать или найти группу внутри типа плательщика.

### ❌ Свойство адреса без адресных флагов
**Почему плохо:** служба доставки не сможет проверить ограничения и рассчитать стоимость по адресу.
**Как надо:** задать `IS_ADDRESS` и `IS_ADDRESS_TO` либо использовать свойство типа `LOCATION`.

## Чек-лист

- [ ] Свойство создается с заполненным `PROPS_GROUP_ID`?
- [ ] Группа ищется по `CODE` внутри `PERSON_TYPE_ID`?
- [ ] У свойства адреса заданы `IS_ADDRESS` и `IS_ADDRESS_TO`?
- [ ] Указан ли `ENTITY_REGISTRY_TYPE = REGISTRY_TYPE_ORDER`?
- [ ] Свойства заказа не смешаны с товарными свойствами инфоблока?

## Связанные разделы

- @docs/modules/sale/architecture/order-properties.md — типы и флаги свойств.
- @docs/modules/sale/settings/person-types.md — тип плательщика.
- @docs/modules/sale/orders/update/change-customer.md — заполнение значений.
