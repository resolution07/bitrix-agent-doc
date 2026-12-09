---
title: "Возврат оплаты"
description: "Возврат через Payment::setReturn для внешней системы и внутреннего счета, частичный возврат через Service::refund и проверка поддержки."
ai_summary: "setReturn() принимает RETURN_PS, RETURN_INNER или RETURN_NONE и возвращает полную сумму оплаты. Для частичного возврата вызывают Service::refund() с суммой. RETURN_NONE меняет только поле IS_RETURN и не отменяет операцию во внешней системе."
tags: [bitrix, sale, payments, refund, irefund, is_return]
---

# Возврат оплаты

## Описание

Возврат выполняйте через `Payment::setReturn()`. Метод принимает одно из трех значений:

- `Payment::RETURN_INNER` — возврат на внутренний счет;
- `Payment::RETURN_PS` — возврат через платежную систему;
- `Payment::RETURN_NONE` — отмена признака возврата.

Для возврата через платежную систему обработчик должен поддерживать интерфейс `Bitrix\Sale\PaySystem\IRefund` или `IRefundExtended`. Если система не поддерживает возврат, результат вернет ошибку. В этом сценарии `setReturn()` запускает возврат через сервис, а не только меняет поле `IS_RETURN`.

Сумма возврата через `setReturn()` равна сумме оплаты. Для частичного возврата вызовите `PaySystem\Service::refund()` и передайте сумму.

## Границы

- Покрывает: `Payment::setReturn()` со значениями `RETURN_PS`, `RETURN_INNER` и `RETURN_NONE`, `Service::refund()` и `isRefundable()`.
- Не покрывает: запуск оплаты и интерфейсы обработчика целиком.
- Смежное — `@docs/modules/sale/payments/pay-flow.md` и `@docs/modules/sale/payments/handler.md`.

## Как выбрать

- Нужен полный возврат через платежную систему — `setReturn(Payment::RETURN_PS)`.
- Нужен возврат на внутренний счет покупателя — `setReturn(Payment::RETURN_INNER)`.
- Нужен частичный возврат — `Service::refund()` с суммой.

## Параметры

- `$payment->isPaid()` — возврат возможен только для оплаченной оплаты.
- `Payment::RETURN_PS` — возврат через платежную систему.
- `Payment::RETURN_INNER` — возврат на внутренний счет покупателя.
- `Payment::RETURN_NONE` — сбросить признак возврата в объекте оплаты.
- `Service::isRefundable()` — поддерживает ли система возврат.
- `$partialRefundSum` — сумма частичного возврата, больше нуля и меньше суммы оплаты.

## Пример

```php
if (!$payment->isPaid())
{
    throw new \RuntimeException('Нельзя вернуть неоплаченную оплату');
}

$result = $payment->setReturn(\Bitrix\Sale\Payment::RETURN_PS);
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$saveResult = $order->save();
if (!$saveResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $saveResult->getErrorMessages()));
}
```

Возврат на внутренний счет:

```php
$result = $payment->setReturn(\Bitrix\Sale\Payment::RETURN_INNER);
```

Сброс признака возврата:

```php
$result = $payment->setReturn(\Bitrix\Sale\Payment::RETURN_NONE);
```

Частичный возврат:

```php
$partialRefundSum = 1000.0;

if ($partialRefundSum <= 0 || $partialRefundSum >= $payment->getSum())
{
    throw new \InvalidArgumentException('Неверная сумма частичного возврата');
}

$service = $payment->getPaySystem();
if (!$service || !$service->isRefundable())
{
    throw new \RuntimeException('Платежная система не поддерживает возврат');
}

$result = $service->refund($payment, $partialRefundSum);
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

`Service::refund()` передает сумму обработчику, но не устанавливает признак полного возврата в объекте оплаты.

## Антипаттерны

### ❌ Возврат неоплаченной оплаты
**Почему плохо:** возвращать нечего, а внешняя система вернет ошибку или создаст некорректную операцию.
**Как надо:** проверять `isPaid()` перед возвратом.

### ❌ Использование `RETURN_NONE` как отмены возврата во внешней системе
**Почему плохо:** метод только меняет поле `IS_RETURN` на `N` и не отменяет финансовую операцию.
**Как надо:** для отмены возврата использовать операции платежного сервиса.

### ❌ Возврат неподдерживаемой суммой без проверки интерфейса
**Почему плохо:** обработчик может не поддерживать частичный возврат, и операция завершится ошибкой.
**Как надо:** проверять `isRefundable()` и правила конкретного обработчика.

## Чек-лист

- [ ] Возврат выполняется только для оплаченной оплаты (`isPaid()`)?
- [ ] Полный и частичный возврат различаются по способу вызова?
- [ ] Для внешнего возврата проверена поддержка `isRefundable()`?
- [ ] `RETURN_NONE` не используется как отмена операции в сервисе?
- [ ] После возврата вызывается `Order::save()`?

## Связанные разделы

- @docs/modules/sale/payments/pay-flow.md — запуск оплаты и ручное подтверждение.
- @docs/modules/sale/payments/handler.md — интерфейсы обработчика.
- @docs/modules/sale/orders/update/change-payments.md — изменение оплат заказа.
