---
title: "Полный сценарий изменения заказа"
description: "Пример изменения телефона и службы доставки с проверкой ограничений, пересчетом, обновлением оплаты и сохранением заказа."
ai_summary: "Пример меняет телефон покупателя и службу доставки: проверяет ограничения, назначает службу, рассчитывает доставку, выполняет doFinalAction(true), синхронизирует сумму оплаты и повторно проверяет сервисы перед save()."
tags: [bitrix, sale, order, update, delivery, payments, example]
---

# Полный сценарий изменения заказа

## Описание

Пример меняет телефон покупателя и службу доставки. Смена службы влияет на стоимость заказа, поэтому код проверяет выбранные сервисы, заново рассчитывает доставку, выполняет `doFinalAction(true)`, обновляет сумму оплаты, повторяет проверку сервисов и сохраняет заказ.

Сценарий рассчитан на одну пользовательскую отгрузку и одну неоплаченную оплату. Перед запуском задайте `$orderId`, `$phonePropertyId`, `$shipmentId`, `$deliveryId`, `$paymentId` и `$newPhone`.

## Границы

- Покрывает: пример смены телефона и службы доставки, проверку ограничений, `calculateDelivery()`, `doFinalAction(true)`, синхронизацию оплаты, `save()` и предупреждения.
- Не покрывает: изменение состава корзины, изменение отгрузок и их состава.
- Данные покупателя — `@docs/modules/sale/orders/update/change-customer.md`; отгрузки — `@docs/modules/sale/orders/update/change-shipments.md`.

## Параметры

- `$orderId` — идентификатор заказа из проверенного запроса, очереди или фоновой задачи.
- `$phonePropertyId` — идентификатор свойства телефона текущего типа плательщика.
- `$shipmentId` — пользовательская отгрузка загруженного заказа.
- `$deliveryId` — служба доставки, подходящая для собранной отгрузки.
- `$paymentId` — неоплаченная оплата заказа.

## Пример

```php
use Bitrix\Main\Loader;
use Bitrix\Sale\Delivery\Services\Manager as DeliveryManager;
use Bitrix\Sale\Order;
use Bitrix\Sale\PaySystem\Manager as PaySystemManager;
use Bitrix\Sale\Services\Base\RestrictionManager;

if (!Loader::includeModule('sale'))
{
    throw new \RuntimeException('Не удалось подключить модуль sale');
}

// Подготовка входных данных
$orderId = 123;
$phonePropertyId = 7;
$shipmentId = 67;
$deliveryId = 3;
$paymentId = 45;
$newPhone = '+7 900 000-00-00';

// Загрузка заказа
$order = Order::load($orderId);

if (!$order)
{
    throw new \RuntimeException('Заказ не найден');
}

// Изменение телефона покупателя
$phoneProperty = $order
    ->getPropertyCollection()
    ->getItemByOrderPropertyId($phonePropertyId);

if (!$phoneProperty)
{
    throw new \RuntimeException('Свойство телефона не найдено');
}

$phoneResult = $phoneProperty->setValue($newPhone);
if (!$phoneResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $phoneResult->getErrorMessages()));
}

// Проверка текущей оплаты
$paymentCollection = $order->getPaymentCollection();
$payment = $paymentCollection->getItemById($paymentId);

if ($paymentCollection->count() !== 1 || !$payment || $payment->isPaid())
{
    throw new \RuntimeException('Сценарий требует одну неоплаченную оплату');
}

$paySystemId = $payment->getPaymentSystemId();

// Выбор службы доставки
$shipmentCollection = $order->getShipmentCollection();
$shipment = $shipmentCollection->getItemById($shipmentId);

if (!$shipment || $shipment->isSystem())
{
    throw new \RuntimeException('Пользовательская отгрузка не найдена');
}

$availableDeliveries = DeliveryManager::getRestrictedObjectsList($shipment);
$delivery = $availableDeliveries[$deliveryId] ?? null;
if (!$delivery)
{
    throw new \RuntimeException('Служба доставки недоступна для заказа');
}

$shipment->setDeliveryService($delivery);

if ($shipment->getDeliveryId() !== $delivery->getId())
{
    throw new \RuntimeException('Не удалось назначить службу доставки');
}

// Пересчет доставки и заказа
$deliveryResult = $shipmentCollection->calculateDelivery();
if (!$deliveryResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $deliveryResult->getErrorMessages()));
}

$availablePaySystems = PaySystemManager::getListWithRestrictions(
    $payment,
    RestrictionManager::MODE_CLIENT
);

if (!isset($availablePaySystems[$paySystemId]))
{
    throw new \RuntimeException('Платежная система недоступна для заказа');
}

$finalActionResult = $order->doFinalAction(true);
if (!$finalActionResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $finalActionResult->getErrorMessages()));
}

// Обновление суммы оплаты
$paymentResult = $payment->setField('SUM', $order->getPrice());
if (!$paymentResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $paymentResult->getErrorMessages()));
}

// Повторная проверка сервисов после финального расчета
$availableDeliveries = DeliveryManager::getRestrictedObjectsList($shipment);
if (!isset($availableDeliveries[$deliveryId]))
{
    throw new \RuntimeException(
        'Служба доставки недоступна после расчета заказа'
    );
}

$availablePaySystems = PaySystemManager::getListWithRestrictions(
    $payment,
    RestrictionManager::MODE_CLIENT
);
if (!isset($availablePaySystems[$paySystemId]))
{
    throw new \RuntimeException(
        'Платежная система недоступна после расчета заказа'
    );
}

// Сохранение заказа
$saveResult = $order->save();
if (!$saveResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $saveResult->getErrorMessages()));
}

$warningMessages = $saveResult->getWarningMessages();
```

Если код выполняется по запросу пользователя, добавьте проверку права на обновление заказа до `Order::load()` или сразу после загрузки. Для фонового процесса ограничьте набор заказов и допустимых переходов правилами самого процесса.

## Антипаттерны

### ❌ Назначение службы доставки без проверки ограничений
**Почему плохо:** служба может быть недоступна для сайта, местоположения или суммы заказа, и расчет вернет ошибку.
**Как надо:** получать службу из `getRestrictedObjectsList()` и повторять проверку после расчета.

### ❌ Сохранение заказа до синхронизации суммы оплаты
**Почему плохо:** оплата останется рассчитанной для прежней стоимости заказа.
**Как надо:** после `doFinalAction(true)` записать `$order->getPrice()` в оплату.

## Чек-лист

- [ ] Служба доставки получена из `getRestrictedObjectsList()`?
- [ ] После смены службы вызваны `calculateDelivery()` и `doFinalAction(true)`?
- [ ] Сумма оплаты обновлена после финального расчета?
- [ ] Ограничения доставки и оплаты проверены повторно перед `save()`?
- [ ] Сценарий рассчитан на одну пользовательскую отгрузку и одну неоплаченную оплату?

## Связанные разделы

- @docs/modules/sale/orders/update/change-customer.md — изменение свойств покупателя.
- @docs/modules/sale/orders/update/change-shipments.md — изменение отгрузок.
- @docs/modules/sale/orders/update/recalc-save.md — пересчет и сохранение.
