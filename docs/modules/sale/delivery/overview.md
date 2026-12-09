---
title: "Доставка и отгрузки: основные объекты"
description: "Объекты отгрузки и службы доставки, базовый сценарий оформления, подготовка данных и выбор доступной службы."
ai_summary: "Отгрузка связывает товары заказа со службой доставки, стоимостью и состоянием. Службу выбирают из getRestrictedList() с учетом ограничений, отгрузку создают через ShipmentCollection, позиции — через ShipmentItemCollection."
tags: [bitrix, sale, delivery, shipments, shipmentcollection, restrictions]
---

# Доставка и отгрузки: основные объекты

## Описание

В модуле Интернет-магазин за доставку заказа отвечает служба доставки, а отгрузка связывает ее с товарами заказа. Через API разработчик выбирает службу, распределяет товары по отгрузкам и рассчитывает стоимость, сохраняет трек-номер, разрешает доставку и списывает товары.

- Служба доставки описывает способ доставки: обработчик, настройки, ограничения, дополнительные услуги, валюту и правила расчета.
- Отгрузка связывает конкретные товары заказа со службой доставки, стоимостью, статусом, трек-номером, разрешением доставки и списанием.

Отгрузка всегда принадлежит заказу. Не сохраняйте `Shipment`, `ShipmentCollection` или `ShipmentItemCollection` отдельно: после изменений сохраняйте заказ через `Order::save()`.

## Границы

- Покрывает: `Shipment`, `ShipmentCollection`, `ShipmentItemCollection`, `Services\Manager`, `getRestrictedList()`, базовый сценарий оформления.
- Не покрывает: расчет стоимости и создание позиций отгрузки.
- Смежное — `@docs/modules/sale/delivery/shipments.md`: создание отгрузок и позиций; `@docs/modules/sale/delivery/calculate-price.md`: расчет стоимости.

## Как выбрать

- Если сценарий клиентский — `MODE_CLIENT` оставляет только службы, прошедшие ограничения.
- Если сценарий административный — `MODE_MANAGER` возвращает полный список с ключом `RESTRICTED`.

## Параметры

| Объект отгрузки | Роль |
|---|---|
| `ShipmentCollection` | Хранит отгрузки, создает новые и пересчитывает стоимость доставки |
| `Shipment` | Служба, стоимость, статус, трек-номер, склад самовывоза, дополнительные услуги |
| `ShipmentItemCollection` | Состав отгрузки: связь позиций корзины с количеством |
| `ShipmentItem` | Одна позиция отгрузки и количество товара из позиции корзины |

| Объект доставки | Роль |
|---|---|
| `Delivery\Services\Manager` | Возвращает службы, проверяет ограничения, запускает расчет |
| `Delivery\Services\Base` | Базовый класс собственной службы доставки |
| `Delivery\CalculationResult` | Цена, стоимость дополнительных услуг, срок, описание, ошибки |
| `Delivery\Restrictions\Base` | Базовый класс ограничения доставки |
| `Delivery\ExtraServices` | Дополнительные услуги: чекбокс, список, количество, склад самовывоза |

Классы классического API `CSaleDelivery`, `CSaleDeliveryHandler`, `CSaleDeliveryHelper` и `CSaleDelivery2PaySystem` могут встречаться в старых проектах. В новых сценариях обработчики создают как наследников `Services\Base`.

## Пример

```php
$availableServices = \Bitrix\Sale\Delivery\Services\Manager::getRestrictedList(
    $shipment,
    \Bitrix\Sale\Delivery\Restrictions\Manager::MODE_CLIENT
);

foreach ($availableServices as $serviceFields)
{
    echo $serviceFields['ID'] . ': ' . $serviceFields['NAME'];
}
```

Второй параметр `getRestrictedList()` — режим проверки ограничений: `MODE_CLIENT` оставляет только прошедшие ограничения службы, `MODE_MANAGER` возвращает полный список. В массиве каждой службы есть ключ `RESTRICTED`: для недоступной службы он равен `true`.

Служба доставки связана с заказом через отгрузку и не заменяет свойства заказа: адрес, местоположение и телефон хранятся в свойствах. Обработчик доставки и ограничения читают эти данные через отгрузку и связанный заказ.

## Базовый сценарий

1. Загрузите или создайте заказ.
2. Получите службу доставки через `Delivery\Services\Manager::getObjectById()`.
3. Создайте отгрузку через `$order->getShipmentCollection()->createItem($delivery)`.
4. Добавьте позиции корзины в `ShipmentItemCollection` и установите количество.
5. Выберите дополнительные услуги через `Shipment::setExtraServices()`, если они нужны.
6. Рассчитайте доставку через `calculateDeliveryPrice()` или `ShipmentCollection::calculateDelivery()`.
7. Выполните финальный расчет заказа через `$order->doFinalAction(true)`.
8. Сохраните заказ через `$order->save()`.

## Антипаттерны

### ❌ Создание обработчика доставки на `CSaleDeliveryHandler`
**Почему плохо:** это классический API, который не дает механизма D7 и ограничений подсистемы.
**Как надо:** наследовать `Bitrix\Sale\Delivery\Services\Base`.

### ❌ Выбор службы по идентификатору без проверки ограничений
**Почему плохо:** служба может быть недоступна для сайта, местоположения или суммы заказа.
**Как надо:** получать службу из списка с ограничениями для собранной отгрузки.

## Исключения и legacy

- `CSaleDelivery`, `CSaleDeliveryHandler`, `CSaleDeliveryHelper` и `CSaleDelivery2PaySystem` — классический API для старых проектов; новые обработчики наследуют `Services\Base`.

## Чек-лист

- [ ] Служба выбирается через `getRestrictedList()`, а не по `ID` без проверки ограничений?
- [ ] Отгрузка сохраняется вместе с заказом через `Order::save()`?
- [ ] Новый обработчик наследует `Services\Base`, а не `CSaleDeliveryHandler`?
- [ ] Режим `getRestrictedList()` соответствует сценарию: `MODE_CLIENT` или `MODE_MANAGER`?

## Связанные разделы

- @docs/modules/sale/delivery/shipments.md — создание отгрузок и позиций.
- @docs/modules/sale/delivery/calculate-price.md — расчет стоимости.
- @docs/modules/sale/architecture/payments-and-shipments.md — место отгрузки в заказе.
