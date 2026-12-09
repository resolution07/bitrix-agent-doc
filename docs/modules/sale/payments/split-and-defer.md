---
title: "Несколько оплат и отложенная оплата"
description: "Разделение суммы заказа между несколькими оплатами, изменение существующей оплаты и оплата после проверки менеджером."
ai_summary: "Несколько оплат создают в PaymentCollection: у каждой своя сумма, система и статус. Если заказ ждет проверки менеджером, оплату создают после смены статуса; смена статуса сама не запускает initiatePay()."
tags: [bitrix, sale, payments, partial, split, deferred, status]
---

# Несколько оплат и отложенная оплата

## Описание

Чтобы разделить оплату на несколько частей, создайте несколько объектов `Payment` в `PaymentCollection`. У каждой оплаты своя сумма, платежная система и статус. Сценарий используют для частичной оплаты, оплаты разными системами или сочетания внешней оплаты с внутренним счетом.

Если заказ уже содержит одну неоплаченную оплату на всю сумму, измените ее сумму и добавьте вторую оплату.

Не меняйте сумму оплаченной или возвращенной оплаты без отдельной проверки: такие изменения могут конфликтовать с платежным сервисом, чеками и учетом.

Если заказ должен пройти проверку менеджером, не запускайте платежный сценарий сразу после оформления. Сохраните заказ в статусе ожидания проверки и не создавайте оплату до выбора платежной системы.

## Границы

- Покрывает: несколько `Payment` в `PaymentCollection`, деление суммы заказа, отложенную оплату после смены статуса и `OrderStatus::isAllowPay()`.
- Не покрывает: выбор платежной системы и запуск шаблона оплаты.
- Смежное — `@docs/modules/sale/payments/create.md` и `@docs/modules/sale/orders/update/change-payments.md`.

## Как выбрать

- Покупатель платит частями — несколько `Payment` с отдельными суммами и системами.
- Заказ ждет проверки менеджером — оплата создается после смены статуса.

## Параметры

- `$firstPaymentSum` — сумма первой оплаты; должна быть больше нуля и меньше суммы заказа.
- `$firstPaySystemId`, `$secondPaySystemId` — системы для частей.
- `$statusAwaitingApproval` — статус ожидания проверки в проекте.
- `$statusPaymentAllowed` — статус, при котором оплату можно показать покупателю.
- `OrderStatus::isAllowPay($status)` — проверяет, разрешает ли статус оплату по опции `sale.allow_pay_status`.
- `initiatePay()` — запуск после сохранения заказа и смены статуса.

## Пример

```php
if ($firstPaymentSum <= 0 || $firstPaymentSum >= $order->getPrice())
{
    throw new \RuntimeException('Сумма первой оплаты должна быть больше нуля и меньше суммы заказа');
}

$firstService = \Bitrix\Sale\PaySystem\Manager::getObjectById($firstPaySystemId);
$secondService = \Bitrix\Sale\PaySystem\Manager::getObjectById($secondPaySystemId);

if (!$firstService || !$secondService)
{
    throw new \RuntimeException('Платежная система не найдена');
}

$paymentCollection = $order->getPaymentCollection();

$firstPayment = $paymentCollection->createItem($firstService);
$firstPayment->setField('SUM', $firstPaymentSum);

$secondPayment = $paymentCollection->createItem($secondService);
$secondPayment->setField('SUM', $order->getPrice() - $firstPaymentSum);

$order->save();
```

Отложенная оплата:

```php
$statusAwaitingApproval = 'N';

$result = $order->setField('STATUS_ID', $statusAwaitingApproval);
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$order->save();
```

После проверки менеджер выбирает систему и переводит заказ в статус, при котором оплата разрешена. Смена статуса сама не запускает оплату: серверный код явно вызывает `initiatePay()`.

```php
$service = \Bitrix\Sale\PaySystem\Manager::getObjectById($paySystemId);
$payment = $order->getPaymentCollection()->createItem($service);
$payment->setField('SUM', $order->getPrice());

if (!\Bitrix\Sale\OrderStatus::isAllowPay($statusPaymentAllowed))
{
    throw new \RuntimeException('Выбранный статус не разрешает оплату');
}

$order->setField('STATUS_ID', $statusPaymentAllowed);
$order->save();

$initResult = $service->initiatePay(
    $payment,
    null,
    \Bitrix\Sale\PaySystem\BaseServiceHandler::STRING
);

if (!$initResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $initResult->getErrorMessages()));
}

$paymentHtml = $initResult->getTemplate();
```

Конкретные коды статусов задаются настройками проекта. Показывайте публичную ссылку или форму оплаты только после бизнес-проверки заказа.

## Антипаттерны

### ❌ Сумма первой оплаты больше суммы заказа или равна ей
**Почему плохо:** вторая оплата получит нулевую или отрицательную сумму, и распределение станет некорректным.
**Как надо:** проверять диапазон `0 < $firstPaymentSum < $order->getPrice()`.

### ❌ Показ платежной формы до разрешения статуса
**Почему плохо:** покупатель может оплатить заказ, который еще не прошел проверку.
**Как надо:** создавать оплату и вызывать `initiatePay()` после смены статуса.

## Чек-лист

- [ ] Сумма каждой оплаты больше нуля и меньше суммы заказа?
- [ ] Оплаты создаются в `PaymentCollection`, а не отдельно?
- [ ] Оплата не создается до разрешающего статуса?
- [ ] `initiatePay()` вызывается явно после смены статуса?
- [ ] Сумма оплаченной или возвращенной оплаты не меняется без проверки?

## Связанные разделы

- @docs/modules/sale/payments/create.md — создание оплаты.
- @docs/modules/sale/orders/update/change-payments.md — перераспределение сумм.
- @docs/modules/sale/orders/checkout/confirm-and-pay.md — оплата после проверки.
