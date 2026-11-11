---
title: "Таблицы настроек заказа и профилей"
description: "Восемь ORM-классов настроек sale: типы плательщиков, статусы, группы и варианты свойств, привязки и профили покупателей."
ai_summary: "Настройки существуют независимо от заказа: PersonTypeTable, StatusTable, StatusLangTable, OrderPropsGroupTable, OrderPropsVariantTable, OrderPropsRelationTable, UserPropsTable, UserPropsValueTable. Заказ ссылается на них по идентификаторам."
tags: [bitrix, sale, settings, persontype, status, userprops, orm]
---

# Таблицы настроек заказа и профилей

## Описание

Восемь ORM-классов описывают настройки заказа и профили покупателя. В этих таблицах хранятся типы плательщиков, статусы, группы свойств, варианты значений и сохраненные профили. Данные настраивают до оформления заказа, а при создании заказа используют их идентификаторы.

| ORM-класс | Что хранит |
|---|---|
| `Internals\PersonTypeTable` | Типы плательщиков: определяют набор свойств и участвуют в выборе платежных систем и служб доставки |
| `Internals\StatusTable` | Коды статусов заказов и отгрузок |
| `Internals\StatusLangTable` | Названия и описания статусов для языков сайта |
| `Internals\OrderPropsGroupTable` | Группы свойств заказа для типа плательщика |
| `Internals\OrderPropsVariantTable` | Варианты значений свойств со списком значений |
| `Internals\OrderPropsRelationTable` | Привязки свойств к платежным системам, службам доставки, лендингам и торговым платформам |
| `Internals\UserPropsTable` | Профили покупателя: наборы значений свойств для пользователя и типа плательщика |
| `Internals\UserPropsValueTable` | Значения свойств внутри профиля покупателя |

## Параметры

Типы плательщиков. Связь заказа с типом плательщика хранится в поле `PERSON_TYPE_ID`. Тип определяет, какие свойства нужно заполнить. Поля: `ID`, `LID`, `NAME`, `CODE`, `SORT`, `ACTIVE`, `XML_ID`, `ENTITY_REGISTRY_TYPE`. Для заказов используют `\Bitrix\Sale\Registry::REGISTRY_TYPE_ORDER`.

Статусы. Назначение задает поле `TYPE`: `O` — заказ, `D` — отгрузка. Текущий статус заказа хранится в `OrderTable.STATUS_ID`, отгрузки — в `ShipmentTable.STATUS_ID`. Поля `StatusTable`: `ID`, `TYPE`, `SORT`, `NOTIFY`, `COLOR`, `XML_ID`. `StatusLangTable` хранит `STATUS_ID`, `LID`, `NAME`, `DESCRIPTION`.

Группы свойств. Группа влияет на организацию свойств в интерфейсе и хранит связь с типом плательщика через `PERSON_TYPE_ID`. Поля: `ID`, `PERSON_TYPE_ID`, `NAME`, `CODE`, `SORT`.

Варианты значений. Если свойство использует фиксированный список, варианты хранятся отдельно: `ID`, `ORDER_PROPS_ID`, `NAME`, `VALUE`, `SORT`, `DESCRIPTION`, `XML_ID`.

Привязки свойств. Класс использует составной ключ из `PROPERTY_ID`, `ENTITY_ID`, `ENTITY_TYPE`. Тип связанного объекта: `P` — платежная система, `D` — служба доставки, `L` — лендинг, `T` — торговая платформа.

Профили покупателя. Профиль — сохраненный набор значений свойств для пользователя и типа плательщика, помогает подставлять данные при следующем оформлении. Текущие значения заказа хранятся отдельно, в `OrderPropsValueTable`. Поля профиля: `ID`, `NAME`, `USER_ID`, `PERSON_TYPE_ID`, `DATE_UPDATE`, `XML_ID`, `VERSION_1C`.

## Пример

```php
$personTypes = \Bitrix\Sale\Internals\PersonTypeTable::getList([
    'select' => ['ID', 'LID', 'NAME', 'CODE', 'ACTIVE'],
    'filter' => [
        '=LID' => $siteId,
        '=ACTIVE' => 'Y',
        '=ENTITY_REGISTRY_TYPE' => \Bitrix\Sale\Registry::REGISTRY_TYPE_ORDER,
    ],
    'order' => ['SORT' => 'ASC', 'ID' => 'ASC'],
])->fetchAll();
```

## Антипаттерны

### ❌ Повторное создание настройки, которая уже есть в интерфейсе
**Почему плохо:** появляются дубли типов плательщиков, свойств и статусов; заказ ссылается на случайную запись.
**Как надо:** сначала найти настройку по `CODE` и `PERSON_TYPE_ID`, создать только при отсутствии.

### ❌ Перенос значения свойства между типами плательщика по идентификатору
**Почему плохо:** у каждого типа плательщика свой набор свойств и свое назначение кодов.
**Как надо:** искать настройку по роли или символьному коду в контексте выбранного типа плательщика.

## Связанные разделы

- @docs/modules/sale/reference/settings-fields.md — полные таблицы полей настроек.
- @docs/modules/sale/settings/person-types.md — создание типа плательщика.
- @docs/modules/sale/settings/statuses.md — создание статуса и названия.
- @docs/modules/sale/architecture/order-properties.md — свойства заказа и их типы.
