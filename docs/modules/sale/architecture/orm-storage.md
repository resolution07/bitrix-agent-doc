---
title: "ORM-классы и карты хранения заказа"
description: "Как объектная модель sale связана с ORM-классами Internals, что содержит getMap и как устроены связи таблиц заказа."
ai_summary: "Объектная модель хранит данные в таблицах модуля через ORM-классы Internals. getMap() описывает поля, типы, связи и валидаторы. Связи строятся от OrderTable по ORDER_ID, но менять заказ одной записью нельзя."
tags: [bitrix, sale, orm, getmap, database, internals]
---

# ORM-классы и карты хранения заказа

## Описание

Объектная модель использует таблицы модуля как слой хранения. С ними работают ORM-классы в пространстве имен `Bitrix\Sale\Internals`.

| Объект заказа | Основной ORM-класс | Что хранит |
|---|---|---|
| `Basket`, `BasketItem` | `Internals\BasketTable` | Позиции корзины и заказа |
| `Order` | `Internals\OrderTable` | Сайт, покупатель, тип плательщика, статус, суммы, служебные признаки |
| `Payment` | `Internals\PaymentTable` | Оплаты заказа |
| `Shipment` | `Internals\ShipmentTable` | Отгрузки заказа |
| `Property` | `Internals\OrderPropsTable` | Настройки свойств заказа |
| `PropertyValue` | `Internals\OrderPropsValueTable` | Значения свойств конкретного заказа |

Используйте ORM-классы для быстрых выборок заказов, оплат, отгрузок и настроек свойств. Например, отчет может читать `OrderTable` и `PaymentTable`, не создавая полный объект заказа.

Для изменения заказа используйте объектную модель. Если изменить только `OrderTable`, система не узнает о связанных изменениях в корзине, оплатах, отгрузках, скидках и истории.

## Границы

- Покрывает: связь объектной модели с `Internals`-классами, `getMap()`, поля и связи от `OrderTable`.
- Не покрывает: состав объектов заказа и таблицы настроек.
- Модель — `@docs/modules/sale/architecture/order-model.md`; настройки — `@docs/modules/sale/architecture/order-settings.md`.

## Как выбрать

- Чтение заказов, оплат и отгрузок — ORM-классы `Internals`.
- Изменение заказа — объектная модель `Order`.

## Параметры

Каждый ORM-класс содержит метод `getMap()`. Он возвращает описание структуры таблицы: поля, типы, связи, значения по умолчанию, валидаторы и модификаторы данных.

ORM использует карту, чтобы строить SQL-запросы, преобразовывать данные между PHP и базой, проверять типы и обязательность полей, применять значения по умолчанию и подключать связи с другими таблицами.

Карты модуля описываются в двух форматах: массивы с ключами `data_type`, `required`, `values`, `validation` и объекты полей `IntegerField`, `StringField`, `BooleanField`, `EnumField`, `FloatField`, `DatetimeField`, `ReferenceField`.

| Тип элемента карты | Что означает | Пример |
|---|---|---|
| Поле хранения | Колонка таблицы, которую ORM читает или сохраняет | `ID`, `USER_ID`, `PRICE`, `CURRENCY` |
| Вычисляемое поле | Значение, вычисляемое в SQL-запросе, не колонка | `DATE_INSERT_SHORT`, `PRODUCTS_QUANT`, `DISCOUNT_ALL` |
| Связь | Описание связи с другой таблицей или объектом ORM | `USER`, `BASKET`, `PAYMENT`, `SHIPMENT`, `PROPERTY` |

Схема связей строится от `OrderTable`: корзина, оплаты, отгрузки, свойства и результаты скидок ссылаются на заказ по `ORDER_ID` или через связанные идентификаторы.

```plain text
OrderTable
  -> BasketTable            ORDER_ID = OrderTable.ID
  -> PaymentTable           ORDER_ID = OrderTable.ID
       -> PayableItemTable  PAYMENT_ID = PaymentTable.ID
  -> ShipmentTable          ORDER_ID = OrderTable.ID
       -> ShipmentItemTable ORDER_DELIVERY_ID = ShipmentTable.ID
  -> OrderPropsValueTable   ORDER_ID = OrderTable.ID
  -> OrderCouponsTable      ORDER_ID = OrderTable.ID
  -> OrderRulesTable        ORDER_ID = OrderTable.ID
```

Настройки свойств, статусов, платежных систем и служб доставки хранятся отдельно. Заказ ссылается на них по `PERSON_TYPE_ID`, `STATUS_ID`, `PAY_SYSTEM_ID`, `DELIVERY_ID`, `ORDER_PROPS_ID`.

## Пример

Фрагмент карты класса `OrderTable`:

```php
return [
    new \Bitrix\Main\Entity\IntegerField(
        'USER_ID',
        [
            'required' => true,
        ]
    ),
    new \Bitrix\Main\Entity\BooleanField(
        'PAYED',
        [
            'values' => ['N', 'Y'],
            'default_value' => 'N',
        ]
    ),
    new \Bitrix\Main\Entity\ReferenceField(
        'PAYMENT',
        'Bitrix\Sale\Internals\Payment',
        [
            '=ref.ORDER_ID' => 'this.ID',
        ]
    ),
];
```

## Антипаттерны

### ❌ Изменение заказа одной записью через `OrderTable`
**Почему плохо:** при сохранении вместе с заказом обновляются корзина, оплаты, отгрузки, свойства, скидки, купоны и история.
**Как надо:** загрузить `Order`, изменить коллекции и вызвать `save()`.

### ❌ Прямой SQL к таблицам `b_sale_*`
**Почему плохо:** обходятся карты ORM, валидаторы, события и преобразование типов.
**Как надо:** `Internals\*Table::getList()` для чтения и объектная модель для записи.

## Чек-лист

- [ ] Заказ не меняется одной записью через `OrderTable`?
- [ ] Нет прямого SQL к таблицам `b_sale_*`?
- [ ] Для выборки указаны нужные поля из `getMap()`?
- [ ] Связи строятся по `ORDER_ID` от `OrderTable`?
- [ ] Настройки читаются из отдельных таблиц по идентификаторам?

## Связанные разделы

- @docs/modules/sale/reference/order-fields.md — поля `OrderTable`.
- @docs/modules/sale/architecture/order-settings.md — таблицы настроек магазина.
- @docs/modules/sale/architecture/order-model.md — объектная модель заказа.
