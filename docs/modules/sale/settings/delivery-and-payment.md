---
title: "Проверка служб доставки и платежных систем"
description: "Проверка наличия активных служб доставки и доступных платежных систем перед сборкой заказа через менеджеры sale."
ai_summary: "Активность службы не гарантирует доступность для отгрузки: ограничения учитывают сайт, местоположение, сумму, вес и тип плательщика. Платежные системы проверяют через getListWithRestrictions() для созданной оплаты."
tags: [bitrix, sale, settings, delivery, paysystem, restrictions]
---

# Проверка служб доставки и платежных систем

## Описание

Служба доставки описывает способ доставки. В заказе выбранная служба сохраняется в отгрузке. Для базовой подготовки достаточно одной доступной службы.

Активность службы не гарантирует доступность для конкретной отгрузки. Ограничения могут учитывать сайт, местоположение, сумму заказа, вес, тип плательщика и другие условия. На этом шаге проверьте наличие активной службы, а доступность для отгрузки проверяйте при создании доставки.

Платежная система описывает способ оплаты. В заказе выбранная система сохраняется в объекте оплаты. Если сценарий создает оплату при оформлении заказа, заранее проверьте, что доступен хотя бы один активный способ оплаты.

## Границы

- Покрывает: `Delivery\Services\Manager::getActiveList()`, `getRestrictedList()`, `PaySystem\Manager::getListWithRestrictions()` и режимы проверки.
- Не покрывает: настройку самих служб доставки и создание оплаты.
- Смежное — `@docs/modules/sale/delivery/overview.md`, `@docs/modules/sale/payments/create.md`.

## Как выбрать

- Нужен список для формы покупателя — режим `MODE_CLIENT`.
- Нужна проверка от лица менеджера — режим `MODE_MANAGER`.
- Нужны активные службы доставки — `getActiveList(true)`.
- Нужна доступность для конкретной отгрузки — `getRestrictedList()`.

## Параметры

- `Delivery\Services\Manager::getActiveList(true)` — активные службы доставки; аргумент `$calculatingOnly` ограничивает список службами, подходящими для расчета.
- `Delivery\Services\Manager::getRestrictedList($shipment, $mode)` — службы с учетом ограничений для отгрузки.
- `PaySystem\Manager::getListWithRestrictions($payment, $mode)` — платежные системы, проходящие ограничения.
- `MODE_CLIENT` — клиентский режим проверки, `MODE_MANAGER` — режим менеджера.

## Пример

Проверка активных служб доставки:

```php
$deliveryServices = \Bitrix\Sale\Delivery\Services\Manager::getActiveList(true);

if (!$deliveryServices)
{
    throw new \RuntimeException('Активные службы доставки не найдены');
}
```

Проверка платежных систем для созданной оплаты:

```php
$paymentCollection = $order->getPaymentCollection();
$payment = $paymentCollection->createItem();
$payment->setField('SUM', $order->getPrice());

$paySystems = \Bitrix\Sale\PaySystem\Manager::getListWithRestrictions(
    $payment,
    \Bitrix\Sale\Services\PaySystem\Restrictions\Manager::MODE_CLIENT
);

if (!$paySystems)
{
    throw new \RuntimeException('Для заказа нет доступных платежных систем');
}

$paySystem = reset($paySystems);
$payment->setFields([
    'PAY_SYSTEM_ID' => (int)$paySystem['ID'],
    'PAY_SYSTEM_NAME' => $paySystem['NAME'],
]);
```

В оплату записываются `PAY_SYSTEM_ID` и `PAY_SYSTEM_NAME` первой доступной системы. В этом сценарии значения задают до сохранения оплаты в составе заказа.

## Антипаттерны

### ❌ Считать активную службу доставки доступной для заказа
**Почему плохо:** ограничения могут исключить службу по сайту, местоположению, сумме или весу; расчет вернет ошибку или нулевую стоимость.
**Как надо:** проверять `getRestrictedList()` или `getRestrictedObjectsList()` для собранной отгрузки.

### ❌ Выбор платежной системы по первому элементу списка
**Почему плохо:** порядок элементов не определяет выбор покупателя и может измениться после расчета.
**Как надо:** вернуть список вызывающему коду и использовать явный выбор, повторно проверив его после `doFinalAction(true)`.

## Чек-лист

- [ ] Для отгрузки используется `getRestrictedList()`, а не только `getActiveList()`?
- [ ] Проверяется ли непустой список платежных систем до `setFields()`?
- [ ] Записывается ли `PAY_SYSTEM_ID` до сохранения оплаты?
- [ ] Передается ли корректный режим проверки ограничений?

## Связанные разделы

- @docs/modules/sale/delivery/overview.md — выбор службы доставки для отгрузки.
- @docs/modules/sale/payments/create.md — создание оплаты и выбор системы.
- @docs/modules/sale/orders/create/overview.md — порядок сборки заказа.
