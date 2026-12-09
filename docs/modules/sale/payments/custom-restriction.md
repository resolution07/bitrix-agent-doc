---
title: "Свое ограничение платежной системы"
description: "Класс ограничения на базе Restriction, регистрация через событие и привязка к платежной системе методом save."
ai_summary: "Пользовательское ограничение наследуется от Services\\Base\\Restriction: extractParams() берет данные из оплаты, check() сравнивает с настройками, getSeverity() задает строгость. Класс регистрируют событием и привязывают save()."
tags: [bitrix, sale, payments, restrictions, custom, events]
---

# Свое ограничение платежной системы

## Описание

Пользовательское ограничение нужно, когда доступность платежной системы зависит от условия проекта: свойства заказа, компании, суммы, типа покупателя, состава корзины или внешнего признака.

Класс ограничения наследуется от `Bitrix\Sale\Services\Base\Restriction`. Метод `extractParams()` получает данные из оплаты, а `check()` сравнивает их с настройками ограничения.

Зарегистрируйте ограничение через событие `onSalePaySystemRestrictionsClassNamesBuildList`. Размещайте регистрацию в коде, который подключается при каждом запросе, например в `/local/php_interface/init.php`. Если зарегистрировать класс только перед вызовом `save()`, ограничение сохранится, но при открытии системы в административном разделе класс может не загрузиться.

## Границы

- Покрывает: класс на базе `Services\Base\Restriction`, `extractParams()`, `check()`, `getParamsStructure()`, `getSeverity()`, регистрацию событием и привязку `save()`.
- Не покрывает: встроенные ограничения платежных систем и ограничения доставки.
- Смежное — `@docs/modules/sale/payments/restrictions.md` и `@docs/modules/sale/delivery/custom-restriction.md`.

## Как выбрать

- Условие уже есть среди встроенных ограничений — используйте встроенное, а не свое.
- Условие зависит от свойства заказа или компании — собственный класс `Restriction`.

## Параметры

- `getClassTitle()` и `getClassDescription()` — название и описание для интерфейса.
- `check($params, $restrictionParams, $serviceId)` — сравнение данных с настройками.
- `extractParams(Entity $entity)` — извлечение данных из оплаты.
- `getParamsStructure($entityId)` — описание полей настройки.
- `getSeverity($mode)` — строгость ограничения.
- `save([...])` — привязка ограничения к системе с `SERVICE_ID`, `SERVICE_TYPE`, `PARAMS`.

## Пример

```php
namespace Local\Sale\PaySystem\Restrictions;

class ByOrderPropertyValue extends \Bitrix\Sale\Services\Base\Restriction
{
    public static function getClassTitle()
    {
        return 'По значению свойства заказа';
    }

    public static function getClassDescription()
    {
        return 'Проверяет значение свойства заказа для оплаты.';
    }

    public static function check($propertyValue, array $restrictionParams, $serviceId = 0)
    {
        if (empty($restrictionParams['VALUE']))
        {
            return true;
        }

        return (string)$propertyValue === (string)$restrictionParams['VALUE'];
    }

    protected static function extractParams(\Bitrix\Sale\Internals\Entity $entity)
    {
        if (!$entity instanceof \Bitrix\Sale\Payment)
        {
            return '';
        }

        $order = $entity->getCollection()->getOrder();
        $property = $order
            ->getPropertyCollection()
            ->getItemByOrderPropertyCode('PAYMENT_ZONE')
        ;

        return $property ? $property->getValue() : '';
    }

    public static function getParamsStructure($entityId = 0)
    {
        return [
            'VALUE' => [
                'TYPE' => 'STRING',
                'DEFAULT' => '',
                'LABEL' => 'Допустимое значение свойства PAYMENT_ZONE',
            ],
        ];
    }

    public static function getSeverity($mode)
    {
        return \Bitrix\Sale\Services\PaySystem\Restrictions\Manager::SEVERITY_STRICT;
    }
}
```

Регистрация:

```php
$eventManager = \Bitrix\Main\EventManager::getInstance();

$eventManager->addEventHandler(
    'sale',
    'onSalePaySystemRestrictionsClassNamesBuildList',
    static function ()
    {
        return new \Bitrix\Main\EventResult(
            \Bitrix\Main\EventResult::SUCCESS,
            [
                '\Local\Sale\PaySystem\Restrictions\ByOrderPropertyValue' =>
                    '/local/php_interface/lib/sale/paysystem/restrictions/byorderpropertyvalue.php',
            ],
            'sale'
        );
    }
);
```

Привязка к системе:

```php
$result = \Local\Sale\PaySystem\Restrictions\ByOrderPropertyValue::save([
    'SERVICE_ID' => $paySystemId,
    'SERVICE_TYPE' => \Bitrix\Sale\Services\PaySystem\Restrictions\Manager::SERVICE_TYPE_PAYMENT,
    'SORT' => 100,
    'PARAMS' => [
        'VALUE' => 'B2B',
    ],
]);
```

## Антипаттерны

### ❌ Повторный запуск привязки без проверки существующей
**Почему плохо:** создается еще одно ограничение с теми же параметрами, и они дублируют друг друга.
**Как надо:** перед `save()` проверить, что ограничение еще не привязано к системе.

### ❌ Регистрация класса только перед вызовом `save()`
**Почему плохо:** при открытии системы в административном разделе класс может не загрузиться.
**Как надо:** регистрировать событие в коде, который выполняется на каждом запросе.

## Чек-лист

- [ ] Класс наследуется от `Services\Base\Restriction`?
- [ ] `extractParams()` возвращает данные из оплаты?
- [ ] Событие регистрируется в коде, который выполняется на каждом запросе?
- [ ] Перед `save()` проверено, что ограничение еще не привязано к системе?
- [ ] `getSeverity()` возвращает ожидаемую строгость для режима?

## Связанные разделы

- @docs/modules/sale/payments/restrictions.md — встроенные ограничения.
- @docs/modules/sale/delivery/custom-restriction.md — ограничение доставки.
- @docs/modules/sale/payments/handler.md — обработчик платежной системы.
