---
title: "Матрица прав статусов заказа и отгрузки"
description: "Методы OrderStatus и DeliveryStatus: доступные переходы, операции в статусах, проверка групп и имена операций."
ai_summary: "OrderStatus и DeliveryStatus работают с матрицей прав: getAllowedUserStatuses() проверяет переход, getStatusesUserCanDoOperations() возвращает статусы с операцией, canGroupDoOperations() требует все операции сразу."
tags: [bitrix, sale, permissions, orderstatus, deliverystatus, statuses]
---

# Матрица прав статусов заказа и отгрузки

## Описание

Для работы только с матрицей прав статусов используйте методы классов `OrderStatus` или `DeliveryStatus`. Методы совпадают, но `DeliveryStatus` работает только со статусами типа `D`.

Матрица статусов не заменяет проверку доступа к конкретному заказу и его сайту. Ее результат используют для фильтрации списков и для вариантов формы.

## Границы

- Покрывает: `OrderStatus` и `DeliveryStatus`, `getAllowedUserStatuses()`, `getStatusesUserCanDoOperations()`, `canGroupDoOperations()` и имена операций.
- Не покрывает: проверку доступа к конкретному заказу и уровни модуля.
- Смежное — `@docs/modules/sale/permissions/overview.md` и `@docs/modules/sale/permissions/order-checks.md`.

## Как выбрать

- Нужны доступные целевые статусы — `getAllowedUserStatuses()`.
- Нужны статусы с одной операцией — `getStatusesUserCanDoOperations()`.
- Нужно проверить набор операций сразу — `canGroupDoOperations()`.

## Параметры

| Задача | Метод | Особенность |
|---|---|---|
| Получить доступные целевые статусы | `getAllowedUserStatuses()` | Проверяет право выхода из текущего статуса и право входа в целевой |
| Получить статусы с разрешенной операцией | `getStatusesUserCanDoOperations()` | Возвращает коды статусов, где доступна указанная операция |
| Проверить операции для групп | `canGroupDoOperations()` | Возвращает `true`, только если группе доступны все переданные операции |
| Получить статусы для групп | `getStatusesGroupCanDoOperations()` | Работает с идентификаторами групп без поиска пользователя |

Имена операций:

| Имя | Что разрешает |
|---|---|
| `view` | Просматривать заказ или отгрузку в статусе |
| `update` | Изменять данные |
| `delete` | Удалять |
| `cancel` | Менять признак отмены заказа |
| `mark` | Менять отметку о проблеме |
| `payment` | Менять состояние оплаты |
| `delivery` | Менять разрешение доставки |
| `deduction` | Менять состояние отгрузки |
| `from` | Выходить из статуса |
| `to` | Переходить в статус |

Методы преобразуют эти имена во внутренние операции `sale_status_*`. Не передавайте внутренний префикс самостоятельно.

## Пример

Варианты для формы:

```php
$currentStatusId = (string) $order->getField('STATUS_ID');

$allowedStatuses = \Bitrix\Sale\OrderStatus::getAllowedUserStatuses(
    $userId,
    $currentStatusId
);

if (!array_key_exists($targetStatusId, $allowedStatuses))
{
    throw new \RuntimeException('Целевой статус недоступен пользователю');
}
```

Проверка операций по группам:

```php
$canViewAndUpdate = \Bitrix\Sale\OrderStatus::canGroupDoOperations(
    $userGroups,
    $currentStatusId,
    ['view', 'update']
);

$groupViewStatusIds =
    \Bitrix\Sale\OrderStatus::getStatusesGroupCanDoOperations(
        $userGroups,
        ['view']
    );
```

Для отгрузки используйте `DeliveryStatus`. Метод `CanUserUpdateOrder()` проверяет доступ к заказу, которому принадлежит отгрузка, а `DeliveryStatus::getAllowedUserStatuses()` — только переход между статусами отгрузки.

```php
$allowedStatuses = \Bitrix\Sale\DeliveryStatus::getAllowedUserStatuses(
    $userId,
    $currentStatusId
);
```

## Антипаттерны

### ❌ Передавать несколько операций в `getStatusesUserCanDoOperations()`
**Почему плохо:** при нескольких операциях метод возвращает статусы, где найдена хотя бы одна из них.
**Как надо:** передавать одну операцию за вызов или использовать `canGroupDoOperations()`.

### ❌ Использовать `getAllowedUserStatuses()` как единственную проверку
**Почему плохо:** метод не проверяет доступ к конкретному заказу и его сайту.
**Как надо:** дополнительно вызывать `CanUserChangeOrderStatus()` для заказа.

## Чек-лист

- [ ] В `getStatusesUserCanDoOperations()` передается одна операция?
- [ ] `getAllowedUserStatuses()` дополнен проверкой доступа к заказу?
- [ ] Используются имена операций, а не префикс `sale_status_*`?
- [ ] Для отгрузки используется `DeliveryStatus`?
- [ ] Для набора операций выбран `canGroupDoOperations()`?

## Связанные разделы

- @docs/modules/sale/permissions/overview.md — уровни доступа.
- @docs/modules/sale/permissions/order-checks.md — проверки конкретного заказа.
- @docs/modules/sale/orders/statuses.md — статусы заказа и отгрузки.
