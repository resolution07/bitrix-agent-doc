---
title: "Данные печатной формы"
description: "Источники данных формы, структура массива для шаблона и выбор одной оплаты или отгрузки с проверкой связи с заказом."
ai_summary: "Данные формы делят на пять групп: ORDER, ITEMS, PROPERTIES, PAYMENTS, SHIPMENTS. Функцию сборки выносят в /local, она ничего не меняет и не вызывает save(). Оплату и отгрузку ищут в коллекциях загруженного заказа — так проверяется связь с заказом."
tags: [bitrix, sale, documents, print, order, basket]
---

# Данные печатной формы

## Описание

Перед созданием шаблона определите, какие данные он должен получить. Для универсальной формы удобно разделить данные на пять групп: `ORDER` (номер, дата, статус, покупатель, сумма и валюта), `ITEMS` (позиции корзины), `PROPERTIES` (значения свойств покупателя), `PAYMENTS` (оплаты) и `SHIPMENTS` (пользовательские отгрузки с позициями). Без блока `ORDER` форму сформировать нельзя, остальные при отсутствии данных дают пустой массив.

Набор реквизитов зависит от вида формы. Счету обычно нужны реквизиты покупателя и продавца, накладной — товары и количество, акту — описание выполненных работ. Не включайте в массив поля только потому, что они доступны в заказе.

Функцию подготовки данных вынесите в отдельный файл проекта в `/local`. Она получает уже загруженный заказ, ничего не изменяет и не вызывает `Order::save()`.

## Границы

- Покрывает: пять групп данных `ORDER`, `ITEMS`, `PROPERTIES`, `PAYMENTS`, `SHIPMENTS`, сборку в `/local`, выбор оплаты и отгрузки в коллекциях.
- Не покрывает: HTML-шаблон и подключение формы в меню.
- Смежное — `@docs/modules/sale/documents/print-forms-template.md`: вывод данных в HTML; `@docs/modules/sale/documents/print-forms.md`: назначение печатной формы.

## Параметры

- `$order->getDateInsert()` — дата создания заказа, объект даты или `null`.
- `$order->getField('ACCOUNT_NUMBER')` — номер заказа для покупателя.
- `$order->getPrice()` и `$order->getCurrency()` — сумма и валюта.
- `$basketItem->getFinalPrice()` — итог по строке с учетом скидки.
- `$basketItem->getVatRate()` и `isVatInPrice()` — ставка НДС и признак включения в цену.
- `$propertyValue->getValue()` — сохраненное значение свойства, не всегда готовое к печати.
- `$payment->getPaymentSystemName()` — название платежной системы.
- `$shipment->isSystem()` — признак системной отгрузки, её пропускают.

## Пример

```php
<?php

use Bitrix\Sale\Order;

function buildOrderPrintData(Order $order): array
{
    $dateInsert = $order->getDateInsert();
    $data = [
        'ORDER' => [
            'ID' => $order->getId(),
            'ACCOUNT_NUMBER' => (string) $order->getField('ACCOUNT_NUMBER'),
            'DATE_INSERT' => $dateInsert
                ? $dateInsert->format('Y-m-d H:i:s')
                : null,
            'STATUS_ID' => (string) $order->getField('STATUS_ID'),
            'USER_ID' => $order->getUserId(),
            'PRICE' => $order->getPrice(),
            'CURRENCY' => $order->getCurrency(),
            'PAID' => $order->isPaid(),
            'CANCELED' => $order->isCanceled(),
        ],
        'ITEMS' => [],
        'PROPERTIES' => [],
        'PAYMENTS' => [],
        'SHIPMENTS' => [],
    ];

    foreach ($order->getBasket() as $basketItem)
    {
        $data['ITEMS'][] = [
            'ID' => $basketItem->getId(),
            'PRODUCT_ID' => (int) $basketItem->getField('PRODUCT_ID'),
            'NAME' => (string) $basketItem->getField('NAME'),
            'QUANTITY' => $basketItem->getQuantity(),
            'BASE_PRICE' => $basketItem->getBasePrice(),
            'PRICE' => $basketItem->getPrice(),
            'DISCOUNT_PRICE' => $basketItem->getDiscountPrice(),
            'LINE_TOTAL' => $basketItem->getFinalPrice(),
            'CURRENCY' => (string) $basketItem->getField('CURRENCY'),
            'VAT_RATE' => $basketItem->getVatRate(),
            'VAT_INCLUDED' => $basketItem->isVatInPrice(),
        ];
    }

    // Добавьте свойства заказа
    foreach ($order->getPropertyCollection() as $propertyValue)
    {
        $property = $propertyValue->getProperty();

        $data['PROPERTIES'][] = [
            'ID' => $propertyValue->getPropertyId(),
            'CODE' => (string) ($property['CODE'] ?? ''),
            'NAME' => $propertyValue->getName(),
            'VALUE' => $propertyValue->getValue(),
        ];
    }

    // Добавьте оплаты
    foreach ($order->getPaymentCollection() as $payment)
    {
        $data['PAYMENTS'][] = [
            'ID' => $payment->getId(),
            'PAY_SYSTEM_ID' => $payment->getPaymentSystemId(),
            'PAY_SYSTEM_NAME' => $payment->getPaymentSystemName(),
            'SUM' => $payment->getSum(),
            'PAID' => $payment->isPaid(),
            'COMPANY_ID' => (int) $payment->getField('COMPANY_ID'),
        ];
    }

    // Добавьте пользовательские отгрузки и их позиции
    foreach ($order->getShipmentCollection() as $shipment)
    {
        if ($shipment->isSystem())
        {
            continue;
        }

        $shipmentData = [
            'ID' => $shipment->getId(),
            'DELIVERY_ID' => $shipment->getDeliveryId(),
            'DELIVERY_NAME' => $shipment->getDeliveryName(),
            'PRICE' => $shipment->getPrice(),
            'SHIPPED' => $shipment->isShipped(),
            'TRACKING_NUMBER' => (string) $shipment->getField(
                'TRACKING_NUMBER'
            ),
            'COMPANY_ID' => $shipment->getCompanyId(),
            'ITEMS' => [],
        ];

        foreach ($shipment->getShipmentItemCollection() as $shipmentItem)
        {
            $basketItem = $shipmentItem->getBasketItem();
            if (!$basketItem)
            {
                continue;
            }

            $shipmentData['ITEMS'][] = [
                'BASKET_ID' => $shipmentItem->getBasketId(),
                'NAME' => (string) $basketItem->getField('NAME'),
                'QUANTITY' => $shipmentItem->getQuantity(),
                'PRICE' => $basketItem->getPrice(),
                'CURRENCY' => (string) $basketItem->getField(
                    'CURRENCY'
                ),
            ];
        }

        $data['SHIPMENTS'][] = $shipmentData;
    }

    return $data;
}
```

Выбор одной оплаты или отгрузки выполняйте в коллекции загруженного заказа — такой поиск одновременно проверяет связь объекта с заказом:

```php
$paymentId = 456;
$payment = $order
    ->getPaymentCollection()
    ->getItemById($paymentId)
;

if (!$payment)
{
    throw new \RuntimeException(
        sprintf('Оплата %d не найдена в заказе %d', $paymentId, $order->getId())
    );
}

$shipmentId = 789;
$shipment = $order
    ->getShipmentCollection()
    ->getItemById($shipmentId)
;

if (!$shipment || $shipment->isSystem())
{
    throw new \RuntimeException(
        sprintf('Отгрузка %d не найдена в заказе %d', $shipmentId, $order->getId())
    );
}
```

Метод `getValue()` возвращает сохраненное значение, которое не всегда готово для печати. Для местоположения, файла или пользовательского типа преобразуйте значение с учетом его типа: для файла извлеките имя из файловой структуры, для местоположения замените внутренний код на понятное название.

## Антипаттерны

### ❌ Передача в шаблон всего массива полей заказа
**Почему плохо:** шаблон получает служебные и персональные данные, которые не нужны документу, и становится связанным с внутренней структурой.
**Как надо:** собирать только согласованный набор полей по виду формы.

### ❌ Поиск оплаты или отгрузки отдельным запросом по идентификатору
**Почему плохо:** теряется проверка принадлежности документа заказу, можно напечатать чужую оплату.
**Как надо:** искать объект через `getItemById()` в коллекции загруженного заказа.

### ❌ Печать сырого значения свойства без учета типа
**Почему плохо:** для файла, местоположения и пользовательского типа в документ попадет внутренний код или структура.
**Как надо:** преобразовывать значение по его типу до передачи в шаблон.

## Чек-лист

- [ ] Функция сборки не изменяет заказ и не вызывает `Order::save()`?
- [ ] В массив попадают только поля, нужные виду формы?
- [ ] Системная отгрузка пропускается через `isSystem()`?
- [ ] Оплата и отгрузка ищутся через `getItemById()` в коллекции загруженного заказа?
- [ ] Значения свойств преобразуются по типу до передачи в шаблон?

## Связанные разделы

- @docs/modules/sale/documents/print-forms.md — назначение печатной формы.
- @docs/modules/sale/documents/print-forms-template.md — вывод данных в HTML.
- @docs/modules/sale/properties/value-types.md — форматы значений свойств.
