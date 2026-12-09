---
title: "Обработчики событий заказа: примеры"
description: "Практические обработчики OnSaleOrderSaved, OnSaleOrderPaid и OnSaleStatusShipmentChange, а также защита от рекурсии через OnSaleOrderBeforeSaved."
ai_summary: "Обработчик проверяет условие срабатывания, берет объект из ENTITY и не вызывает save() повторно. Для изменения значения в текущем сохранении используют OnSaleOrderBeforeSaved с проверкой текущего поля. Идемпотентность обеспечивают уникальным ключом операции."
tags: [bitrix, sale, events, handlers, recursion, idempotency]
---

# Обработчики событий заказа: примеры

## Описание

Обработчик не должен менять заказ во время уже идущего сохранения и не должен выполняться повторно для одного и того же состояния. Для действий после сохранения используйте `OnSaleOrderSaved`, `OnSaleOrderPaid`, `OnSaleOrderCanceled` или события смены статуса. Для правки значения в текущем цикле — `OnSaleOrderBeforeSaved`.

Результаты обработчиков `OnSaleOrderSaved` не изменяют результат завершенного сохранения. Отложенные события состояния также не подходят для отмены `Order::save()`.

## Границы

- Покрывает: обработчики `OnSaleOrderSaved`, `OnSaleOrderPaid`, `OnSaleOrderCanceled`, `OnSaleStatusOrderChange`, `OnSaleStatusShipmentChange`, `OnSaleOrderBeforeSaved`, защиту от рекурсии и дублей.
- Не покрывает: полную таблицу событий и их параметров, надежность почтовых уведомлений.
- Полная таблица событий — `@docs/modules/sale/orders/events.md`; повторные отправки — `@docs/modules/sale/orders/notifications-reliability.md`.

## Как выбрать

- Значение должно попасть в текущее сохранение — меняйте объект в `OnSaleOrderBeforeSaved`; действие после записи — `OnSaleOrderSaved`.
- Нужно действие после сохранения — `OnSaleOrderSaved`; нужно остановить сохранение — возвращайте ошибку из `OnSaleOrderBeforeSaved`.

## Параметры

- `$event->getParameter('ENTITY')` — объект `Order` или `Shipment` в состоянии, для которого вызвано событие.
- `$event->getParameter('VALUE')` и `'OLD_VALUE'` — новый и предыдущий коды статуса.
- `$event->getParameter('IS_NEW')` — признак создания нового заказа.
- `Bitrix\Main\Diag\Debug::writeToFile($data, $message, $path)` — запись диагностики в файл.

## Пример

Действие только при переходе заказа в статус `F`:

```php
\Bitrix\Main\EventManager::getInstance()->addEventHandler(
    'sale',
    'OnSaleStatusOrderChange',
    static function (\Bitrix\Main\Event $event): void
    {
        $newStatusId = (string) $event->getParameter('VALUE');
        $oldStatusId = (string) $event->getParameter('OLD_VALUE');

        if ($newStatusId !== 'F' || $oldStatusId === $newStatusId)
        {
            return;
        }

        /** @var \Bitrix\Sale\Order $order */
        $order = $event->getParameter('ENTITY');

        \Bitrix\Main\Diag\Debug::writeToFile(
            ['ORDER_ID' => $order->getId()],
            'Order status changed',
            '/local/var/log/order-status.log'
        );
    }
);
```

Событие `OnSaleOrderPaid` вызывается и при установке, и при снятии признака полной оплаты. Проверяйте текущее состояние заказа:

```php
\Bitrix\Main\EventManager::getInstance()->addEventHandler(
    'sale',
    'OnSaleOrderPaid',
    static function (\Bitrix\Main\Event $event): void
    {
        /** @var \Bitrix\Sale\Order $order */
        $order = $event->getParameter('ENTITY');

        if (!$order->isPaid())
        {
            return;
        }

        // Действие только после полной оплаты
    }
);
```

Смена статуса отгрузки:

```php
\Bitrix\Main\EventManager::getInstance()->addEventHandler(
    'sale',
    'OnSaleStatusShipmentChange',
    static function (\Bitrix\Main\Event $event): void
    {
        $newStatusId = (string) $event->getParameter('VALUE');
        $oldStatusId = (string) $event->getParameter('OLD_VALUE');

        if ($newStatusId === $oldStatusId)
        {
            return;
        }

        /** @var \Bitrix\Sale\Shipment $shipment */
        $shipment = $event->getParameter('ENTITY');
    }
);
```

Если значение должно попасть в заказ при текущем сохранении, измените объект в `OnSaleOrderBeforeSaved` и не вызывайте `save()` повторно:

```php
\Bitrix\Main\EventManager::getInstance()->addEventHandler(
    'sale',
    'OnSaleOrderBeforeSaved',
    static function (\Bitrix\Main\Event $event): \Bitrix\Main\EventResult
    {
        /** @var \Bitrix\Sale\Order $order */
        $order = $event->getParameter('ENTITY');

        if ((string) $order->getField('ADDITIONAL_INFO') === 'export_required')
        {
            return new \Bitrix\Main\EventResult(
                \Bitrix\Main\EventResult::SUCCESS
            );
        }

        $setResult = $order->setField('ADDITIONAL_INFO', 'export_required');
        if (!$setResult->isSuccess())
        {
            return new \Bitrix\Main\EventResult(
                \Bitrix\Main\EventResult::ERROR,
                new \Bitrix\Sale\ResultError(
                    implode('; ', $setResult->getErrorMessages())
                )
            );
        }

        return new \Bitrix\Main\EventResult(
            \Bitrix\Main\EventResult::SUCCESS
        );
    }
);
```

## Антипаттерны

### ❌ Вызов `$order->save()` из `OnSaleOrderSaved`
**Почему плохо:** исходный `save()` еще выполняется, повторный вызов создает рекурсивное сохранение и дубликаты уведомлений.
**Как надо:** менять объект в `OnSaleOrderBeforeSaved`, а отложенные действия ставить в очередь отдельной задачей.

### ❌ Обработчик без указания уникального ключа операции
**Почему плохо:** повторный запрос, фоновая задача или интеграция запускают обработку того же состояния, и действие выполняется дважды.
**Как надо:** хранить уникальный ключ (заказ, тип сообщения, целевое состояние) с уникальным индексом до постановки в очередь.

### ❌ Обход прав на смену статуса в обработчике
**Почему плохо:** обработчик может перевести заказ в статус, недоступный пользователю операции.
**Как надо:** перед изменением `STATUS_ID` вызывать `getAllowedUserStatuses()` для пользователя, от имени которого выполняется операция.

## Чек-лист

- [ ] Обработчик не вызывает `$order->save()` из `OnSaleOrderSaved`?
- [ ] Для `OnSaleOrderPaid` проверяется `isPaid()`, чтобы не сработать при снятии признака?
- [ ] Для смены статуса сравниваются `VALUE` и `OLD_VALUE`?
- [ ] Действие защищено уникальным ключом операции с уникальным индексом?
- [ ] Изменение поля выполняется в `OnSaleOrderBeforeSaved` без повторного `save()`?

## Связанные разделы

- @docs/modules/sale/orders/events.md — полная таблица событий.
- @docs/modules/sale/orders/notifications-reliability.md — идемпотентность и повторные отправки.
- @docs/modules/sale/orders/status-change.md — проверка переходов статуса.
