---
title: "Изменение отгрузок сохраненного заказа"
description: "Трек-номер и разрешение доставки, перераспределение товаров между отгрузками, удаление неотгруженной отгрузки и резервирование."
ai_summary: "Отгрузку получают из ShipmentCollection, системную не меняют. Трек-номер и allowDelivery меняются через объект Shipment, товары переносят через ShipmentItem::setQuantity, удаляют через Shipment::delete(). Резерв ведут tryReserve() и tryUnreserve()."
tags: [bitrix, sale, order, shipments, delivery, update, reserve]
---

# Изменение отгрузок сохраненного заказа

## Описание

Получите пользовательскую отгрузку из `ShipmentCollection`. Не меняйте системную отгрузку напрямую: коллекция использует ее для нераспределенного количества товаров.

Изменение трек-номера или разрешения доставки не требует пересчета стоимости. Смена службы доставки, состава или количества товаров требует повторного расчета доставки и заказа.

Если заказ разделен на несколько отгрузок, измените разрешение у каждой нужной пользовательской отгрузки. Общий признак разрешенной доставки заказа принимает значение `Y`, когда доставка разрешена для всех пользовательских отгрузок.

## Границы

- Покрывает: `TRACKING_NUMBER`, `allowDelivery()`, `disallowDelivery()`, перераспределение позиций, `Shipment::delete()`, `tryReserve()`, `tryUnreserve()`, `DEDUCTED`.
- Не покрывает: смену статуса отгрузки, списание товаров.
- Состояние отгрузки — `@docs/modules/sale/delivery/shipment-state.md`; списание — `@docs/modules/sale/reservation/deduct.md`.

## Как выбрать

- Меняются трек-номер или разрешение доставки — пересчет не нужен; служба, состав или количество — нужен.
- Отгрузка отгружена — возврат отдельным сценарием; иначе меняйте позиции через `setQuantity()`.

## Параметры

- `TRACKING_NUMBER` — трек-номер отправления.
- `allowDelivery()` и `disallowDelivery()` — установить или снять разрешение доставки.
- `setQuantity($quantity)` — количество в позиции отгрузки; при уменьшении разница возвращается в системную отгрузку.
- `delete()` — удалить пользовательскую отгрузку.
- `tryReserve()` и `tryUnreserve()` — резервирование и снятие резерва.
- `DEDUCTED` — фактическое списание товаров, `Y` или `N`.

## Пример

```php
$shipmentId = 67;
$trackingNumber = 'TRACK-123456';

$shipment = $order->getShipmentCollection()->getItemById($shipmentId);

if (!$shipment || $shipment->isSystem())
{
    throw new \RuntimeException('Отгрузка не найдена');
}

$result = $shipment->setField('TRACKING_NUMBER', $trackingNumber);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$allowResult = $shipment->allowDelivery();

if (!$allowResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $allowResult->getErrorMessages()));
}
```

Перераспределение товаров:

```php
$sourceShipment = $order->getShipmentCollection()->getItemById($sourceShipmentId);
$targetShipment = $order->getShipmentCollection()->getItemById($targetShipmentId);

if (
    !$sourceShipment
    || !$targetShipment
    || $sourceShipment->isSystem()
    || $targetShipment->isSystem()
    || $sourceShipment->isShipped()
    || $targetShipment->isShipped()
)
{
    throw new \RuntimeException('Не найдены доступные отгрузки');
}

$sourceItem = $sourceShipment
    ->getShipmentItemCollection()
    ->getItemById($sourceShipmentItemId);

$basketItem = $sourceItem->getBasketItem();

$sourceItem->setQuantity($sourceItem->getQuantity() - $movedQuantity);

$targetItem = $targetShipment
    ->getShipmentItemCollection()
    ->createItem($basketItem);

$targetItem->setQuantity($targetItem->getQuantity() + $movedQuantity);

$order->getShipmentCollection()->calculateDelivery();
$order->doFinalAction(true);
```

Удаление отгрузки возвращает товары в системную отгрузку как нераспределенные. После удаления рассчитайте доставку, выполните `doFinalAction(true)` и обновите сумму неоплаченной оплаты.

Резервирование:

```php
$shipment->tryReserve();
$isReserved = $shipment->isReserved();
$isShipped = $shipment->isShipped();
```

Для частичного резерва сравните `$shipmentItem->getReservedQuantity()` с `$shipmentItem->getQuantity()` у каждой позиции.

## Антипаттерны

### ❌ Изменение количества в отгруженной отгрузке
**Почему плохо:** состав зафиксирован, и изменение нарушает складские данные и документы.
**Как надо:** использовать отдельный сценарий возврата.

### ❌ Установка `DEDUCTED = 'Y'` без проверки склада и состава
**Почему плохо:** списание при неверном количестве или без склада создает расхождения в остатках.
**Как надо:** проверить состав, количество, склад и правила проекта.

### ❌ Прямое изменение системной отгрузки
**Почему плохо:** она хранит нераспределенные позиции, и ручное изменение ломает распределение.
**Как надо:** работать только с пользовательскими отгрузками.

## Чек-лист

- [ ] Изменяется пользовательская отгрузка, а не системная?
- [ ] `TRACKING_NUMBER` и `allowDelivery()` меняются без пересчета стоимости?
- [ ] После смены службы или состава вызваны `calculateDelivery()` и `doFinalAction(true)`?
- [ ] `DEDUCTED = 'Y'` устанавливается после проверки склада и количества?
- [ ] В отгруженной отгрузке количество не меняется?

## Связанные разделы

- @docs/modules/sale/delivery/shipment-state.md — состояние отгрузки.
- @docs/modules/sale/reservation/deduct.md — списание товаров.
- @docs/modules/sale/orders/update/recalc-save.md — пересчет и сохранение.
