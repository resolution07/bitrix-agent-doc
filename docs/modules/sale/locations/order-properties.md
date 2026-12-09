---
title: "Создание местоположения и заполнение свойств заказа"
description: "Добавление узла справочника через LocationTable::add и запись кода в свойства доставки, налогов и адреса."
ai_summary: "LocationTable::add() принимает CODE, TYPE_ID, PARENT_ID и локализованное NAME. Значения в заказ пишут через getDeliveryLocation(), getTaxLocation() и getItemByOrderPropertyCode(). setValue() не проверяет существование кода, проверка обязательна заранее."
tags: [bitrix, sale, location, properties, order, address]
---

# Создание местоположения и заполнение свойств заказа

## Описание

Создавайте узел справочника через `LocationTable::add()`. Подготовьте уникальный строковый код, идентификатор типа, идентификатор родительского узла и локализованное название. Метод добавляет узел в иерархию и возвращает `AddResult`. Поле `CODE` обязательно, а `TYPE_ID` должно ссылаться на существующий тип. Если `PARENT_ID` равен `0`, местоположение станет корневым узлом.

До заполнения свойств задайте тип плательщика: от него зависит, какие свойства попадут в коллекцию заказа. Изменение остается в объекте заказа до вызова `Order::save()`. При сохранении настройки свойства флаг `IS_LOCATION` или `IS_LOCATION4TAX` принудительно устанавливает для него `REQUIRED = Y`.

## Границы

- Покрывает: `LocationTable::add()`, проверку кода через `getByCode()`, заполнение `getDeliveryLocation()`, `getTaxLocation()`, `getItemByOrderPropertyCode()`.
- Не покрывает: поиск местоположения и налоговые ставки.
- Смежное — `@docs/modules/sale/locations/find.md`: поиск и иерархия; `@docs/modules/sale/locations/delivery.md`: расчет доставки по региону.

## Как выбрать

- Если нужно местоположение доставки — `getDeliveryLocation()`.
- Если нужен отдельный налоговый регион — `getTaxLocation()`.
- Если нужен строковый адрес — `getItemByOrderPropertyCode()`.

## Параметры

- `LocationTable::getByCode($code, ['select' => ['ID']])` — проверка существования кода.
- `LocationTable::add(['CODE', 'TYPE_ID', 'PARENT_ID', 'NAME'])` — создание узла.
- `PropertyValueCollection::getDeliveryLocation()` — свойство местоположения доставки.
- `PropertyValueCollection::getTaxLocation()` — свойство местоположения для налогов.
- `PropertyValueCollection::getItemByOrderPropertyCode($code)` — свойство по символьному коду.
- `PropertyValue::setValue($value)` — запись значения, возвращает `Result`.

## Пример

```php
use Bitrix\Sale\Location\LocationTable;

$newLocationCode = 'custom-svetlogorsk';
$languageId = LANGUAGE_ID;

$existingLocation = LocationTable::getByCode(
    $newLocationCode,
    ['select' => ['ID']]
)->fetch();

if ($existingLocation)
{
    throw new \RuntimeException('Местоположение с таким кодом уже существует');
}

$result = LocationTable::add([
    'CODE' => $newLocationCode,
    'TYPE_ID' => $typeId,
    'PARENT_ID' => $parentLocationId,
    'NAME' => [
        $languageId => [
            'NAME' => 'Светлогорск',
        ],
    ],
]);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$newLocationId = (int) $result->getId();
```

При пакетной загрузке добавляйте родительские узлы раньше дочерних и проверяйте результат каждой операции.

Заполнение местоположения доставки:

```php
$propertyCollection = $order->getPropertyCollection();

$deliveryLocation = $propertyCollection->getDeliveryLocation();
if ($deliveryLocation === null)
{
    throw new \RuntimeException(
        'Для типа плательщика не настроено свойство местоположения доставки'
    );
}

$result = $deliveryLocation->setValue($locationCode);
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

Отдельное налоговое местоположение:

```php
$taxLocation = $propertyCollection->getTaxLocation();
if ($taxLocation !== null)
{
    $result = $taxLocation->setValue($taxLocationCode);

    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }
}
```

Строковый адрес:

```php
$addressProperty = $propertyCollection->getItemByOrderPropertyCode('ADDRESS');
if ($addressProperty !== null)
{
    $result = $addressProperty->setValue('ул. Примерная, д. 1');

    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }
}
```

До записи значения проверьте код через `LocationTable`: вызов `setValue()` не заменяет такую проверку. Символьный код `ADDRESS` — пример настройки, используйте код свойства из своего типа плательщика.

## Антипаттерны

### ❌ Копирование местоположения доставки в налоговое без бизнес-правила
**Почему плохо:** для юридического лица налоговый регион может определяться иначе, чем адрес доставки, и налог рассчитается неверно.
**Как надо:** заполнять налоговое свойство по правилам проекта.

### ❌ Создание узла без проверки существующего кода
**Почему плохо:** появляются дубли местоположений, а значения свойств ссылаются на разные узлы с одинаковым смыслом.
**Как надо:** проверять `getByCode()` перед `add()`.

### ❌ Запись в свойство без предварительной проверки кода
**Почему плохо:** `setValue()` сохранит произвольную строку, и доставка не найдет регион.
**Как надо:** проверять код через `LocationTable` до вызова `setValue()`.

## Чек-лист

- [ ] Код проверяется через `LocationTable::getByCode()` до `add()` и до `setValue()`?
- [ ] Тип плательщика задан до заполнения свойств?
- [ ] Для доставки используется `getDeliveryLocation()`, для налогов — `getTaxLocation()`?
- [ ] Налоговое местоположение заполняется по бизнес-правилу, а не копией адреса доставки?
- [ ] Результат `setValue()` проверяется через `isSuccess()`?

## Связанные разделы

- @docs/modules/sale/locations/find.md — поиск и иерархия.
- @docs/modules/sale/locations/delivery.md — расчет доставки по региону.
- @docs/modules/sale/properties/fill-new-order.md — заполнение свойств нового заказа.
