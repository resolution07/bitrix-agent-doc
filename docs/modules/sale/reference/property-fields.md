---
title: "Справочник: поля свойств заказа"
description: "Карта настроек и значений свойств: OrderPropsTable, OrderPropsValueTable, флаги роли, области заказа и отгрузки."
ai_summary: "OrderPropsTable хранит настройку свойства для типа плательщика, OrderPropsValueTable — значение конкретного заказа или отгрузки. ENTITY_TYPE разделяет свойства заказа и отгрузки, флаги задают роль поля."
tags: [bitrix, sale, orderprops, properties, database, fields, reference]
---

# Справочник: поля свойств заказа

## Описание

Класс `Bitrix\Sale\Internals\OrderPropsTable` хранит настройки свойств заказа и отгрузки. Значения этих свойств для конкретного заказа хранятся отдельно, в `OrderPropsValueTable`. Обязательные поля отмечены `*`.

## Границы

- Покрывает: поля `OrderPropsTable` и `OrderPropsValueTable`, флаги роли, `ENTITY_TYPE` заказа и отгрузки.
- Не покрывает: поля заказа и профилей покупателя.
- Смежное — `@docs/modules/sale/architecture/order-properties.md` и `@docs/modules/sale/settings/order-properties-setup.md`.

## Параметры

Поля `OrderPropsTable`:

| Поле | Тип | Описание |
|---|---|---|
| `ID`* | int | Идентификатор свойства |
| `PERSON_TYPE_ID`* | int | Тип плательщика, для которого доступно свойство |
| `NAME`* | string(255) | Название свойства |
| `TYPE`* | string(20) | Тип свойства: определяет формат ввода и хранения |
| `REQUIRED` | bool | Свойство обязательно: `Y`/`N` |
| `DEFAULT_VALUE` | string | Значение по умолчанию; массивы хранятся сериализованными |
| `SORT` | int | Сортировка в списках и формах |
| `USER_PROPS` | bool | Сохранять в профиле покупателя: `Y`/`N` |
| `IS_LOCATION` | bool | Свойство является местоположением: `Y`/`N` |
| `PROPS_GROUP_ID`* | int | Идентификатор группы свойств |
| `DESCRIPTION` | string(255) | Описание свойства |
| `IS_EMAIL` | bool | Свойство хранит e-mail покупателя |
| `IS_PROFILE_NAME` | bool | Свойство хранит название профиля покупателя |
| `IS_PAYER` | bool | Свойство относится к плательщику |
| `IS_LOCATION4TAX` | bool | Местоположение для расчета налогов |
| `IS_FILTERED` | bool | Свойство используется в фильтрах; для множественного сбрасывается в `N` |
| `CODE` | string(50) | Символьный код свойства для поиска в коде |
| `IS_ZIP` | bool | Свойство хранит почтовый индекс |
| `IS_PHONE` | bool | Свойство хранит телефон |
| `IS_ADDRESS` | bool | Свойство хранит адрес |
| `IS_ADDRESS_FROM` | bool | Свойство хранит адрес отправления |
| `IS_ADDRESS_TO` | bool | Свойство хранит адрес получения |
| `ACTIVE` | bool | Свойство активно: `Y`/`N` |
| `UTIL` | bool | Свойство служебное: `Y`/`N` |
| `INPUT_FIELD_LOCATION` | int | Идентификатор поля ввода местоположения |
| `MULTIPLE` | bool | Свойство множественное: `Y`/`N` |
| `SETTINGS` | string | Сериализованные настройки; ORM преобразует в массив |
| `ENTITY_REGISTRY_TYPE` | string | Область применения; для заказов — `Registry::REGISTRY_TYPE_ORDER` |
| `XML_ID` | string | Внешний идентификатор свойства |
| `ENTITY_TYPE`* | enum | `ORDER` — свойство заказа, `SHIPMENT` — свойство отгрузки. По умолчанию `ORDER` |

Поля `OrderPropsValueTable`:

| Поле | Тип | Описание |
|---|---|---|
| `ID`* | int | Идентификатор значения свойства |
| `ORDER_ID` | int | Идентификатор заказа |
| `ORDER_PROPS_ID` | int | Идентификатор настройки из `OrderPropsTable` |
| `NAME`* | string(255) | Название свойства, сохраненное вместе со значением |
| `VALUE` | string | Значение свойства; массивы сериализуются, ORM преобразует обратно |
| `CODE` | string(50) | Символьный код, сохраненный со значением |
| `XML_ID` | string | Внешний идентификатор значения |
| `ENTITY_ID` | int | Идентификатор объекта: для заказа обычно совпадает с `ORDER_ID` |
| `ENTITY_TYPE`* | enum | `ORDER` — значение свойства заказа, `SHIPMENT` — отгрузки |

## Пример

```php
$values = \Bitrix\Sale\Internals\OrderPropsValueTable::getList([
    'select' => ['ID', 'ORDER_ID', 'ORDER_PROPS_ID', 'CODE', 'VALUE'],
    'filter' => [
        '=ORDER_ID' => $orderIds,
        '=ENTITY_TYPE' => 'ORDER',
    ],
    'order' => ['ID' => 'ASC'],
])->fetchAll();
```

## Антипаттерны

### ❌ Запись значений свойств через `OrderPropsValueTable::update()`
**Почему плохо:** не проверяются обязательность, тип и роль свойства; изменения не попадут в историю заказа.
**Как надо:** менять значения через `PropertyValueCollection` и сохранять заказ.

### ❌ Выборка свойств отгрузки без фильтра `ENTITY_TYPE`
**Почему плохо:** в одной таблице лежат свойства заказа и отгрузки, результат смешивается.
**Как надо:** явно фильтровать по `ORDER` или `SHIPMENT`.

## Чек-лист

- [ ] Значения не пишутся через `OrderPropsValueTable::update()`?
- [ ] Выборка фильтруется по `ENTITY_TYPE`?
- [ ] Изменение идет через `PropertyValueCollection`?
- [ ] `SETTINGS` читается как массив из ORM?
- [ ] Флаги роли `IS_EMAIL` и `IS_PHONE` учтены?

## Связанные разделы

- @docs/modules/sale/architecture/order-properties.md — типы и флаги свойств.
- @docs/modules/sale/settings/order-properties-setup.md — создание свойств.
- @docs/modules/sale/orders/update/change-customer.md — изменение значений.
