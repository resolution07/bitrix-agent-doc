---
title: "Изменение данных покупателя в заказе"
description: "Изменение полей заказа, значений свойств, местоположения и адреса, ограничения на смену типа плательщика и пересчет после адреса."
ai_summary: "Поля заказа меняют через setField(), контакты и адрес — через PropertyValueCollection. CURRENCY и USER_ID через setField() не меняются, а смена типа плательщика требует отдельной миграции свойств. После адреса пересчитывают доставку."
tags: [bitrix, sale, order, update, properties, location, address]
---

# Изменение данных покупателя в заказе

## Описание

Поля заказа и свойства заказа относятся к разным наборам данных. Поля хранят состояние и служебные данные заказа. Контактные данные, адрес и местоположение обычно хранятся в `PropertyValueCollection`.

`Order::setField(string $name, mixed $value)` принимает техническое имя поля и новое значение, возвращает `Bitrix\Sale\Result`. Проверяйте результат каждого изменения до пересчета и сохранения.

`Order::getAvailableFields()` возвращает технический список полей, которые распознает объект. Этот список не означает, что любое поле можно безопасно менять: изменение `CURRENCY` и `USER_ID` через `setField()` не реализовано. Стоимость, оплаченную сумму и даты состояний изменяйте через профильные объекты и методы.

## Границы

- Покрывает: `setField()` для полей заказа, `PropertyValueCollection`, местоположение и адрес, пересчет после адреса, ограничения `CURRENCY` и `USER_ID`.
- Не покрывает: изменение состава корзины, поля и флаги свойств.
- Состав корзины — `@docs/modules/sale/orders/update/change-basket.md`; поля свойств — `@docs/modules/sale/reference/property-fields.md`.

## Как выбрать

- Меняются телефон, имя или комментарий — пересчет не нужен; местоположение или адрес — `calculateDelivery()` и `doFinalAction(true)`.
- Нужна смена типа плательщика — отдельная миграция значений и пересчет; обычный `setField()` значения не переносит.

## Параметры

- `USER_DESCRIPTION` — комментарий покупателя.
- `COMMENTS` — служебный комментарий.
- `ADDITIONAL_INFO` — дополнительная информация.
- `getItemByOrderPropertyCode($code)` — значение свойства по коду.
- `getDeliveryLocation()` — свойство местоположения с признаком `IS_LOCATION`.
- `setValue($value)` — новое значение свойства.
- `calculateDelivery()` и `doFinalAction(true)` — пересчет после изменения адреса.

## Пример

Изменение поля:

```php
$userDescription = 'Позвонить перед доставкой';

$result = $order->setField('USER_DESCRIPTION', $userDescription);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

Изменение свойства:

```php
$newPhone = '+7 900 000-00-00';

$phoneProperty = $order
    ->getPropertyCollection()
    ->getItemByOrderPropertyCode('PHONE');

if (!$phoneProperty)
{
    throw new \RuntimeException('Свойство PHONE не найдено');
}

$result = $phoneProperty->setValue($newPhone);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

Местоположение и адрес:

```php
$locationCode = '0000073738';
$address = 'ул. Примерная, д. 10';

$propertyCollection = $order->getPropertyCollection();
$locationProperty = $propertyCollection->getDeliveryLocation();
$addressProperty = $propertyCollection->getItemByOrderPropertyCode('ADDRESS');

if (!$locationProperty || !$addressProperty)
{
    throw new \RuntimeException('Свойство местоположения или адреса не найдено');
}

$locationProperty->setValue($locationCode);
$addressProperty->setValue($address);

$deliveryResult = $order->getShipmentCollection()->calculateDelivery();

if (!$deliveryResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $deliveryResult->getErrorMessages()));
}

$finalActionResult = $order->doFinalAction(true);

if (!$finalActionResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $finalActionResult->getErrorMessages()));
}
```

Изменение телефона, имени или комментария не требует `doFinalAction()`. После изменения местоположения или адреса повторно проверьте ограничения служб, рассчитайте доставку и выполните финальный пересчет. Если стоимость изменилась, обновите неоплаченные оплаты перед `save()`.

## Антипаттерны

### ❌ Смена типа плательщика как обычного поля
**Почему плохо:** `setPersonTypeId()` не заменяет значения свойств старого типа значениями нового.
**Как надо:** выполнить отдельную миграцию значений, проверить ограничения служб и пересчитать заказ.

### ❌ Изменение адреса без пересчета доставки
**Почему плохо:** стоимость и доступность службы зависят от местоположения; заказ сохранится с устаревшей ценой.
**Как надо:** вызвать `calculateDelivery()`, затем `doFinalAction(true)` и проверить ограничения.

### ❌ Прямая запись `CURRENCY` и `USER_ID` через `setField()`
**Почему плохо:** изменение этих полей не реализовано и не пройдет проверку объекта.
**Как надо:** использовать профильные сценарии и методы заказа.

## Чек-лист

- [ ] Поля меняются через `setField()` с проверкой `Result`?
- [ ] Контактные данные и адрес меняются через `PropertyValueCollection`?
- [ ] После изменения местоположения или адреса вызваны `calculateDelivery()` и `doFinalAction(true)`?
- [ ] `CURRENCY` и `USER_ID` не меняются через `setField()`?
- [ ] Смена типа плательщика выполнена отдельной миграцией значений свойств?

## Связанные разделы

- @docs/modules/sale/properties/edit.md — изменение значений свойств.
- @docs/modules/sale/orders/update/change-basket.md — изменение состава корзины.
- @docs/modules/sale/reference/property-fields.md — поля свойств.
