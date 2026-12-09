---
title: "Создание типа плательщика"
description: "Создание типа плательщика через PersonTypeTable, привязка к сайту через PersonTypeSiteTable и проверка списка PersonType::load."
ai_summary: "Тип плательщика определяет набор свойств, ограничения оплат и доставок. Его создают через PersonTypeTable::add(), затем привязывают к сайту через PersonTypeSiteTable. Без привязки PersonType::load() не вернет тип."
tags: [bitrix, sale, persontype, settings, site, orm]
---

# Создание типа плательщика

## Описание

Тип плательщика определяет набор свойств заказа, ограничения оплат и доставок, бизнес-смыслы платежных документов. Для физического и юридического лица обычно создают разные типы плательщиков.

Создайте тип плательщика через `\Bitrix\Sale\Internals\PersonTypeTable::add()`. Перед созданием проверьте, нет ли типа плательщика с таким кодом. После создания привяжите тип к сайту через `\Bitrix\Sale\Internals\PersonTypeSiteTable`.

## Границы

- Покрывает: `PersonTypeTable::add()`, `PersonTypeSiteTable`, `PersonType::load()`, поля `CODE`, `ACTIVE` и `ENTITY_REGISTRY_TYPE`.
- Не покрывает: свойства заказа и назначение типа плательщика в заказе.
- Смежное — `@docs/modules/sale/settings/order-properties-setup.md`, `@docs/modules/sale/orders/create/build-order.md`.

## Параметры

Поля типа плательщика:

- `LID` — сайт, для которого создается тип плательщика.
- `NAME` — название в административном интерфейсе.
- `CODE` — код типа плательщика; используйте его, чтобы повторно найти настройку.
- `SORT` — порядок показа в списках.
- `ACTIVE` — активность, значение `Y` включает тип.
- `ENTITY_REGISTRY_TYPE` — область применения; для заказов передайте `\Bitrix\Sale\Registry::REGISTRY_TYPE_ORDER`.

Для привязки передайте `PERSON_TYPE_ID` и `SITE_ID`.

## Пример

```php
$personTypeCode = 'PERSON';
$personType = \Bitrix\Sale\Internals\PersonTypeTable::getList([
    'select' => ['ID'],
    'filter' => [
        '=CODE' => $personTypeCode,
        '=ENTITY_REGISTRY_TYPE' => \Bitrix\Sale\Registry::REGISTRY_TYPE_ORDER,
    ],
    'limit' => 1,
])->fetch();

if ($personType)
{
    $personTypeId = (int)$personType['ID'];
}
else
{
    $result = \Bitrix\Sale\Internals\PersonTypeTable::add([
        'LID' => $siteId,
        'NAME' => 'Физическое лицо',
        'CODE' => $personTypeCode,
        'SORT' => 100,
        'ACTIVE' => 'Y',
        'ENTITY_REGISTRY_TYPE' => \Bitrix\Sale\Registry::REGISTRY_TYPE_ORDER,
    ]);

    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }

    $personTypeId = (int)$result->getId();
}
```

Привязка к сайту:

```php
$personTypeSite = \Bitrix\Sale\Internals\PersonTypeSiteTable::getList([
    'select' => ['PERSON_TYPE_ID', 'SITE_ID'],
    'filter' => [
        '=PERSON_TYPE_ID' => $personTypeId,
        '=SITE_ID' => $siteId,
    ],
    'limit' => 1,
])->fetch();

if (!$personTypeSite)
{
    $result = \Bitrix\Sale\Internals\PersonTypeSiteTable::add([
        'PERSON_TYPE_ID' => $personTypeId,
        'SITE_ID' => $siteId,
    ]);

    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }
}
```

Проверка результата:

```php
$personTypes = \Bitrix\Sale\PersonType::load($siteId);

if (!$personTypes)
{
    throw new \RuntimeException('Для сайта не настроены типы плательщиков');
}
```

## Антипаттерны

### ❌ Создание типа плательщика без привязки к сайту
**Почему плохо:** `PersonType::load($siteId)` не вернет тип, и компонент оформления не покажет его покупателю.
**Как надо:** добавить запись в `PersonTypeSiteTable` с `PERSON_TYPE_ID` и `SITE_ID`.

### ❌ Проверка существования только по `NAME`
**Почему плохо:** названия редактируются и повторяются, поэтому дубли не находятся.
**Как надо:** искать по `CODE` вместе с `ENTITY_REGISTRY_TYPE`.

## Чек-лист

- [ ] Тип плательщика привязан к сайту через `PersonTypeSiteTable`?
- [ ] Поиск существующего типа идет по `CODE` и `ENTITY_REGISTRY_TYPE`?
- [ ] Указан ли `ENTITY_REGISTRY_TYPE = REGISTRY_TYPE_ORDER`?
- [ ] Возвращает ли `PersonType::load($siteId)` созданный тип?

## Связанные разделы

- @docs/modules/sale/settings/order-properties-setup.md — свойства для типа плательщика.
- @docs/modules/sale/reference/settings-fields.md — поля таблиц настроек.
- @docs/modules/sale/orders/create/build-order.md — назначение типа плательщика в заказе.
