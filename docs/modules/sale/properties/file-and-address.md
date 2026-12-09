---
title: "Файловое свойство и структурированный адрес"
description: "Загрузка файла через setValuesFromPost, проверка файловой структуры и сохранение адреса типа ADDRESS через Address::toArray."
ai_summary: "Файл из формы передают в PropertyValueCollection::setValuesFromPost() с $_POST и $_FILES, не вызывая CFile::SaveFile(). Адрес типа ADDRESS принимает результат Address::toArray(). Оба обработчика могут не вернуть отдельную ошибку, поэтому заказ перезагружают и проверяют значение."
tags: [bitrix, sale, properties, file, address, location]
---

# Файловое свойство и структурированный адрес

## Описание

Создайте одиночное свойство `ATTACHMENT` типа `FILE`. В имени поля формы используйте идентификатор настройки свойства. После проверки прав доступа и защиты запроса передайте `$_POST` и `$_FILES` в `PropertyValueCollection::setValuesFromPost()`: коллекция нормализует файловую структуру и назначает значение свойству с соответствующим идентификатором.

Не вызывайте `CFile::SaveFile()` перед `setValue()`: во время `Order::save()` обработчик свойства пытается передать файл в файловое хранилище и записать его идентификатор в значение свойства.

Для типа `ADDRESS` нужен модуль `location`. Передайте в свойство результат `Address::toArray()`. Объект `Address` заранее сохранять не нужно: во время `Order::save()` модуль попытается создать или обновить объект адреса и записать его идентификатор в значение.

## Границы

- Покрывает: файловое свойство через `setValuesFromPost()`, проверку `MAXSIZE` и `ACCEPT`, тип `ADDRESS` через `Address::toArray()`.
- Не покрывает: остальные типы значений и собственный тип свойства.
- Смежное — `@docs/modules/sale/properties/value-types.md` и `@docs/modules/sale/properties/read.md`.

## Параметры

- `PropertyValueCollection::setValuesFromPost($_POST, $_FILES)` — принять значения и файлы формы.
- `PropertyValue::verify()` — проверить ограничения `MAXSIZE` и `ACCEPT`.
- `PROPERTIES[321]` — имя поля файла, где `321` — идентификатор настройки.
- `PROPERTIES[321][]` — имя поля для множественного файлового свойства.
- `Address::toArray()` и `Address::fromArray()` — преобразование структурированного адреса.
- `FieldType::POSTAL_CODE`, `LOCALITY`, `STREET`, `BUILDING`, `ROOM` — поля адреса.

## Пример

Файловое свойство:

```php
$order = Order::load($orderId);
if (!$order)
{
    throw new \RuntimeException('Заказ не найден');
}

$propertyCollection = $order->getPropertyCollection();
$propertyValue = $propertyCollection->getItemByOrderPropertyId($filePropertyId);

if (!$propertyValue)
{
    throw new \RuntimeException('Свойство заказа не найдено');
}

$property = $propertyValue->getProperty();
if (
    ($property['TYPE'] ?? '') !== 'FILE'
    || ($property['MULTIPLE'] ?? 'N') !== 'N'
)
{
    throw new \RuntimeException('Свойство должно быть одиночным и иметь тип FILE');
}

$setValuesResult = $propertyCollection->setValuesFromPost($_POST, $_FILES);
if (!$setValuesResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $setValuesResult->getErrorMessages())
    );
}

$verifyResult = $propertyValue->verify();
if (!$verifyResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $verifyResult->getErrorMessages())
    );
}

$saveResult = $order->save();
if (!$saveResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $saveResult->getErrorMessages())
    );
}

$savedOrder = Order::load($orderId);
$savedPropertyValue = $savedOrder
    ? $savedOrder->getPropertyCollection()->getItemByOrderPropertyId($filePropertyId)
    : null;

$savedFile = $savedPropertyValue?->getValue();
if (!is_array($savedFile) || (int)($savedFile['ID'] ?? 0) <= 0)
{
    throw new \RuntimeException('Файл свойства не сохранен');
}
```

Структурированный адрес:

```php
use Bitrix\Location\Entity\Address;
use Bitrix\Location\Entity\Address\FieldType;

$address = (new Address('ru'))
    ->setFieldValue(FieldType::POSTAL_CODE, '236000')
    ->setFieldValue(FieldType::LOCALITY, 'Калининград')
    ->setFieldValue(FieldType::STREET, 'ул. Примерная')
    ->setFieldValue(FieldType::BUILDING, '1')
    ->setFieldValue(FieldType::ROOM, '15')
;

$setValueResult = $propertyValue->setValue($address->toArray());

if (!$setValueResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $setValueResult->getErrorMessages())
    );
}

$verifyResult = $propertyValue->verify();
if (!$verifyResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $verifyResult->getErrorMessages())
    );
}

$saveResult = $order->save();
if (!$saveResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $saveResult->getErrorMessages())
    );
}

// Повторно загрузите заказ и проверьте сохраненный адрес
$savedOrder = Order::load($orderId);
$savedPropertyValue = $savedOrder
    ? $savedOrder->getPropertyCollection()->getItemByOrderPropertyCode($propertyCode)
    : null;

$savedAddressValue = $savedPropertyValue?->getValue();
if (!is_array($savedAddressValue))
{
    throw new \RuntimeException('Структурированный адрес не сохранен');
}

$savedAddress = Address::fromArray($savedAddressValue);
$savedStreet = $savedAddress->getFieldValue(FieldType::STREET);

if ($savedStreet !== 'ул. Примерная')
{
    throw new \RuntimeException(
        'Сохраненное значение улицы не совпадает с переданным'
    );
}
```

Если хранилище не примет файл или адрес, результат сохранения заказа не обязательно будет содержать отдельную ошибку этого свойства. Поэтому пример повторно загружает заказ и проверяет значение.

## Антипаттерны

### ❌ Вызов `CFile::SaveFile()` перед `setValue()`
**Почему плохо:** обработчик свойства сам передаст файл в хранилище, а двойное сохранение создаст лишнюю запись.
**Как надо:** передавать данные формы через `setValuesFromPost()`.

### ❌ Множественное файловое свойство без `[]` в имени поля
**Почему плохо:** `setValuesFromPost()` получит один файл вместо массива, остальные вложения потеряются.
**Как надо:** использовать `PROPERTIES[321][]` и настраивать `MULTIPLE = Y`.

### ❌ Замена структуры адреса произвольным массивом
**Почему плохо:** структура может содержать объект местоположения, координаты и дополнительные поля, обработчик `ADDRESS` ожидает её контракт.
**Как надо:** передавать результат `Address::toArray()`.

### ❌ Проверка только результата `Order::save()`
**Почему плохо:** ошибка файлового или адресного обработчика может не попасть в общий результат.
**Как надо:** перезагружать заказ и проверять сохраненное значение.

## Чек-лист

- [ ] Файл принимается через `setValuesFromPost()`, без `CFile::SaveFile()`?
- [ ] Имя поля множественного файла оканчивается на `[]`?
- [ ] Адрес передается результатом `Address::toArray()`?
- [ ] Вызван `verify()` перед сохранением?
- [ ] Заказ перезагружен и значение проверено после `save()`?

## Связанные разделы

- @docs/modules/sale/properties/value-types.md — `LOCATION`, `ENUM`, множественные значения.
- @docs/modules/sale/properties/read.md — чтение файловых структур.
- @docs/modules/sale/properties/custom-type.md — собственный тип свойства.
