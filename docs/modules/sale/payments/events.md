---
title: "События платежных систем"
description: "События sale для платежных сценариев: до и после обработки запроса, запуск оплаты, описание обработчика и обновление системы."
ai_summary: "Для расширения платежных сценариев используют события OnSalePsServiceProcessRequestBeforePaid, OnSaleAfterPsServiceProcessRequest, onSalePsBeforeInitiatePay и другие. Обработчик может остановить запуск оплаты и записать данные в журнал."
tags: [bitrix, sale, payments, events, logging, initiatepay]
---

# События платежных систем

## Описание

Для расширения платежных сценариев используйте события модуля `sale`. События подходят для дополнительного логирования, маркировки, интеграции с внутренними системами и точечных проверок.

Обработчики не заменяют проверку возвращаемого `Result` и не должны повторять финансовые операции. Выбирайте событие по моменту: до изменения статуса оплаты, после обработки запроса или вокруг запуска платежного сценария. Если реакция нужна только для конкретной системы, сравнивайте `pay_system_id`, а не полагайтесь на порядок вызова.

## Параметры

| Событие | Когда использовать |
|---|---|
| `OnSalePsServiceProcessRequestBeforePaid` | Перед изменением статуса оплаты после успешной обработки ответа. Передаются `payment`, `status`, `pay_system_id` |
| `OnSaleAfterPsServiceProcessRequest` | После обработки запроса платежной системы |
| `onSalePsBeforeInitiatePay` | Перед запуском сценария через `initiatePay()`; обработчик может вернуть ошибку и остановить оплату |
| `OnSaleGetHandlerDescription` | При получении описания системы; позволяет дополнить описание бизнес-значений |
| `OnSalePaySystemUpdate` | При изменении платежной системы |
| `onSalePsInitiatePaySuccess` | После успешного запуска сценария, передается `payment` |
| `onSalePsInitiatePayError` | После ошибки запуска, передаются `payment` и массив `errors` |

## Пример

```php
\Bitrix\Main\EventManager::getInstance()->addEventHandler(
    'sale',
    'onSalePsInitiatePaySuccess',
    static function (\Bitrix\Main\Event $event)
    {
        /** @var \Bitrix\Sale\Payment $payment */
        $payment = $event->getParameter('payment');

        \Bitrix\Main\Diag\Debug::writeToFile(
            ['PAYMENT_ID' => $payment->getId()],
            'Payment initiated',
            '/local/var/log/payment.log'
        );
    }
);
```

Обработчик запишет идентификатор оплаты в файл `/local/var/log/payment.log` после успешного вызова `initiatePay()`.

## Антипаттерны

### ❌ Финансовая операция в обработчике события
**Почему плохо:** событие может сработать несколько раз, и списание или возврат продублируется.
**Как надо:** использовать события для логирования и проверок, а операции выполнять через обработчик системы.

### ❌ Журналирование персональных и платежных данных
**Почему плохо:** номера карт, токены и контакты попадают в открытый файл.
**Как надо:** записывать только идентификаторы и результат операции.

### ❌ Остановка оплаты через исключение
**Почему плохо:** исключение прерывает сценарий в непредсказуемом месте.
**Как надо:** возвращать ошибку через `EventResult` в `onSalePsBeforeInitiatePay`.

## Связанные разделы

- @docs/modules/sale/payments/process-request.md — обработка уведомлений.
- @docs/modules/sale/payments/pay-flow.md — запуск оплаты.
- @docs/modules/sale/orders/events.md — события заказа.
