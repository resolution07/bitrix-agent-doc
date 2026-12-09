---
title: "Отгрузка, оплата и финальный расчет заказа"
description: "Создание отгрузки с позициями, выбор службы доставки, создание оплаты с платежной системой и doFinalAction перед сохранением."
ai_summary: "Пользовательскую отгрузку создают без параметров, позиции переносят из корзины, службу выбирают из списка с ограничениями и рассчитывают доставку. Оплату создают с предварительной суммой, после doFinalAction(true) сумму синхронизируют."
tags: [bitrix, sale, order, shipment, payment, dofinalaction]
---

# Отгрузка, оплата и финальный расчет заказа

## Описание

Коллекция отгрузок содержит системную отгрузку. Она хранит количество товаров, которое еще не распределено по пользовательским отгрузкам. Не назначайте системной отгрузке службу доставки.

Создайте обычную отгрузку через `ShipmentCollection::createItem()` без параметров: метод вернет объект `Shipment` и добавит его в коллекцию заказа. Службу доставки назначайте после проверки ограничений.

Создайте оплату через `PaymentCollection::createItem()` без параметров. Установите текущую сумму собранного заказа, проверьте предварительную доступность платежной системы и получите ее через `PaySystem\Manager::getObjectById()`. Назначьте объект сервиса через `Payment::setPaySystemService()`.

Итоговую сумму оплаты устанавливайте после финального расчета заказа. До расчета оплата может находиться в коллекции с нулевой или предварительной суммой.

## Границы

- Покрывает: `ShipmentCollection::createItem()`, позиции `ShipmentItem`, `getRestrictedObjectsList()`, `calculateDelivery()`, `PaymentCollection::createItem()`, `setPaySystemService()`, `doFinalAction(true)`.
- Не покрывает: создание заказа и заполнение свойств, полный сценарий с повторной проверкой ограничений.
- Создание заказа — `@docs/modules/sale/orders/create/build-order.md`; полный пример — `@docs/modules/sale/orders/create/full-example.md`.

## Параметры

- `ShipmentItemCollection::createItem($basketItem)` — позиция отгрузки или `null`, если создать нельзя.
- `ShipmentItem::setQuantity($quantity)` — количество в отгрузке.
- `Delivery\Services\Manager::getRestrictedObjectsList($shipment)` — доступные службы с ограничениями.
- `Shipment::setDeliveryService($delivery)` — назначить службу доставки.
- `ShipmentCollection::calculateDelivery()` — расчет пользовательских отгрузок с выбранной службой.
- `PaySystem\Manager::getListWithRestrictions($payment, MODE_CLIENT)` — доступные платежные системы.
- `Order::doFinalAction(true)` — расчет скидок, налогов и итоговых полей.

## Пример

```php
$shipmentCollection = $order->getShipmentCollection();
$shipment = $shipmentCollection->createItem();
$shipmentItemCollection = $shipment->getShipmentItemCollection();

foreach ($order->getBasket() as $basketItem)
{
    $shipmentItem = $shipmentItemCollection->createItem($basketItem);
    if (!$shipmentItem)
    {
        throw new \RuntimeException('Не удалось создать позицию отгрузки');
    }

    $quantityResult = $shipmentItem->setQuantity($basketItem->getQuantity());
    if (!$quantityResult->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $quantityResult->getErrorMessages()));
    }
}

$availableDeliveries = \Bitrix\Sale\Delivery\Services\Manager::getRestrictedObjectsList($shipment);
$delivery = $availableDeliveries[$deliveryId] ?? null;

if (!$delivery)
{
    throw new \RuntimeException('Служба доставки недоступна для заказа');
}

$shipment->setDeliveryService($delivery);

$deliveryResult = $shipmentCollection->calculateDelivery();
if (!$deliveryResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $deliveryResult->getErrorMessages()));
}

$payment = $order->getPaymentCollection()->createItem();

$sumResult = $payment->setField('SUM', $order->getPrice());
if (!$sumResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $sumResult->getErrorMessages()));
}

$availablePaySystems = \Bitrix\Sale\PaySystem\Manager::getListWithRestrictions(
    $payment,
    \Bitrix\Sale\Services\Base\RestrictionManager::MODE_CLIENT
);

if (!isset($availablePaySystems[$paySystemId]))
{
    throw new \RuntimeException('Платежная система недоступна для заказа');
}

$paySystem = \Bitrix\Sale\PaySystem\Manager::getObjectById($paySystemId);
$payment->setPaySystemService($paySystem);
```

## Антипаттерны

### ❌ Назначение службы доставки системной отгрузке
**Почему плохо:** системная отгрузка нужна для нераспределенных позиций и не представляет выбранную доставку.
**Как надо:** создавать отдельную пользовательскую отгрузку.

### ❌ Сохранение суммы оплаты до финального расчета
**Почему плохо:** после применения скидок и налогов сумма изменится, и оплата разойдется с заказом.
**Как надо:** вызвать `doFinalAction(true)` и затем записать `$order->getPrice()` в оплату.

### ❌ Смена только платежной системы без повторной проверки ограничений
**Почему плохо:** доступность доставки и оплаты зависит друг от друга и от итоговой суммы.
**Как надо:** после смены системы повторно проверить ограничения обеих служб.

## Чек-лист

- [ ] Пользовательская отгрузка создается через `createItem()` без параметров?
- [ ] Служба доставки назначается только из `getRestrictedObjectsList()`?
- [ ] Системной отгрузке служба доставки не назначается?
- [ ] Сумма оплаты записывается после `doFinalAction(true)`?
- [ ] Платежная система проверена через `getListWithRestrictions()` до `setPaySystemService()`?

## Связанные разделы

- @docs/modules/sale/delivery/shipments.md — создание отгрузок и позиций.
- @docs/modules/sale/payments/create.md — создание оплаты.
- @docs/modules/sale/orders/create/full-example.md — полный сценарий с повторной проверкой.
