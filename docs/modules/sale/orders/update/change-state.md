---
title: "Смена статуса, отмена и отметка заказа"
description: "Изменение STATUS_ID, отмена и восстановление заказа, установка отметки о проблеме и комментариев через setField."
ai_summary: "Статус, отмена и отметка хранятся в полях заказа и меняются через setField(), чтобы вызвать проверки и события. Отмена невозможна при оплаченной оплате или отгруженной отгрузке. Восстановление не возвращает операции во внешних системах."
tags: [bitrix, sale, order, status, cancel, marked, update]
---

# Смена статуса, отмена и отметка заказа

## Описание

Статус, отмена и отметка о проблеме хранятся в полях заказа. Изменяйте их через `setField()`, чтобы объект вызвал проверки и события жизненного цикла.

Перед сменой статуса по пользовательскому запросу проверьте право через `CSaleOrder::CanUserChangeOrderStatus()`: передайте идентификатор заказа, код нового статуса и массив групп текущего пользователя.

Заказ нельзя отменить, пока в нем есть оплаченная оплата или отгруженная отгрузка: `setField('CANCELED', 'Y')` вернет ошибку. Сначала отмените подтверждение оплаты и отгрузки по правилам проекта.

Физическое удаление заказа не подходит для обычного отказа покупателя: данные должны остаться доступны для истории, отчетов и интеграций.

## Границы

- Покрывает: `setField('STATUS_ID')`, `CANCELED`, `REASON_CANCELED`, `MARKED`, `REASON_MARKED`, проверки `CSaleOrder::CanUserChangeOrderStatus()` и `CanUserCancelOrder()`.
- Не покрывает: смену статуса с матрицей переходов, изменение отгрузок.
- Смена статуса с правами — `@docs/modules/sale/orders/status-change.md`; матрица — `@docs/modules/sale/permissions/status-matrix.md`.

## Как выбрать

- Отказ покупателя — отмена через `CANCELED = 'Y'`; физическое удаление — только по регламенту хранения.
- Есть оплаченная оплата или отгруженная отгрузка — сначала снимите подтверждение и отгрузку; иначе `setField()` вернет ошибку.

## Параметры

- `STATUS_ID` — код статуса заказа.
- `CANCELED` — признак отмены, `Y` или `N`.
- `REASON_CANCELED` — причина отмены для истории.
- `MARKED` — отметка о проблеме, `Y` или `N`.
- `REASON_MARKED` — причина, по которой заказ требует внимания.
- `USER_DESCRIPTION`, `COMMENTS`, `ADDITIONAL_INFO` — текстовые данные заказа.

При изменении `STATUS_ID` модуль вызывает событие перед сменой статуса. Обработчик может запретить операцию, и ошибка попадет в результат `setField()`. Событие об измененном статусе модуль ставит в очередь и отправляет при сохранении заказа. Смена статуса не требует пересчета стоимости.

## Пример

Смена статуса:

```php
global $USER;

$statusId = 'P';

if (!\CSaleOrder::CanUserChangeOrderStatus(
    $order->getId(),
    $statusId,
    $USER->GetUserGroupArray()
))
{
    throw new \RuntimeException('Нет права изменить статус заказа');
}

$result = $order->setField('STATUS_ID', $statusId);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

Отмена:

```php
$cancelReason = 'Покупатель отказался от заказа';

if (!\CSaleOrder::CanUserCancelOrder(
    $order->getId(),
    $USER->GetUserGroupArray(),
    (int)$USER->GetID()
))
{
    throw new \RuntimeException('Нет права отменить заказ');
}

$order->setField('REASON_CANCELED', $cancelReason);
$order->setField('CANCELED', 'Y');
```

Восстановление:

```php
if (!$order->isCanceled())
{
    throw new \RuntimeException('Заказ не отменен');
}

$restoreResult = $order->setField('CANCELED', 'N');

if (!$restoreResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $restoreResult->getErrorMessages()));
}

$order->save();
```

Отметка о проблеме:

```php
$order->setField('REASON_MARKED', 'Не удалось подтвердить адрес доставки');
$order->setField('MARKED', 'Y');
```

## Антипаттерны

### ❌ Физическое удаление заказа вместо отмены
**Почему плохо:** удаленный заказ и связанные строки нельзя восстановить установкой `CANCELED = 'N'`, история теряется.
**Как надо:** отменить заказ через `CANCELED = 'Y'` и сохранить причину.

### ❌ Отмена заказа с оплаченной оплатой
**Почему плохо:** `setField()` вернет ошибку, а при обходе проверки состояние оплаты и заказа разойдется.
**Как надо:** сначала отменить подтверждение оплаты и отгрузки.

### ❌ Возврат `CANCELED = 'N'` как полное восстановление
**Почему плохо:** отмена могла повлиять на оплаты, резервы и внешние системы; возврат флага их не восстанавливает.
**Как надо:** проверить связанные операции и повторить их по правилам проекта.

## Исключения и legacy

- Права проверяют `CSaleOrder::CanUserChangeOrderStatus()` и `CSaleOrder::CanUserCancelOrder()` — это классический API, но он остается штатной проверкой.

## Чек-лист

- [ ] Право на смену статуса проверено через `CSaleOrder::CanUserChangeOrderStatus()`?
- [ ] Отмена выполняется через `CANCELED = 'Y'`, а не удалением заказа?
- [ ] Причина отмены записана в `REASON_CANCELED`?
- [ ] Перед отменой нет оплаченных оплат и отгруженных отгрузок?
- [ ] После `CANCELED = 'N'` проверены связанные операции и резервы?

## Связанные разделы

- @docs/modules/sale/orders/status-change.md — смена статуса с учетом прав.
- @docs/modules/sale/permissions/status-matrix.md — матрица переходов.
- @docs/modules/sale/orders/update/recalc-save.md — сохранение и проверка состояния.
