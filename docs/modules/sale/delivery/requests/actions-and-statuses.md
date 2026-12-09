---
title: "Действия, статусы и события заявки"
description: "Список и выполнение действий обработчика, ошибки внешней службы, удаление заявки, статусы и обновление внешних свойств."
ai_summary: "Действия получают через getDeliveryRequestActions() и выполняют executeDeliveryRequestAction(). Ошибки отгрузок сохраняются в ShipmentTable::ERROR_DESCRIPTION. Статусы задаются константами STATUS_PREPARED, STATUS_SENT, STATUS_PROCESSED, внешние свойства — updateDeliveryRequest()."
tags: [bitrix, sale, delivery, requests, actions, statuses, events]
---

# Действия, статусы и события заявки

## Описание

Действия зависят от конкретной службы доставки. Обработчик может поддерживать отмену заявки, печать документов, повторную отправку, получение статуса или другие операции. Сначала получите список действий, затем выполните нужное.

Ошибки могут быть общими для заявки или относиться к конкретной отгрузке. Общие ошибки возвращает `Requests\Result`, ошибки отгрузок — вложенные `ShipmentResult`. Если `ShipmentResult` содержит ошибку, менеджер сохраняет ее текст в `ShipmentTable::ERROR_DESCRIPTION`.

## Границы

- Покрывает: `getDeliveryRequestActions()`, `executeDeliveryRequestAction()`, `updateDeliveryRequest()`, `deleteDeliveryRequest()`, статусы и события заявки.
- Не покрывает: создание заявки и ее состав.
- Смежное — `@docs/modules/sale/delivery/requests/manage.md`: состав и чтение заявки; `@docs/modules/sale/delivery/requests/overview.md`: устройство заявки.

## Параметры

- `getDeliveryRequestActions($requestId)` — коды и названия действий.
- `executeDeliveryRequestAction($requestId, $actionCode, $additional)` — действие над заявкой.
- `executeDeliveryRequestShipmentAction($requestId, $shipmentId, $actionCode)` — действие над отгрузкой.
- `getDeliveryRequestFormFields(..., FORM_FIELDS_TYPE_ACTION, ...)` — поля формы действия.
- `deleteDeliveryRequest($requestId)` — удалить заявку.
- `updateDeliveryRequest($requestId, $fields)` — обновить статус и внешние свойства.

Статусы: `STATUS_PREPARED` (`0`) — этап до отправки, `STATUS_SENT` (`10`) — отправленная заявка (менеджер ставит при создании), `STATUS_PROCESSED` (`20`) — этап после обработки внешней службой.

Внешние поля: `EXTERNAL_STATUS` — строковый статус, `EXTERNAL_STATUS_SEMANTIC` — `success` или `process`, `EXTERNAL_PROPERTIES` — дополнительные свойства.

## Пример

```php
$actions = \Bitrix\Sale\Delivery\Requests\Manager::getDeliveryRequestActions($requestId);

$actionCode = \Bitrix\Sale\Delivery\Requests\HandlerBase::CANCEL_ACTION_CODE;

$result = \Bitrix\Sale\Delivery\Requests\Manager::executeDeliveryRequestAction(
    $requestId,
    $actionCode,
    [
        'ACTION_TYPE' => $actionCode,
        'REASON' => 'Покупатель отменил заказ',
    ]
);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

Действие над отгрузкой:

```php
$result = \Bitrix\Sale\Delivery\Requests\Manager::executeDeliveryRequestShipmentAction(
    $requestId,
    $shipmentId,
    'PRINT_LABEL'
);
```

Обновление статуса и свойств:

```php
$result = \Bitrix\Sale\Delivery\Requests\Manager::updateDeliveryRequest(
    $requestId,
    [
        'STATUS' => \Bitrix\Sale\Delivery\Requests\Manager::STATUS_PROCESSED,
        'EXTERNAL_STATUS' => 'accepted',
        'EXTERNAL_STATUS_SEMANTIC' => \Bitrix\Sale\Delivery\Requests\Manager::EXTERNAL_STATUS_SEMANTIC_SUCCESS,
        'EXTERNAL_PROPERTIES' => [
            [
                'NAME' => 'COURIER',
                'VALUE' => 'Иван Петров',
            ],
        ],
    ]
);
```

По умолчанию `updateDeliveryRequest()` объединяет новые `EXTERNAL_PROPERTIES` с существующими по ключу `NAME`. Чтобы заменить массив полностью, передайте третьим параметром `true`.

Удаление заявки вызывает обработчик, только если заявка найдена и служба поддерживает заявки. Если обработчик не найден, метод удаляет локальные связи и запись без внешнего запроса.

## События

`OnDeliveryRequestCreated`, `OnDeliveryRequestDeleted`, `OnDeliveryRequestUpdated`, `OnDeliveryRequestActionExecuted`, `OnDeliveryRequestMessageReceived` передают идентификаторы, дополнительные данные и результат операции. События не заменяют проверку возвращаемого `Result`. Метод `sendMessage()` только отправляет событие и не сохраняет сообщение.

## Антипаттерны

### ❌ Использование собственного кода действия вместо кода обработчика
**Почему плохо:** обработчик не распознает действие и вернет ошибку.
**Как надо:** получать коды через `getDeliveryRequestActions()` и `getDeliveryRequestShipmentActions()`.

### ❌ Замена признака ошибки отгрузки общим статусом заявки
**Почему плохо:** причина отказа по конкретной отгрузке теряется.
**Как надо:** сохранять и показывать `ERROR_DESCRIPTION` рядом с отгрузкой.

### ❌ Ожидание, что `sendMessage()` сохранит сообщение
**Почему плохо:** метод только отправляет событие; без обработчика сообщение нигде не остается.
**Как надо:** добавить обработчик `OnDeliveryRequestMessageReceived` и записать сообщение самому.

## Чек-лист

- [ ] Код действия получен через `getDeliveryRequestActions()` или `getDeliveryRequestShipmentActions()`?
- [ ] Ошибки отгрузок читаются из `ShipmentResult` и `ERROR_DESCRIPTION`?
- [ ] Статус обновляется через `updateDeliveryRequest()`, а не прямой записью в таблицу?
- [ ] Для замены `EXTERNAL_PROPERTIES` передан третий параметр `true`?
- [ ] Для сохранения сообщения добавлен обработчик `OnDeliveryRequestMessageReceived`?

## Связанные разделы

- @docs/modules/sale/delivery/requests/overview.md — устройство заявки.
- @docs/modules/sale/delivery/requests/manage.md — состав и чтение заявки.
- @docs/modules/sale/orders/events.md — события модуля sale.
