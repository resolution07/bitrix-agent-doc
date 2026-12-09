---
title: "Чтение полей и коллекций заказа"
description: "Методы чтения заказа: идентификатор, номер, стоимость, валюта, покупатель, статус, корзина, свойства, оплаты и отгрузки."
ai_summary: "Частые значения возвращают отдельные методы: getId(), getPrice(), getCurrency(), getBasket(). Остальные поля читают через getField(). Коллекции обходят через foreach, а системную отгрузку пропускают."
tags: [bitrix, sale, order, read, fields, collections]
---

# Чтение полей и коллекций заказа

## Описание

У заказа есть отдельные методы для часто используемых значений. Остальные доступные поля возвращает `getField()`. Коллекции реализуют `Iterator`, поэтому их можно обходить через `foreach`.

Не вызывайте `Order::load()` в цикле, если нужно только прочитать поля для списка, отчета или экспорта: каждый объект заказа может загрузить связанные данные и увеличить расход памяти и количество запросов. Для списка используйте `Order::getList()`.

## Границы

- Покрывает: `getId()`, `getPrice()`, `getCurrency()`, `getUserId()`, `getField()`, `getBasket()`, `getPropertyCollection()`, `getPaymentCollection()`, `getShipmentCollection()`, обход коллекций.
- Не покрывает: изменение заказа, устройство свойств заказа.
- Порядок изменения — `@docs/modules/sale/orders/update/overview.md`; свойства — `@docs/modules/sale/architecture/order-properties.md`.

## Как выбрать

- Один заказ — `Order::load()`; список для отчета или экспорта — `Order::getList()`.
- Код свойства уникален — `getItemByOrderPropertyCode()`; возможны дубли — `getItemByOrderPropertyId()`.

## Параметры

| Данные | Метод объекта `$order` |
|---|---|
| Внутренний идентификатор | `getId()` |
| Номер заказа | `getField('ACCOUNT_NUMBER')` |
| Стоимость | `getPrice()` |
| Валюта | `getCurrency()` |
| Идентификатор покупателя | `getUserId()` |
| Статус | `getField('STATUS_ID')` |
| Признак отмены | `isCanceled()` |
| Корзина | `getBasket()` |
| Свойства | `getPropertyCollection()` |
| Оплаты | `getPaymentCollection()` |
| Отгрузки | `getShipmentCollection()` |

## Пример

Корзина:

```php
$basket = $order->getBasket();

foreach ($basket as $basketItem)
{
    $basketItemId = $basketItem->getId();
    $productName = $basketItem->getField('NAME');
    $quantity = $basketItem->getQuantity();
}
```

Свойства:

```php
$propertyCollection = $order->getPropertyCollection();

$phoneProperty = $propertyCollection->getItemByOrderPropertyCode('PHONE');
if ($phoneProperty)
{
    $phone = $phoneProperty->getValue();
}

$propertyId = 7;
$propertyValue = $propertyCollection->getItemByOrderPropertyId($propertyId);
```

Если несколько свойств имеют одинаковый код, `getItemByOrderPropertyCode()` вернет первое найденное значение. Чтобы выбрать свойство однозначно, ищите его по идентификатору.

Оплаты:

```php
foreach ($order->getPaymentCollection() as $payment)
{
    $paymentId = $payment->getId();
    $paymentSum = $payment->getSum();
    $isPaid = $payment->isPaid();
    $paySystemId = $payment->getPaymentSystemId();
}
```

Отгрузки:

```php
foreach ($order->getShipmentCollection() as $shipment)
{
    if ($shipment->isSystem())
    {
        continue;
    }

    $shipmentId = $shipment->getId();
    $deliveryId = $shipment->getDeliveryId();
    $deliveryPrice = $shipment->getPrice();
}
```

## Антипаттерны

### ❌ Обход системной отгрузки как пользовательской
**Почему плохо:** системная отгрузка хранит нераспределенные позиции и не имеет выбранной доставки.
**Как надо:** пропускать отгрузки с `isSystem()`.

### ❌ Поиск свойства только по коду при неуникальных кодах
**Почему плохо:** будет возвращено первое совпадение, и значение может относиться к другому полю.
**Как надо:** использовать `getItemByOrderPropertyId()` с идентификатором настройки.

## Чек-лист

- [ ] Частые значения читаются методами `getId()`, `getPrice()`, `getCurrency()`?
- [ ] Остальные поля читаются через `getField()`?
- [ ] Системная отгрузка пропускается при обходе коллекции?
- [ ] Для неуникальных кодов свойств используется `getItemByOrderPropertyId()`?
- [ ] Для списка используется `Order::getList()`, а не `Order::load()` в цикле?

## Связанные разделы

- @docs/modules/sale/orders/update/overview.md — порядок изменения.
- @docs/modules/sale/architecture/order-properties.md — свойства заказа.
- @docs/modules/sale/performance/batch-reads.md — чтение нескольких заказов.
