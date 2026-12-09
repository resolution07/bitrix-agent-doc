---
title: "Заказ без оплаты и пользовательской отгрузки"
description: "Варианты первого сохранения: только оплата, только отгрузка, минимальный заказ и выбор события создания."
ai_summary: "Оплата и отгрузка не зависят от обязательного наличия друг друга при первом сохранении. Можно сохранить заказ только с оплатой, только с отгрузкой или без них, а коллекции добавить позже через загруженный заказ."
tags: [bitrix, sale, order, create, payment, shipment, events]
---

# Заказ без оплаты и пользовательской отгрузки

## Описание

Оплата и пользовательская отгрузка не зависят от обязательного наличия друг друга при первом сохранении. Соберите только те коллекции, которые нужны текущему этапу процесса.

| Сценарий | Что создать до `doFinalAction(true)` | Следующий шаг |
|---|---|---|
| Физический товар с немедленной оплатой | Пользовательскую отгрузку и оплату | Сохранить заказ и запустить платежный сценарий |
| Цифровой товар без доставки | Только оплату | Сохранить заказ и запустить платежный сценарий |
| Доставка с оплатой после проверки | Только пользовательскую отгрузку | Сохранить заказ, затем создать оплату отдельным изменением |
| Отложенное формирование | Не создавать оплату и отгрузку | Сохранить минимальный заказ и дополнить позже |

## Границы

- Покрывает: заказ только с оплатой, только с отгрузкой, минимальный заказ без коллекций, `doFinalAction(true)`, события создания.
- Не покрывает: полный сценарий с оплатой и отгрузкой, параметры событий заказа.
- Полный сценарий — `@docs/modules/sale/orders/create/full-example.md`; события — `@docs/modules/sale/orders/events.md`.

## Как выбрать

- Физический товар с немедленной оплатой — создавайте пользовательскую отгрузку и оплату.
- Цифровой товар без доставки — создавайте только оплату.
- Оплата после проверки менеджером — создавайте только отгрузку, оплату добавьте позже.
- Отложенное формирование — сохраняйте минимальный заказ и дополните коллекции позже.

## Параметры

Создание только оплаты:

1. Получите `PaymentCollection` и создайте оплату через `createItem()`.
2. Установите предварительную сумму через `Payment::setField('SUM', $order->getPrice())`.
3. Получите доступные платежные системы через `getListWithRestrictions()` и назначьте выбранную через `setPaySystemService()`.
4. Вызовите `Order::doFinalAction(true)` и проверьте результат.
5. Запишите итоговую сумму заказа в `SUM` оплаты и повторно проверьте доступность системы.
6. Сохраните заказ через `Order::save()` и обработайте ошибки и предупреждения.

Создание только отгрузки:

1. Получите `ShipmentCollection` и создайте пользовательскую отгрузку через `createItem()`.
2. Создайте позиции отгрузки и передайте в них количества товаров.
3. Получите доступные службы через `getRestrictedObjectsList()` и назначьте выбранную через `setDeliveryService()`.
4. Рассчитайте доставку через `calculateDelivery()` и проверьте результат.
5. Вызовите `Order::doFinalAction(true)` и повторно проверьте доступность службы.
6. Сохраните заказ и обработайте ошибки и предупреждения.

## Пример

Минимальный заказ без отгрузки и оплаты:

```php
$basket = \Bitrix\Sale\Basket::create($siteId);
$basketItem = $basket->createItem('catalog', $productId);

$basketItemResult = $basketItem->setFields([
    'QUANTITY' => 1,
    'PRODUCT_PROVIDER_CLASS' => \Bitrix\Catalog\Product\Basket::getDefaultProviderName(),
]);

if (!$basketItemResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $basketItemResult->getErrorMessages()));
}

$refreshResult = $basket->refresh();
if (!$refreshResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $refreshResult->getErrorMessages()));
}

$orderableBasket = $basket->getOrderableItems();
if ($orderableBasket->isEmpty())
{
    throw new \RuntimeException('Нет доступных для заказа товаров');
}

$order = \Bitrix\Sale\Order::create($siteId, $userId);

$personTypeResult = $order->setPersonTypeId($personTypeId);
if (!$personTypeResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $personTypeResult->getErrorMessages()));
}

$basketResult = $order->setBasket($orderableBasket);
if (!$basketResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $basketResult->getErrorMessages()));
}

$finalActionResult = $order->doFinalAction(true);
if (!$finalActionResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $finalActionResult->getErrorMessages()));
}

$saveResult = $order->save();
if (!$saveResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $saveResult->getErrorMessages()));
}
```

Отсутствие оплаты не означает, что заказ оплачен. Отсутствие пользовательской отгрузки не означает, что доставка разрешена или товары отгружены. Создайте коллекции и снова сохраните заказ, когда эти этапы понадобятся.

## События создания

Для проверки заказа перед записью используйте `OnSaleOrderBeforeSaved`: обработчик может изменить объект или вернуть ошибку и остановить `save()`. Для действия после первого полного сохранения используйте `OnSaleOrderSaved` и проверяйте, что параметр `IS_NEW` равен `true`. Не вызывайте повторный `save()` без условия выхода: новый цикл снова запустит обработчики.

## Антипаттерны

### ❌ Добавление оплаты или отгрузки прямой записью после сохранения
**Почему плохо:** коллекции заказа не узнают о новой записи, суммы и история расходятся.
**Как надо:** загрузить заказ и создать элемент через коллекцию.

### ❌ Повторный `save()` из `OnSaleOrderSaved` без условия выхода
**Почему плохо:** возникает рекурсивное сохранение и повторные внешние действия.
**Как надо:** менять объект до записи или защитить обработчик идентификатором заказа.

## Чек-лист

- [ ] До `doFinalAction(true)` созданы только коллекции, нужные текущему этапу?
- [ ] Отсутствие оплаты не трактуется как оплаченный заказ?
- [ ] Отсутствие пользовательской отгрузки не трактуется как разрешенная доставка?
- [ ] Коллекции добавляются позже через загруженный заказ и `Order::save()`?
- [ ] В `OnSaleOrderSaved` проверяется `IS_NEW`, а повторный `save()` защищен условием?

## Связанные разделы

- @docs/modules/sale/orders/create/full-example.md — полный сценарий.
- @docs/modules/sale/orders/create/edge-cases.md — проверки и повторные запросы.
- @docs/modules/sale/orders/events.md — события заказа.
