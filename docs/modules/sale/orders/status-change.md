---
title: "Смена статуса заказа и отгрузки"
description: "Базовый сценарий смены статуса: загрузка заказа, проверка разрешенных переходов, изменение STATUS_ID, сохранение и чтение истории."
ai_summary: "Статус меняют через setField('STATUS_ID') после проверки OrderStatus::getAllowedUserStatuses(). Сохраняют весь заказ методом Order::save(). История изменений читается через CSaleOrderChange, а не служит источником текущего состояния."
tags: [bitrix, sale, statuses, order, shipment, history]
---

# Смена статуса заказа и отгрузки

## Описание

Работа со статусом состоит из последовательных действий: загрузить заказ, получить текущий `STATUS_ID`, запросить разрешенные целевые статусы для пользователя, проверить нужный статус в результате, изменить поле, сохранить заказ и выполнить дополнительное действие в подходящем событии.

После успешного сохранения новый статус появляется в объекте и истории изменений. Модуль вызывает событие смены статуса и при `NOTIFY = Y` передает изменение подсистеме штатных уведомлений.

## Границы

- Покрывает: `OrderStatus::getAllowedUserStatuses()`, `DeliveryStatus::getAllowedUserStatuses()`, `setField('STATUS_ID')`, `Order::save()`, чтение истории через `CSaleOrderChange`.
- Не покрывает: устройство статусов и `StatusTable`, отмену и отметку заказа.
- Устройство статусов — `@docs/modules/sale/orders/statuses.md`; события статуса — `@docs/modules/sale/orders/events.md`.

## Как выбрать

- Код есть в `getAllowedUserStatuses()` — меняйте `STATUS_ID` и сохраняйте заказ; кода нет — завершайте сценарий ошибкой.
- Нужно текущее состояние — берите из `Order`; история `CSaleOrderChange` служит только для аудита.

## Параметры

- `Order::load($orderId)` — загружает заказ или возвращает `null`.
- `OrderStatus::getAllowedUserStatuses($userId, $currentStatusId)` — возвращает доступные целевые статусы для пользователя и текущего статуса.
- `DeliveryStatus::getAllowedUserStatuses()` — то же для отгрузки.
- `Order::setField('STATUS_ID', $targetStatusId)` — меняет статус, возвращает `Result`.
- `Order::save()` — сохраняет заказ и связанные коллекции.
- `OrderStatus::getAllStatusesNames(LANGUAGE_ID)` — массив «код статуса => название».
- `Shipment::isSystem()` — признак системной отгрузки, её нужно пропускать.

`getAllowedUserStatuses()` проверяет только разрешенный переход между статусами. Право на просмотр или изменение самого заказа проверяется отдельно в сценарии проекта.

## Пример

```php
// $order — ранее загруженный заказ
// $userId — идентификатор пользователя, который выполняет переход
$currentStatusId = (string) $order->getField('STATUS_ID');

// Код статуса, в который нужно перевести заказ
$targetStatusId = 'F';

$allowedStatuses = \Bitrix\Sale\OrderStatus::getAllowedUserStatuses(
    $userId,
    $currentStatusId
);

if (!array_key_exists($targetStatusId, $allowedStatuses))
{
    throw new \RuntimeException('Переход в выбранный статус недоступен');
}

$setResult = $order->setField('STATUS_ID', $targetStatusId);
if (!$setResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $setResult->getErrorMessages()));
}

$saveResult = $order->save();
if (!$saveResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $saveResult->getErrorMessages()));
}
```

Для отгрузки порядок тот же: получите разрешенные переходы через `DeliveryStatus`, измените поле отгрузки и сохраните заказ.

```php
$shipment = $order->getShipmentCollection()->getItemById($shipmentId);
if (!$shipment || $shipment->isSystem())
{
    throw new \RuntimeException('Отгрузка не найдена');
}

$currentStatusId = (string) $shipment->getField('STATUS_ID');
$targetStatusId = 'DF';

$allowedStatuses = \Bitrix\Sale\DeliveryStatus::getAllowedUserStatuses(
    $userId,
    $currentStatusId
);

if (!array_key_exists($targetStatusId, $allowedStatuses))
{
    throw new \RuntimeException('Переход отгрузки в выбранный статус недоступен');
}

$setResult = $shipment->setField('STATUS_ID', $targetStatusId);
if (!$setResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $setResult->getErrorMessages()));
}

$saveResult = $order->save();
if (!$saveResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $saveResult->getErrorMessages()));
}
```

Историю изменений читайте через методы классического API `CSaleOrderChange`: `GetList()` возвращает записи журнала, `GetRecordDescription($type, $data)` преобразует запись в название и описание.

```php
$historyResult = \CSaleOrderChange::GetList(
    ['DATE_CREATE' => 'DESC'],
    ['ORDER_ID' => $orderId],
    false,
    false,
    ['ID', 'DATE_CREATE', 'TYPE', 'DATA', 'USER_ID', 'ENTITY', 'ENTITY_ID']
);

$history = [];

while ($record = $historyResult->Fetch())
{
    $description = \CSaleOrderChange::GetRecordDescription(
        $record['TYPE'],
        $record['DATA']
    );

    $history[] = [
        'ID' => (int) $record['ID'],
        'DATE_CREATE' => $record['DATE_CREATE'],
        'TYPE' => $record['TYPE'],
        'NAME' => $description['NAME'] ?? $record['TYPE'],
        'INFO' => $description['INFO'] ?? '',
        'USER_ID' => (int) $record['USER_ID'],
    ];
}
```

Чтобы получить только смены статусов, добавьте фильтр `'@TYPE' => ['ORDER_STATUS_CHANGED', 'SHIPMENT_STATUS_CHANGED']`.

## Антипаттерны

### ❌ Смена `STATUS_ID` без проверки разрешенных переходов
**Почему плохо:** обход прав на статусы ломает регламент процесса и позволяет перевести заказ в недоступное состояние.
**Как надо:** проверять целевой код через `getAllowedUserStatuses()` до `setField()`.

### ❌ Использование истории как источника текущего состояния
**Почему плохо:** журнал предназначен для аудита, в нём нет актуальных коллекций и вычисленных полей.
**Как надо:** текущее состояние получать из загруженного `Order`, `Payment` или `Shipment`.

## Исключения и legacy

- Историю читают через классический `CSaleOrderChange`; для текущего состояния он не подходит — берите значения из `Order`, `Payment`, `Shipment`.

## Чек-лист

- [ ] Целевой код проверяется в `getAllowedUserStatuses()` до `setField()`?
- [ ] Права на изменение самого заказа проверяются отдельно в сценарии проекта?
- [ ] Системная отгрузка пропускается при работе со статусом отгрузки?
- [ ] Результат `save()` проверяется через `isSuccess()`?
- [ ] Текущее состояние берется из объекта, а не из истории `CSaleOrderChange`?

## Связанные разделы

- @docs/modules/sale/orders/statuses.md — устройство статусов и `StatusTable`.
- @docs/modules/sale/orders/events.md — событие `OnSaleStatusOrderChange`.
- @docs/modules/sale/orders/notifications.md — флаг `NOTIFY` и штатные письма.
