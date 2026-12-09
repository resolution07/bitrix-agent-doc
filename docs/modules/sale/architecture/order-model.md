---
title: "Объектная модель заказа"
description: "Пространства имен модуля sale, состав объекта Order, коллекции свойств, оплат и отгрузок, роли основных классов."
ai_summary: "Заказ — центральный объект продажи: Order объединяет Basket, PropertyValueCollection, PaymentCollection и ShipmentCollection. Коллекции не создают отдельно: заказ загружает или создает их сам. Для чтения таблиц используют Internals\\*Table."
tags: [bitrix, sale, order, basket, collections, d7]
---

# Объектная модель заказа

## Описание

Модуль `sale` использует заказ как центральный объект продажи. Заказ объединяет корзину, свойства покупателя, оплаты, отгрузки, скидки, купоны, статусы и историю изменений.

Для работы с заказом используйте классы из пространства имен `Bitrix\Sale`. Они образуют объектную модель заказа и связанных коллекций.

```php
use Bitrix\Sale\Order; // Заказ
use Bitrix\Sale\Basket; // Корзина
use Bitrix\Sale\BasketItem; // Позиция корзины
use Bitrix\Sale\Fuser; // Покупатель корзины
use Bitrix\Sale\PropertyValueCollection; // Значения свойств заказа
use Bitrix\Sale\PaymentCollection; // Коллекция оплат
use Bitrix\Sale\Payment; // Оплата
use Bitrix\Sale\ShipmentCollection; // Коллекция отгрузок
use Bitrix\Sale\Shipment; // Отгрузка
use Bitrix\Sale\Discount; // Расчет правил работы с корзиной
```

Для чтения табличных данных используйте ORM-классы из пространства имен `Bitrix\Sale\Internals`: `OrderTable`, `BasketTable`, `PaymentTable`, `ShipmentTable`, `OrderPropsTable` и другие.

Отдельные подсистемы модуля находятся в собственных пространствах имен.

| Пространство имен | Что содержит |
|---|---|
| `Bitrix\Sale\PaySystem` | Платежные системы, обработчики оплат и результаты их работы |
| `Bitrix\Sale\Delivery\Services` | Службы доставки и менеджер служб |
| `Bitrix\Sale\Cashbox` | Онлайн-кассы, чеки и менеджеры фискальных документов |
| `Bitrix\Sale\Reservation` | Сервисы резервирования и расчета доступного количества |
| `Bitrix\Sale\Helpers` | Служебные помощники, в том числе очистка устаревших резервов |

## Границы

- Покрывает: пространства имен `sale`, состав `Order` и его коллекций, методы доступа к ним.
- Не покрывает: последовательность сборки и сохранения заказа, карты ORM-таблиц.
- Жизненный цикл — `@docs/modules/sale/architecture/order-lifecycle.md`; хранение — `@docs/modules/sale/architecture/orm-storage.md`.

## Как выбрать

- Чтение табличных данных — классы `Internals\*Table`.
- Изменение заказа — `Order` и его коллекции.

## Параметры

Корзина существует до оформления заказа. После создания заказа корзина становится частью заказа, а остальные данные добавляются через коллекции.

```plain text
Basket
  -> BasketItem

Order
  -> Basket
  -> PropertyValueCollection
  -> PaymentCollection
  -> Payment
  -> ShipmentCollection
  -> Shipment
  -> Discount
```

| Объект | Роль в модели заказа |
|---|---|
| `Order` | Объединяет корзину, свойства, оплаты, отгрузки, скидки, статусы и историю продажи |
| `Basket` | Хранит позиции до оформления и передает их в заказ через `Order::setBasket()` |
| `BasketItem` | Одна позиция: товар, предложение или услуга, количество, цена, валюта, поставщик |
| `PropertyValueCollection` | Значения свойств заказа для выбранного типа плательщика |
| `PaymentCollection` | Хранит оплаты заказа и создает объекты `Payment` |
| `Payment` | Сумма, валюта, платежная система и состояние оплаты |
| `ShipmentCollection` | Хранит отгрузки и создает объекты `Shipment` |
| `Shipment` | Служба доставки, стоимость, состав и состояние отгрузки |
| `Discount` | Рассчитывает правила работы с корзиной, скидки и купоны |

Методы заказа для доступа к коллекциям:

| Метод | Что возвращает | Назначение |
|---|---|---|
| `Order::getBasket()` | `Basket` | Корзина, связанная с заказом |
| `Order::setBasket()` | `Result` | Передача подготовленной корзины в новый несохраненный заказ |
| `Order::getPropertyCollection()` | `PropertyValueCollection` | Свойства заказа для чтения или заполнения |
| `Order::getPaymentCollection()` | `PaymentCollection` | Создание, чтение и изменение оплат |
| `Order::getShipmentCollection()` | `ShipmentCollection` | Создание, чтение и изменение отгрузок |

Оплата и отгрузка относятся к заказу. Не создавайте их как независимые записи в таблицах при оформлении покупки через объекты заказа.

## Пример

Чтение коллекций загруженного заказа:

```php
$order = \Bitrix\Sale\Order::load($orderId);

if (!$order)
{
    throw new \RuntimeException('Заказ не найден');
}

$basket = $order->getBasket();
$properties = $order->getPropertyCollection();
$payments = $order->getPaymentCollection();
$shipments = $order->getShipmentCollection();
```

## Антипаттерны

### ❌ Создание `Payment` или `Shipment` вне заказа
```php
// ПЛОХО
$payment = new \Bitrix\Sale\Payment();
```
**Почему плохо:** объект не связан с коллекцией и заказом, поэтому не участвует в расчетах и сохранении.
**Как надо:** `$order->getPaymentCollection()->createItem()`.

### ❌ Изменение корзины сохраненного заказа через `Basket::save()`
**Почему плохо:** не согласуются отгрузки, оплаты, скидки и итоговая сумма заказа.
**Как надо:** менять корзину заказа и сохранять весь заказ через `Order::save()`.

## Чек-лист

- [ ] Оплата и отгрузка создаются через коллекции, а не `new Payment()`?
- [ ] Корзина сохраненного заказа меняется и сохраняется через `Order::save()`?
- [ ] Значения свойств задаются через `getPropertyCollection()`?
- [ ] Для чтения используется `Internals\*Table`, а не прямое изменение?
- [ ] Тип плательщика задан до работы с коллекцией свойств?

## Связанные разделы

- @docs/modules/sale/architecture/order-lifecycle.md — жизненный цикл заказа.
- @docs/modules/sale/architecture/orm-storage.md — связь объектов и ORM-классов.
- @docs/modules/sale/architecture/payments-and-shipments.md — устройство оплат и отгрузок.
