---
title: "Списание товара при отгрузке"
description: "Установка DEDUCTED, предварительная проверка резерва и склада, изменения состояния отгрузки и проверка остатков после сохранения."
ai_summary: "Списание выполняют на уровне отгрузки: проверяют, что она не пустая, при необходимости резервируют, затем ставят DEDUCTED = Y и сохраняют заказ. При складском учете склад задают до списания. Провайдер обновляет AMOUNT и QUANTITY_RESERVED."
tags: [bitrix, sale, reservation, deduct, shipment, store]
---

# Списание товара при отгрузке

## Описание

Списание выполняется на уровне отгрузки. Установите поле `DEDUCTED` в `Y` и сохраните заказ. При изменении `DEDUCTED` отгрузка заполняет дату и пользователя списания и запускает событие изменения списания.

Изменение поля переводит отгрузку в новое состояние. Провайдер товара проверяет количество, резерв, складские данные и настройки товара при сохранении заказа.

Списание меняет остатки через провайдер товара после сохранения заказа. При складском учете провайдер обновляет поля `AMOUNT` и `QUANTITY_RESERVED` через ORM-класс `StoreProductTable`.

## Границы

- Покрывает: списание через `Shipment::setField('DEDUCTED', 'Y')`, проверки `isEmpty()` и `isReserved()`, `setStoreId()` и обновление остатков.
- Не покрывает: создание резерва и его снятие.
- Смежное — `@docs/modules/sale/reservation/reserve.md`, `@docs/modules/sale/reservation/available-and-cleanup.md`.

## Как выбрать

- Позиции отгрузки не зарезервированы — вызвать `tryReserve()` перед изменением `DEDUCTED`.
- Включен складской учет — задать `setStoreId()` до списания, чтобы провайдер проверил остатки нужного склада.

## Параметры

- `Shipment::isEmpty()` — пустая отгрузка, списывать нельзя.
- `Shipment::isReserved()` — полностью ли зарезервированы позиции.
- `Shipment::tryReserve()` — резервирование перед списанием.
- `Shipment::setField('DEDUCTED', 'Y')` — списание, возвращает `Result`.
- `Shipment::setStoreId($storeId)` — склад списания при складском учете.
- `Shipment::isShipped()` — признак выполненной отгрузки.
- `Order::save()` — сохраняет заказ и запускает обновление остатков.

## Пример

```php
if ($shipment->isEmpty())
{
    throw new \RuntimeException('Нельзя списать пустую отгрузку');
}

if (!$shipment->isReserved())
{
    $reserveResult = $shipment->tryReserve();
    if (!$reserveResult->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $reserveResult->getErrorMessages()));
    }
}

$result = $shipment->setField('DEDUCTED', 'Y');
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

Если включен складской учет, списание зависит от склада. Укажите склад самовывоза или используйте склад по умолчанию — склад нужно задать до списания, чтобы провайдер проверял остатки по нему.

```php
// Склад нужно указать до списания, чтобы провайдер проверял остатки по нему
$shipment->setStoreId($storeId);

$result = $shipment->setField('DEDUCTED', 'Y');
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

Проверка результата: после сохранения у отгрузки `DEDUCTED` равно `Y`, у позиции отгрузки `RESERVED_QUANTITY` соответствует ожидаемому резерву до списания, в `StoreProductTable` изменились `AMOUNT` и `QUANTITY_RESERVED` при складском учете, в `ProductTable` изменились `QUANTITY` и `QUANTITY_RESERVED` при общем количественном учете.

## Антипаттерны

### ❌ Списание пустой отгрузки
**Почему плохо:** провайдеру нечего списывать, операция завершится ошибкой или создаст некорректное состояние.
**Как надо:** проверять `isEmpty()` и заполнять позиции отгрузки до списания.

### ❌ Установка склада после `DEDUCTED = 'Y'`
**Почему плохо:** провайдер проверит остатки по другому складу или по складу по умолчанию.
**Как надо:** задавать `setStoreId()` до изменения `DEDUCTED`.

### ❌ Прямое обновление `AMOUNT` и `QUANTITY_RESERVED` в `StoreProductTable`
**Почему плохо:** обходятся проверки товара, история и события списания.
**Как надо:** менять `DEDUCTED` через объект отгрузки и сохранять заказ.

### ❌ Игнорирование `isSuccess()` у `setField('DEDUCTED', 'Y')`
**Почему плохо:** провайдер может отклонить списание, а код продолжит работу с неизмененным состоянием.
**Как надо:** проверять результат и сохранять заказ только после успеха.

## Чек-лист

- [ ] Проверяется ли `isEmpty()` до списания?
- [ ] Вызывается ли `setStoreId()` до `setField('DEDUCTED', 'Y')`?
- [ ] Проверяется ли `isSuccess()` у результата списания?
- [ ] Сохраняется ли заказ через `Order::save()` после изменения `DEDUCTED`?
- [ ] Остатки меняются через отгрузку, а не прямой записью в `StoreProductTable`?

## Связанные разделы

- @docs/modules/sale/reservation/reserve.md — резервирование товара.
- @docs/modules/sale/reservation/available-and-cleanup.md — остатки и очистка резервов.
- @docs/modules/sale/orders/events.md — событие `OnShipmentDeducted`.
