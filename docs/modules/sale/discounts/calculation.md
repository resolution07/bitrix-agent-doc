---
title: "Расчет правил для корзины и заказа"
description: "Предварительный расчет корзины, применение правил к заказу, расчет доставки и подстановка купона в нужном режиме."
ai_summary: "Корзину без заказа считают через Discount::buildFromBasket() и calculate(). Заказ — через doFinalAction(true) с последующим save(). Для существующего заказа используют MODE_ORDER, для нового купона при оформлении — MODE_CLIENT. Доставку пересчитывают до финального расчета."
tags: [bitrix, sale, discounts, calculation, order, delivery]
---

# Расчет правил для корзины и заказа

## Описание

Правила применяются, когда условия подходят под корзину или заказ и действие может изменить расчет. Для корзины без заказа создайте контекст покупателя, постройте объект скидок через `Discount::buildFromBasket()` и выполните `calculate()`. Для заказа правила применяются через `Order::doFinalAction(true)`: метод получает объект скидок заказа, запускает расчет, применяет результат к корзине, доставке и налогам. После расчета сохраните заказ через `Order::save()`.

Если правило не требует купон, достаточно пересчитать и сохранить заказ. Если покупатель вводит купон при оформлении, инициализируйте менеджер купонов в режиме клиента, добавьте купон и затем пересчитайте заказ.

## Границы

- Покрывает: расчет корзины через `Discount::buildFromBasket()`, заказа через `doFinalAction(true)`, расчет доставки, режимы купонов.
- Не покрывает: структуру правил и диагностику результата.
- Смежное — `@docs/modules/sale/discounts/coupons.md`: режимы и статусы купонов; `@docs/modules/sale/discounts/result-and-troubleshooting.md`: чтение результата и причины отказа.

## Как выбрать

- Если корзина без заказа — `buildFromBasket()` и `calculate()`.
- Если оформляется или существует заказ — `doFinalAction(true)`, затем `save()`.
- Если купон вводит покупатель — инициализируйте `MODE_CLIENT`.
- Если пересчитывается сохраненный заказ — `MODE_ORDER` с `orderId`.

## Параметры

- `$basket->refresh()` — обновить товарные данные корзины.
- `new Discount\Context\Fuser($basket->getFUserId(true))` — контекст покупателя.
- `Discount::buildFromBasket($basket, $context)` — объект скидок для корзины.
- `$discount->calculate()` — расчет правил.
- `$discount->getApplyResult(true)` / `getShowPrices()` — результат и цены для показа.
- `$order->doFinalAction(true)` — применить правила к заказу.
- `$order->getDiscount()->getApplyResult(false)` — результат расчета заказа.
- `$shipmentCollection->calculateDelivery()` — рассчитать доставку до финального расчета.

## Пример

Заказ без купона:

```php
$calculateResult = $order->doFinalAction(true);
if (!$calculateResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $calculateResult->getErrorMessages()));
}

$saveResult = $order->save();
if (!$saveResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $saveResult->getErrorMessages()));
}
```

Заказ с новым купоном:

```php
\Bitrix\Sale\DiscountCouponsManager::init(
    \Bitrix\Sale\DiscountCouponsManager::MODE_CLIENT,
    [
        'userId' => $order->getUserId(),
    ]
);

if (!\Bitrix\Sale\DiscountCouponsManager::add($couponCode))
{
    throw new \RuntimeException('Не удалось добавить купон в расчет');
}

$calculateResult = $order->doFinalAction(true);
if (!$calculateResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $calculateResult->getErrorMessages()));
}

$saveResult = $order->save();
if (!$saveResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $saveResult->getErrorMessages()));
}
```

Существующий заказ: используйте режим `MODE_ORDER`, он загружает купоны, уже связанные с заказом, и позволяет добавить новые.

```php
\Bitrix\Sale\DiscountCouponsManager::init(
    \Bitrix\Sale\DiscountCouponsManager::MODE_ORDER,
    [
        'userId' => $order->getUserId(),
        'orderId' => $order->getId(),
    ]
);
```

Расчет правил для доставки:

```php
$shipmentCollection = $order->getShipmentCollection();

$deliveryResult = $shipmentCollection->calculateDelivery();
if (!$deliveryResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $deliveryResult->getErrorMessages()));
}

$calculateResult = $order->doFinalAction(true);
if (!$calculateResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $calculateResult->getErrorMessages()));
}

$applyResult = $order->getDiscount()->getApplyResult(false);
$deliveryDiscounts = [];

foreach ($applyResult['APPLY_BLOCKS'] ?? [] as $applyBlock)
{
    foreach ($applyBlock['ORDER'] ?? [] as $discount)
    {
        foreach ($discount['RESULT']['DELIVERY'] ?? [] as $deliveryResult)
        {
            $deliveryDiscounts[] = $deliveryResult;
        }
    }
}
```

Правило не изменит доставку, если у отгрузки установлена пользовательская стоимость доставки или доставка не подходит под условия.

После сохранения заказ хранит итоговую сумму, скидки на позиции корзины, скидки на доставку и примененные купоны. Сохраняйте заказ целиком, а не отдельные строки скидок.

## Антипаттерны

### ❌ Сохранение строк скидок вместо `Order::save()`
**Почему плохо:** нарушается связность результата расчета с позициями корзины, доставкой и налогами.
**Как надо:** сохранять весь заказ после `doFinalAction(true)`.

### ❌ Расчет доставки после `doFinalAction(true)`
**Почему плохо:** правило доставки проверяется по нерассчитанной стоимости, скидка на доставку не применится.
**Как надо:** вызывать `calculateDelivery()` до финального расчета заказа.

### ❌ Использование `MODE_CLIENT` для редактирования сохраненного заказа
**Почему плохо:** не загружаются купоны, уже связанные с заказом, и расчет расходится с сохраненным результатом.
**Как надо:** `MODE_ORDER` с `orderId`.

## Чек-лист

- [ ] Для корзины без заказа используется `buildFromBasket()` и `calculate()`?
- [ ] Для заказа вызывается `doFinalAction(true)`, затем `Order::save()`?
- [ ] Доставка пересчитана через `calculateDelivery()` до финального расчета?
- [ ] Для сохраненного заказа инициализирован `MODE_ORDER` с `orderId`?
- [ ] Строки скидок не сохраняются отдельно от заказа?

## Связанные разделы

- @docs/modules/sale/discounts/coupons.md — режимы и статусы купонов.
- @docs/modules/sale/discounts/result-and-troubleshooting.md — чтение результата и причины отказа.
- @docs/modules/sale/discounts/overview.md — этапы расчета.
