---
title: "Создание простого товара в каталоге"
description: "Четыре шага: инфоблок через CIBlock::Add, регистрация каталога CCatalog::Add, карточка и товарные параметры, цена через Model\\Price::add."
ai_summary: "Простой товар создают в четыре шага: инфоблок с API_CODE, регистрация через CCatalog::Add, элемент плюс Model\\Product::add, затем цена через Model\\Price::add с базовым типом цены. Без товарной записи элемент остается карточкой."
tags: [bitrix, catalog, products, create, price]
---

# Создание простого товара в каталоге

## Описание

Простой товар создают, если у него нет вариантов: одна карточка, одна цена,
один остаток. Например, книга без размеров и цветов. Для такой структуры
хватает одного инфоблока, зарегистрированного как торговый каталог.

**Шаг 1. Инфоблок товаров.** Создают через `CIBlock::Add()`, передавая
`IBLOCK_TYPE_ID` (код существующего типа), `NAME`, `CODE`, `API_CODE`
(уникальный в рамках типа), `ACTIVE` и `LID` (массив кодов сайтов).

**Шаг 2. Регистрация каталога.** Обычный инфоблок хранит карточки, но не
работает с ценами и остатками. Регистрация через `CCatalog::Add()` подключает
к инфоблоку цены, остатки, типы товаров и связь с предложениями. Для простого
каталога `PRODUCT_IBLOCK_ID = 0` и `SKU_PROPERTY_ID = 0`.

**Шаг 3. Карточка и товарные параметры.** Элемент создают через
`CIBlockElement::Add()`, затем добавляют товарную запись через
`\Bitrix\Catalog\Model\Product::add()` с типом `TYPE_PRODUCT`, остатком
и правилами учета. Пока второй шаг не выполнен, элемент не считается товаром.

**Шаг 4. Цена.** Добавляют через `\Bitrix\Catalog\Model\Price::add()`
с `PRODUCT_ID`, `CATALOG_GROUP_ID`, `PRICE` и `CURRENCY`.

## Границы

- Покрывает: четыре шага — `CIBlock::Add()`, `CCatalog::Add()`, `CIBlockElement::Add()` с `Model\Product::add()`, `Model\Price::add()`.
- Не покрывает: создание услуги и каталога с торговыми предложениями.
- Услуга — `@docs/modules/catalog/products/service.md`; предложения — `@docs/modules/catalog/products/offers.md`.

## Как выбрать

- Товар без вариантов — один инфоблок и `PRODUCT_IBLOCK_ID = 0`.
- Товар с вариантами — второй инфоблок предложений.

## Параметры

- `CIBlock::Add()`: `IBLOCK_TYPE_ID`, `NAME`, `CODE`, `API_CODE`, `LID`.
- `CCatalog::Add()`: `IBLOCK_ID`, `YANDEX_EXPORT`, `SUBSCRIPTION`, `VAT_ID`,
  `PRODUCT_IBLOCK_ID`, `SKU_PROPERTY_ID`.
- `Model\Product::add()`: `ID`, `TYPE`, `QUANTITY`, `QUANTITY_TRACE`,
  `CAN_BUY_ZERO`, `SUBSCRIBE`.
- `Model\Price::add()`: `PRODUCT_ID`, `CATALOG_GROUP_ID`, `PRICE`, `CURRENCY`.

## Пример

```php
$iblock = new \CIBlock;
$productIblockId = $iblock->Add([
    'IBLOCK_TYPE_ID' => 'catalog',
    'NAME'           => 'Каталог товаров',
    'CODE'           => 'products',
    'API_CODE'       => 'Products',
    'ACTIVE'         => 'Y',
    'LID'            => ['s1'],
]);

if (!$productIblockId)
{
    throw new \RuntimeException($iblock->getLastError()->getMessage());
}
```

```php
$result = \CCatalog::Add([
    'IBLOCK_ID'      => $productIblockId,
    'YANDEX_EXPORT'  => 'N',
    'SUBSCRIPTION'   => 'Y',
    'VAT_ID'         => 0,
    'PRODUCT_IBLOCK_ID' => 0,
    'SKU_PROPERTY_ID'   => 0,
]);

if (!$result)
{
    throw new \RuntimeException('Не удалось создать торговый каталог');
}
```

```php
$element = new \CIBlockElement;
$productId = $element->Add([
    'IBLOCK_ID' => $productIblockId, // идентификатор инфоблока
    'NAME'      => 'Настольная лампа',
    'CODE'      => 'desk-lamp',
    'ACTIVE'    => 'Y',
]);

if (!$productId)
{
    throw new \RuntimeException($element->LAST_ERROR);
}

$result = \Bitrix\Catalog\Model\Product::add([
    'ID'              => $productId, // идентификатор элемента инфоблока
    'TYPE'            => \Bitrix\Catalog\ProductTable::TYPE_PRODUCT,
    'QUANTITY'        => 15,
    'QUANTITY_TRACE'  => 'Y',
    'CAN_BUY_ZERO'    => 'N',
    'SUBSCRIBE'       => 'Y',
]);
```

```php
$result = \Bitrix\Catalog\Model\Price::add([
    'PRODUCT_ID'       => $productId, // идентификатор товара
    'CATALOG_GROUP_ID' => $basePriceTypeId,
    'PRICE'            => 1250.00,
    'CURRENCY'         => 'RUB',
]);
```

## Антипаттерны

### ❌ Создание элемента без регистрации каталога
**Почему плохо:** у инфоблока нет настроек каталога, поэтому цены и остатки
не подключаются к товару.
**Как надо:** вызывать `CCatalog::Add()` до создания товаров.

### ❌ Пропуск `Model\Product::add()`
**Почему плохо:** элемент останется карточкой: не будет типа, остатка
и доступности, корзина его не увидит.
**Как надо:** сразу после создания элемента добавлять товарные параметры.

### ❌ Цена без базового типа
**Почему плохо:** `CATALOG_GROUP_ID` должен указывать на существующий тип,
иначе цена не попадет в расчет.
**Как надо:** получать `GroupTable::getBasePriceType()` заранее.

## Чек-лист

- [ ] Инфоблок зарегистрирован как каталог через `CCatalog::Add()` до создания товаров?
- [ ] Для простого каталога `PRODUCT_IBLOCK_ID` и `SKU_PROPERTY_ID` равны `0`?
- [ ] После создания элемента вызывается `Model\Product::add()` с `TYPE_PRODUCT`?
- [ ] Цена добавлена с существующим `CATALOG_GROUP_ID`?
- [ ] `API_CODE` инфоблока уникален в рамках типа?

## Связанные разделы

- @docs/modules/catalog/products/service.md — создание услуги.
- @docs/modules/catalog/products/offers.md — каталог с предложениями.
- @docs/modules/catalog/settings/price-types.md — типы цен.
