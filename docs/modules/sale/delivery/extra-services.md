---
title: "Дополнительные услуги доставки"
description: "Встроенные типы услуг, создание записи через ExtraServices\\Table, права RIGHTS и выбор услуги в отгрузке."
ai_summary: "Дополнительная услуга уточняет доставку и может изменить стоимость. Встроенные типы: Checkbox, Enum, Quantity, Store. Запись создают в ExtraServices\\Table с RIGHTS из трех символов Y/N, значение выбирают через setExtraServices()."
tags: [bitrix, sale, delivery, extraservices, rights, shipment]
---

# Дополнительные услуги доставки

## Описание

Дополнительная услуга уточняет доставку и может изменить ее стоимость. Например, это подъем на этаж, страховка, выбор пункта самовывоза или упаковка.

Встроенные типы услуг: `Bitrix\Sale\Delivery\ExtraServices\Checkbox` — флаг `Y` или `N`, `Enum` — выбор одного значения из списка, `Quantity` — количество, умноженное на цену, `Store` — выбор склада самовывоза.

## Границы

- Покрывает: встроенные типы `Checkbox`, `Enum`, `Quantity`, `Store`, запись в `ExtraServices\Table`, `RIGHTS`, `setExtraServices()`.
- Не покрывает: собственный тип услуги и расчет стоимости доставки.
- Смежное — `@docs/modules/sale/delivery/custom-extra-service.md`: собственный тип услуги; `@docs/modules/sale/delivery/calculate-price.md`: расчет стоимости.

## Как выбрать

- Если нужен флаг — `Checkbox`; если выбор из списка — `Enum`.
- Если услуга считается по количеству — `Quantity`; если выбор склада самовывоза — `Store`.

## Параметры

- `CODE` — символьный код услуги.
- `NAME` — название услуги.
- `CLASS_NAME` — класс типа услуги.
- `PARAMS` — параметры типа, например `PRICE`.
- `RIGHTS` — права на изменение значения: три символа `Y`/`N` для администратора, менеджера и клиента; `YYY` разрешает всем.
- `DELIVERY_ID` — служба доставки.
- `INIT_VALUE` — значение по умолчанию.
- `ACTIVE`, `SORT` — активность и сортировка.

## Пример

Создание записи:

```php
$result = \Bitrix\Sale\Delivery\ExtraServices\Table::add([
    'CODE' => 'LIFT',
    'NAME' => 'Подъем на этаж',
    'CLASS_NAME' => '\Bitrix\Sale\Delivery\ExtraServices\Checkbox',
    'PARAMS' => [
        'PRICE' => 300,
    ],
    'RIGHTS' => 'YYY',
    'DELIVERY_ID' => $deliveryId,
    'INIT_VALUE' => 'N',
    'ACTIVE' => 'Y',
    'SORT' => 100,
]);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$extraServiceId = $result->getId();
```

Выбор услуги в отгрузке:

```php
$shipment->setExtraServices([
    $extraServiceId => 'Y',
]);

$calculationResult = \Bitrix\Sale\Delivery\Services\Manager::calculateDeliveryPrice(
    $shipment,
    $deliveryId,
    $shipment->getExtraServices()
);

if (!$calculationResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $calculationResult->getErrorMessages()));
}

$shipment->setField('BASE_PRICE_DELIVERY', $calculationResult->getPrice());
```

Ключ массива — идентификатор услуги, значение зависит от типа услуги. Выбранные услуги сохранятся вместе с заказом.

## Антипаттерны

### ❌ Значение `RIGHTS = 'YYY'` по умолчанию для всех услуг
**Почему плохо:** клиент сможет менять служебные услуги, которые должны быть доступны только магазину.
**Как надо:** задавать права по ролям, например `YNN` для административных услуг.

### ❌ Расчет стоимости без передачи выбранных услуг
**Почему плохо:** стоимость услуг не попадет в расчет, и итог разойдется с составом отгрузки.
**Как надо:** передавать `$shipment->getExtraServices()` в расчет.

## Чек-лист

- [ ] Тип услуги выбран из встроенных: `Checkbox`, `Enum`, `Quantity` или `Store`?
- [ ] `RIGHTS` заданы по ролям, а не `YYY` для служебных услуг?
- [ ] Выбранные услуги передаются в расчет через `$shipment->getExtraServices()`?
- [ ] Запись создается в `Delivery\ExtraServices\Table` с проверкой `isSuccess()`?

## Связанные разделы

- @docs/modules/sale/delivery/custom-extra-service.md — собственный тип услуги.
- @docs/modules/sale/delivery/calculate-price.md — расчет стоимости.
- @docs/modules/sale/delivery/shipment-state.md — состояние отгрузки.
