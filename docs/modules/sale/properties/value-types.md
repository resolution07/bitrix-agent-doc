---
title: "Значения свойств разных типов"
description: "Заполнение LOCATION, ENUM и множественных свойств: проверка допустимых вариантов и передача массива без ручной сериализации."
ai_summary: "Для LOCATION передают внутренний код из getDeliveryLocation(). Для ENUM сверяют код с getOptions() в формате VALUE => NAME. Для MULTIPLE передают массив значений базового типа и не сериализуют его самостоятельно."
tags: [bitrix, sale, properties, enum, multiple, location]
---

# Значения свойств разных типов

## Описание

Формат значения зависит от `TYPE` и `MULTIPLE`. Получите элемент из `PropertyValueCollection`, вызовите `setValue()`, проверьте результат и сохраните весь заказ через `Order::save()`.

Свойству `LOCATION` передавайте внутренний код местоположения, а не название. Для свойства `ENUM` объект настройки возвращает варианты через `getOptions()` в формате `VALUE => NAME`: проверьте выбранный код и передайте в `setValue()` именно его. Названия вариантов предназначены для отображения и могут изменяться — не сохраняйте их вместо кодов `VALUE`.

Для свойства с `MULTIPLE = Y` передавайте массив значений, которые поддерживает базовый тип. Не сериализуйте массив самостоятельно: модуль подготовит значение при сохранении заказа и восстановит массив при чтении.

## Границы

- Покрывает: значения `LOCATION`, `ENUM` и множественных свойств, проверку вариантов через `getOptions()`, запись массива без сериализации.
- Не покрывает: файловые и адресные значения.
- Смежное — `@docs/modules/sale/properties/file-and-address.md` и `@docs/modules/sale/properties/overview.md`.

## Параметры

- `$propertyCollection->getDeliveryLocation()` — свойство местоположения доставки.
- `PropertyValue::getPropertyObject()` — объект настройки свойства.
- `Property::getOptions()` — варианты `ENUM` в формате `VALUE => NAME`.
- `PropertyValue::setValue($value)` — запись значения.
- `PropertyValue::verify()` — проверка значения.
- `PropertyValue::getValue()` — чтение сохраненного значения.

## Пример

Свойство `LOCATION`:

```php
$deliveryLocation = $propertyCollection->getDeliveryLocation();
if ($deliveryLocation === null)
{
    throw new \RuntimeException('Свойство местоположения не настроено');
}

// $locationCode — проверенный строковый код из LocationTable
$result = $deliveryLocation->setValue($locationCode);
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

Свойство `ENUM`:

```php
$selectedValue = 'PICKUP';

$propertyObject = $propertyValue->getPropertyObject();
$options = $propertyObject?->getOptions();

if (
    !is_array($options)
    || !array_key_exists($selectedValue, $options)
)
{
    throw new \RuntimeException(
        'Выбранное значение отсутствует в списке'
    );
}

$setValueResult = $propertyValue->setValue($selectedValue);
if (!$setValueResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $setValueResult->getErrorMessages())
    );
}
```

Для `ENUM` с `MULTIPLE = Y` передавайте массив значений вариантов, например `['COURIER', 'PICKUP']`. Метод `verify()` проверит каждый элемент по доступным вариантам.

Множественное строковое свойство:

```php
$setValueResult = $propertyValue->setValue([
    '+7 900 000-00-00',
    '+7 900 000-00-01',
]);

if (!$setValueResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $setValueResult->getErrorMessages())
    );
}
```

Элементы массива должны соответствовать базовому типу свойства. После заполнения вызывайте `verify()` для сложных и пользовательских типов и сохраняйте заказ.

## Антипаттерны

### ❌ Передача названия варианта `ENUM` вместо кода `VALUE`
**Почему плохо:** название зависит от языка и настроек, проверка значения не пройдет или сохранится неверный код.
**Как надо:** сверять код с `getOptions()` и передавать ключ массива.

### ❌ Ручная сериализация множественного значения
**Почему плохо:** модуль сам сериализует массив при сохранении и восстанавливает при чтении, двойная сериализация ломает значение.
**Как надо:** передавать массив в `setValue()`.

### ❌ Передача названия местоположения в свойство `LOCATION`
**Почему плохо:** доставка и налоги работают с кодом справочника, название не будет найдено.
**Как надо:** передавать строковый код из `LocationTable`.

### ❌ Пропуск `verify()` для сложного типа
**Почему плохо:** ошибка формата обнаружится только при сохранении заказа, а причина будет неочевидной.
**Как надо:** вызывать `verify()` до `Order::save()`.

## Чек-лист

- [ ] Для `LOCATION` передается внутренний код, а не название?
- [ ] Код `ENUM` сверен с `getOptions()`?
- [ ] Множественное значение передается массивом без ручной сериализации?
- [ ] `verify()` вызван до `Order::save()`?
- [ ] Элементы массива соответствуют базовому типу?

## Связанные разделы

- @docs/modules/sale/properties/file-and-address.md — файловое свойство и `ADDRESS`.
- @docs/modules/sale/properties/overview.md — таблица форматов `TYPE`.
- @docs/modules/sale/locations/order-properties.md — местоположение в заказе.
