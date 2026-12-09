---
title: "Изменение состава корзины заказа"
description: "Порядок изменения количества товара в сохраненном заказе: отгрузки, пересчет позиции, доставка, финальный расчет и оплата."
ai_summary: "Корзина заказа связана с отгрузками и оплатами. При уменьшении количества сначала меняют позицию отгрузки, затем корзину; при увеличении наоборот. После изменений пересчитывают позицию, доставку, заказ и сумму неоплаченной оплаты."
tags: [bitrix, sale, order, basket, quantity, update, shipment]
---

# Изменение состава корзины заказа

## Описание

Корзина сохраненного заказа связана с отгрузками, оплатами и рассчитанной стоимостью. Получите ее через `$order->getBasket()` и измените позиции через `BasketItem`. Не загружайте такую корзину через `Basket::loadItemsForFUser()` и не сохраняйте отдельно через `Basket::save()`.

Порядок действий в заказе:

1. Согласуйте новое количество с позициями пользовательских отгрузок.
2. Измените позицию корзины и проверьте `Result`.
3. Обновите товарные данные через `$basket->refresh()`.
4. Рассчитайте доставку и проверьте ограничения выбранных служб.
5. Выполните `doFinalAction(true)`, приведите неоплаченные оплаты к новой стоимости и повторно проверьте ограничения служб.
6. Сохраните весь заказ через `Order::save()`.

## Границы

- Покрывает: изменение количества позиции, порядок при уменьшении и увеличении, `RefreshFactory`, `calculateDelivery()`, `doFinalAction(true)`, синхронизацию оплаты, `BasketItem::delete()`.
- Не покрывает: общий пересчет и сохранение заказа, состояние отгрузки и списание.
- Пересчет и сохранение — `@docs/modules/sale/orders/update/recalc-save.md`; состояние отгрузки — `@docs/modules/sale/delivery/shipment-state.md`.

## Как выбрать

- Количество уменьшается — сначала позиция отгрузки, затем корзина; увеличивается — наоборот.
- Товар в отгруженной отгрузке — отдельный сценарий возврата; иначе состав менять нельзя.

## Параметры

- `$basketItemId` — позиция из корзины загруженного заказа; должна принадлежать этому заказу.
- `$shipmentId` — пользовательская отгрузка, не системная и не отгруженная.
- `$paymentId` — единственная неоплаченная оплата заказа в примере.
- `$newQuantity` — число больше нуля, отличное от текущего.
- `RefreshFactory::createSingle($basketCode)` — пересчет одной позиции по внутреннему коду корзины.
- `$comparisonTolerance` — допустимая погрешность сравнения дробного количества, в примере `1e-10`.

При уменьшении количества сначала уменьшите количество в позиции отгрузки, иначе новое количество корзины окажется меньше распределенного и `setField()` вернет ошибку. При увеличении сначала измените корзину, затем распределите добавленное количество из системной отгрузки в пользовательскую.

## Пример

```php
$basketItemId = 789;
$shipmentId = 67;
$paymentId = 45;
$newQuantity = 2.0;
$comparisonTolerance = 1e-10;

$ensureSuccess = static function (
    \Bitrix\Main\Result $result,
    string $message
): void
{
    if (!$result->isSuccess())
    {
        throw new \RuntimeException(
            $message . ': ' . implode('; ', $result->getErrorMessages())
        );
    }
};

$basket = $order->getBasket();
$basketItem = $basket->getItemById($basketItemId);

if (!$basketItem)
{
    throw new \RuntimeException('Позиция корзины не найдена');
}

$shipment = $order->getShipmentCollection()->getItemById($shipmentId);

if (!$shipment || $shipment->isSystem() || $shipment->isShipped())
{
    throw new \RuntimeException('Нет доступной пользовательской отгрузки');
}

$shipmentItem = $shipment
    ->getShipmentItemCollection()
    ->getItemByBasketId($basketItemId);

if (!$shipmentItem)
{
    throw new \RuntimeException('Позиция отгрузки не найдена');
}

$oldQuantity = $basketItem->getQuantity();
$distributedQuantity = $order
    ->getShipmentCollection()
    ->getBasketItemDistributedQuantity($basketItem);

if (
    $newQuantity <= 0
    || abs($newQuantity - $oldQuantity) < $comparisonTolerance
)
{
    throw new \RuntimeException('Некорректное новое количество');
}

if (
    abs($shipmentItem->getQuantity() - $oldQuantity) >= $comparisonTolerance
    || abs($distributedQuantity - $oldQuantity) >= $comparisonTolerance
)
{
    throw new \RuntimeException('Товар распределен не только в выбранную отгрузку');
}

if ($newQuantity < $oldQuantity)
{
    $ensureSuccess(
        $shipmentItem->setQuantity($newQuantity),
        'Не удалось уменьшить количество в отгрузке'
    );
}

$ensureSuccess(
    $basketItem->setField('QUANTITY', $newQuantity),
    'Не удалось изменить количество в корзине'
);

if ($newQuantity > $oldQuantity)
{
    $ensureSuccess(
        $shipmentItem->setQuantity($newQuantity),
        'Не удалось увеличить количество в отгрузке'
    );
}

$ensureSuccess(
    $basket->refresh(
        \Bitrix\Sale\Basket\RefreshFactory::createSingle(
            $basketItem->getBasketCode()
        )
    ),
    'Не удалось обновить данные товара'
);

$ensureSuccess(
    $order->getShipmentCollection()->calculateDelivery(),
    'Не удалось рассчитать доставку'
);

$ensureSuccess($order->doFinalAction(true), 'Не удалось пересчитать заказ');

$paymentCollection = $order->getPaymentCollection();
$payment = $paymentCollection->getItemById($paymentId);

if ($paymentCollection->count() !== 1 || !$payment || $payment->isPaid())
{
    throw new \RuntimeException('Сценарий требует одну неоплаченную оплату');
}

$ensureSuccess(
    $payment->setField('SUM', $order->getPrice()),
    'Не удалось обновить сумму оплаты'
);

$ensureSuccess($order->save(), 'Не удалось сохранить заказ');
```

Чтобы удалить товар, вызовите `BasketItem::delete()`. Объектная модель удалит связанные позиции отгрузок, если операция разрешена. После удаления выполните тот же пересчет и согласуйте оплаты. Если товар входит в отгруженную отгрузку, не меняйте состав корзины без отдельного сценария возврата.

## Антипаттерны

### ❌ Уменьшение количества только в корзине
**Почему плохо:** новое количество окажется меньше уже распределенного по отгрузкам, и `setField()` вернет ошибку.
**Как надо:** сначала уменьшить количество в позиции отгрузки.

### ❌ Пересчет заказа после каждого изменения по отдельности
**Почему плохо:** скидки и налоги считаются на несогласованном состоянии и повторно.
**Как надо:** подготовить все изменения и выполнить один финальный расчет.

### ❌ Изменение состава корзины в отгруженном заказе
**Почему плохо:** состав отгрузки зафиксирован, и изменение нарушает распределение товаров.
**Как надо:** использовать отдельный сценарий возврата.

## Чек-лист

- [ ] При уменьшении количества позиция отгрузки меняется до корзины?
- [ ] При увеличении количества сначала меняется корзина, затем отгрузка?
- [ ] Отгрузка пользовательская и не отгружена?
- [ ] После изменений вызваны `calculateDelivery()` и `doFinalAction(true)`?
- [ ] Сумма единственной неоплаченной оплаты синхронизирована с `getPrice()`?

## Связанные разделы

- @docs/modules/sale/basket/edit-items.md — изменение позиции корзины.
- @docs/modules/sale/orders/update/recalc-save.md — пересчет и сохранение.
- @docs/modules/sale/delivery/shipment-state.md — списание и разрешение доставки.
