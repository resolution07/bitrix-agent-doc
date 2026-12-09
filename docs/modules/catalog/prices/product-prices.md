---
title: "Чтение и обновление цен товара"
description: "PriceTable::getList для всех цен товара, поиск записи по PRODUCT_ID и CATALOG_GROUP_ID, обновление через Model\\Price::update без дублей."
ai_summary: "Все цены товара читают через PriceTable::getList с фильтром по PRODUCT_ID. Перед изменением ищут запись по паре PRODUCT_ID и CATALOG_GROUP_ID: если она есть — обновляют через Model\\Price::update, если нет — создают через add. Это защищает от дублей."
tags: [bitrix, catalog, prices, update, price-table]
---

# Чтение и обновление цен товара

## Описание

Цены товаров хранятся в отдельной таблице и привязаны к типу цены. Один товар
может содержать розничную, оптовую и валютную цены одновременно.

**Чтение.** Все цены товара возвращает `\Bitrix\Catalog\PriceTable::getList()`
с `select` (поля цены), `filter` по `=PRODUCT_ID` и `order`
(например, по `CATALOG_GROUP_ID`). `fetchAll()` возвращает массив строк:
каждая строка — отдельная цена с типом, суммой и валютой. Элементов столько,
сколько типов цен настроено для товара.

**Обновление без дублей.** Сначала ищут цену по паре `PRODUCT_ID`
и `CATALOG_GROUP_ID` через `Model\Price::getList()`. Если запись существует,
вызывают `Model\Price::update()` с идентификатором записи и полями `PRICE`
и `CURRENCY`. Если записи нет — создают новую через `Model\Price::add()`
с `PRODUCT_ID`, `CATALOG_GROUP_ID`, `PRICE`, `CURRENCY`. Такой порядок
защищает от дублей цен.

Не используйте `PRICE_SCALE` как исходную цену: при добавлении и изменении
цены передают `PRICE` и `CURRENCY`, а система пересчитывает `PRICE_SCALE`
по валюте и текущему курсу.

Если в проекте меняются курсы валют, проверяют, что зависимые цены
и сортировка по цене пересчитались корректно.

## Границы

- Покрывает: чтение всех цен `PriceTable::getList()`, поиск по `PRODUCT_ID` и `CATALOG_GROUP_ID`, обновление через `Model\Price::update()` и создание через `add()` без дублей.
- Не покрывает: диапазонные цены, округление и итоговую цену со скидками.
- Диапазонные цены — `@docs/modules/catalog/prices/quantity-prices.md`; итоговая цена — `@docs/modules/catalog/prices/optimal-price.md`.

## Как выбрать

- Цена для пары товар и тип уже есть — `Model\Price::update()`.
- Записи цены нет — `Model\Price::add()`.

## Параметры

- `PriceTable::getList()`: `select`, `filter` по `=PRODUCT_ID`, `order`.
- `Model\Price::getList()`: поиск по `PRODUCT_ID` и `CATALOG_GROUP_ID`.
- `Model\Price::update($priceId, ['PRICE' => ..., 'CURRENCY' => ...])`.
- `Model\Price::add(['PRODUCT_ID', 'CATALOG_GROUP_ID', 'PRICE', 'CURRENCY'])`.

## Пример

```php
$prices = \Bitrix\Catalog\PriceTable::getList([
    'select' => [
        'ID',
        'PRODUCT_ID',
        'CATALOG_GROUP_ID',
        'PRICE',
        'CURRENCY',
    ],
    'filter' => [
        '=PRODUCT_ID' => $productId,
    ],
    'order' => [
        'CATALOG_GROUP_ID' => 'ASC',
    ],
])->fetchAll();
```

```php
$price = \Bitrix\Catalog\Model\Price::getList([
    'select' => ['ID'],
    'filter' => [
        '=PRODUCT_ID' => $productId,
        '=CATALOG_GROUP_ID' => $basePriceTypeId,
    ],
])->fetch();

if ($price)
{
    $result = \Bitrix\Catalog\Model\Price::update((int)$price['ID'], [
        'PRICE'    => 1350.00,
        'CURRENCY' => 'RUB',
    ]);
}
else
{
    $result = \Bitrix\Catalog\Model\Price::add([
        'PRODUCT_ID'       => $productId,
        'CATALOG_GROUP_ID' => $basePriceTypeId,
        'PRICE'            => 1350.00,
        'CURRENCY'         => 'RUB',
    ]);
}
```

## Антипаттерны

### ❌ `PriceTable::update()` для изменения цены
**Почему плохо:** прямая запись в таблицу не пересчитывает `PRICE_SCALE`
и связанные данные предложений.
**Как надо:** `\Bitrix\Catalog\Model\Price::update()`.

### ❌ Создание цены без проверки существующей
**Почему плохо:** для одной пары товар и тип цены появляется дубль,
и расчет может выбрать устаревшую запись.
**Как надо:** сначала искать цену через `Model\Price::getList()`.

### ❌ Цена в валюте без пересчета
**Почему плохо:** сортировка и сравнение идут по `PRICE_SCALE`; при смене
курса данные разойдутся.
**Как надо:** менять цену через API каталога и следить за пересчетом.

## Чек-лист

- [ ] Перед изменением цена ищется по `PRODUCT_ID` и `CATALOG_GROUP_ID`?
- [ ] Существующая запись обновляется, а не дублируется?
- [ ] Изменение идет через `Model\Price`, а не `PriceTable::update()`?
- [ ] Передаются `PRICE` и `CURRENCY`, а не `PRICE_SCALE`?
- [ ] Результат `add()` или `update()` проверяется?

## Связанные разделы

- @docs/modules/catalog/prices/quantity-prices.md — диапазонные цены.
- @docs/modules/catalog/architecture/prices.md — поля цен.
- @docs/modules/catalog/prices/optimal-price.md — итоговая цена.
