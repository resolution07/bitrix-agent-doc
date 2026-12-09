---
title: "Создание оплаты и выбор платежной системы"
description: "Создание оплаты через PaymentCollection, назначение сервиса, проверка ограничений в клиентском и менеджерском режимах."
ai_summary: "Оплату создают через createItem(), передавая объект сервиса или заполняя PAY_SYSTEM_ID вручную. Систему выбирают через getListWithRestrictions(), а для еще не созданной оплаты — getListWithRestrictionsByOrder()."
tags: [bitrix, sale, payments, create, paysystem, restrictions]
---

# Создание оплаты и выбор платежной системы

## Описание

Новую оплату создают через коллекцию заказа. Заказ может содержать одну или несколько оплат: несколько нужны, когда покупатель платит частями или разными способами, а также когда менеджер делит сумму между внешней оплатой и внутренним счетом.

Создавайте оплату через коллекцию заказа. Передайте в `createItem()` объект платежной системы, если способ оплаты уже выбран.

Перед показом способов оплаты покупателю проверьте ограничения платежных систем: они учитывают данные оплаты, заказа и плательщика.

## Границы

- Покрывает: создание `Payment` через `PaymentCollection::createItem()`, ручное заполнение `PAY_SYSTEM_ID`, выбор систем `getListWithRestrictions()` и `getListWithRestrictionsByOrder()`.
- Не покрывает: запуск оплаты и устройство самих ограничений платежных систем.
- Смежное — `@docs/modules/sale/payments/restrictions.md` и `@docs/modules/sale/payments/pay-flow.md`.

## Как выбрать

- Способ оплаты уже выбран — `createItem($service)` с объектом `PaySystem\Service`.
- Нужно показать доступные системы покупателю — `getListWithRestrictions()` в `MODE_CLIENT`.
- Оплаты еще нет, а проверить надо по заказу — `getListWithRestrictionsByOrder()`.
- Нужен административный режим — `MODE_MANAGER` с признаком `RESTRICTED` у мягких ограничений.

## Параметры

- `createItem($service)` — добавить `Payment` в коллекцию и взять данные системы из сервиса.
- `createItem()` без параметра — создать оплату с ручным заполнением полей.
- `setField('SUM', $sum)` — установить сумму оплаты.
- `PaySystem\Manager::getListWithRestrictions($payment, $mode)` — системы, проходящие ограничения.
- `MODE_CLIENT` — клиентский режим, только доступные системы.
- `MODE_MANAGER` — административный режим; непрошедшие мягкое ограничение системы получают признак `RESTRICTED`, строгие исключаются.
- `getListWithRestrictionsByOrder($order, $sum, $mode)` — проверка по данным заказа до создания оплаты.

`getListWithRestrictionsByOrder()` создает временную оплату в клоне заказа и не меняет исходный заказ. Переданная сумма используется, если она больше нуля и не превышает сумму заказа; иначе системы проверяются по полной сумме.

## Пример

```php
$service = \Bitrix\Sale\PaySystem\Manager::getObjectById($paySystemId);
if (!$service)
{
    throw new \RuntimeException('Платежная система не найдена');
}

$payment = $order->getPaymentCollection()->createItem($service);

$result = $payment->setField('SUM', $paymentSum);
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

Ручное заполнение полей:

```php
$payment = $order->getPaymentCollection()->createItem();

$result = $payment->setFields([
    'PAY_SYSTEM_ID' => $paySystemId,
    'PAY_SYSTEM_NAME' => 'Оплата картой',
    'SUM' => $paymentSum,
]);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

Выбор доступных систем:

```php
$paySystemList = \Bitrix\Sale\PaySystem\Manager::getListWithRestrictions(
    $payment,
    \Bitrix\Sale\Services\Base\RestrictionManager::MODE_CLIENT
);

foreach ($paySystemList as $paySystem)
{
    echo $paySystem['NAME'];
}
```

Ручное заполнение полезно только когда объект сервиса еще не нужен. Для обычного сценария передавайте `PaySystem\Service`, чтобы оплата сразу получила согласованные данные системы.

## Антипаттерны

### ❌ Выбор системы только по `getObjectById()`
**Почему плохо:** идентификатор не подтверждает доступность системы для текущего заказа.
**Как надо:** сначала получить список с ограничениями, затем загрузить выбранный сервис.

### ❌ Создание оплаты с нулевой суммой и последующим «дозаполнением»
**Почему плохо:** ограничения по сумме проверяются на предварительных данных, и результат может отличаться от итогового.
**Как надо:** задать предварительную сумму, выполнить финальный расчет и синхронизировать сумму перед сохранением.

## Чек-лист

- [ ] Оплата добавлена в `PaymentCollection` через `createItem()`?
- [ ] Система выбрана после проверки ограничений, а не только по `getObjectById()`?
- [ ] Сумма задана до сохранения и не равна нулю?
- [ ] Режим `MODE_CLIENT` или `MODE_MANAGER` выбран осознанно?
- [ ] После изменений вызывается `Order::save()`?

## Связанные разделы

- @docs/modules/sale/payments/restrictions.md — устройство ограничений.
- @docs/modules/sale/payments/pay-flow.md — запуск оплаты.
- @docs/modules/sale/orders/create/shipment-and-payment.md — оплата при создании заказа.
