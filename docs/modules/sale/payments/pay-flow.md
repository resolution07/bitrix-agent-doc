---
title: "Запуск оплаты, повторная оплата и внутренний счет"
description: "initiatePay и режимы вывода шаблона, данные ServiceResult, рекуррентные платежи, ручное подтверждение и оплата с баланса."
ai_summary: "initiatePay() вызывает обработчик и возвращает ServiceResult: шаблон, ссылку, QR-код или данные для полей оплаты. Повторная оплата требует IRecurring. Ручное подтверждение делают setPaid('Y'), оплату с баланса — через внутреннюю систему."
tags: [bitrix, sale, payments, initiatepay, recurring, internal]
---

# Запуск оплаты, повторная оплата и внутренний счет

## Описание

После выбора платежной системы запустите ее через объект сервиса. `initiatePay()` вызывает обработчик платежной системы и возвращает `ServiceResult`.

Третий параметр задает режим вывода шаблона:

- `BaseServiceHandler::STRING` — возвращает HTML-шаблон строкой через `ServiceResult::getTemplate()`;
- `BaseServiceHandler::STREAM` — сразу подключает шаблон и выводит его в поток.

Обработчик может заполнить `ServiceResult` HTML-формой или блоком оплаты (`setTemplate()`), ссылкой на оплату (`setPaymentUrl()`), QR-кодом (`setQr()`), данными для полей оплаты (`setPsData()`) и ошибками. Если `getPsData()` содержит данные, `PaySystem\Service::initiatePay()` запишет их в оплату через `setFields()` и сохранит заказ.

## Границы

- Покрывает: `initiatePay()`, режимы `STRING` и `STREAM`, данные `ServiceResult`, рекуррентные платежи `IRecurring`, `setPaid()` и оплату внутренним счетом.
- Не покрывает: возвраты и деление суммы заказа между несколькими оплатами.
- Смежное — `@docs/modules/sale/payments/refunds.md` и `@docs/modules/sale/payments/split-and-defer.md`.

## Как выбрать

- Нужен HTML-шаблон строкой — режим `BaseServiceHandler::STRING`.
- Нужен немедленный вывод формы в поток — `BaseServiceHandler::STREAM`.
- Нужно повторное списание по токену — `repeatRecurrent()` после `isRecurring()`.

## Параметры

```php
$result = $service->initiatePay(
    $payment,
    \Bitrix\Main\Context::getCurrent()->getRequest(),
    \Bitrix\Sale\PaySystem\BaseServiceHandler::STRING
);
```

Повторная оплата возможна, если обработчик реализует `IRecurring`. Сервис проверяет поддержку через `isRecurring()`, запускает списание через `repeatRecurrent()` и отменяет через `cancelRecurrent()`. Токен хранится в поле `PS_RECURRING_TOKEN`, если обработчик передал его в данных сервиса.

Оплата внутренним счетом использует систему, которая платит средствами с баланса покупателя: `PaySystem\Manager::getInnerPaySystemId()`. Проверить принадлежность оплаты к внутреннему счету можно через `Payment::isInner()`.

## Пример

```php
$service = $payment->getPaySystem();
if (!$service)
{
    throw new \RuntimeException('Для оплаты не задана платежная система');
}

$result = $service->initiatePay(
    $payment,
    \Bitrix\Main\Context::getCurrent()->getRequest(),
    \Bitrix\Sale\PaySystem\BaseServiceHandler::STRING
);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

echo $result->getTemplate();
```

Повторная оплата:

```php
if ($service->isRecurring($payment))
{
    $result = $service->repeatRecurrent($payment);

    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }
}
```

Ручное подтверждение:

```php
$result = $payment->setPaid('Y');
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$order->save();

if ($payment->isPaid())
{
    echo $order->getPaymentCollection()->getPaidSum();
}
```

Для автоматизированных систем статус оплаты обычно меняет обработчик при обработке ответа сервиса. Не дублируйте это действие в шаблоне платежной системы.

## Антипаттерны

### ❌ Установка `setPaid('Y')` в шаблоне или обработчике ответа вручную
**Почему плохо:** сервис применяет результат сам по типу операции `MONEY_COMING`; ручная установка дублирует и искажает состояние.
**Как надо:** возвращать корректный `ServiceResult` и позволять сервису применить его.

### ❌ Запуск повторной оплаты без проверки `isRecurring()`
**Почему плохо:** обработчик может не поддерживать рекуррентные списания, и операция завершится ошибкой.
**Как надо:** проверять поддержку перед вызовом.

### ❌ Использование `setPaid('N')` для возврата денег
**Почему плохо:** снятие признака оплаты не возвращает средства во внешней системе.
**Как надо:** оформлять возврат через `setReturn()` или `Service::refund()`.

## Чек-лист

- [ ] Режим `STRING` или `STREAM` выбран по сценарию вывода?
- [ ] Повторная оплата запускается только после `isRecurring()`?
- [ ] Статус оплаты не устанавливается вручную в шаблоне?
- [ ] Возврат оформляется через `setReturn()` или `Service::refund()`?
- [ ] Данные из `getPsData()` записываются сервисом, а не кодом?

## Связанные разделы

- @docs/modules/sale/payments/refunds.md — возвраты.
- @docs/modules/sale/payments/split-and-defer.md — несколько оплат и отложенная оплата.
- @docs/modules/sale/payments/handler.md — собственный обработчик.
