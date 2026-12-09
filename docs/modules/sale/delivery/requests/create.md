---
title: "Создание транспортной заявки"
description: "Создание заявки по одной и нескольким отгрузкам, разбор вложенных результатов и передача дополнительных данных обработчику."
ai_summary: "createDeliveryRequest() принимает идентификатор службы и массив отгрузок. Ошибки приходят на верхнем уровне и по отдельным отгрузкам. Дополнительные поля получают через getDeliveryRequestFormFields() с типом CREATE."
tags: [bitrix, sale, delivery, requests, create, formfields]
---

# Создание транспортной заявки

## Описание

Заявку можно создать для одной или нескольких отгрузок. Если обработчику нужны дополнительные данные, получите описание полей и передайте их значения в `$additional`.

В одну заявку передавайте только отгрузки одной службы доставки. Обработчик определяет, можно ли передать несколько отправлений в одной заявке.

`Requests\Manager` может вернуть ошибки верхнего уровня и ошибки по отдельным отгрузкам. Сначала разберите вложенные результаты, чтобы не потерять частично успешные операции.

## Границы

- Покрывает: `createDeliveryRequest()`, создание по одной и нескольким отгрузкам, `getDeliveryRequestFormFields()`, вложенные результаты.
- Не покрывает: изменение состава заявки и действия над ней.
- Смежное — `@docs/modules/sale/delivery/requests/manage.md`: изменение состава; `@docs/modules/sale/delivery/requests/actions-and-statuses.md`: действия и статусы.

## Как выбрать

- Если отправление одно — передайте массив из одного идентификатора отгрузки.
- Если отправлений несколько — передайте несколько идентификаторов одной службы доставки.

## Параметры

- `$deliveryId` — идентификатор службы доставки.
- `$shipmentId` или `$shipmentIds` — сохраненные пользовательские отгрузки.
- `$additional` — дополнительные данные, набор определяет обработчик.
- `createDeliveryRequest($deliveryId, $shipmentIds, $additional)` — создать заявку.
- `getDeliveryRequestFormFields($deliveryId, FORM_FIELDS_TYPE_CREATE, $shipmentIds)` — описание полей.
- `getRequestResults()` и `getShipmentResults()` — вложенные результаты.

## Пример

```php
if (!\Bitrix\Main\Loader::includeModule('sale'))
{
    throw new \RuntimeException('Не удалось подключить модуль sale');
}

$shipment = $order->getShipmentCollection()->getItemById($shipmentId);
if (!$shipment)
{
    throw new \RuntimeException('Отгрузка не найдена');
}

$deliveryId = (int)$shipment->getDeliveryId();
$delivery = \Bitrix\Sale\Delivery\Services\Manager::getObjectById($deliveryId);
if (!$delivery)
{
    throw new \RuntimeException('Служба доставки не найдена');
}

if (!$delivery->getDeliveryRequestHandler())
{
    throw new \RuntimeException('Служба доставки не поддерживает транспортные заявки');
}

$result = \Bitrix\Sale\Delivery\Requests\Manager::createDeliveryRequest(
    $deliveryId,
    [$shipment->getId()]
);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

foreach ($result->getRequestResults() as $requestResult)
{
    echo 'Транспортная заявка: ' . $requestResult->getInternalId();
    echo 'Внешний номер: ' . $requestResult->getExternalId();
}
```

Несколько отгрузок:

```php
$shipmentIds = [1024, 1025, 1026];
$deliveryId = 7;

$result = \Bitrix\Sale\Delivery\Requests\Manager::createDeliveryRequest(
    $deliveryId,
    $shipmentIds
);

foreach ($result->getShipmentResults() as $shipmentResult)
{
    if (!$shipmentResult->isSuccess())
    {
        echo 'Отгрузка ' . $shipmentResult->getInternalId() . ': ';
        echo implode('; ', $shipmentResult->getErrorMessages());
    }
}
```

Дополнительные данные:

```php
$fields = \Bitrix\Sale\Delivery\Requests\Manager::getDeliveryRequestFormFields(
    $deliveryId,
    \Bitrix\Sale\Delivery\Requests\Manager::FORM_FIELDS_TYPE_CREATE,
    $shipmentIds
);

$additional = [
    $pickupDateFieldCode => '2026-07-10',
    $pickupIntervalFieldCode => '10:00-14:00',
    $commentFieldCode => 'Позвонить за час до приезда курьера',
];

$result = \Bitrix\Sale\Delivery\Requests\Manager::createDeliveryRequest(
    $deliveryId,
    $shipmentIds,
    $additional
);
```

Модуль не задает единый формат массива `$additional`: коды полей возвращает обработчик конкретной службы доставки.

## Антипаттерны

### ❌ Разбор только `isSuccess()` верхнего результата
**Почему плохо:** часть отгрузок может быть добавлена, а часть отклонена с ошибкой; успешные связи потеряются из виду.
**Как надо:** перебирать `getRequestResults()` и `getShipmentResults()`.

### ❌ Передача отгрузок разных служб в одну заявку
**Почему плохо:** обработчик одной службы не сможет передать отправления другой, и заявка завершится ошибкой.
**Как надо:** группировать отгрузки по идентификатору службы.

## Чек-лист

- [ ] Отгрузки в одну заявку относятся к одной службе доставки?
- [ ] Проверено, что служба возвращает `getDeliveryRequestHandler()`?
- [ ] Разобраны `getRequestResults()` и `getShipmentResults()`, а не только `isSuccess()`?
- [ ] Поля `$additional` получены через `getDeliveryRequestFormFields()`?
- [ ] Переданы сохраненные пользовательские отгрузки, а не системная?

## Связанные разделы

- @docs/modules/sale/delivery/requests/overview.md — устройство заявки.
- @docs/modules/sale/delivery/requests/manage.md — изменение состава.
- @docs/modules/sale/delivery/requests/actions-and-statuses.md — действия и статусы.
