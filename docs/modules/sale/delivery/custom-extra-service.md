---
title: "Свой тип дополнительной услуги"
description: "Класс дополнительной услуги на базе ExtraServices\\Base, его методы, расчет стоимости и регистрация через событие."
ai_summary: "Пользовательский тип услуги наследуют от Delivery\\ExtraServices\\Base и переопределяют getClassTitle(), getCostShipment(), getAdminParamsName(), prepareParamsToSave() и getAdminParamsControl(). Класс регистрируют событием."
tags: [bitrix, sale, delivery, extraservices, custom, events]
---

# Свой тип дополнительной услуги

## Описание

Пользовательский тип дополнительной услуги нужен, когда встроенных типов недостаточно. Унаследуйте класс от `Bitrix\Sale\Delivery\ExtraServices\Base`.

В классе-наследнике переопределите методы:

- `getClassTitle()` — название типа;
- `getCostShipment()` — стоимость услуги для отгрузки;
- `getAdminParamsName()` — название блока с настройками услуги;
- `prepareParamsToSave()` — подготовка параметров перед сохранением, например приведение стоимости к числу;
- `getAdminParamsControl()` — поле настройки в административной форме службы доставки.

## Границы

- Покрывает: наследование `ExtraServices\Base`, `getClassTitle()`, `getCostShipment()`, `prepareParamsToSave()`, `getAdminParamsControl()`, регистрацию события.
- Не покрывает: встроенные типы услуг и расчет стоимости доставки.
- Смежное — `@docs/modules/sale/delivery/extra-services.md`: встроенные услуги; `@docs/modules/sale/delivery/custom-service.md`: собственная служба доставки.

## Параметры

- `$this->params` — параметры услуги, включая `PRICE`.
- `$this->value` — выбранное значение услуги.
- Тип `Y/N` в конструкторе задает элемент управления для значения по умолчанию.

## Пример

```php
namespace Local\Sale\Delivery\ExtraServices;

class FragilePackaging extends \Bitrix\Sale\Delivery\ExtraServices\Base
{
    public function __construct($id, array $structure, $currency, $value = null, array $additionalParams = [])
    {
        parent::__construct($id, $structure, $currency, $value, $additionalParams);

        $this->params['TYPE'] = 'Y/N';
    }

    public static function getClassTitle()
    {
        return 'Хрупкая упаковка';
    }

    public static function getAdminParamsName()
    {
        return 'Стоимость упаковки';
    }

    public static function prepareParamsToSave(array $params)
    {
        $params['PARAMS']['PRICE'] ??= 0;
        $params['PARAMS']['PRICE'] = (float)$params['PARAMS']['PRICE'];

        return $params;
    }

    public static function getAdminParamsControl($name, array $params, $currency = '')
    {
        return \Bitrix\Sale\Internals\Input\Manager::getEditHtml(
            $name . '[PARAMS][PRICE]',
            [
                'TYPE' => 'NUMBER',
            ],
            $params['PARAMS']['PRICE'] ?? 0
        ) . ($currency !== '' ? ' (' . $currency . ')' : '');
    }

    public function getCostShipment(?\Bitrix\Sale\Shipment $shipment = null)
    {
        if ($this->value !== 'Y')
        {
            return 0;
        }

        $basePrice = isset($this->params['PRICE'])
            ? (float)$this->params['PRICE']
            : 0
        ;

        return $basePrice;
    }
}
```

В конструкторе тип `Y/N` задает элемент управления для значения услуги по умолчанию. Без этого административная форма попытается вывести массив `PARAMS` как описание поля и покажет ошибку.

Регистрация:

```php
$eventManager = \Bitrix\Main\EventManager::getInstance();

$eventManager->addEventHandler(
    'sale',
    'onSaleDeliveryExtraServicesClassNamesBuildList',
    static function ()
    {
        return new \Bitrix\Main\EventResult(
            \Bitrix\Main\EventResult::SUCCESS,
            [
                '\Local\Sale\Delivery\ExtraServices\FragilePackaging' =>
                    '/local/php_interface/lib/sale/delivery/extra_services/fragilepackaging.php',
            ],
            'sale'
        );
    }
);
```

После регистрации укажите этот класс в `CLASS_NAME` записи дополнительной услуги.

## Антипаттерны

### ❌ Отсутствие типа значения в конструкторе
**Почему плохо:** административная форма выводит массив `PARAMS` как описание поля и показывает ошибку.
**Как надо:** задать `$this->params['TYPE']` в конструкторе.

### ❌ Возврат строки из `getCostShipment()`
**Почему плохо:** стоимость участвует в арифметике, и строка приводит к неверному расчету.
**Как надо:** приводить значение к `float`.

## Чек-лист

- [ ] Класс наследует `Bitrix\Sale\Delivery\ExtraServices\Base`?
- [ ] В конструкторе задан `$this->params['TYPE']`?
- [ ] `getCostShipment()` возвращает `float`, а не строку?
- [ ] Класс зарегистрирован событием `onSaleDeliveryExtraServicesClassNamesBuildList`?
- [ ] Класс указан в `CLASS_NAME` записи дополнительной услуги?

## Связанные разделы

- @docs/modules/sale/delivery/extra-services.md — встроенные услуги.
- @docs/modules/sale/delivery/custom-service.md — собственная служба доставки.
- @docs/modules/sale/delivery/custom-restriction.md — ограничение доставки.
