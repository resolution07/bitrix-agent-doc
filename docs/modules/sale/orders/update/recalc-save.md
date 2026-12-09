---
title: "Пересчет, купон и сохранение заказа"
description: "doFinalAction после изменений, применение купона к сохраненному заказу, обработка предупреждений, проверка состояния и отличие удаления от обновления."
ai_summary: "doFinalAction(true) запускает расчет скидок и налогов после значимых изменений. Купон добавляют через DiscountCouponsManager в режиме MODE_ORDER и проверяют статус APPLYED. После save() заказ перезагружают и сверяют важные поля."
tags: [bitrix, sale, order, update, dofinalaction, coupons, save]
---

# Пересчет, купон и сохранение заказа

## Описание

`Order::doFinalAction(true)` применяет отложенные действия после изменений, значимых для расчета. Аргумент `true` сообщает, что изменились данные, значимые для стоимости, и запускает финальный расчет скидок, налогов и рассчитанных полей. Перед вызовом отдельно рассчитайте доставку, если изменились служба, местоположение или состав отгрузок.

Пересчет нужен после изменения состава или количества товаров, применения или удаления скидок и купонов, смены местоположения, смены службы, состава или стоимости доставки, изменения данных для налогов. Для статуса, отмены, трек-номера, контакта или комментария пересчет обычно не нужен.

После финального расчета синхронизируйте сумму единственной неоплаченной оплаты с `Order::getPrice()` и повторно проверьте ограничения выбранных служб.

## Границы

- Покрывает: `doFinalAction(true)`, применение купона через `DiscountCouponsManager` в `MODE_ORDER`, проверку `STATUS_APPLYED`, предупреждения `save()`, перезагрузку и сверку, удаление.
- Не покрывает: пересчет после изменения состава корзины, общую работу с купонами.
- Состав корзины — `@docs/modules/sale/orders/update/change-basket.md`; купоны — `@docs/modules/sale/discounts/coupons.md`.

## Как выбрать

- Изменились состав, скидки, адрес, доставка или налоги — `doFinalAction(true)`; статус, комментарий или трек-номер — без пересчета.
- Отказ покупателя — `CANCELED = 'Y'`; физическое удаление — только по регламенту.

## Параметры

- `doFinalAction(true)` — расчет скидок, налогов и итоговых полей.
- `DiscountCouponsManager::init(MODE_ORDER, ['userId' => ..., 'orderId' => ...])` — инициализация для сохраненного заказа.
- `DiscountCouponsManager::add($code)` — принять купон; `true` не подтверждает применение скидки.
- `DiscountCouponsManager::get(true, ['COUPON' => $code], true, true)` — результат проверки купона.
- `STATUS_APPLYED` — статус примененного купона.
- `getWarningMessages()` — предупреждения сохранения.

## Пример

```php
use Bitrix\Sale\DiscountCouponsManager;

$couponCode = 'SALE10';

DiscountCouponsManager::init(
    DiscountCouponsManager::MODE_ORDER,
    [
        'userId' => $order->getUserId(),
        'orderId' => $order->getId(),
    ]
);

if (!DiscountCouponsManager::add($couponCode))
{
    throw new \RuntimeException('Не удалось добавить купон в расчет');
}

$finalActionResult = $order->doFinalAction(true);

if (!$finalActionResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $finalActionResult->getErrorMessages()));
}

$coupons = DiscountCouponsManager::get(
    true,
    ['COUPON' => $couponCode],
    true,
    true
);

$coupon = $coupons ? reset($coupons) : null;

if (!$coupon || ($coupon['STATUS'] ?? null) !== DiscountCouponsManager::STATUS_APPLYED)
{
    throw new \RuntimeException('Купон не применился к заказу');
}
```

Сохранение и проверка:

```php
$saveResult = $order->save();

if (!$saveResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $saveResult->getErrorMessages()));
}

foreach ($saveResult->getWarningMessages() as $warningMessage)
{
    error_log($warningMessage);
}

$storedOrder = \Bitrix\Sale\Order::load($order->getId());

if (!$storedOrder)
{
    throw new \RuntimeException('Не удалось загрузить заказ после сохранения');
}

if ($storedOrder->getField('STATUS_ID') !== $order->getField('STATUS_ID'))
{
    throw new \RuntimeException('Сохраненное состояние заказа отличается');
}
```

При обновлении объекты передают в базу только измененные поля. При этом `setField()`, пересчет, синхронизация коллекций и обработчики могут изменить дополнительные поля.

## Удаление и обновление

События `OnSaleOrderDeleted`, `OnSalePaymentDeleted`, `OnSaleShipmentDeleted` и `OnSalePropertyValueDeleted` относятся к физическому удалению. Отмена через `setField('CANCELED', 'Y')` не является удалением и не вызывает `OnSaleOrderDeleted`: для отмены используйте `OnSaleOrderCanceled`. Удаленный заказ нельзя восстановить установкой `CANCELED = 'N'`.

## Антипаттерны

### ❌ Считать `add()` подтверждением применения купона
**Почему плохо:** купон может быть принят, но не примениться к условиям заказа.
**Как надо:** после пересчета проверить `STATUS` купона.

### ❌ Повторный `save()` с тем же объектом после предупреждения
**Почему плохо:** причина может сохраниться, а обработчики выполнятся повторно.
**Как надо:** разобрать предупреждения, перезагрузить заказ и проверить необходимость повтора.

### ❌ `Order::delete()` для обычного отказа покупателя
**Почему плохо:** история, отчеты и интеграции теряют данные.
**Как надо:** отменить заказ через `CANCELED = 'Y'`.

## Чек-лист

- [ ] `doFinalAction(true)` вызван после изменений, значимых для стоимости?
- [ ] Перед `doFinalAction()` рассчитана доставка, если она изменилась?
- [ ] Купон проверен по `STATUS_APPLYED`, а не по результату `add()`?
- [ ] Предупреждения `getWarningMessages()` обработаны после `save()`?
- [ ] После сохранения заказ перезагружен и важные поля сверены?

## Связанные разделы

- @docs/modules/sale/orders/update/change-basket.md — пересчет после изменения состава.
- @docs/modules/sale/discounts/coupons.md — работа с купонами.
- @docs/modules/sale/orders/update/full-example.md — полный сценарий изменения.
