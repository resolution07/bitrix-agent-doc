---
title: "Каталог с торговыми предложениями"
description: "Шесть шагов создания каталога с вариантами: два инфоблока, свойство CML2_LINK, связка каталогов, TYPE_SKU, TYPE_OFFER, цена предложения."
ai_summary: "Каталог с предложениями собирают из двух инфоблоков: товаров и предложений. Свойство CML2_LINK типа E с USER_TYPE SKU связывает вариант с товаром, CCatalog::Add связывает каталоги, родитель получает TYPE_SKU, предложение — TYPE_OFFER и свою цену."
tags: [bitrix, catalog, offers, sku, cm2link]
---

# Каталог с торговыми предложениями

## Описание

Каталог с предложениями нужен, когда у товара есть варианты с разными
параметрами: цвет, размер, комплектация, своя цена и свой остаток.
Основная карточка хранит родительский товар без цены и остатка, каждое
предложение хранит конкретный вариант, его цену и остаток.

Сборка состоит из шести шагов:

1. Создать инфоблок товаров и инфоблок торговых предложений.
2. Создать в инфоблоке предложений свойство привязки к товару.
3. Зарегистрировать оба инфоблока как торговые каталоги и связать их
   через свойство привязки.
4. Создать основной товар с типом `TYPE_SKU`.
5. Создать торговое предложение с типом `TYPE_OFFER`.
6. Добавить цену и остаток к торговому предложению, а не к основной карточке.

Свойство привязки создают через `CIBlockProperty::Add()` с `PROPERTY_TYPE = 'E'`,
`USER_TYPE = 'SKU'`, `LINK_IBLOCK_ID` инфоблока товаров и `CODE = 'CML2_LINK'`
для совместимости. Для инфоблока предложений в `CCatalog::Add()` указывают
`PRODUCT_IBLOCK_ID` инфоблока товаров и `SKU_PROPERTY_ID` этого свойства.

## Границы

- Покрывает: шесть шагов создания каталога с предложениями, свойство `CML2_LINK` с `USER_TYPE = 'SKU'`, связку `CCatalog::Add()`, типы `TYPE_SKU` и `TYPE_OFFER`, цену предложения.
- Не покрывает: пересчет состояния предложений и удаление товара с вариантами.
- Пересчет — `@docs/modules/catalog/architecture/offers.md`; удаление — `@docs/modules/catalog/products/update-delete.md`.

## Как выбрать

- Нужны варианты товара — заводят инфоблок предложений и передают `PRODUCT_IBLOCK_ID`.
- Вариантов нет — обходятся простым каталогом без второго инфоблока.

## Параметры

- `CIBlock::Add()` — два инфоблока с уникальными `CODE` и `API_CODE`.
- `CIBlockProperty::Add()`: `CODE = 'CML2_LINK'`, `PROPERTY_TYPE = 'E'`,
  `USER_TYPE = 'SKU'`, `LINK_IBLOCK_ID`, `MULTIPLE = 'N'`.
- `CCatalog::Add()`: `PRODUCT_IBLOCK_ID`, `SKU_PROPERTY_ID`.
- `ProductTable::TYPE_SKU`, `TYPE_OFFER` — типы записей.

## Пример

```php
$property = new \CIBlockProperty;
$skuPropertyId = $property->Add([
    'IBLOCK_ID'        => $offerIblockId,
    'NAME'             => 'Товар',
    'CODE'             => 'CML2_LINK',
    'PROPERTY_TYPE'    => 'E',
    'USER_TYPE'        => 'SKU',
    'LINK_IBLOCK_ID'   => $productIblockId,
    'MULTIPLE'         => 'N',
]);
```

```php
$offerCatalogCreated = \CCatalog::Add([
    'IBLOCK_ID'      => $offerIblockId,
    'YANDEX_EXPORT'  => 'N',
    'SUBSCRIPTION'   => 'Y',
    'VAT_ID'         => 0,
    'PRODUCT_IBLOCK_ID' => $productIblockId,
    'SKU_PROPERTY_ID'   => $skuPropertyId,
]);
```

```php
$result = \Bitrix\Catalog\Model\Product::add([
    'ID'   => $productId,
    'TYPE' => \Bitrix\Catalog\ProductTable::TYPE_SKU,
]);
```

```php
$element = new \CIBlockElement;
$offerId = $element->Add([
    'IBLOCK_ID' => $offerIblockId, // идентификатор инфоблока предложений
    'NAME'      => 'Диван, цвет бежевый',
    'CODE'      => 'sofa-beige',
    'ACTIVE'    => 'Y',
    'PROPERTY_VALUES' => [
        'CML2_LINK' => $productId, // идентификатор основного товара
    ],
]);
```

## Антипаттерны

### ❌ Цена на родительском товаре
**Почему плохо:** покупатель выбирает предложение, поэтому цена родителя
не попадает в расчет.
**Как надо:** передавать в `PRODUCT_ID` идентификатор предложения `$offerId`.

### ❌ Свойство привязки без `USER_TYPE = 'SKU'`
**Почему плохо:** каталог не распознает свойство как связь с предложениями,
`getOffersList()` не вернет варианты.
**Как надо:** задавать `PROPERTY_TYPE = 'E'` и `USER_TYPE = 'SKU'`.

### ❌ Предложение без `CML2_LINK`
**Почему плохо:** вариант существует, но не привязан к товару — в карточке
не появится.
**Как надо:** заполнять `CML2_LINK` идентификатором родительского товара.

## Чек-лист

- [ ] В инфоблоке предложений создано свойство с `PROPERTY_TYPE = 'E'` и `USER_TYPE = 'SKU'`?
- [ ] В `CCatalog::Add()` переданы `PRODUCT_IBLOCK_ID` и `SKU_PROPERTY_ID`?
- [ ] Родитель имеет тип `TYPE_SKU`, предложение — `TYPE_OFFER`?
- [ ] Цена и остаток записаны на предложение, а не на карточку?
- [ ] У предложения заполнено свойство `CML2_LINK`?

## Связанные разделы

- @docs/modules/catalog/architecture/catalog-iblock.md — связь каталогов.
- @docs/modules/catalog/architecture/offers.md — пересчет предложений.
- @docs/modules/catalog/products/update-delete.md — удаление с предложениями.
