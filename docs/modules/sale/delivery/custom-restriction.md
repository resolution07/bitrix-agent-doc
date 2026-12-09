---
title: "Свое ограничение доставки"
description: "Класс ограничения на базе Delivery\\Restrictions\\Base, извлечение данных отгрузки, проверка условия и привязка к службе."
ai_summary: "Ограничение доставки наследуют от Delivery\\Restrictions\\Base: extractParams() берет данные отгрузки, check() сравнивает их с настройками. Класс регистрируют событием onSaleDeliveryRestrictionsClassNamesBuildList и привязывают save()."
tags: [bitrix, sale, delivery, restrictions, custom, events]
---

# Свое ограничение доставки

## Описание

Ограничение доставки проверяет доступность службы для конкретной отгрузки. Например, доступность может зависеть от значения свойства заказа, местоположения, суммы или типа плательщика.

Унаследуйте класс от `Bitrix\Sale\Delivery\Restrictions\Base`. Метод `extractParams()` получает данные из отгрузки, а `check()` сравнивает их с настройками ограничения.

## Границы

- Покрывает: наследование `Restrictions\Base`, `check()`, `extractParams()`, `getParamsStructure()`, `save()`, регистрацию события.
- Не покрывает: ограничения платежных систем и выбор службы для отгрузки.
- Смежное — `@docs/modules/sale/delivery/custom-service.md`: собственная служба доставки; `@docs/modules/sale/payments/custom-restriction.md`: ограничение платежной системы.

## Параметры

- `getClassTitle()` и `getClassDescription()` — название и описание ограничения.
- `check($params, $restrictionParams, $deliveryId)` — проверка условия.
- `extractParams(Entity $entity)` — данные из отгрузки или связанного заказа.
- `getParamsStructure($entityId)` — описание полей настройки.
- `save([...])` — привязка с `SERVICE_ID`, `SERVICE_TYPE`, `PARAMS`.

## Пример

```php
namespace Local\Sale\Delivery\Restrictions;

class ByOrderPropertyValue extends \Bitrix\Sale\Delivery\Restrictions\Base
{
    public static function getClassTitle()
    {
        return 'По значению свойства заказа';
    }

    public static function getClassDescription()
    {
        return 'Проверяет значение свойства заказа для отгрузки.';
    }

    public static function check($propertyValue, array $restrictionParams, $deliveryId = 0)
    {
        if (empty($restrictionParams['VALUE']))
        {
            return true;
        }

        return (string)$propertyValue === (string)$restrictionParams['VALUE'];
    }

    protected static function extractParams(\Bitrix\Sale\Internals\Entity $entity)
    {
        if (!$entity instanceof \Bitrix\Sale\Shipment)
        {
            return '';
        }

        $order = $entity->getCollection()->getOrder();
        $property = $order
            ->getPropertyCollection()
            ->getItemByOrderPropertyCode('DELIVERY_ZONE')
        ;

        return $property ? $property->getValue() : '';
    }

    public static function getParamsStructure($entityId = 0)
    {
        return [
            'VALUE' => [
                'TYPE' => 'STRING',
                'DEFAULT' => '',
                'LABEL' => 'Допустимое значение свойства DELIVERY_ZONE',
            ],
        ];
    }
}
```

Регистрация:

```php
$eventManager = \Bitrix\Main\EventManager::getInstance();

$eventManager->addEventHandler(
    'sale',
    'onSaleDeliveryRestrictionsClassNamesBuildList',
    static function ()
    {
        return new \Bitrix\Main\EventResult(
            \Bitrix\Main\EventResult::SUCCESS,
            [
                '\Local\Sale\Delivery\Restrictions\ByOrderPropertyValue' =>
                    '/local/php_interface/lib/sale/delivery/restrictions/byorderpropertyvalue.php',
            ],
            'sale'
        );
    }
);
```

Привязка к службе:

```php
$result = \Local\Sale\Delivery\Restrictions\ByOrderPropertyValue::save([
    'SERVICE_ID' => $deliveryId,
    'SERVICE_TYPE' => \Bitrix\Sale\Delivery\Restrictions\Manager::SERVICE_TYPE_SHIPMENT,
    'SORT' => 100,
    'PARAMS' => [
        'VALUE' => 'CENTER',
    ],
]);
```

После этого `getRestrictedList()` и `Restrictions\Manager::checkService()` будут учитывать новое ограничение.

## Антипаттерны

### ❌ Извлечение данных не из отгрузки
**Почему плохо:** ограничение получает сущность отгрузки, и проверка по другому объекту вернет неверный результат.
**Как надо:** проверять `instanceof Shipment` и получать заказ через коллекцию.

### ❌ Повторная привязка ограничения без проверки
**Почему плохо:** создаются дубли с одинаковыми параметрами.
**Как надо:** проверять существующую привязку перед `save()`.

## Чек-лист

- [ ] Класс наследует `Bitrix\Sale\Delivery\Restrictions\Base`?
- [ ] `extractParams()` проверяет `instanceof Shipment` и получает заказ через коллекцию?
- [ ] `check()` возвращает `true`, если настройка ограничения пуста?
- [ ] Класс зарегистрирован событием `onSaleDeliveryRestrictionsClassNamesBuildList`?
- [ ] Перед `save()` проверяется отсутствие такой же привязки?

## Связанные разделы

- @docs/modules/sale/payments/custom-restriction.md — ограничение платежной системы.
- @docs/modules/sale/delivery/custom-service.md — собственная служба доставки.
- @docs/modules/sale/delivery/overview.md — выбор доступной службы.
