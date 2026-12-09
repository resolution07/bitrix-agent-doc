---
title: "Чтение значений свойств заказа"
description: "Перебор коллекции, поиск элемента по коду, идентификатору и индексу, чтение множественных и файловых значений, методы служебных ролей."
ai_summary: "У Order нет метода getPropertyValueByCode(): используют getPropertyCollection() и getItemByOrderPropertyCode(). Файловое значение приходит файловой структурой, множественное — массивом. Методы getPhone(), getUserEmail() и getDeliveryLocation() ищут свойство по служебному флагу."
tags: [bitrix, sale, properties, read, order, file]
---

# Чтение значений свойств заказа

## Описание

Загрузите заказ и работайте с его `PropertyValueCollection`. Коллекция позволяет перебрать все значения, найти отдельное свойство и получить данные с учетом его типа.

У объекта `Order` нет отдельного метода `getPropertyValueByCode()`: получите коллекцию, найдите её элемент по коду настройки и прочитайте значение. Цепочка с оператором `?->` возвращает `null` и при отсутствии свойства, и при пустом значении — чтобы различить эти ситуации, сначала сохраните объект свойства.

После загрузки заказа `getValue()` возвращает массив для свойства с `MULTIPLE = Y`. Не разбирайте сериализованное значение из базы самостоятельно. Пустое сохраненное множественное свойство возвращает пустой массив.

## Границы

- Покрывает: перебор `PropertyValueCollection`, поиск по коду, идентификатору и индексу, чтение множественных и файловых значений, методы ролей.
- Не покрывает: изменение значений и отчетные выборки.
- Смежное — `@docs/modules/sale/properties/edit.md` и `@docs/modules/sale/properties/report-and-security.md`.

## Как выбрать

- Строка значения уже существует — `getItemById()`.
- Нужна настройка — `getItemByOrderPropertyId()` или `getItemByOrderPropertyCode()`.
- Важна роль свойства — `getPhone()`, `getUserEmail()`, `getDeliveryLocation()`.

## Параметры

Методы поиска элемента коллекции:

- `getItemById($valueId)` — по идентификатору значения из `OrderPropsValueTable.ID`, когда строка уже существует.
- `getItemByOrderPropertyId($propertyId)` — по идентификатору настройки из `OrderPropsTable.ID`.
- `getItemByOrderPropertyCode($code)` — по символьному коду настройки.
- `getItemByIndex($index)` — по внутреннему индексу коллекции.

Методы служебных ролей: `getAddress()`, `getPhone()`, `getProfileName()`, `getTaxLocation()`, `getDeliveryLocationZip()`, `getDeliveryLocation()`, `getPayerName()`, `getUserEmail()`. Они ориентируются на служебные флаги настройки — используйте их, когда важна роль свойства, а код может отличаться между типами плательщика.

`PropertyValue::getProperty()` возвращает настройку массивом, `getPropertyObject()` — объектом: `getId()`, `getPersonTypeId()`, `getName()`, `getType()`, `getGroupId()`, `getRelations()`, `isRequired()`, `isUtil()`. Для поля без отдельного метода вызывайте `getField()`, например `getField('SIZE')`.

## Пример

```php
use Bitrix\Sale\Order;

$orderId = 123;
$order = Order::load($orderId);

if (!$order)
{
    throw new \RuntimeException('Заказ не найден');
}

$propertyValue = $order
    ->getPropertyCollection()
    ->getItemByOrderPropertyCode('PHONE')
;

if (!$propertyValue)
{
    throw new \RuntimeException('Свойство заказа PHONE не найдено');
}

$phone = $propertyValue->getValue();
$propertySettings = $propertyValue->getProperty();

$propertyId = (int)$propertySettings['ID'];
$isRequired = $propertySettings['REQUIRED'] === 'Y';
```

Множественное значение:

```php
$property = $propertyValue->getProperty();
if (($property['MULTIPLE'] ?? 'N') !== 'Y')
{
    throw new \RuntimeException('Свойство должно иметь флаг MULTIPLE = Y');
}

$values = $propertyValue->getValue();
if (!is_array($values))
{
    throw new \RuntimeException('Множественное значение должно быть массивом');
}

foreach ($values as $value)
{
    // Обработайте одно значение свойства
}
```

Файловое значение:

```php
$value = $propertyValue->getValue();
$isMultiple = ($property['MULTIPLE'] ?? 'N') === 'Y';

if ($isMultiple)
{
    $files = is_array($value) ? $value : [];
}
else
{
    $files = $value === null ? [] : [$value];
}

foreach ($files as $file)
{
    if (!is_array($file) || (int)($file['ID'] ?? 0) <= 0)
    {
        continue;
    }

    $fileId = (int)$file['ID'];
    $fileName = (string)($file['ORIGINAL_NAME'] ?? $file['FILE_NAME'] ?? '');
    $fileSource = (string)($file['SRC'] ?? '');
}
```

Внутренний индекс не является идентификатором строки базы данных: не сохраняйте его во внешней системе и не используйте после повторной загрузки заказа.

## Антипаттерны

### ❌ Использование `getItemByIndex()` как стабильного идентификатора
**Почему плохо:** индекс существует только в текущем объекте коллекции и меняется после перезагрузки заказа.
**Как надо:** сохранять `OrderPropsValueTable.ID` или код настройки.

### ❌ Сборка пути к файлу из его идентификатора
**Почему плохо:** путь зависит от настроек файлового хранилища и прав доступа.
**Как надо:** использовать `SRC` и файловый API, проверяя право пользователя на заказ.

### ❌ Разбор сериализованного значения множественного свойства
**Почему плохо:** объектная модель уже возвращает массив, ручной разбор ломается при изменении формата.
**Как надо:** вызывать `getValue()` и проверять `is_array()`.

### ❌ Чтение свойства по коду без проверки роли
**Почему плохо:** код может отличаться между типами плательщика, и значение не найдется.
**Как надо:** использовать `getUserEmail()`, `getPhone()`, `getDeliveryLocation()` и подобные методы.

## Чек-лист

- [ ] Поиск идет через коллекцию, а не несуществующим методом `getPropertyValueByCode()`?
- [ ] Внутренний индекс не сохраняется как идентификатор?
- [ ] Множественное значение читается как массив?
- [ ] Для файла используются `ID` и `SRC`, без ручной сборки пути?
- [ ] Для роли применяется служебный метод, а не код?

## Связанные разделы

- @docs/modules/sale/properties/edit.md — изменение и очистка значений.
- @docs/modules/sale/properties/report-and-security.md — выборка для отчета и ограничение доступа.
- @docs/modules/sale/documents/print-forms-data.md — использование значений в шаблоне.
