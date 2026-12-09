---
title: "Собственные уведомления по заказу"
description: "Создание отдельного почтового события, выбор события заказа, регистрация обработчика и отправка письма после оплаты или смены статуса."
ai_summary: "Для собственного письма создают тип почтового события и активный шаблон, затем подписываются на событие заказа и вызывают Bitrix\\Main\\Mail\\Event::send() с плоским массивом C_FIELDS. Параметр LID задает сайт для выбора шаблона и берется из заказа."
tags: [bitrix, sale, notifications, mail, event, order]
---

# Собственные уведомления по заказу

## Описание

Для собственного уведомления создайте тип почтового события, выберите событие заказа и зарегистрируйте обработчик. Затем подготовьте плоский массив полей и вызовите почтовое событие.

Код типа события должен совпадать со значением `EVENT_NAME`, которое обработчик передает в `Bitrix\Main\Mail\Event::send()`. Для каждого кода создайте отдельный тип события и активный шаблон. Параметр `LID` не входит в `C_FIELDS`: он передается отдельно и определяет сайт, по которому почтовая система выбирает шаблон.

## Границы

- Покрывает: тип почтового события, активный шаблон, `Event::send()`, плоский массив `C_FIELDS`, параметр `LID`, выбор события заказа.
- Не покрывает: штатные коды писем и их шаблоны, защиту от повторной отправки.
- Штатные уведомления — `@docs/modules/sale/orders/notifications.md`; надежность — `@docs/modules/sale/orders/notifications-reliability.md`.

## Как выбрать

- Нужно изменить существующее письмо — правьте шаблон; нужно отдельное письмо — создайте свой тип события.
- Нужно письмо об оплате — подписка на `OnSaleOrderPaid`; о смене статуса — на `OnSaleStatusOrderChange`.

## Параметры

Поля для типа `SALE_CUSTOM_ORDER_PAID`:

- `ORDER_ID` — внутренний идентификатор заказа.
- `ORDER_ACCOUNT_NUMBER` — номер заказа для покупателя.
- `ORDER_PRICE` — стоимость заказа.
- `ORDER_CURRENCY` — код валюты.
- `EMAIL_TO` — адрес получателя.

Поля для типа `SALE_CUSTOM_ORDER_FINISHED`: `ORDER_ID`, `ORDER_ACCOUNT_NUMBER`, `STATUS_ID`, `OLD_STATUS_ID`, `EMAIL_TO`.

События заказа для подписки:

- `OnSaleOrderSaved` с `IS_NEW = true` — при первом сохранении.
- `OnSaleOrderPaid` — при установке или снятии признака полной оплаты.
- `OnSaleOrderCanceled` — при отмене или восстановлении.
- `OnSaleStatusOrderChange` — при изменении статуса (параметры `VALUE`, `OLD_VALUE`).
- `OnSaleStatusShipmentChange` — при изменении статуса отгрузки.
- `OnSalePaymentEntitySaved`, `OnSaleShipmentEntitySaved` — сохранение конкретной оплаты или отгрузки.

## Пример

Регистрация обработчика:

```php
use Bitrix\Main\EventManager;
use Bitrix\Main\Loader;

if (Loader::includeModule('sale'))
{
    EventManager::getInstance()->addEventHandler(
        'sale',
        'OnSaleOrderPaid',
        'sendPaidOrderNotification'
    );
}
```

Отправка письма только после установки признака полной оплаты:

```php
use Bitrix\Main\Event;
use Bitrix\Main\Mail\Event as MailEvent;
use Bitrix\Sale\Order;

function sendPaidOrderNotification(Event $event): void
{
    /** @var Order $order */
    $order = $event->getParameter('ENTITY');

    if (!$order->isPaid())
    {
        return;
    }

    $emailProperty =
        $order
            ->getPropertyCollection()
            ->getUserEmail()
    ;

    if (!$emailProperty)
    {
        return;
    }

    $email = (string) $emailProperty->getValue();
    if ($email === '')
    {
        return;
    }

    $sendResult = MailEvent::send([
        'EVENT_NAME' => 'SALE_CUSTOM_ORDER_PAID',
        'LID' => $order->getSiteId(),
        'C_FIELDS' => [
            'ORDER_ID' => $order->getId(),
            'ORDER_ACCOUNT_NUMBER' => $order->getField('ACCOUNT_NUMBER'),
            'ORDER_PRICE' => $order->getPrice(),
            'ORDER_CURRENCY' => $order->getCurrency(),
            'EMAIL_TO' => $email,
        ],
    ]);

    if (!$sendResult->isSuccess())
    {
        error_log(implode('; ', $sendResult->getErrorMessages()));
    }
}
```

Письмо при смене статуса отправляйте только для нужного перехода: сравните `VALUE` и `OLD_VALUE` и пропустите повтор значения.

## Антипаттерны

### ❌ Подстановка email текущего авторизованного пользователя
**Почему плохо:** событие может выполняться в административном, фоновом или интеграционном сценарии, и письмо уйдет не покупателю.
**Как надо:** брать адрес из `$order->getPropertyCollection()->getUserEmail()` и завершать работу, если значения нет.

### ❌ Использование глобальной константы `SITE_ID` в параметре `LID`
**Почему плохо:** шаблон будет искаться для сайта текущего запроса, а не для сайта заказа.
**Как надо:** передавать `$order->getSiteId()`.

### ❌ Передача объекта заказа в `C_FIELDS`
**Почему плохо:** почтовая система подставляет в макросы строки и числа, объект не сериализуется в шаблон.
**Как надо:** формировать плоский массив строковых и числовых значений и согласовывать его состав с шаблоном.

## Чек-лист

- [ ] Код в `EVENT_NAME` совпадает с кодом типа почтового события и имеет активный шаблон?
- [ ] `LID` передается отдельно и равен `$order->getSiteId()`?
- [ ] `C_FIELDS` — плоский массив строк и чисел, без объекта заказа?
- [ ] Адрес получателя берется из `getUserEmail()`, а не у текущего пользователя?
- [ ] Письмо о статусе отправляется только при реальной смене `VALUE`?

## Связанные разделы

- @docs/modules/sale/orders/notifications.md — штатные события и шаблоны.
- @docs/modules/sale/orders/notifications-reliability.md — повторная отправка и проверка результата.
- @docs/modules/sale/orders/events.md — параметры событий заказа.
