---
title: "События заказа и связанных объектов"
description: "События модуля sale: момент вызова, параметры ENTITY, VALUE и VALUES, пары OnBefore/OnSale и порядок срабатывания при сохранении заказа."
ai_summary: "Обработчики регистрируют через Bitrix\\Main\\EventManager в /local/php_interface/init.php. Измененный объект приходит в параметре ENTITY. События OnBefore...SetField могут отменить изменение, события после сохранения — нет. Сначала срабатывают события записей и коллекций, затем OnSaleOrderSaved и отложенные события состояния."
tags: [bitrix, sale, events, eventmanager, order, shipment, payment]
---

# События заказа и связанных объектов

## Описание

События модуля `sale` позволяют выполнить дополнительное действие после сохранения, оплаты, отмены или изменения статуса. Постоянную регистрацию размещайте в `/local/php_interface/init.php` или в подключаемом из него файле, чтобы код выполнялся на каждом запросе.

Выбирайте событие по моменту жизненного цикла. События изменения поля срабатывают до записи значения. События финального расчета относятся к `Order::doFinalAction()`. События `*EntitySaved` сообщают о сохранении отдельного объекта, а `OnSaleOrderSaved` — о завершении сохранения заказа и связанных коллекций.

## Границы

- Покрывает: события модуля `sale`, пары `OnBefore...SetField` и `On...SetField`, параметры `ENTITY`, `NAME`, `VALUE`, `VALUES`, порядок срабатывания при сохранении.
- Не покрывает: примеры обработчиков, события компонента оформления, уведомления.
- Примеры обработчиков — `@docs/modules/sale/orders/events-examples.md`; уведомления — `@docs/modules/sale/orders/notifications.md`.

## Как выбрать

- Нужно заменить или отменить значение — событие `OnBefore...SetField`; нужно только узнать о записи — событие без префикса `OnBefore`.
- Нужно остановить сохранение — верните ошибку из `OnSaleOrderBeforeSaved`; после `OnSaleOrderSaved` отменить сохранение нельзя.

## Параметры

Основные события передают измененный объект в параметре `ENTITY`:

- `OnBeforeSaleOrderSetField` — перед изменением поля заказа: `ENTITY`, `NAME`, `VALUE`. Обработчик может заменить значение или вернуть ошибку и отменить изменение.
- `OnSaleOrderSetField` — перед записью значения: `ENTITY`, `NAME`, `VALUE`, `OLD_VALUE`.
- `OnBeforeSaleOrderFinalAction` / `OnAfterSaleOrderFinalAction` — до и после расчета скидок и налогов.
- `OnSaleOrderBeforeSaved` — при подготовке к сохранению: `ENTITY`, `VALUES`. Возврат ошибки останавливает сохранение.
- `OnSaleOrderEntitySaved` — после сохранения строки заказа, коллекции могут еще сохраняться.
- `OnSaleOrderSaved` — при завершении сохранения: `ENTITY`, `IS_NEW`, `IS_CHANGED`, `VALUES`.
- `OnSaleStatusOrderChange` — `ENTITY`, `VALUE`, `OLD_VALUE`.
- `OnSaleOrderPaid` — `ENTITY` с новым состоянием оплаты.
- `OnSaleOrderCanceled` — `ENTITY` с новым состоянием отмены.
- `OnSaleStatusShipmentChange` — `ENTITY` (отгрузка), `VALUE`, `OLD_VALUE`.
- `OnSaleShipmentDelivery`, `OnShipmentDeducted`, `OnShipmentTrackingNumberChange`, `OnShipmentAllowDelivery` — события отгрузки.
- `OnSalePaymentEntitySaved`, `OnSaleShipmentEntitySaved` — завершение сохранения оплаты или отгрузки.

Для позиций корзины, оплат, отгрузок, позиций отгрузок и значений свойств существуют пары `OnBeforeSale...SetField` и `OnSale...SetField`. Обработчик `OnBefore` может вернуть `EventResult::SUCCESS` с параметром `VALUE`, чтобы заменить значение, или `EventResult::ERROR`, чтобы отменить изменение. Событие без префикса `OnBefore` дополнительно получает `OLD_VALUE`, но ошибка в его результате не отменяет изменение.

Имена пар для вложенных объектов: `OnBeforeSaleBasketItemSetField`, `OnBeforeSaleShipmentSetField`, `OnBeforeSaleShipmentItemSetField`, `OnBeforeSalePaymentSetField`, `OnBeforeSalePropertyValueSetField`.

## Пример

```php
\Bitrix\Main\EventManager::getInstance()->addEventHandler(
    'sale',
    'OnSaleOrderSaved',
    static function (\Bitrix\Main\Event $event): void
    {
        if (!$event->getParameter('IS_NEW'))
        {
            return;
        }

        /** @var \Bitrix\Sale\Order $order */
        $order = $event->getParameter('ENTITY');

        $orderId = $order->getId();
        $orderPrice = $order->getPrice();

        // Выполните идемпотентное действие для нового заказа
    }
);
```

При сохранении заказа сначала срабатывают события отдельных записей и коллекций, затем `OnSaleOrderSaved`. После него модуль отправляет отложенные события состояния: смены статуса, полной оплаты, отмены и изменений отгрузки.

## Антипаттерны

### ❌ Попытка отменить `Order::save()` из `OnSaleOrderSaved`
**Почему плохо:** сохранение уже завершено, результат обработчика не изменяет его итог. Отложенные события состояния тоже не подходят для отмены.
**Как надо:** запрещать сохранение в `OnSaleOrderBeforeSaved` или в подходящем событии `OnBefore...SetField`.

### ❌ Игнорирование результата `setField()` при наличии обработчиков
**Почему плохо:** событие до изменения может отклонить новое значение, и объект останется в прежнем состоянии.
**Как надо:** проверять `isSuccess()` у результата `setField()`, `setValue()` и `setQuantity()`.

## Чек-лист

- [ ] Обработчик зарегистрирован в `/local/php_interface/init.php`, а не в шаблоне компонента?
- [ ] Для отмены изменения выбран обработчик `OnBefore...SetField`?
- [ ] Объект берется из параметра `ENTITY`, а не загружается повторно?
- [ ] Результат `setField()` проверяется через `isSuccess()` при наличии обработчиков?
- [ ] `OLD_VALUE` используется только в событии без префикса `OnBefore`?

## Связанные разделы

- @docs/modules/sale/orders/events-examples.md — обработчики создания, оплаты и смены статуса.
- @docs/modules/sale/orders/status-change.md — смена статуса с учетом прав.
- @docs/modules/sale/orders/notifications.md — уведомления из обработчиков.
