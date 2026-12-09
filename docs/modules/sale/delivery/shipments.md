---
title: "Создание отгрузки и распределение позиций"
description: "Коллекция отгрузок и системная отгрузка, создание отгрузки, добавление позиций корзины и частичная отгрузка."
ai_summary: "В коллекции всегда есть системная отгрузка для нераспределенных позиций. Пользовательскую отгрузку создают через createItem(), позиции — через ShipmentItemCollection::createItem() с setQuantity(). Частичная отгрузка требует проверки распределенного количества."
tags: [bitrix, sale, delivery, shipment, shipmentitem, partial]
---

# Создание отгрузки и распределение позиций

## Описание

Заказ может содержать несколько отгрузок: так оформляют заказ, если товары отправляют разными службами, с разных складов или несколькими партиями.

В коллекции всегда есть системная отгрузка. Она хранит товары, которые еще не распределены по пользовательским отгрузкам. Когда разработчик добавляет позицию корзины в обычную отгрузку, система уменьшает количество этой позиции в системной отгрузке или переносит позицию полностью. В своем коде чаще работают с пользовательскими отгрузками.

## Границы

- Покрывает: `ShipmentCollection::createItem()`, системную отгрузку, `ShipmentItemCollection`, `setQuantity()`, частичную отгрузку, `getBasketItemDistributedQuantity()`.
- Не покрывает: расчет стоимости доставки и изменение состояния отгрузки.
- Смежное — `@docs/modules/sale/delivery/calculate-price.md`: расчет стоимости; `@docs/modules/sale/orders/update/change-shipments.md`: изменение отгрузок заказа.

## Как выбрать

- Если отгружается все количество — создайте одну отгрузку и перенесите позиции.
- Если отгружается часть — проверьте, что распределенное количество не превышает корзину.

## Параметры

- `ShipmentCollection::createItem($delivery)` — создать отгрузку и связать с заказом; параметр службы необязателен.
- `getNotSystemItems()` — пользовательские отгрузки.
- `getItemById($id)`, `getItemByIndex($index)`, `getItemByShipmentCode($code)` — поиск отгрузки.
- `ShipmentItemCollection::createItem($basketItem)` — позиция отгрузки; возвращает существующую, если позиция уже есть, или `null`, если отгрузка списана.
- `getShippableItems()` — позиции, участвующие в отгрузке, без родительских позиций комплекта.
- `getSellableItems()` — фактически продаваемые позиции без состава комплекта.
- `getBasketItemDistributedQuantity($basketItem)` — распределенное количество.

## Пример

```php
$shipmentCollection = $order->getShipmentCollection();

foreach ($shipmentCollection->getNotSystemItems() as $shipment)
{
    echo $shipment->getField('ACCOUNT_NUMBER');
}

$shipment = $shipmentCollection->createItem($delivery);

$shipmentItemCollection = $shipment->getShipmentItemCollection();

foreach ($order->getBasket() as $basketItem)
{
    $shipmentItem = $shipmentItemCollection->createItem($basketItem);
    if (!$shipmentItem)
    {
        throw new \RuntimeException('Не удалось создать позицию отгрузки');
    }

    $result = $shipmentItem->setQuantity($basketItem->getQuantity());
    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }
}
```

Частичная отгрузка:

```php
if ($firstQuantity <= 0 || $firstQuantity >= $basketItem->getQuantity())
{
    throw new \RuntimeException(
        'Количество для первой отгрузки должно быть больше нуля и меньше количества в корзине'
    );
}

$firstShipmentItem = $shipment
    ->getShipmentItemCollection()
    ->createItem($basketItem);

$firstShipmentItem->setQuantity($firstQuantity);

$secondShipment = $order->getShipmentCollection()->createItem($secondDelivery);
$secondShipmentItem = $secondShipment
    ->getShipmentItemCollection()
    ->createItem($basketItem);

$secondShipmentItem->setQuantity($basketItem->getQuantity() - $firstQuantity);
```

Проверка распределения:

```php
$distributedQuantity = $order
    ->getShipmentCollection()
    ->getBasketItemDistributedQuantity($basketItem);

if ($distributedQuantity > $basketItem->getQuantity())
{
    throw new \RuntimeException('Количество в отгрузках больше количества в корзине');
}

$order->doFinalAction(true);
$order->save();
```

## Антипаттерны

### ❌ Распределение количества больше, чем в корзине
**Почему плохо:** суммарное количество по несистемным отгрузкам превышает количество позиции, и сохранение вернет ошибку.
**Как надо:** проверять `getBasketItemDistributedQuantity()` перед сохранением.

### ❌ Работа с системной отгрузкой как с пользовательской
**Почему плохо:** она хранит остаток нераспределенных товаров и не имеет выбранной доставки.
**Как надо:** создавать отдельную отгрузку и использовать `getNotSystemItems()`.

### ❌ Сохранение отгрузки отдельно от заказа
**Почему плохо:** не сохраняются позиции, стоимость и связанные расчеты заказа.
**Как надо:** вызывать `Order::save()`.

## Чек-лист

- [ ] Пользовательская отгрузка создана через `ShipmentCollection::createItem()`?
- [ ] Системная отгрузка не используется как пользовательская?
- [ ] Распределенное количество проверено через `getBasketItemDistributedQuantity()`?
- [ ] Позиция создана через `ShipmentItemCollection::createItem()` с проверкой `null`?
- [ ] Отгрузка сохранена через `Order::save()`, а не отдельно?

## Связанные разделы

- @docs/modules/sale/delivery/calculate-price.md — расчет стоимости.
- @docs/modules/sale/delivery/extra-services.md — дополнительные услуги.
- @docs/modules/sale/orders/update/change-shipments.md — изменение отгрузок.
