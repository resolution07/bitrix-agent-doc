---
title: "Изменение и удаление товара"
description: "Что менять каким методом, обновление карточки и товарных параметров, цены без дублей, удаление простого товара и товара с предложениями."
ai_summary: "Карточку меняют через CIBlockElement::Update, товарные параметры — через Model\\Product::update, цену — через Model\\Price::update без дублей. Перед удалением товара с предложениями получают список через CCatalogSKU::getOffersList и удаляют предложения первыми."
tags: [bitrix, catalog, products, update, delete]
---

# Изменение и удаление товара

## Описание

Товар состоит из нескольких частей. Перед обновлением определяют, что именно
нужно изменить: карточку инфоблока, товарные параметры, цену или настройки
продажи.

| Что изменить | Метод |
|---|---|
| Название, символьный код, активность и свойства карточки | `CIBlockElement::Update()` |
| Тип товара, общий остаток, правила учета количества и подписки | `\Bitrix\Catalog\Model\Product::update()` |
| Цену | `\Bitrix\Catalog\Model\Price::update()` |
| НДС, единицу измерения и коэффициент продажи | `\Bitrix\Catalog\Model\Product::update()` и таблицы каталога |
| Остатки, доступность и подписку | Методы товарных параметров |
| Комплекты, наборы и скидки | `CCatalogProductSet` и методы скидок |

**Карточка.** `CIBlockElement::Update()` подходит для названия, символьного
кода, активности и свойств. Для простого товара или родительской карточки
передают `$productId`, для предложения — `$offerId`.

**Товарные параметры.** `Model\Product::update()` меняет товарную запись,
а не поля элемента инфоблока.

**Цена.** Обновляют существующую запись для пары `PRODUCT_ID`
и `CATALOG_GROUP_ID`, а не создают новую.

**Удаление.** Перед удалением проверяют наличие предложений: система не
удаляет их автоматически вместе с родителем. Предложения удаляют первыми,
затем родительскую карточку.

## Границы

- Покрывает: выбор метода для карточки, товарных параметров и цены, обновление без дублей, удаление товара с предложениями.
- Не покрывает: создание товара и массовые операции.
- Предложения — `@docs/modules/catalog/products/offers.md`; массовые операции — `@docs/modules/catalog/performance/queries.md`.

## Как выбрать

- Меняется карточка (название, код, активность) — `CIBlockElement::Update()`.
- Меняются товарные параметры — `Model\Product::update()`.
- Меняется цена — `Model\Price::update()`.

## Параметры

- `CIBlockElement::Update($id, [...])` — карточка.
- `Model\Product::update($id, [...])` — товарные параметры.
- `Model\Price::update($priceId, [...])` — цена.
- `CCatalogSKU::getOffersList()` — предложения товара.
- `CIBlockElement::Delete($id)` — удаление элемента.

## Пример

```php
$element = new \CIBlockElement;
$updated = $element->Update($productId, [
    'NAME'   => 'Настольная лампа с регулировкой',
    'CODE'   => 'adjustable-desk-lamp',
    'ACTIVE' => 'Y',
]);

if (!$updated)
{
    throw new \RuntimeException($element->LAST_ERROR);
}
```

```php
$result = \Bitrix\Catalog\Model\Product::update($productId, [
    'QUANTITY_TRACE' => 'Y',
    'CAN_BUY_ZERO'   => 'N',
    'SUBSCRIBE'      => 'Y',
]);
```

Удаление товара с предложениями:

```php
$offersByProduct = \CCatalogSKU::getOffersList(
    $productId,
    0,
    [],
    ['ID']
);

$offers = $offersByProduct[$productId] ?? [];

foreach ($offers as $offer)
{
    \CIBlockElement::Delete((int)$offer['ID']);
}

\CIBlockElement::Delete($productId);
```

## Антипаттерны

### ❌ Новая цена вместо обновления существующей
**Почему плохо:** для пары «товар + тип цены» появляется дубль, и расчет
может взять устаревшую запись.
**Как надо:** искать цену через `Model\Price::getList()` и обновлять ее.

### ❌ Удаление родительского товара первым
**Почему плохо:** предложения остаются без товара и теряют связь с карточкой.
**Как надо:** сначала удалять предложения, затем родителя.

### ❌ `ProductTable::update()` для остатка
**Почему плохо:** прямая запись не пересчитывает доступность и не вызывает
события каталога.
**Как надо:** `\Bitrix\Catalog\Model\Product::update()`.

## Чек-лист

- [ ] Карточка меняется через `CIBlockElement::Update()`, а не через товарную модель?
- [ ] Товарные параметры меняются через `Model\Product::update()`?
- [ ] Существующая цена обновляется, а не создается заново?
- [ ] Предложения удаляются до родительского товара?
- [ ] `ProductTable::update()` не используется для остатка?

## Связанные разделы

- @docs/modules/catalog/products/offers.md — предложения товара.
- @docs/modules/catalog/prices/product-prices.md — цены без дублей.
- @docs/modules/catalog/performance/queries.md — массовые операции.
