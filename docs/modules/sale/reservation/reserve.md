---
title: "Резервирование товара в отгрузке"
description: "Проверка резерва позиции и отгрузки, вызов tryReserve и ручное создание строки ReserveQuantity с контролем количества."
ai_summary: "Shipment::isReserved() возвращает true, когда RESERVED_QUANTITY каждой позиции равно QUANTITY. Резерв создают через Shipment::tryReserve() либо вручную через ReserveQuantityCollection: сначала setStoreId, затем setQuantity. После изменений сохраняют весь заказ."
tags: [bitrix, sale, reservation, shipment, tryreserve, reservequantity]
---

# Резервирование товара в отгрузке

## Описание

Зарезервируйте и спишите товар в такой последовательности: загрузите заказ через `Order::load()`, получите отгрузку и позиции отгрузки, проверьте состав и склад, зарезервируйте товары через `Shipment::tryReserve()` или дайте системе сделать это автоматически по настройке резервирования, сохраните заказ, при фактической отгрузке установите `DEDUCTED = 'Y'`, сохраните заказ еще раз и проверьте результат.

Метод `tryReserve()` передает позиции отгрузки провайдеру товара, проверяет доступное количество и меняет зарезервированное количество позиций отгрузки.

## Границы

- Покрывает: `Shipment::isReserved()`, `tryReserve()`, `ReserveQuantityCollection::create()`, `setStoreId()` и `setQuantity()`.
- Не покрывает: списание товара и снятие резерва.
- Смежное — `@docs/modules/sale/reservation/deduct.md`, `@docs/modules/sale/reservation/available-and-cleanup.md`.

## Как выбрать

- Нужно зарезервировать всю отгрузку — `Shipment::tryReserve()`.
- Нужна отдельная строка резерва по складу — `ReserveQuantityCollection::create()` с `setStoreId()` и `setQuantity()`.
- Настроено автоматическое резервирование — система резервирует по условию `getProductReservationCondition()`.

## Параметры

- `BasketItem::getReserveQuantityCollection()` — коллекция строк резерва позиции корзины.
- `ReserveQuantityCollection::getQuantity()` — сумма всех строк резерва.
- `ReserveQuantityCollection::getQuantityByStoreId($storeId)` — резерв по одному складу.
- `ReserveQuantityCollection::create()` — новая строка резерва.
- `ReserveQuantity::setStoreId($storeId)` — склад строки резерва.
- `ReserveQuantity::setQuantity($quantity)` — количество резерва.
- `ShipmentItem::getReservedQuantity()` — зарезервированное количество позиции отгрузки.
- `Shipment::isReserved()` — полностью ли зарезервирована отгрузка.
- `Shipment::tryReserve()` — зарезервировать товары отгрузки.

## Пример

```php
$result = $shipment->tryReserve();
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

Ручное резервирование конкретной позиции корзины: сначала задайте склад, затем количество — менять склад у строки с положительным количеством нельзя.

```php
if ($quantityToReserve <= 0)
{
    throw new \RuntimeException('Количество к резервированию должно быть больше нуля');
}

if ($quantityToReserve > $basketItem->getQuantity())
{
    throw new \RuntimeException('Резерв не может быть больше количества позиции корзины');
}

$reserveCollection = $basketItem->getReserveQuantityCollection();
if (!$reserveCollection)
{
    throw new \RuntimeException('Позиция корзины не поддерживает резервирование');
}

$reserve = $reserveCollection->create();
$result = $reserve->setStoreId($storeId);
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$result = $reserve->setQuantity($quantityToReserve);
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

При изменении количества `ReserveQuantity::setQuantity()` проверяет, что суммарный резерв коллекции не превышает количество позиции корзины, и вызывает провайдер каталога.

Если количество в отгрузке изменилось, приведите резерв к новому значению: найдите позицию отгрузки через `getItemByBasketCode()` или создайте её через `createItem()`, задайте `setQuantity()` и вызовите `tryReserve()`.

## Антипаттерны

### ❌ Смена склада у строки резерва с положительным количеством
**Почему плохо:** операция не поддерживается объектной моделью и оставляет несогласованные остатки по двум складам.
**Как надо:** сначала обнулить количество, затем менять склад и задавать новое количество.

### ❌ Резерв больше количества позиции корзины
**Почему плохо:** `setQuantity()` вернет ошибку, а при прямом обходе проверки остатки станут некорректными.
**Как надо:** проверять `$quantityToReserve <= $basketItem->getQuantity()` до вызова.

### ❌ Изменение состава отгрузки после списания
**Почему плохо:** `ShipmentItemCollection::createItem()` вернет `null`, а `setQuantity()` — результат с ошибкой.
**Как надо:** проверять `isShipped()` и не менять состав списанной отгрузки.

### ❌ Игнорирование предупреждений `tryReserve()`
**Почему плохо:** при предупреждении отгрузка может получить пометку `MARKED = 'Y'`, причина сохраняется в `REASON_MARKED` заказа.
**Как надо:** логировать текст предупреждения и показывать причину менеджеру.

## Чек-лист

- [ ] Проверяется ли `$quantityToReserve <= $basketItem->getQuantity()` до `setQuantity()`?
- [ ] Склад задается до изменения количества?
- [ ] После изменений вызывается `Order::save()`?
- [ ] Обрабатываются ли предупреждения `tryReserve()` и пометка `MARKED`?

## Связанные разделы

- @docs/modules/sale/reservation/overview.md — объекты и настройки резервирования.
- @docs/modules/sale/reservation/deduct.md — списание товара.
- @docs/modules/sale/reservation/available-and-cleanup.md — доступное количество и снятие резерва.
