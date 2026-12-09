---
title: "Проверка прав на конкретный заказ"
description: "Методы CSaleOrder::CanUser*: просмотр, изменение, отмена, отметка, удаление, оплата и отгрузка, а также предварительная проверка владельца."
ai_summary: "Методы CSaleOrder проверяют права на конкретный заказ с учетом уровня модуля, сайта, статуса и владельца. Сначала запрашивают только ID и USER_ID, затем проверяют роль и вызывают профильный CanUser-метод."
tags: [bitrix, sale, permissions, csaleorder, order, access]
---

# Проверка прав на конкретный заказ

## Описание

Методы классического API `CSaleOrder` проверяют права на конкретный заказ. Порядок проверки зависит от роли пользователя.

- **Сотрудник магазина.** Учитываются уровень доступа к модулю `sale`, доступ к сайту заказа и разрешение операции в текущем статусе.
- **Владелец.** Методы просмотра, отмены, отметки и удаления дополнительно сравнивают переданный `$userId` с полем `USER_ID` заказа.

Перед вызовом метода, который учитывает владельца, явно определите роль пользователя. Сотрудник магазина должен иметь доступ для обработки заказов или полный доступ к модулю `sale`.

## Границы

- Покрывает: методы `CSaleOrder::CanUser*`, предварительную проверку владельца и уровня модуля, значения `PERM_PAYMENT`, `PERM_DELIVERY`, `PERM_DEDUCTION`.
- Не покрывает: матрицу прав статусов и бизнес-правила проекта.
- Смежное — `@docs/modules/sale/permissions/overview.md` и `@docs/modules/sale/permissions/status-matrix.md`.

## Как выбрать

- Проверка для сотрудника магазина — уровень `U` или `W` и доступ к сайту заказа.
- Проверка для владельца — сравнение `USER_ID` заказа с текущим пользователем.

## Параметры

| Задача | Метод `CSaleOrder` | Результат |
|---|---|---|
| Просмотреть заказ | `CanUserViewOrder()` | `true`, если просмотр разрешен |
| Изменить заказ | `CanUserUpdateOrder()` | `true`, если изменение разрешено |
| Отменить заказ | `CanUserCancelOrder()` | `true`, если отмена разрешена |
| Отметить проблему | `CanUserMarkOrder()` | `true`, если изменение отметки разрешено |
| Изменить оплату, разрешение доставки или отгрузку | `CanUserChangeOrderFlag()` | `true`, если выбранная операция разрешена |
| Изменить статус заказа | `CanUserChangeOrderStatus()` | `true`, если разрешены заказ и переход |
| Удалить заказ | `CanUserDeleteOrder()` | `true`, если удаление разрешено |

Значения второго аргумента `CanUserChangeOrderFlag()`: `PERM_PAYMENT` — изменение состояния оплаты, `PERM_DELIVERY` — разрешение доставки, `PERM_DEDUCTION` — состояние отгрузки.

## Пример

Проверка просмотра до загрузки заказа:

```php
$orderAccess = \Bitrix\Sale\Order::getList([
    'select' => ['ID', 'USER_ID'],
    'filter' => ['=ID' => $orderId],
    'limit' => 1,
])->fetch();

if (!$orderAccess)
{
    throw new \RuntimeException('Недостаточно прав для просмотра заказа');
}

$isOwner = (
    $userId > 0
    && (int) $orderAccess['USER_ID'] === $userId
);
$moduleRight = \CMain::GetUserRight('sale', $userGroups, 'Y', 'Y');
$isEmployee = ($moduleRight >= 'U');

if (!$isOwner && !$isEmployee)
{
    throw new \RuntimeException('Недостаточно прав для просмотра заказа');
}

$canView = \CSaleOrder::CanUserViewOrder(
    $orderId,
    $userGroups,
    $userId
);

if (!$canView)
{
    throw new \RuntimeException('Недостаточно прав для просмотра заказа');
}

$order = \Bitrix\Sale\Order::load($orderId);
```

Сравнение `$moduleRight >= 'U'` разрешает уровни `U` и `W` и отклоняет `D` и `P`. На публичной точке входа сохраняйте порядок проверок: одинаковая ошибка для отсутствующего и недоступного заказа не раскрывает факт его существования.

Для еще не созданного заказа передайте `0` вместо идентификатора и укажите сайт третьим аргументом: `CanUserUpdateOrder(0, $userGroups, $siteId)`.

Проверка изменения и отдельной операции:

```php
if (!\CSaleOrder::CanUserUpdateOrder($orderId, $userGroups))
{
    throw new \RuntimeException('Недостаточно прав для изменения заказа');
}

$operations = [
    'payment' => 'PERM_PAYMENT',
    'delivery' => 'PERM_DELIVERY',
    'deduction' => 'PERM_DEDUCTION',
];

$permission = $operations[$requestedOperation] ?? null;
if ($permission === null)
{
    throw new \InvalidArgumentException('Неизвестная операция с заказом');
}

if (!\CSaleOrder::CanUserChangeOrderFlag($orderId, $permission, $userGroups))
{
    throw new \RuntimeException('Операция с заказом недоступна');
}
```

Проверка отмены, отметки и удаления выполняется отдельными методами с передачей `$userId`:

```php
if (!\CSaleOrder::CanUserCancelOrder($orderId, $userGroups, $userId))
{
    throw new \RuntimeException('Недостаточно прав для отмены заказа');
}

if (!\CSaleOrder::CanUserDeleteOrder($orderId, $userGroups, $userId))
{
    throw new \RuntimeException('Недостаточно прав для удаления заказа');
}

$canMark = \CSaleOrder::CanUserMarkOrder($orderId, $userGroups, $userId);
```

## Антипаттерны

### ❌ Проверка только уровня доступа к модулю
**Почему плохо:** уровень `U` не подтверждает доступ к сайту и операцию статуса.
**Как надо:** дополнительно проверять сайт заказа и нужную операцию.

### ❌ Полагаться только на метод, который учитывает владельца
**Почему плохо:** для чужого заказа нужно отдельно подтвердить роль сотрудника.
**Как надо:** сначала проверить владельца или уровень `U` либо `W`.

### ❌ Смешивать пользователя и его группы
**Почему плохо:** методы принимают разные типы аргументов, проверка всегда будет ложной.
**Как надо:** передавать идентификатор пользователя классам статусов, а массив групп — методам `CSaleOrder`.

## Чек-лист

- [ ] Право проверено до `Order::load()`?
- [ ] Проверен доступ к сайту заказа, а не только уровень модуля?
- [ ] Для операции используется профильный `CanUser*`-метод?
- [ ] Массив групп и идентификатор пользователя переданы в правильные аргументы?
- [ ] Одинаковая ошибка отдается для отсутствующего и недоступного заказа?

## Связанные разделы

- @docs/modules/sale/permissions/overview.md — уровни доступа.
- @docs/modules/sale/permissions/status-matrix.md — переходы и операции статуса.
- @docs/modules/sale/orders/update/change-state.md — смена статуса и отмена.
