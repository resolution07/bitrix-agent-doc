---
title: "Настройка свойства: группы, варианты и связи"
description: "Создание группы и свойства через OrderPropsGroupTable и OrderPropsTable, варианты ENUM, связи с доставкой и оплатой и удаление настройки."
ai_summary: "Настройку создают через OrderPropsGroupTable::add() и OrderPropsTable::add() с обязательными PERSON_TYPE_ID, CODE, TYPE, ENTITY_TYPE. Варианты ENUM лежат в OrderPropsVariantTable, связи — в OrderPropsRelationTable. Перед удалением свойство деактивируют."
tags: [bitrix, sale, properties, settings, enum, relations]
---

# Настройка свойства: группы, варианты и связи

## Описание

Настройка определяет доступность, формат и роль свойства. Сначала свяжите свойство с типом плательщика, затем задайте группу, тип значения и дополнительные параметры.

Группы свойств объединяют поля в интерфейсе, например контактные данные отдельно от адреса доставки. Группа хранится в `OrderPropsGroupTable`, а свойство ссылается на нее через `PROPS_GROUP_ID`. Если коллекция уже создана, `getGroups()` возвращает её группы, а `getPropertiesByGroupId($groupId)` — значения выбранной группы.

Настройка принадлежит одному типу плательщика. Если одинаковое поле нужно физическому и юридическому лицу, создайте отдельную настройку для каждого типа и задайте обеим одинаковый символьный код.

## Границы

- Покрывает: `OrderPropsGroupTable::add()`, `OrderPropsTable::add()`, `OrderPropsVariantTable`, `OrderPropsRelationTable` и удаление настройки.
- Не покрывает: заполнение значений в заказе и форматы значений.
- Смежное — `@docs/modules/sale/properties/overview.md` и `@docs/modules/sale/properties/value-types.md`.

## Как выбрать

- Одинаковые поля нужны двум типам плательщика — отдельные настройки с общим кодом.
- Свойство больше не нужно — сначала деактивировать, затем удалять.

## Параметры

`OrderPropsTable::add()` принимает:

- `PERSON_TYPE_ID` — идентификатор типа плательщика;
- `PROPS_GROUP_ID` — идентификатор группы;
- `NAME` — название свойства;
- `CODE` — символьный код;
- `TYPE` — тип значения;
- `ENTITY_TYPE` — для свойства заказа `ORDER` (`Registry::ENTITY_ORDER`);
- `ENTITY_REGISTRY_TYPE` — `Registry::REGISTRY_TYPE_ORDER`;
- `ACTIVE`, `REQUIRED`, `MULTIPLE` — строки `Y` или `N`;
- `SORT` — целое число;
- `DEFAULT_VALUE` — значение, соответствующее типу;
- `SETTINGS` — параметры обработчика типа.

`OrderPropsVariantTable::add()` принимает `ORDER_PROPS_ID`, `NAME`, `VALUE`, `SORT`. В значение заказа передавайте не `ID`, а стабильный код из поля `VALUE`; внутри одного свойства значения уникальны.

`OrderPropsRelationTable` связывает свойство с платежной системой или доставкой: `ENTITY_TYPE` — `P` (платежная система), `D` (доставка), `L` (лендинг), `T` (торговая платформа), `ENTITY_ID` — идентификатор настройки, а не объекта заказа.

## Пример

```php
use Bitrix\Main\Loader;
use Bitrix\Sale\Internals\OrderPropsGroupTable;
use Bitrix\Sale\Internals\OrderPropsTable;
use Bitrix\Sale\Registry;

if (!Loader::includeModule('sale'))
{
    throw new \RuntimeException('Модуль sale не установлен');
}

$personTypeId = 1;
$groupCode = 'CONTACTS';
$propertyCode = 'LOYALTY_NUMBER';

$group = OrderPropsGroupTable::getList([
    'select' => ['ID'],
    'filter' => [
        '=PERSON_TYPE_ID' => $personTypeId,
        '=CODE' => $groupCode,
    ],
    'limit' => 1,
])->fetch();

if ($group)
{
    $propertyGroupId = (int)$group['ID'];
}
else
{
    $groupResult = OrderPropsGroupTable::add([
        'PERSON_TYPE_ID' => $personTypeId,
        'NAME' => 'Контактные данные',
        'CODE' => $groupCode,
        'SORT' => 100,
    ]);

    if (!$groupResult->isSuccess())
    {
        throw new \RuntimeException(
            implode('; ', $groupResult->getErrorMessages())
        );
    }

    $propertyGroupId = (int)$groupResult->getId();
}

$propertyResult = OrderPropsTable::add([
    'PERSON_TYPE_ID' => $personTypeId,
    'PROPS_GROUP_ID' => $propertyGroupId,
    'NAME' => 'Номер карты лояльности',
    'CODE' => $propertyCode,
    'TYPE' => 'STRING',
    'REQUIRED' => 'N',
    'MULTIPLE' => 'N',
    'ACTIVE' => 'Y',
    'SORT' => 500,
    'ENTITY_REGISTRY_TYPE' => Registry::REGISTRY_TYPE_ORDER,
    'ENTITY_TYPE' => Registry::ENTITY_ORDER,
]);

if (!$propertyResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $propertyResult->getErrorMessages())
    );
}

$propertyId = (int)$propertyResult->getId();
```

Чтобы не создать дубли, найдите группу и свойство по кодам и добавляйте только отсутствующие записи. После создания повторно прочитайте настройку через `OrderPropsTable::getRow()` и проверьте `TYPE`, `PROPS_GROUP_ID`, `REQUIRED`, `MULTIPLE` и `ACTIVE`.

Связи ограничивают показ свойства в форме: свойство без связей показывается всегда, при нескольких связях — когда выбран хотя бы один из указанных критериев. К свойству с флагом `IS_LOCATION` связи не применяются.

## Антипаттерны

### ❌ Вызов `OrderPropsTable::add()` в коде оформления заказа
**Почему плохо:** настройка создается при каждом заказе, появляются дубли и меняется структура формы.
**Как надо:** получать готовое свойство из `PropertyValueCollection`.

### ❌ Перенос идентификаторов настроек между проектами
**Почему плохо:** у каждого проекта собственные типы плательщиков, группы и свойства, идентификаторы не совпадут.
**Как надо:** сопоставлять по символьному коду и типу плательщика.

### ❌ Физическое удаление свойства без анализа зависимостей
**Почему плохо:** сохраненные заказы, профили покупателей, отчеты и интеграции могут ссылаться на идентификатор или код настройки.
**Как надо:** сначала деактивировать настройку, проверить зависимости, затем удалять `OrderPropsTable::delete()`.

### ❌ Использование `ID` варианта `ENUM` как значения свойства
**Почему плохо:** идентификатор строки нестабилен между средами, а значение должно быть кодом `VALUE`.
**Как надо:** передавать в заказ `VALUE` выбранного варианта.

## Чек-лист

- [ ] Настройка создается один раз, без дублей при каждом заказе?
- [ ] Обязательные поля `PERSON_TYPE_ID`, `CODE`, `TYPE`, `ENTITY_TYPE` заданы?
- [ ] Для `ENUM` в заказ передается `VALUE`, а не `ID`?
- [ ] Типы связей `P`, `D`, `L`, `T` указаны верно?
- [ ] Перед удалением настройка деактивирована и зависимости проверены?

## Связанные разделы

- @docs/modules/sale/properties/overview.md — уровни настройки и значения.
- @docs/modules/sale/properties/value-types.md — заполнение `ENUM` и множественных значений.
- @docs/modules/sale/properties/fill-new-order.md — заполнение свойств нового заказа.
