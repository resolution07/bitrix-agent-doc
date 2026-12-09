---
title: "Расчет стоимости доставки"
description: "calculateDeliveryPrice для одной отгрузки, состав CalculationResult, пересчет всех отгрузок и ручная стоимость доставки."
ai_summary: "calculateDeliveryPrice() возвращает CalculationResult с ценой, сроком и описанием. Коллекция calculateDelivery() пересчитывает все несистемные отгрузки, пропуская системную и отгрузки с CUSTOM_PRICE_DELIVERY = Y."
tags: [bitrix, sale, delivery, price, calculationresult, shipments]
---

# Расчет стоимости доставки

## Описание

Метод `Delivery\Services\Manager::calculateDeliveryPrice()` рассчитывает стоимость одной отгрузки и возвращает `Bitrix\Sale\Delivery\CalculationResult`.

Результат хранит стоимость, срок и описание: `getDeliveryPrice()` — стоимость без дополнительных услуг, `getExtraServicesPrice()` — стоимость выбранных услуг, `getPrice()` — итоговая стоимость с услугами, `getPeriodFrom()`, `getPeriodTo()`, `getPeriodType()` — срок доставки, `getDescription()` и `getPeriodDescription()` — описание расчета и срока.

Чтобы пересчитать все несистемные отгрузки заказа, используйте `ShipmentCollection::calculateDelivery()`. Коллекция пропускает системную отгрузку. Если у отгрузки установлен флаг ручной цены `CUSTOM_PRICE_DELIVERY = 'Y'`, коллекция не вызывает обработчик доставки и берет текущую цену отгрузки.

## Границы

- Покрывает: `calculateDeliveryPrice()`, состав `CalculationResult`, `ShipmentCollection::calculateDelivery()`, `CUSTOM_PRICE_DELIVERY`, `BASE_PRICE_DELIVERY`.
- Не покрывает: состав отгрузки и стоимость дополнительных услуг.
- Смежное — `@docs/modules/sale/delivery/shipments.md`: состав отгрузки; `@docs/modules/sale/delivery/extra-services.md`: стоимость дополнительных услуг.

## Как выбрать

- Если нужна стоимость одной отгрузки — `calculateDeliveryPrice()`.
- Если нужно пересчитать все несистемные отгрузки — `ShipmentCollection::calculateDelivery()`.
- Если цена задана вручную — установите `CUSTOM_PRICE_DELIVERY = 'Y'`.

## Параметры

- `$shipment` — отгрузка с составом и адресными данными.
- `$deliveryId` — идентификатор службы доставки.
- `$shipment->getExtraServices()` — выбранные дополнительные услуги.
- `BASE_PRICE_DELIVERY` — базовая стоимость доставки до скидок и ручных изменений.
- `PRICE_DELIVERY` — итоговая стоимость доставки.

## Пример

```php
$calculationResult = \Bitrix\Sale\Delivery\Services\Manager::calculateDeliveryPrice(
    $shipment,
    $deliveryId,
    $shipment->getExtraServices()
);

if (!$calculationResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $calculationResult->getErrorMessages()));
}

$result = $shipment->setField(
    'BASE_PRICE_DELIVERY',
    $calculationResult->getPrice()
);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

Пересчет всех отгрузок заказа:

```php
$result = $order->getShipmentCollection()->calculateDelivery();

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$order->doFinalAction(true);
```

После расчета стоимости доставки выполните финальный расчет заказа: он обновит скидки, налоги и итоговые суммы.

## Антипаттерны

### ❌ Запись стоимости доставки без расчета обработчиком
**Почему плохо:** обработчик учитывает вес, местоположение, ограничения и дополнительные услуги; ручное значение расходится с правилами службы.
**Как надо:** рассчитывать через `calculateDeliveryPrice()` или `calculateDelivery()`.

### ❌ Вызов расчета до заполнения состава отгрузки
**Почему плохо:** стоимость зависит от веса и состава, и результат окажется неверным.
**Как надо:** сначала добавить позиции и установить количества, затем рассчитывать доставку.

### ❌ Финальный расчет заказа без пересчета доставки
**Почему плохо:** итоговая сумма останется рассчитанной для прежней стоимости доставки.
**Как надо:** сначала `calculateDelivery()`, затем `doFinalAction(true)`.

## Чек-лист

- [ ] Стоимость считается через `calculateDeliveryPrice()` или `calculateDelivery()`, а не пишется вручную?
- [ ] Состав и количество отгрузки заполнены до расчета доставки?
- [ ] После расчета доставки вызывается `$order->doFinalAction(true)`?
- [ ] Значение из `CalculationResult` записывается в `BASE_PRICE_DELIVERY`?
- [ ] Отгрузки с `CUSTOM_PRICE_DELIVERY = 'Y'` не пересчитываются обработчиком?

## Связанные разделы

- @docs/modules/sale/delivery/shipments.md — состав отгрузки.
- @docs/modules/sale/delivery/extra-services.md — стоимость дополнительных услуг.
- @docs/modules/sale/orders/update/recalc-save.md — пересчет заказа.
