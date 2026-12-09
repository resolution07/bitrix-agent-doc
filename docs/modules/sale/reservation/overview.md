---
title: "Резервирование и списание: объекты и настройки"
description: "Связь корзины, отгрузки и каталога при резервировании, классы ReserveQuantity и Shipment, настройки модулей sale и catalog."
ai_summary: "Резерв хранится в строках ReserveQuantity позиции корзины и в поле RESERVED_QUANTITY позиции отгрузки. Условие автоматического резервирования задает Configuration::getProductReservationCondition. При складском учете операции идут по складам, иначе по общим остаткам."
tags: [bitrix, sale, reservation, deduct, catalog, shipment]
---

# Резервирование и списание: объекты и настройки

## Описание

Модуль Интернет-магазин резервирует товар по заказу до списания. Списание меняет состояние отгрузки, а провайдер товара обновляет остатки при сохранении заказа.

В объектной модели резерв связан с тремя объектами: позиция корзины хранит строки резерва по складам, позиция отгрузки хранит количество товара в конкретной отгрузке, отгрузка объединяет позиции, проверяет, зарезервированы ли они полностью, и запускает резервирование или списание через провайдер каталога.

Позиция корзины описывает товар заказа: связь с заказом, количество, цену и служебные поля резерва. Для товаров каталога позиция обычно использует провайдер `catalog`. Позиция отгрузки описывает, какая часть позиции корзины входит в конкретную отгрузку; при отгрузке частями одна позиция корзины может быть распределена между несколькими отгрузками.

## Границы

- Покрывает: объекты `ReserveQuantity`, `ReserveQuantityCollection`, `BasketReservationService`, `Shipment`, `ShipmentItem` и настройки `Configuration`.
- Не покрывает: пошаговое создание резерва и списание при отгрузке.
- Смежное — `@docs/modules/sale/reservation/reserve.md`, `@docs/modules/sale/reservation/deduct.md`.

## Как выбрать

- Складской учет включен — резерв и списание идут по складам, остатки проверяются через `StoreProductTable`.
- Складской учет выключен — провайдер работает с общими остатками, склад в строке резерва может быть `0`.
- Автоматическое резервирование — условие задает `getProductReservationCondition()`.

## Параметры

- `Bitrix\Sale\ReserveQuantity` — одна строка резерва: количество, склад, дата резерва, дата окончания, автор.
- `Bitrix\Sale\ReserveQuantityCollection` — строки резерва одной позиции корзины.
- `Bitrix\Sale\Reservation\BasketReservationService` — добавление, обновление и удаление строк резерва, история, доступное к списанию количество.
- `Bitrix\Sale\Reservation\AvailableQuantityCalculator` — расчет доступного количества по остаткам и истории резервов.
- `Bitrix\Sale\Helpers\ReservedProductCleaner` — пошаговое снятие просроченных резервов.
- `Bitrix\Sale\Shipment` и `Bitrix\Sale\ShipmentItem` — отгрузка и её позиция.

Настройки `sale` читаются через `Bitrix\Sale\Configuration`:

- `getProductReservationCondition()` — `ON_CREATE`, `ON_PAY`, `ON_FULL_PAY`, `ON_ALLOW_DELIVERY`, `ON_SHIP`;
- `isEnableAutomaticReservation()` — включено ли автоматическое резервирование;
- `getProductReserveClearPeriod()` — период хранения резерва в днях.

Настройки `catalog`: `useStoreControl()`, `isEnabledReservation()`, `getDefaultStoreId()` (возвращает `0`, если складской учет не используется).

## Пример

Резерв может храниться на двух уровнях: в строках `ReserveQuantity` позиции корзины и в поле `RESERVED_QUANTITY` позиции отгрузки. Когда меняется `RESERVED_QUANTITY`, объектная модель синхронизирует строки резерва: при увеличении создает или увеличивает строку, при уменьшении уменьшает существующие строки или удаляет их.

```php
// $basketItem — объект \Bitrix\Sale\BasketItem из заказа
$reserveCollection = $basketItem->getReserveQuantityCollection();
if (!$reserveCollection)
{
    throw new \RuntimeException('Позиция корзины не поддерживает резервирование');
}

echo 'Всего зарезервировано: ' . $reserveCollection->getQuantity();

foreach ($reserveCollection as $reserve)
{
    echo sprintf(
        'Склад %d: %F',
        $reserve->getStoreId(),
        $reserve->getQuantity()
    );
}
```

Если складской учет включен, резерв и списание работают по складам: передавайте склад позиции резерва или склад отгрузки и после операции проверяйте остатки через `StoreProductTable`. Если складской учет выключен, провайдер работает с общими остатками товара, а склад в строке резерва может быть равен `0`.

## Антипаттерны

### ❌ Прямая запись полей резервирования в таблицы
**Почему плохо:** такая запись не запустит провайдер товара, историю резервирования, пересчет складских остатков и проверки заказа.
**Как надо:** менять `RESERVED_QUANTITY` через `ShipmentItem` и вызывать `Shipment::tryReserve()`.

### ❌ Работа через `CSaleBasket`, `CSaleProduct`, `CSaleStoreBarcode`
**Почему плохо:** это классы классического API, они не отражают объектную модель резерва и списания.
**Как надо:** использовать `Order`, `Shipment`, `ShipmentItem`, `ReserveQuantity` и сервисы пространства `Bitrix\Sale\Reservation`.

### ❌ Сохранение отгрузки, позиции отгрузки и строк резерва по отдельности
**Почему плохо:** нарушается согласованность коллекций и расчетов заказа.
**Как надо:** после изменений сохранять весь заказ через `Order::save()`.

## Исключения и legacy

- `CSaleBasket`, `CSaleProduct`, `CSaleStoreBarcode` — классический API; допустим только в существующем коде, новый пишется через `Order`, `Shipment`, `ReserveQuantity`.

## Чек-лист

- [ ] Резерв меняется через `ShipmentItem` и `ReserveQuantity`, а не прямой записью в таблицы?
- [ ] После изменений сохраняется весь заказ через `Order::save()`?
- [ ] Учитывается ли режим складского учета при выборе склада?
- [ ] Настройки читаются через `Configuration`, а не хардкодятся в коде?

## Связанные разделы

- @docs/modules/sale/reservation/reserve.md — проверка и создание резерва.
- @docs/modules/sale/reservation/deduct.md — списание при отгрузке.
- @docs/modules/sale/reservation/available-and-cleanup.md — доступное количество и очистка резервов.
