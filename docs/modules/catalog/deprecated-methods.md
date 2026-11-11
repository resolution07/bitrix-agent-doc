---
title: "Устаревшие методы каталога и замены"
description: "Сводная таблица устаревших методов торгового каталога: товарные параметры, цены, НДС, единицы измерения, купоны и определение инфоблока предложений."
ai_summary: "Старые методы CCatalogProduct, CPrice, CCatalogVat, CCatalogMeasure и CCatalogDiscount заменяются моделями Product, Price, Vat и таблицами MeasureTable. Купоны передают через Bitrix\\Sale\\DiscountCouponsManager, связь предложений определяют через CCatalogSKU."
tags: [bitrix, catalog, deprecated, legacy, api]
---

# Устаревшие методы каталога и замены

## Описание

Старые методы могут встречаться в проектах, которые давно используют модуль
`catalog`. При поддержке такого кода сначала проверьте текущий сценарий
и риски замены. Для нового кода, новых примеров и автоматической генерации
используйте классы из колонки «Актуальная замена».

Замена затрагивает четыре группы: товарные параметры и цены, базовые настройки
(типы цен, НДС, единицы измерения), купоны и расчет скидок, определение
инфоблока предложений. В первых двух группах замена идет на D7-модели
и ORM-таблицы, в третьей — на менеджер купонов модуля `sale`, в четвертой —
на класс `CCatalogSKU`.

## Параметры

| Задача | Устаревшие методы | Актуальная замена |
|---|---|---|
| Создать товарные параметры | `\CCatalogProduct::Add()` | `\Bitrix\Catalog\Model\Product::add()` |
| Обновить товарные параметры | `\CCatalogProduct::Update()` | `\Bitrix\Catalog\Model\Product::update()` |
| Удалить товарные параметры | `\CCatalogProduct::Delete()` | `\Bitrix\Catalog\Model\Product::delete()` |
| Создать цену | `\CPrice::Add()` | `\Bitrix\Catalog\Model\Price::add()` |
| Обновить цену | `\CPrice::Update()` | `\Bitrix\Catalog\Model\Price::update()` |
| Удалить цену | `\CPrice::Delete()` | `\Bitrix\Catalog\Model\Price::delete()` |
| Получить базовый тип цены | `\CCatalogGroup::GetBaseGroup()` | `\Bitrix\Catalog\GroupTable::getBasePriceType()` |
| Получить идентификатор базового типа цены | `\CCatalogGroup::GetBaseGroupId()` | `\Bitrix\Catalog\GroupTable::getBasePriceTypeId()` |
| Создать ставку НДС | `\CCatalogVat::Add()` | `\Bitrix\Catalog\Model\Vat::add()` |
| Обновить ставку НДС | `\CCatalogVat::Update()` | `\Bitrix\Catalog\Model\Vat::update()` |
| Удалить ставку НДС | `\CCatalogVat::Delete()` | `\Bitrix\Catalog\Model\Vat::delete()` |
| Создать единицу измерения | `\CCatalogMeasure::add()` | `\Bitrix\Catalog\MeasureTable::add()` |
| Обновить единицу измерения | `\CCatalogMeasure::update()` | `\Bitrix\Catalog\MeasureTable::update()` |
| Удалить единицу измерения | `\CCatalogMeasure::delete()` | `\Bitrix\Catalog\MeasureTable::delete()` |
| Передать купон в расчет скидки | `\CCatalogDiscount::SetCoupon()` | `\Bitrix\Sale\DiscountCouponsManager::add()` |
| Получить купоны для расчета | `\CCatalogDiscount::GetCoupons()` | `\Bitrix\Sale\DiscountCouponsManager` |
| Очистить купоны расчета | `\CCatalogDiscount::ClearCoupon()` | `\Bitrix\Sale\DiscountCouponsManager` |
| Определить инфоблок предложений по товару | `\CCatalog::GetSkuInfoByProductID()` | `\CCatalogSKU::GetInfoByProductIBlock()` |
| Определить связь предложений по свойству | `\CCatalog::GetSkuInfoByPropID()` | `\CCatalogSKU::GetInfoByLinkProperty()` |
| Получить расширенную информацию о каталоге | `\CCatalog::GetByIDExt()` | `\CCatalogSKU::GetInfoByIBlock()` |

## Пример

```php
// Было: \CCatalogProduct::Update($productId, ['QUANTITY' => 20]);

// Стало:
$result = \Bitrix\Catalog\Model\Product::update($productId, [
    'QUANTITY' => 20,
]);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

## Антипаттерны

### ❌ Механическая замена `CCatalogProduct` на `ProductTable`
**Почему плохо:** таблица не выполняет проверки и не вызывает события;
данные сохранятся, но доступность и связанные записи не пересчитаются.
**Как надо:** заменять на `\Bitrix\Catalog\Model\Product`.

### ❌ `\CCatalogDiscount::SetCoupon()` в новом коде
**Почему плохо:** купоны должны проходить через менеджер модуля `sale`,
иначе расчет скидок в заказе их не увидит.
**Как надо:** `\Bitrix\Sale\DiscountCouponsManager::add()`.

### ❌ Определение инфоблока предложений через `\CCatalog::GetSkuInfoByProductID()`
**Почему плохо:** метод устарел и не покрывает все типы связи каталога.
**Как надо:** `\CCatalogSKU::GetInfoByProductIBlock()`.

## Связанные разделы

- @docs/modules/catalog/api-choice.md — правило выбора API.
- @docs/modules/catalog/common-mistakes.md — ошибки уровня API.
- @docs/modules/catalog/products/update-delete.md — изменение товара.
