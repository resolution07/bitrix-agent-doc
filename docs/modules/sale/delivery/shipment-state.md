---
title: "Разрешение доставки, списание и трекинг"
description: "allowDelivery и disallowDelivery, флаг DEDUCTED, трек-номер и документы доставки, регистрация класса трекинга."
ai_summary: "Состояние отгрузки задают STATUS_ID, allowDelivery(), DEDUCTED, TRACKING_NUMBER и документы доставки. Перед списанием проверяют состав, количество и склад. Класс трекинга регистрируют событием и назначают через setTrackingClass()."
tags: [bitrix, sale, delivery, shipment, deduct, tracking]
---

# Разрешение доставки, списание и трекинг

## Описание

Состояние отгрузки задают поля и методы объекта `Shipment`. Изменения сохраняются вместе с заказом через `Order::save()`.

Поле `DEDUCTED = 'Y'` переводит отгрузку в состояние списания. При изменении поля система обновляет служебные поля, события и связанные документы.

Перед списанием учитывайте состав отгрузки, складской учет, провайдеров товаров и настройки проекта. Резерв — количество товара, которое система закрепляет за заказом или отгрузкой до списания. Перед изменением поля проверьте условия: состав отгрузки заполнен, количество корректно распределено, склад выбран, проектная логика разрешает списание.

## Параметры

| Поле или метод | Что делает |
|---|---|
| `STATUS_ID` | Статус отгрузки, настраивается в модуле |
| `allowDelivery()` | Устанавливает разрешение доставки и связанные служебные поля |
| `disallowDelivery()` | Снимает разрешение доставки |
| `DEDUCTED` | Показывает, списаны ли товары: `Y` или `N` |
| `TRACKING_NUMBER` | Трек-номер отправления |
| `DELIVERY_DOC_NUM` | Номер документа доставки |
| `DELIVERY_DOC_DATE` | Дата документа доставки |
| `setStoreId($storeId)` | Устанавливает склад самовывоза |

## Пример

```php
$result = $shipment->allowDelivery();
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$result = $shipment->setFields([
    'TRACKING_NUMBER' => 'RA123456789RU',
    'DELIVERY_DOC_NUM' => 'D-1024',
    'DELIVERY_DOC_DATE' => new \Bitrix\Main\Type\Date(),
]);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$result = $shipment->setField('DEDUCTED', 'Y');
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

## Трекинг

Трек-номер хранится в поле `TRACKING_NUMBER`. Проверка статуса отправления зависит от обработчика трекинга службы доставки.

Зарегистрируйте класс трекинга через событие `onSaleDeliveryTrackingClassNamesBuildList` и укажите его в службе доставки через `Delivery\Services\Base::setTrackingClass()`.

```php
$eventManager = \Bitrix\Main\EventManager::getInstance();

$eventManager->addEventHandler(
    'sale',
    'onSaleDeliveryTrackingClassNamesBuildList',
    static function ()
    {
        return new \Bitrix\Main\EventResult(
            \Bitrix\Main\EventResult::SUCCESS,
            [
                '\Local\Sale\Delivery\Tracking\CityCourierTracking' =>
                    '/local/php_interface/lib/sale/delivery/tracking/citycouriertracking.php',
            ],
            'sale'
        );
    }
);
```

```php
class CityCourier extends \Bitrix\Sale\Delivery\Services\Base
{
    public function __construct(array $initParams)
    {
        parent::__construct($initParams);

        $this->setTrackingClass(\Local\Sale\Delivery\Tracking\CityCourierTracking::class);
    }
}
```

После изменения статусов отправлений модуль вызывает `onSaleShipmentsTrackingStatusesChanged`. Используйте его, чтобы записать историю статусов или передать изменение во внешнюю систему.

## Антипаттерны

### ❌ Списание без проверки состава и склада
**Почему плохо:** остатки и резервы расходятся, а документы содержат неверные данные.
**Как надо:** проверить состав, количество, склад и правила проекта перед `DEDUCTED = 'Y'`.

### ❌ Разрешение доставки только у одной отгрузки составного заказа
**Почему плохо:** общий признак разрешенной доставки заказа не станет `Y`.
**Как надо:** изменять разрешение у каждой нужной пользовательской отгрузки.

### ❌ Запись трек-номера без проверки формата службы
**Почему плохо:** трекинг не сможет найти отправление, а покупатель получит неверную ссылку.
**Как надо:** проверять значение по правилам интеграции.

## Связанные разделы

- @docs/modules/sale/orders/update/change-shipments.md — изменение отгрузок заказа.
- @docs/modules/sale/reservation/deduct.md — списание товаров.
- @docs/modules/sale/delivery/requests/overview.md — транспортные заявки.
