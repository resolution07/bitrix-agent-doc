---
title: "Создание услуги в каталоге"
description: "Три шага для услуги: элемент инфоблока, товарная запись с TYPE_SERVICE без складского остатка и цена через Model\\Price::add."
ai_summary: "Услуга остается элементом инфоблока, но получает товарную запись с типом TYPE_SERVICE. Сценарий: CIBlockElement::Add, затем Model\\Product::add с типом услуги, затем Model\\Price::add. Складской остаток для услуги не ведется."
tags: [bitrix, catalog, service, products, price]
---

# Создание услуги в каталоге

## Описание

Услугу создают, если продается работа или цифровой результат без складского
остатка: доставка, консультация, доступ к сервису. Услуга остается элементом
инфоблока, но в товарной записи получает тип
`'TYPE' => \Bitrix\Catalog\ProductTable::TYPE_SERVICE`.

Сценарий состоит из трех шагов:

1. Создать элемент инфоблока через `CIBlockElement::Add()`.
2. Добавить товарную запись через `\Bitrix\Catalog\Model\Product::add()`
   с типом `\Bitrix\Catalog\ProductTable::TYPE_SERVICE`.
3. Добавить цену через `\Bitrix\Catalog\Model\Price::add()`.

Для услуги не нужно вести складской остаток. Если услуга продается
по фиксированной цене, достаточно карточки, товарной записи с типом услуги
и цены.

После успешного выполнения услуга доступна как продаваемая позиция каталога.
Проверить цену и доступность можно сценариями из статьи о ценах и подписке.
Услуга, как и обычный товар, участвует в корзине и заказе, но правила
складского учета к ней не применяются.

## Границы

- Покрывает: три шага создания услуги — `CIBlockElement::Add()`, `Model\Product::add()` с `TYPE_SERVICE`, `Model\Price::add()`.
- Не покрывает: создание простого товара и работу с ценами.
- Простой товар — `@docs/modules/catalog/products/simple-product.md`; цены — `@docs/modules/catalog/prices/product-prices.md`.

## Как выбрать

- Продается работа или цифровой результат — `TYPE_SERVICE`.
- Продается физический товар с остатком — `TYPE_PRODUCT`.

## Параметры

- `CIBlockElement::Add()`: `IBLOCK_ID`, `NAME`, `CODE`, `ACTIVE`.
- `Model\Product::add()`: `ID`, `TYPE` = `TYPE_SERVICE`.
- `Model\Price::add()`: `PRODUCT_ID`, `CATALOG_GROUP_ID`, `PRICE`, `CURRENCY`.
- `ProductTable::TYPE_SERVICE` — константа типа услуги (`7`).

## Пример

```php
$element = new \CIBlockElement;
$serviceId = $element->Add([
    'IBLOCK_ID' => $productIblockId, // идентификатор инфоблока
    'NAME'      => 'Настройка оборудования',
    'CODE'      => 'equipment-setup',
    'ACTIVE'    => 'Y',
]);

if (!$serviceId)
{
    throw new \RuntimeException($element->LAST_ERROR);
}

$productResult = \Bitrix\Catalog\Model\Product::add([
    'ID'   => $serviceId,
    'TYPE' => \Bitrix\Catalog\ProductTable::TYPE_SERVICE,
]);

if (!$productResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $productResult->getErrorMessages()));
}

$priceResult = \Bitrix\Catalog\Model\Price::add([
    'PRODUCT_ID'       => $serviceId,
    'CATALOG_GROUP_ID' => $basePriceTypeId,
    'PRICE'            => 3000.00,
    'CURRENCY'         => 'RUB',
]);
```

## Антипаттерны

### ❌ Тип `TYPE_PRODUCT` для услуги
**Почему плохо:** товар попадает под правила складского учета, у него
запрашивается остаток и доступность по количеству.
**Как надо:** использовать `ProductTable::TYPE_SERVICE`.

### ❌ Ведение остатка для услуги
**Почему плохо:** остаток не имеет смысла, а нулевое количество сделает
услугу недоступной при включенном учете.
**Как надо:** не задавать `QUANTITY_TRACE` и складские остатки для услуг.

### ❌ Создание услуги без цены
**Почему плохо:** позиция попадет в каталог, но корзина не сможет рассчитать
стоимость.
**Как надо:** добавлять цену через `Model\Price::add()`.

## Чек-лист

- [ ] Товарная запись создана с типом `TYPE_SERVICE`?
- [ ] Услуге не задаются складские остатки и `QUANTITY_TRACE`?
- [ ] Для услуги добавлена цена через `Model\Price::add()`?
- [ ] Результаты `Model\Product::add()` и `Model\Price::add()` проверены?

## Связанные разделы

- @docs/modules/catalog/products/simple-product.md — простой товар.
- @docs/modules/catalog/architecture/products.md — типы товара.
- @docs/modules/catalog/prices/product-prices.md — работа с ценами.
