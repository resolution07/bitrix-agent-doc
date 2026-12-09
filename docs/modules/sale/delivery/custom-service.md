---
title: "Собственная служба доставки"
description: "Класс службы на базе Services\\Base, методы расчета и настроек, регистрация через событие и сохранение через Manager::add."
ai_summary: "Служба доставки наследуется от Delivery\\Services\\Base и реализует calculateConcrete() и getConfigStructure(). Класс регистрируют событием onSaleDeliveryHandlersClassNamesBuildList, затем создают запись через Manager::add()."
tags: [bitrix, sale, delivery, service, handler, custom]
---

# Собственная служба доставки

## Описание

Собственная служба доставки нужна, когда проект рассчитывает доставку по своим правилам или обращается к внешнему сервису.

Унаследуйте класс службы от `Bitrix\Sale\Delivery\Services\Base`. В обработчике важны четыре части:

- `$handlerCode` задает код обработчика;
- `getClassTitle()` и `getClassDescription()` возвращают название и описание для списка обработчиков;
- `getConfigStructure()` описывает настройки службы;
- `calculateConcrete()` рассчитывает стоимость и возвращает `CalculationResult`.

## Границы

- Покрывает: наследование `Services\Base`, `$handlerCode`, `getConfigStructure()`, `calculateConcrete()`, регистрацию класса и `Manager::add()`.
- Не покрывает: профили службы и расчет стоимости отгрузки.
- Смежное — `@docs/modules/sale/delivery/service-config.md`: структура настроек службы; `@docs/modules/sale/delivery/profiles.md`: профили службы доставки.

## Параметры

- `$this->config` — сохраненная конфигурация службы по группам и кодам.
- `$shipment->getWeight()` — вес отгрузки.
- `CalculationResult::setDeliveryPrice()`, `setPeriodFrom()`, `setPeriodTo()`, `setPeriodType()`, `setPeriodDescription()` — результат расчета.
- `Manager::add([...])` — сохранение службы с `NAME`, `ACTIVE`, `CLASS_NAME`, `CURRENCY`, `SORT`, `CONFIG`.

## Пример

```php
namespace Local\Sale\Delivery\Services;

class CityCourier extends \Bitrix\Sale\Delivery\Services\Base
{
    protected $handlerCode = 'LOCAL_CITY_COURIER';

    public static function getClassTitle()
    {
        return 'Городской курьер';
    }

    public static function getClassDescription()
    {
        return 'Рассчитывает доставку городским курьером.';
    }

    protected function calculateConcrete(\Bitrix\Sale\Shipment $shipment)
    {
        $result = new \Bitrix\Sale\Delivery\CalculationResult();

        $basePrice = isset($this->config['MAIN']['BASE_PRICE'])
            ? (float)$this->config['MAIN']['BASE_PRICE']
            : 0
        ;

        $weightPrice = $shipment->getWeight() > 5000 ? 200 : 0;

        $result->setDeliveryPrice($basePrice + $weightPrice);
        $result->setPeriodFrom(1);
        $result->setPeriodTo(2);
        $result->setPeriodType(\Bitrix\Sale\Delivery\CalculationResult::PERIOD_TYPE_DAY);
        $result->setPeriodDescription('1-2 дня');

        return $result;
    }

    protected function getConfigStructure()
    {
        return [
            'MAIN' => [
                'TITLE' => 'Настройки расчета',
                'DESCRIPTION' => 'Базовые параметры курьерской доставки',
                'ITEMS' => [
                    'BASE_PRICE' => [
                        'TYPE' => 'NUMBER',
                        'MIN' => 0,
                        'DEFAULT' => 500,
                        'NAME' => 'Базовая стоимость',
                    ],
                ],
            ],
        ];
    }
}
```

Регистрация класса:

```php
$eventManager = \Bitrix\Main\EventManager::getInstance();

$eventManager->addEventHandler(
    'sale',
    'onSaleDeliveryHandlersClassNamesBuildList',
    static function ()
    {
        return new \Bitrix\Main\EventResult(
            \Bitrix\Main\EventResult::SUCCESS,
            [
                '\Local\Sale\Delivery\Services\CityCourier' =>
                    '/local/php_interface/lib/sale/delivery/services/citycourier.php',
            ],
            'sale'
        );
    }
);
```

Сохранение службы:

```php
$result = \Bitrix\Sale\Delivery\Services\Manager::add([
    'NAME' => 'Городской курьер',
    'ACTIVE' => 'Y',
    'CLASS_NAME' => '\Local\Sale\Delivery\Services\CityCourier',
    'CURRENCY' => 'RUB',
    'SORT' => 100,
    'CONFIG' => [
        'MAIN' => [
            'BASE_PRICE' => 500,
        ],
    ],
]);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$deliveryId = $result->getId();
```

После сохранения службу можно получить через `getObjectById($deliveryId)`, привязать к отгрузке и рассчитать стоимость через API доставки.

## Антипаттерны

### ❌ Обращение к внешнему сервису без таймаута и обработки ошибок
**Почему плохо:** расчет доставки блокирует оформление заказа и падает без понятной ошибки.
**Как надо:** задавать таймаут и возвращать `CalculationResult` с ошибкой.

### ❌ Хранение настроек службы в константах класса
**Почему плохо:** настройки нельзя изменить в интерфейсе, а несколько служб одного класса получат одинаковые параметры.
**Как надо:** описывать поля в `getConfigStructure()` и читать значения из `$this->config`.

## Чек-лист

- [ ] Класс наследует `Bitrix\Sale\Delivery\Services\Base` и задает `$handlerCode`?
- [ ] `calculateConcrete()` возвращает `CalculationResult` и не обращается к внешнему сервису без таймаута?
- [ ] Настройки описаны в `getConfigStructure()`, а не в константах класса?
- [ ] Класс зарегистрирован событием `onSaleDeliveryHandlersClassNamesBuildList`?
- [ ] Служба сохранена через `Manager::add()` с `CLASS_NAME` и `CONFIG`?

## Связанные разделы

- @docs/modules/sale/delivery/service-config.md — структура настроек службы.
- @docs/modules/sale/delivery/profiles.md — профили службы доставки.
- @docs/modules/sale/delivery/calculate-price.md — расчет стоимости.
