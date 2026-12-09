---
title: "Снятие резерва, доступное количество и очистка"
description: "tryUnreserve и удаление строки резерва, расчет доступного количества через BasketReservationService и очистка просроченных резервов."
ai_summary: "Снять резерв можно через Shipment::tryUnreserve() или ReserveQuantity::delete(). Доступное к списанию количество дает BasketReservationService по позиции и складу. ReservedProductCleaner снимает просроченные резервы порциями по 100 записей."
tags: [bitrix, sale, reservation, unreserve, available, cleanup]
---

# Снятие резерва, доступное количество и очистка

## Описание

Для снятия резерва в отгрузке используйте `Shipment::tryUnreserve()`: метод снимает резерв по позициям отгрузки через провайдер товара. Для отдельной строки резерва используйте `ReserveQuantity::delete()` — метод сначала устанавливает количество резерва `0`, затем удаляет строку.

Метод `BasketReservationService::getAvailableCountForBasketItem($basketId, $storeId)` возвращает доступное к списанию количество для позиции корзины и склада с учетом истории резервов. Для нескольких позиций заказа используйте `getAvailableCountForOrder($orderId)`.

## Границы

- Покрывает: `Shipment::tryUnreserve()`, `ReserveQuantity::delete()`, `BasketReservationService`, `AvailableQuantityCalculator` и `ReservedProductCleaner::execute()`.
- Не покрывает: создание резерва и списание товара при отгрузке.
- Смежное — `@docs/modules/sale/reservation/reserve.md`, `@docs/modules/sale/reservation/deduct.md`.

## Как выбрать

- Нужно снять резерв по всей отгрузке — `Shipment::tryUnreserve()`.
- Нужно снять резерв по одной строке — `ReserveQuantity::delete()`.
- Нужна пакетная очистка просроченных резервов — `ReservedProductCleaner::execute($state)`.
- Нужно доступное количество по позиции и складу — `getAvailableCountForBasketItem()`; по заказу — `getAvailableCountForOrder()`.

## Параметры

- `Shipment::tryUnreserve()` — снять резерв по позициям отгрузки.
- `Shipment::isShipped()` — запрет снятия резерва со списанной отгрузки.
- `ReserveQuantityCollection::getItemById($reserveId)` — строка резерва по идентификатору.
- `ReserveQuantity::delete()` — удалить строку резерва.
- `BasketReservationService::getInstance()->getAvailableCountForBasketItem()` — доступное количество по позиции и складу.
- `BasketReservationService::getInstance()->getAvailableCountForOrder()` — доступное количество по заказу: `basketId => storeId => quantity`.
- `AvailableQuantityCalculator` — расчет по собственному набору остатков и истории.
- `ReservedProductCleaner::execute($state)` — пошаговая очистка просроченных резервов.
- `StoreProductTable::getList()` и `ProductTable::getList()` — проверка остатков.

## Пример

```php
if ($shipment->isShipped())
{
    throw new \RuntimeException('Нельзя снять резерв со списанной отгрузки');
}

$result = $shipment->tryUnreserve();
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

Доступное количество по позиции:

```php
$availableQuantity = \Bitrix\Sale\Reservation\BasketReservationService::getInstance()
    ->getAvailableCountForBasketItem(
        $basketItem->getId(),
        $storeId
    )
;

echo 'Доступно к списанию: ' . $availableQuantity;
```

Проверка остатков при складском учете:

```php
$storeProduct = \Bitrix\Catalog\StoreProductTable::getList([
    'select' => [
        'AMOUNT',
        'QUANTITY_RESERVED',
    ],
    'filter' => [
        '=PRODUCT_ID' => $productId,
        '=STORE_ID' => $storeId,
    ],
    'limit' => 1,
])
    ->fetch()
;

if ($storeProduct)
{
    echo 'Остаток на складе: ' . (float)$storeProduct['AMOUNT'];
    echo 'Резерв на складе: ' . (float)$storeProduct['QUANTITY_RESERVED'];
}
```

Очистка устаревших резервов:

```php
$cleaner = new \Bitrix\Sale\Helpers\ReservedProductCleaner();
$state = [];

$cleaner->execute($state);
```

Класс снимает просроченные резервы порциями по 100 записей: выбирает строки с положительным количеством и датой окончания `DATE_RESERVE_END` не позже текущей, но только для неоплаченных и неотмененных заказов. После удаления строк резерва класс сохраняет заказ; при ошибке сохранения устанавливает заказу `MARKED = 'Y'` и добавляет сообщения в `REASON_MARKED`.

## Антипаттерны

### ❌ Снятие резерва со списанной отгрузки
**Почему плохо:** товар уже списан, снятие резерва приведет к рассогласованию остатков и истории.
**Как надо:** проверять `isShipped()` и не менять резерв выполненной отгрузки.

### ❌ Проверка доступного количества по `ProductTable` при включенном складском учете
**Почему плохо:** общие остатки не отражают распределение по складам и историю резервов.
**Как надо:** использовать `StoreProductTable` и `BasketReservationService`.

### ❌ Собственный расчет доступного количества «на глаз»
**Почему плохо:** не учитываются история резервов, настройки количественного учета и склады.
**Как надо:** `AvailableQuantityCalculator` с явно переданными остатками и историей.

### ❌ Игнорирование `MARKED` и `REASON_MARKED` после очистки
**Почему плохо:** причина проблемы с резервом остается незамеченной, заказ помечен без разбора.
**Как надо:** добавлять текст в лог интеграции и передавать менеджеру.

## Чек-лист

- [ ] Проверяется ли `isShipped()` перед снятием резерва?
- [ ] При складском учете используется `BasketReservationService`, а не `ProductTable`?
- [ ] Передается ли склад в запрос доступного количества?
- [ ] Обрабатываются ли `MARKED` и `REASON_MARKED` после очистки резервов?
- [ ] Сохраняется ли заказ через `Order::save()` после удаления строк резерва?

## Связанные разделы

- @docs/modules/sale/reservation/overview.md — настройки резервирования.
- @docs/modules/sale/reservation/reserve.md — создание резерва.
- @docs/modules/sale/reservation/deduct.md — списание и остатки.
