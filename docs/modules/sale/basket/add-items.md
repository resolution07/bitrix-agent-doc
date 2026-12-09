---
title: "Добавление товара и торгового предложения"
description: "Добавление товара каталога через addProductToBasket и createItem, объединение позиций и передача идентификатора предложения."
ai_summary: "Для кнопки добавления используют Catalog\\Product\\Basket::addProductToBasket(): метод сам задает модуль, провайдер и товарные данные. createItem() нужен для явного управления строкой. Предложение передают вместо родительского товара."
tags: [bitrix, sale, basket, catalog, product, offer]
---

# Добавление товара и торгового предложения

## Описание

В позицию корзины передайте идентификатор продаваемого товара из торгового каталога. Для простого товара это идентификатор элемента, у которого есть товарная запись в `catalog`.

Для кнопки добавления товара используйте `\Bitrix\Catalog\Product\Basket::addProductToBasket()`. Метод сам задает модуль `catalog`, стандартный провайдер и заполняет товарные данные перед добавлением.

Если нужно явно управлять созданием строки, используйте `Basket::createItem()`.

## Границы

- Покрывает: `Catalog\Product\Basket::addProductToBasket()`, `Basket::createItem()`, объединение позиций, передачу ID предложения.
- Не покрывает: загрузку корзины и изменение количества или цены.
- Загрузка — `@docs/modules/sale/basket/load-and-create.md`; изменение — `@docs/modules/sale/basket/edit-items.md`.

## Как выбрать

- Кнопка добавления товара — `addProductToBasket()`, он заполняет товарные данные.
- Нужно явно управлять строкой — `Basket::createItem()` с `PRODUCT_PROVIDER_CLASS`.
- У товара есть предложения — передавать ID предложения, а не родительской карточки.

## Параметры

- `$basket` — текущая корзина посетителя.
- `PRODUCT_ID` — идентификатор простого товара или торгового предложения.
- `QUANTITY` — количество товара.
- `SITE_ID` — идентификатор сайта.
- `USE_MERGE => 'N'` — всегда создавать отдельную строку вместо увеличения количества.
- `PRODUCT_PROVIDER_CLASS` — класс провайдера; для каталога `Catalog\Product\Basket::getDefaultProviderName()`.

Метод `addProductToBasket()` по умолчанию ищет существующую позицию с тем же товаром и набором свойств и увеличивает ее количество. Результат содержит добавленную позицию по ключу `BASKET_ITEM`.

## Пример

```php
$siteId = 's1';
$productId = 123;
$basket = \Bitrix\Sale\Basket::loadItemsForFUser(
    \Bitrix\Sale\Fuser::getId(),
    $siteId
);

$basketResult = \Bitrix\Catalog\Product\Basket::addProductToBasket(
    $basket,
    [
        'PRODUCT_ID' => $productId,
        'QUANTITY' => 1,
    ],
    [
        'SITE_ID' => $siteId,
    ]
);

if (!$basketResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $basketResult->getErrorMessages()));
}

$saveResult = $basket->save();

if (!$saveResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $saveResult->getErrorMessages()));
}

$basketItem = $basketResult->getData()['BASKET_ITEM'];
```

Явное создание строки с пересчетом одной позиции:

```php
$basketItem = $basket->createItem('catalog', $productId);

$setFieldsResult = $basketItem->setFields([
    'QUANTITY' => 1,
    'PRODUCT_PROVIDER_CLASS' => \Bitrix\Catalog\Product\Basket::getDefaultProviderName(),
]);

if (!$setFieldsResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $setFieldsResult->getErrorMessages()));
}

$refreshResult = $basket->refresh(
    \Bitrix\Sale\Basket\RefreshFactory::createSingle($basketItem->getBasketCode())
);

if (!$refreshResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $refreshResult->getErrorMessages()));
}

$basket->save();
```

## Торговое предложение

Если товар имеет торговые предложения, в корзину добавляют выбранное предложение, а не родительскую карточку. Код почти не отличается: в `PRODUCT_ID` передайте `$offerId`.

```php
$offerId = 456;

$basketResult = \Bitrix\Catalog\Product\Basket::addProductToBasket(
    $basket,
    [
        'PRODUCT_ID' => $offerId,
        'QUANTITY' => 1,
    ],
    [
        'SITE_ID' => $siteId,
    ]
);
```

При создании через `createItem()` используйте тот же подход: `$basket->createItem('catalog', $offerId)`.

## Антипаттерны

### ❌ Добавление родительского товара вместо предложения
**Почему плохо:** заказ содержит неверный покупаемый объект, а цена и остаток относятся к другому товару.
**Как надо:** передавать идентификатор конкретного предложения.

### ❌ Отдельный вызов `refresh()` после `addProductToBasket()`
**Почему плохо:** метод уже получил данные товара через каталог, повторный пересчет создает лишнюю нагрузку.
**Как надо:** сразу сохранять корзину через `save()`.

### ❌ Ручная установка `PRICE` и `CURRENCY` для товара каталога
**Почему плохо:** значения будут перезаписаны провайдером или разойдутся с расчетом скидок и НДС.
**Как надо:** оставлять расчет провайдеру.

## Чек-лист

- [ ] `PRODUCT_ID` указывает на конкретное предложение, если оно есть?
- [ ] `PRODUCT_PROVIDER_CLASS` задан при `createItem()`?
- [ ] `PRICE` и `CURRENCY` не задаются вручную для товара каталога?
- [ ] После `addProductToBasket()` не вызывается лишний `refresh()`?
- [ ] Результат `save()` проверяется на `isSuccess()`?

## Связанные разделы

- @docs/modules/sale/basket/edit-items.md — изменение количества и цены.
- @docs/modules/sale/basket/load-and-create.md — загрузка корзины.
- @docs/modules/sale/basket/overview.md — поля позиции корзины.
