---
title: "Заполнение свойств нового заказа"
description: "Создание заказа с типом плательщика, запись значений по кодам, проверка обязательных свойств и сохранение заказа."
ai_summary: "Сначала Order::create() и setPersonTypeId(), затем getPropertyCollection(). Значения пишут через getItemByOrderPropertyCode() и setValue(). Обязательные свойства проверяют через isRequired() и checkRequiredValue(), сохраняют весь заказ через Order::save()."
tags: [bitrix, sale, properties, order, validation, save]
---

# Заполнение свойств нового заказа

## Описание

Назначьте новому заказу тип плательщика до получения коллекции свойств. Создайте заказ через `Order::create()`, назначьте тип через `setPersonTypeId()` и только после этого получите `PropertyValueCollection`. Элемент коллекции ищите методом `getItemByOrderPropertyCode()`.

Метод возвращает первый элемент, который найдет коллекция, поэтому коды должны быть уникальны внутри типа плательщика. Если это правило нельзя гарантировать, найдите настройку через `OrderPropsTable`, получите её идентификатор и вызовите `getItemByOrderPropertyId()`.

Проверить свойства недостаточно: обработайте результат, который вернет `Order::save()`. Сохраняйте коллекцию через `Order::save()`, не вызывая `PropertyValue::save()` или `PropertyValueCollection::save()` отдельно.

## Границы

- Покрывает: `Order::create()`, `setPersonTypeId()`, `getPropertyCollection()`, запись и проверку обязательных свойств, `Order::save()`.
- Не покрывает: изменение существующего заказа и форматы значений по типам.
- Смежное — `@docs/modules/sale/properties/overview.md` и `@docs/modules/sale/properties/value-types.md`.

## Как выбрать

- Коды уникальны внутри типа плательщика — `getItemByOrderPropertyCode()`.
- Уникальность не гарантирована — `getItemByOrderPropertyId()` по настройке из `OrderPropsTable`.

## Параметры

- `Order::create($siteId, $userId)` — новый заказ в памяти.
- `Order::setPersonTypeId($personTypeId)` — тип плательщика, возвращает `Result`.
- `Order::getPropertyCollection()` — коллекция значений свойств.
- `getItemByOrderPropertyCode($code)` — значение по символьному коду.
- `PropertyValue::setValue($value)` — запись значения.
- `PropertyValue::isRequired()` — признак обязательного свойства.
- `PropertyValue::checkRequiredValue($propertyId, $value)` — проверка обязательного значения.
- `Order::save()` — сохранение заказа, возвращает `Result` с `getId()`.

## Пример

```php
use Bitrix\Sale\Order;

$siteId = 's1';
$userId = 25;
$personTypeId = 1;

$order = Order::create($siteId, $userId);

$personTypeResult = $order->setPersonTypeId($personTypeId);
if (!$personTypeResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $personTypeResult->getErrorMessages())
    );
}

$propertyCollection = $order->getPropertyCollection();

$propertyValues = [
    'FIO' => 'Анна Иванова',
    'EMAIL' => 'anna@example.com',
    'PHONE' => '+7 900 000-00-00',
    'ADDRESS' => 'Калининград, ул. Примерная, д. 1',
];

foreach ($propertyValues as $code => $value)
{
    $propertyValue =
        $propertyCollection->getItemByOrderPropertyCode($code);

    if (!$propertyValue)
    {
        throw new \RuntimeException(
            sprintf('Не найдено свойство заказа с кодом %s', $code)
        );
    }

    $setValueResult = $propertyValue->setValue($value);
    if (!$setValueResult->isSuccess())
    {
        throw new \RuntimeException(
            implode('; ', $setValueResult->getErrorMessages())
        );
    }
}
```

Проверка обязательных свойств: проверяйте все обязательные элементы коллекции, а не только переданные коды.

```php
$propertyErrors = [];

foreach ($propertyCollection as $propertyValue)
{
    if (!$propertyValue->isRequired())
    {
        continue;
    }

    $propertyResult = $propertyValue->checkRequiredValue(
        $propertyValue->getPropertyId(),
        $propertyValue->getValue()
    );

    if (!$propertyResult->isSuccess())
    {
        $propertyErrors = array_merge(
            $propertyErrors,
            $propertyResult->getErrorMessages()
        );
    }
}

if ($propertyErrors !== [])
{
    throw new \RuntimeException(
        'Не заполнены обязательные свойства: '
        . implode('; ', $propertyErrors)
    );
}
```

Сохранение:

```php
$saveResult = $order->save();

if (!$saveResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $saveResult->getErrorMessages())
    );
}

$orderId = (int)$saveResult->getId();
```

Стандартный компонент оформления заказа вызывает `verify()` и `checkRequiredValue()` для несистемных значений при подтверждении заказа. В собственном серверном сценарии выполняйте нужные проверки явно.

## Антипаттерны

### ❌ Получение коллекции до `setPersonTypeId()`
**Почему плохо:** коллекция формируется по типу плательщика, до его назначения состав свойств не определен.
**Как надо:** сначала `setPersonTypeId()`, затем `getPropertyCollection()`.

### ❌ Вызов `PropertyValueCollection::save()` отдельно
**Почему плохо:** значения сохраняются в отрыве от заказа, проверки и связанных коллекций.
**Как надо:** сохранять весь заказ через `Order::save()`.

### ❌ Проверка только тех кодов, которые передал код
**Почему плохо:** обязательное свойство, которое не передавалось, останется пустым и сохранение вернет ошибку позже.
**Как надо:** перебирать всю коллекцию и проверять все элементы с `isRequired()`.

## Чек-лист

- [ ] Тип плательщика назначен до получения коллекции?
- [ ] Обязательные свойства проверяются по всей коллекции?
- [ ] Значения сохраняются через `Order::save()`, без отдельного `save()` коллекции?
- [ ] Результаты `setValue()` и `save()` проверяются?
- [ ] Коды свойств уникальны или используется идентификатор?

## Связанные разделы

- @docs/modules/sale/properties/overview.md — устройство свойств и выбор API.
- @docs/modules/sale/properties/value-types.md — значения разных типов.
- @docs/modules/sale/accounts/orders-and-profiles.md — перенос профиля в новый заказ.
