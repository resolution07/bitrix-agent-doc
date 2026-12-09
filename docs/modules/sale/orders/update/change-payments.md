---
title: "Изменение оплат сохраненного заказа"
description: "Изменение суммы неоплаченной оплаты, перераспределение суммы между оплатами и удаление неоплаченной оплаты."
ai_summary: "Оплату получают из PaymentCollection и меняют методами Payment. Подтвержденную оплату нельзя менять этим сценарием: нужна отмена платежа или возврат. Суммы оплат не пересчитывают товары, скидки и доставку."
tags: [bitrix, sale, order, payments, update, refund]
---

# Изменение оплат сохраненного заказа

## Описание

Получите оплату из `PaymentCollection` и измените ее через методы объекта `Payment`. Не записывайте напрямую поля заказа `SUM_PAID` и `PAYED`: они отражают состояние оплат.

Состояние подтвержденной оплаты изменяйте через `$payment->setPaid('Y')` или обработчик платежной системы. Значение `Y` подтверждает оплату, `N` снимает подтверждение. Такой переход может вызвать операции платежной системы, создание кассовых чеков и события оплаты.

Заказ переходит в оплаченное состояние, когда сумма оплат с признаком `PAID = Y` достигает стоимости заказа. При нескольких частичных оплатах проверяйте результат `setPaid()` для каждой части.

## Границы

- Покрывает: `PaymentCollection`, `Payment::setField('SUM')`, перераспределение суммы, `Payment::delete()`, `setPaid()`, состояние подтвержденной оплаты.
- Не покрывает: создание оплаты, возвраты и отмену платежа.
- Создание оплаты — `@docs/modules/sale/payments/create.md`; возвраты — `@docs/modules/sale/payments/refunds.md`.

## Как выбрать

- Оплата не подтверждена — меняйте `SUM`; подтверждена — нужен возврат или отмена платежа.

## Параметры

- `$paymentId` — идентификатор из `PaymentCollection`; оплата должна принадлежать заказу и не быть подтвержденной.
- `$newPaymentSum` — новая сумма в валюте заказа.
- `Payment::setField('SUM', $sum)` — изменить сумму, возвращает `Result`.
- `Payment::delete()` — удалить неоплаченную оплату из коллекции в памяти.

## Пример

Изменение одной оплаты:

```php
$paymentId = 45;
$newPaymentSum = 1500.00;

$payment = $order->getPaymentCollection()->getItemById($paymentId);

if (!$payment)
{
    throw new \RuntimeException('Оплата не найдена в заказе');
}

if ($payment->isPaid())
{
    throw new \RuntimeException(
        'Нельзя менять сумму подтвержденной оплаты этим сценарием'
    );
}

$result = $payment->setField('SUM', $newPaymentSum);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

Перераспределение суммы между двумя неоплаченными оплатами:

```php
$firstPaymentSum = 1500.00;
$firstPayment = $order->getPaymentCollection()->getItemById($firstPaymentId);
$secondPayment = $order->getPaymentCollection()->getItemById($secondPaymentId);

if (!$firstPayment || !$secondPayment || $firstPayment->isPaid() || $secondPayment->isPaid())
{
    throw new \RuntimeException('Требуются две неоплаченные оплаты');
}

if ($firstPaymentSum < 0 || $firstPaymentSum > $order->getPrice())
{
    throw new \RuntimeException('Некорректная сумма первой оплаты');
}

$firstPayment->setField('SUM', $firstPaymentSum);
$secondPayment->setField('SUM', $order->getPrice() - $firstPaymentSum);

$order->save();
```

Удаление неоплаченной оплаты:

```php
$payment = $order->getPaymentCollection()->getItemById($paymentId);

if (!$payment)
{
    throw new \RuntimeException('Оплата не найдена');
}

$deleteResult = $payment->delete();

if (!$deleteResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $deleteResult->getErrorMessages()));
}

$order->save();
```

Изменение сумм оплат не пересчитывает товары, скидки и доставку. Если стоимость заказа изменилась раньше, сначала пересчитайте заказ, затем распределите актуальную сумму.

## Антипаттерны

### ❌ Изменение суммы подтвержденной оплаты
**Почему плохо:** изменение конфликтует с платежным сервисом, чеками и учетом; нужен возврат или отмена платежа.
**Как надо:** оформлять отмену платежа или возврат по правилам платежной системы.

### ❌ Запись `SUM_PAID` и `PAYED` напрямую
**Почему плохо:** значения должны следовать из подтвержденных оплат, иначе заказ считается неверно оплаченным.
**Как надо:** менять оплаты через `PaymentCollection` и сохранять заказ.

### ❌ Удаление оплаты без проверки остатка к оплате
**Почему плохо:** заказ останется без оплаты на нужную сумму и не сможет быть оплачен.
**Как надо:** создать новую оплату или перераспределить сумму до сохранения.

## Чек-лист

- [ ] Изменяемая оплата не подтверждена?
- [ ] Суммы меняются через `Payment::setField('SUM')`, а не прямой записью `SUM_PAID`?
- [ ] `SUM_PAID` и `PAYED` не записываются напрямую?
- [ ] После удаления оплаты остаток к оплате закрыт другой оплатой?
- [ ] Для подтвержденной оплаты используется отмена платежа или возврат?

## Связанные разделы

- @docs/modules/sale/payments/create.md — создание оплаты.
- @docs/modules/sale/payments/refunds.md — возвраты оплаты.
- @docs/modules/sale/orders/update/change-basket.md — пересчет после изменения стоимости.
