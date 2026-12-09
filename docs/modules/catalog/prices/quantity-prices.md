---
title: "Диапазонные цены и округление"
description: "Цены с QUANTITY_FROM и QUANTITY_TO, выбор подходящей цены через GetNearestQuantityPrice, roundPrice по правилам типа цены и roundValue."
ai_summary: "Диапазонная цена — отдельная запись PriceTable с границами QUANTITY_FROM и QUANTITY_TO, диапазоны не должны пересекаться. Подходящую цену выбирает CCatalogProduct::GetNearestQuantityPrice, округление выполняют Product\\Price::roundPrice по правилам типа цены или roundValue."
tags: [bitrix, catalog, prices, quantity, rounding]
---

# Диапазонные цены и округление

## Описание

**Диапазонные цены** используют для оптовых продаж и акций, когда сумма
зависит от количества. Каждый диапазон — отдельная запись в таблице цен.
Для каждого диапазона вызывают `\Bitrix\Catalog\Model\Price::add()` с полями
`PRODUCT_ID`, `CATALOG_GROUP_ID`, `PRICE`, `CURRENCY`, `QUANTITY_FROM`
и `QUANTITY_TO`. Значение `null` в `QUANTITY_TO` означает отсутствие
ограничения сверху. Диапазоны не должны пересекаться.

**Выбор цены для количества.** Метод `CCatalogProduct::GetNearestQuantityPrice`
принимает идентификатор товара, количество для расчета и массив групп
пользователя. Он возвращает массив с данными цены или `false`, если подходящий
диапазон не найден. Вызов используют для предварительного расчета суммы
в каталоге и корзине.

**Округление по правилам типа цены.** Типы цен содержат правила округления
(до целых, до 99 копеек). Их применяют через
`\Bitrix\Catalog\Product\Price::roundPrice($priceTypeId, $price, $currency)`.

**Техническое округление** без привязки к настройкам выполняет `roundValue()`
с параметрами: значение, точность и режим, например
`\Bitrix\Catalog\RoundingTable::ROUND_DOWN`.

Текущие правила возвращает `getRoundRules($priceTypeId)`. Методы `roundPrice()`
и `roundValue()` возвращают число, `getRoundRules()` — массив правил.

## Границы

- Покрывает: диапазонные цены `QUANTITY_FROM` и `QUANTITY_TO`, выбор `GetNearestQuantityPrice()`, округление `roundPrice()`, `roundValue()`, `getRoundRules()`.
- Не покрывает: чтение и обновление отдельных цен, итоговую цену со скидками.
- Цены товара — `@docs/modules/catalog/prices/product-prices.md`; итоговая цена — `@docs/modules/catalog/prices/optimal-price.md`.

## Как выбрать

- Сумма зависит от количества — заводят диапазоны `QUANTITY_FROM`–`QUANTITY_TO`.
- Нужна итоговая сумма со скидками — `GetOptimalPrice()`.

## Параметры

- `QUANTITY_FROM`, `QUANTITY_TO` — границы диапазона; `null` — без ограничения.
- `CCatalogProduct::GetNearestQuantityPrice($productId, $quantity, $groups)` —
  выбор диапазонной цены.
- `Price::roundPrice($priceTypeId, $price, $currency)` — округление по правилам.
- `Price::roundValue($value, $precision, $mode)` — техническое округление.
- `Price::getRoundRules($priceTypeId)` — правила округления.

## Пример

```php
$result = \Bitrix\Catalog\Model\Price::add([
    'PRODUCT_ID'       => $productId,
    'CATALOG_GROUP_ID' => $basePriceTypeId,
    'PRICE'            => 1350.00,
    'CURRENCY'         => 'RUB',
    'QUANTITY_FROM'    => 1,
    'QUANTITY_TO'      => 9,
]);
```

```php
$roundedPrice = \Bitrix\Catalog\Product\Price::roundPrice(
    $basePriceTypeId,
    1250.37,
    'RUB'
);
```

```php
$roundedValue = \Bitrix\Catalog\Product\Price::roundValue(
    555.9,
    1,
    \Bitrix\Catalog\RoundingTable::ROUND_DOWN
);
```

## Антипаттерны

### ❌ Пересекающиеся диапазоны
**Почему плохо:** для одного количества подходят несколько записей, и выбор
цены становится непредсказуемым.
**Как надо:** задавать непересекающиеся интервалы, например 1–9 и 10–`null`.

### ❌ Ручное округление в шаблоне
**Почему плохо:** правила типа цены и валюты не учитываются, суммы в каталоге,
корзине и заказе расходятся.
**Как надо:** `\Bitrix\Catalog\Product\Price::roundPrice()`.

### ❌ `GetNearestQuantityPrice` для итоговой суммы
**Почему плохо:** метод выбирает диапазонную цену, но не учитывает скидки,
купоны и права пользователя.
**Как надо:** для итоговой суммы использовать `GetOptimalPrice()`.

## Чек-лист

- [ ] Диапазоны `QUANTITY_FROM`–`QUANTITY_TO` не пересекаются?
- [ ] `QUANTITY_TO = null` использован для границы без ограничения?
- [ ] Округление выполняется `roundPrice()`, а не вручную?
- [ ] Для итоговой суммы используется `GetOptimalPrice()`?
- [ ] Каждый диапазон создан отдельной записью `Model\Price::add()`?

## Связанные разделы

- @docs/modules/catalog/prices/product-prices.md — чтение и обновление цен.
- @docs/modules/catalog/prices/optimal-price.md — итоговая цена со скидками.
- @docs/modules/catalog/architecture/price-selection.md — условия выбора цены.
