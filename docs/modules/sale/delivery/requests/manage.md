---
title: "Состав и чтение транспортной заявки"
description: "Добавление и удаление отгрузок, чтение заявки через RequestTable, связанные отгрузки, поиск заявки по отгрузке и обновление данных."
ai_summary: "Состав заявки меняют addShipmentsToDeliveryRequest() и deleteShipmentsFromDeliveryRequest(). Заявку читают через RequestTable, связи — через ShipmentTable, обратный поиск — getRequestIdByShipmentId(). Данные отгрузки обновляют updateShipmentsFromDeliveryRequest()."
tags: [bitrix, sale, delivery, requests, shipments, update]
---

# Состав и чтение транспортной заявки

## Описание

Для изменения состава передайте в `$requestId` идентификатор уже созданной заявки. Обработчик службы доставки должен поддерживать добавление и удаление отгрузок.

Если служба поддерживает добавление отправлений в существующую заявку, используйте `addShipmentsToDeliveryRequest()`. Метод проверяет, что заявка существует, отгрузка еще не входит в другую заявку и обработчик поддерживает операцию.

`deleteShipmentsFromDeliveryRequest()` последовательно вызывает обработчик, удаляет локальную связь только для успешных `ShipmentResult`, возвращает ошибку, если обработчик вернул успех без вложенных результатов, и удаляет запись заявки, если в ней не осталось отгрузок.

## Границы

- Покрывает: `addShipmentsToDeliveryRequest()`, `deleteShipmentsFromDeliveryRequest()`, чтение `RequestTable` и `ShipmentTable`, `getRequestIdByShipmentId()`, `updateShipmentsFromDeliveryRequest()`.
- Не покрывает: создание заявки и выполнение действий.
- Смежное — `@docs/modules/sale/delivery/requests/create.md`: создание заявки; `@docs/modules/sale/delivery/requests/actions-and-statuses.md`: действия и статусы.

## Параметры

- `addShipmentsToDeliveryRequest($requestId, [$shipmentId])` — добавить отгрузки.
- `deleteShipmentsFromDeliveryRequest($requestId, [$shipmentId])` — удалить отгрузки.
- `RequestTable::getList()` — чтение заявки: `ID`, `DATE`, `DELIVERY_ID`, `STATUS`, `EXTERNAL_ID`, `EXTERNAL_STATUS`, `EXTERNAL_PROPERTIES`.
- `ShipmentTable::getList()` — связи: `SHIPMENT_ID`, `REQUEST_ID`, `EXTERNAL_ID`, `ERROR_DESCRIPTION`.
- `getRequestIdByShipmentId($shipmentId)` — заявка по отгрузке.
- `updateShipmentsFromDeliveryRequest($requestId, $shipmentIds)` — обновить данные отгрузок.

## Пример

```php
$result = \Bitrix\Sale\Delivery\Requests\Manager::addShipmentsToDeliveryRequest(
    $requestId,
    [$shipmentId]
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

### Удаление отгрузки из заявки

```php
$result = \Bitrix\Sale\Delivery\Requests\Manager::deleteShipmentsFromDeliveryRequest(
    $requestId,
    [$shipmentId]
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

Чтение:

```php
$request = \Bitrix\Sale\Delivery\Requests\RequestTable::getList([
    'select' => [
        'ID',
        'DATE',
        'DELIVERY_ID',
        'STATUS',
        'EXTERNAL_ID',
        'EXTERNAL_STATUS',
        'EXTERNAL_STATUS_SEMANTIC',
        'EXTERNAL_PROPERTIES',
    ],
    'filter' => ['=ID' => $requestId],
    'limit' => 1,
])->fetch();

$requestShipments = \Bitrix\Sale\Delivery\Requests\ShipmentTable::getList([
    'select' => ['SHIPMENT_ID', 'REQUEST_ID', 'EXTERNAL_ID', 'ERROR_DESCRIPTION'],
    'filter' => ['=REQUEST_ID' => $requestId],
])->fetchAll();

$requestId = \Bitrix\Sale\Delivery\Requests\Manager::getRequestIdByShipmentId($shipmentId);
```

Обновление данных отгрузки:

```php
$result = \Bitrix\Sale\Delivery\Requests\Manager::updateShipmentsFromDeliveryRequest(
    $requestId,
    [$shipmentId]
);

foreach ($result->getResults() as $shipmentResult)
{
    if ($shipmentResult->isSuccess())
    {
        echo 'Трек-номер: ' . $shipmentResult->getTrackingNumber();
        echo 'Документ доставки: ' . $shipmentResult->getDeliveryDocNum();
    }
}
```

При успехе менеджер сохраняет в отгрузку `TRACKING_NUMBER`, `DELIVERY_DOC_NUM` и `DELIVERY_DOC_DATE`. Если отгрузка уже входит в заявку и разработчик меняет ее вручную, модуль добавляет маркер `DELIVERY_REQUEST_NOT_UPDATED`: локальная отгрузка изменилась и данные заявки могут требовать обновления во внешней службе.

## Антипаттерны

### ❌ Ручное изменение связанной отгрузки без обновления заявки
**Почему плохо:** локальные данные расходятся с отправлением во внешней службе; появляется маркер `DELIVERY_REQUEST_NOT_UPDATED`.
**Как надо:** после изменения вызвать `updateShipmentsFromDeliveryRequest()`.

### ❌ Удаление отгрузки из заявки без разбора `ShipmentResult`
**Почему плохо:** менеджер удаляет связи только по успешным результатам, и часть связей может остаться.
**Как надо:** проверять вложенные результаты отгрузок.

## Чек-лист

- [ ] Добавление и удаление отгрузок разбирает `ShipmentResult` по каждой отгрузке?
- [ ] После ручного изменения связанной отгрузки вызван `updateShipmentsFromDeliveryRequest()`?
- [ ] Заявка читается через `RequestTable` с `filter` и `limit`?
- [ ] Учтено, что заявка удаляется, когда в ней не осталось отгрузок?

## Связанные разделы

- @docs/modules/sale/delivery/requests/create.md — создание заявки.
- @docs/modules/sale/delivery/requests/actions-and-statuses.md — действия и статусы.
- @docs/modules/sale/reference/shipment-fields.md — поля отгрузки.
