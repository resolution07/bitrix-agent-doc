---
title: "Подготовка корзины к созданию заказа"
description: "Пересчет корзины пользователя, получение доступных для заказа позиций и сборка корзины из заданного списка товаров."
ai_summary: "FUSER связывает пользователя с несохраненной корзиной. Перед заказом вызывают refresh() и save(), затем getOrderableItems(): в заказ попадают только доступные позиции. Корзину можно собрать в памяти через Basket::create()."
tags: [bitrix, sale, order, basket, fuser, orderable]
---

# Подготовка корзины к созданию заказа

## Описание

Идентификатор покупателя `FUSER` связывает пользователя с несохраненной корзиной. Метод `Fuser::getIdByUserId()` возвращает идентификатор покупателя корзины и создает его, если записи еще нет.

Загрузите корзину пользователя для нужного сайта и вызовите `Basket::refresh()`: провайдер товаров обновит цены, доступность и другие товарные данные.

Методы `refresh()` и `save()` возвращают `Bitrix\Sale\Result`. Проверяйте результат каждого вызова до создания заказа.

`Basket::getOrderableItems()` создает отдельный объект корзины только с позициями, доступными для покупки. Отложенные позиции в объект не входят. Если объект пуст, заказ создавать не из чего.

После передачи корзины в заказ не сохраняйте ее отдельно: `Order::save()` сохранит заказ и связанные коллекции согласованно.

## Границы

- Покрывает: `Fuser::getIdByUserId()`, `Basket::loadItemsForFUser()`, `refresh()`, `save()`, `getOrderableItems()`, `Basket::create()`, `isEmpty()`.
- Не покрывает: передачу корзины в заказ, изменение корзины сохраненного заказа.
- Передача в заказ — `@docs/modules/sale/orders/create/build-order.md`; поля позиции — `@docs/modules/sale/basket/overview.md`.

## Как выбрать

- Корзина посетителя — `Basket::loadItemsForFUser()` по `FUSER`; заданный список товаров — `Basket::create()` в памяти.

## Параметры

- `$fuserId` — идентификатор покупателя корзины из `Fuser::getIdByUserId()`.
- `$siteId` — идентификатор сайта.
- `$orderableBasket` — корзина с доступными для заказа позициями.
- `Basket::create($siteId)` — новая корзина в памяти для заданного сайта.
- `Basket::isEmpty()` — проверка, что доступных позиций нет.

## Пример

Корзина пользователя:

```php
$fuserId = \Bitrix\Sale\Fuser::getIdByUserId($userId);
if ($fuserId === false)
{
    throw new \RuntimeException('Не удалось получить FUSER для пользователя');
}

$basket = \Bitrix\Sale\Basket::loadItemsForFUser($fuserId, $siteId);

$refreshResult = $basket->refresh();
if (!$refreshResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $refreshResult->getErrorMessages()));
}

$saveResult = $basket->save();
if (!$saveResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $saveResult->getErrorMessages()));
}

$orderableBasket = $basket->getOrderableItems();

if ($orderableBasket->isEmpty())
{
    throw new \RuntimeException('В корзине нет доступных для заказа позиций');
}
```

Корзина из заданного списка товаров:

```php
$siteId = 's1';
$products = [
    ['PRODUCT_ID' => 1811, 'QUANTITY' => 5],
    ['PRODUCT_ID' => 1812, 'QUANTITY' => 1],
];

$basket = \Bitrix\Sale\Basket::create($siteId);

foreach ($products as $product)
{
    $basketItem = $basket->createItem('catalog', $product['PRODUCT_ID']);
    $setFieldsResult = $basketItem->setFields([
        'QUANTITY' => $product['QUANTITY'],
        'PRODUCT_PROVIDER_CLASS' => \Bitrix\Catalog\Product\Basket::getDefaultProviderName(),
    ]);

    if (!$setFieldsResult->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $setFieldsResult->getErrorMessages()));
    }
}

$refreshResult = $basket->refresh();

if (!$refreshResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $refreshResult->getErrorMessages()));
}

$orderableBasket = $basket->getOrderableItems();
```

Корзина, созданная через `Basket::create()`, не привязывается к пользователю и не сохраняется отдельно, поэтому товары не появятся в публичной корзине.

## Антипаттерны

### ❌ Проверка только `isEmpty()` при обязательном полном составе
**Почему плохо:** `getOrderableItems()` может вернуть не все позиции исходной корзины, и заказ потеряет часть товаров.
**Как надо:** сохранить ожидаемые позиции и количества, сопоставить их после пересчета и решить, допустим ли частичный заказ.

### ❌ Ручная установка цены и валюты товара каталога
**Почему плохо:** стандартный провайдер должен заполнить эти поля; ручные значения искажают расчет скидок и налогов.
**Как надо:** оставлять расчет провайдеру, а собственную цену задавать только через `CUSTOM_PRICE`.

## Чек-лист

- [ ] `Fuser::getIdByUserId()` проверен на `false`?
- [ ] `refresh()` и `save()` корзины проверены через `isSuccess()`?
- [ ] Для заказа используется `getOrderableItems()`, а не исходная корзина?
- [ ] Пустая `$orderableBasket` обрабатывается как отсутствие товаров?
- [ ] Для корзины из списка цена и валюта не задаются вручную?

## Связанные разделы

- @docs/modules/sale/basket/totals-and-discounts.md — пересчет и orderable-позиции.
- @docs/modules/sale/orders/create/build-order.md — передача корзины в заказ.
- @docs/modules/sale/basket/overview.md — поля позиции корзины.
