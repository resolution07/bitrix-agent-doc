---
title: "Создание заказа, тип плательщика и свойства"
description: "Order::create, назначение типа плательщика, передача корзины через setBasket и заполнение PropertyValueCollection по кодам."
ai_summary: "Order::create($siteId, $userId, $currency) создает заказ в памяти. Тип плательщика задают до получения коллекции свойств. setBasket() доступен только новому заказу, а значения свойств заполняют по символьному коду."
tags: [bitrix, sale, order, create, persontype, properties, basket]
---

# Создание заказа, тип плательщика и свойства

## Описание

Метод `Order::create($siteId, $userId, $currency)` создает заказ в памяти. Третий параметр можно не передавать: метод возьмет валюту сайта, а если она не задана — базовую валюту. Новый объект получает начальный статус и служебные значения. Запись в базе появится только после успешного `Order::save()`.

Вызовите `Order::setPersonTypeId()` до получения коллекции свойств: тип плательщика определяет, какие свойства доступны заказу. Метод не проверяет активность типа и его привязку к сайту, поэтому идентификатор получайте из настроек проекта или из списка доступных типов.

`Order::setBasket()` связывает корзину с новым заказом и обновляет ее данные. Во время привязки модуль пересчитывает корзину и обновляет связанные суммы. После успешного вызова `getPrice()` возвращает текущую стоимость корзины; итоговая сумма изменится после выбора доставки, применения скидок и расчета налогов.

Передать корзину через `setBasket()` можно только новому заказу. Если заказ сохранен, получите корзину через `getBasket()` и измените существующий объект.

## Границы

- Покрывает: `Order::create()`, `setPersonTypeId()`, `setBasket()`, `PropertyValueCollection`, `getItemByOrderPropertyCode()`, `PropertyValue::setValue()`.
- Не покрывает: подготовку корзины, отгрузку и оплату, полный сценарий сохранения.
- Подготовка корзины — `@docs/modules/sale/orders/create/prepare-basket.md`; свойства — `@docs/modules/sale/architecture/order-properties.md`.

## Параметры

- `$siteId` — сайт заказа.
- `$userId` — идентификатор зарегистрированного пользователя.
- `$currency` — трехсимвольный код валюты; необязательный параметр.
- `$personTypeId` — тип плательщика, привязанный к сайту.
- `PropertyValueCollection::getItemByOrderPropertyCode($code)` — значение свойства по коду.
- `PropertyValue::setValue($value)` — установить значение, возвращает `Result`.

Коды свойств задаются в настройках магазина. Для свойства местоположения передайте внутренний код местоположения, а не название.

## Пример

```php
$order = \Bitrix\Sale\Order::create($siteId, $userId, $currency);

$personTypeResult = $order->setPersonTypeId($personTypeId);

if (!$personTypeResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $personTypeResult->getErrorMessages()));
}

$basketSetResult = $order->setBasket($orderableBasket);

if (!$basketSetResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $basketSetResult->getErrorMessages()));
}

$propertyValues = [
    'FIO' => 'Иван Петров',
    'EMAIL' => 'buyer@example.ru',
    'PHONE' => '+7 900 000-00-00',
    'LOCATION' => '0000073738',
    'ADDRESS' => 'ул. Примерная, д. 1',
];

$propertyCollection = $order->getPropertyCollection();

foreach ($propertyValues as $propertyCode => $propertyValue)
{
    $property = $propertyCollection->getItemByOrderPropertyCode($propertyCode);

    if (!$property)
    {
        throw new \RuntimeException("Свойство заказа с кодом {$propertyCode} не найдено");
    }

    $propertyResult = $property->setValue($propertyValue);

    if (!$propertyResult->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $propertyResult->getErrorMessages()));
    }
}
```

## Антипаттерны

### ❌ Получение коллекции свойств до назначения типа плательщика
**Почему плохо:** коллекция формируется по типу плательщика, и до его назначения нужных свойств в ней нет.
**Как надо:** сначала `setPersonTypeId()`, затем `getPropertyCollection()`.

### ❌ Повторный `setBasket()` для сохраненного заказа
**Почему плохо:** метод предназначен для нового несохраненного заказа, и связанные коллекции могут разойтись.
**Как надо:** получить корзину через `getBasket()` и изменить существующие позиции.

### ❌ Передача названия города вместо кода местоположения
**Почему плохо:** ограничения доставки и налоги используют внутренний код, и расчет не сможет определить местоположение.
**Как надо:** получить код из справочника местоположений.

## Чек-лист

- [ ] `Order::create()` вызывается с сайтом, пользователем и валютой проекта?
- [ ] `setPersonTypeId()` выполняется до `getPropertyCollection()`?
- [ ] `setBasket()` вызывается только для нового несохраненного заказа?
- [ ] Для местоположения передается внутренний код, а не название города?
- [ ] Результаты `setPersonTypeId()`, `setBasket()` и `setValue()` проверяются?

## Связанные разделы

- @docs/modules/sale/orders/create/prepare-basket.md — подготовка корзины.
- @docs/modules/sale/architecture/order-properties.md — типы и флаги свойств.
- @docs/modules/sale/settings/order-properties-setup.md — настройка свойств.
