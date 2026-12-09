---
title: "Цены товаров и типы цен"
description: "PriceTable и GroupTable: поля цены, валюта, диапазоны количества, PRICE_SCALE, базовый тип цены и флаг BASE."
ai_summary: "PriceTable хранит цены товаров и предложений: PRODUCT_ID, CATALOG_GROUP_ID, PRICE, CURRENCY, диапазон QUANTITY_FROM–QUANTITY_TO и PRICE_SCALE. GroupTable описывает типы цен, один из которых базовый (BASE = Y) и возвращается GroupTable::getBasePriceType()."
tags: [bitrix, catalog, prices, price-types, grouptable]
---

# Цены товаров и типы цен

## Описание

Класс `Bitrix\Catalog\PriceTable` хранит цены товаров и торговых предложений.
Одна запись цены относится к товару или предложению, типу цены и валюте.

Поля цены: `PRODUCT_ID` (совпадает с `ID` элемента инфоблока и `ID` товарной
записи), `CATALOG_GROUP_ID` (тип цены из `GroupTable`), `PRICE`, `CURRENCY`,
`EXTRA_ID` (наценка из `ExtraTable`), `QUANTITY_FROM` и `QUANTITY_TO` (границы
диапазонной цены), `TMP_ID` (служебный идентификатор импорта) и `PRICE_SCALE`
(цена в базовой валюте для внутренних расчетов и сортировки).

Класс `Bitrix\Catalog\GroupTable` хранит типы цен: `ID`, `NAME`, `BASE`,
`SORT`, `XML_ID`, а также служебные поля создания и изменения. Поле `BASE = 'Y'`
отмечает базовый тип цены. В торговом каталоге только один тип цены может быть
базовым; он всегда есть в системе и его нельзя удалить. Для дополнительных
типов цен указывают `BASE = 'N'`.

Метод `GroupTable::getBasePriceType()` возвращает базовый тип цены, если он есть.
Его идентификатор из поля `ID` передают в `CATALOG_GROUP_ID` при добавлении
цены товару.

Не используйте `PRICE_SCALE` как исходную цену товара: при добавлении
и изменении цены API пересчитывает его по `PRICE`, `CURRENCY` и текущему курсу
валюты, если значение не передано явно.

## Границы

- Покрывает: поля `PriceTable` (`PRODUCT_ID`, `CATALOG_GROUP_ID`, `PRICE`, `CURRENCY`, `QUANTITY_FROM`, `QUANTITY_TO`, `PRICE_SCALE`) и поля `GroupTable`, базовый тип цены.
- Не покрывает: права на типы цен и порядок создания типа цены.
- Выбор цены — `@docs/modules/catalog/architecture/price-selection.md`; создание типов — `@docs/modules/catalog/settings/price-types.md`.

## Параметры

- `PRODUCT_ID`, `CATALOG_GROUP_ID`, `PRICE`, `CURRENCY` — основные поля цены.
- `QUANTITY_FROM`, `QUANTITY_TO` — границы диапазона количества.
- `PRICE_SCALE` — цена в базовой валюте, служебное поле.
- `BASE` — флаг базового типа цены в `GroupTable`.
- `GroupTable::getBasePriceType()` — базовый тип цены.

## Пример

```php
$basePriceType = \Bitrix\Catalog\GroupTable::getBasePriceType();

if (!$basePriceType)
{
    throw new \RuntimeException('Базовый тип цен не найден');
}

$basePriceTypeId = (int)$basePriceType['ID'];
```

```php
$prices = \Bitrix\Catalog\PriceTable::getList([
    'select' => ['ID', 'PRODUCT_ID', 'CATALOG_GROUP_ID', 'PRICE', 'CURRENCY'],
    'filter' => ['=PRODUCT_ID' => $productId],
    'order' => ['CATALOG_GROUP_ID' => 'ASC'],
])->fetchAll();
```

## Антипаттерны

### ❌ `PRICE_SCALE` как источник цены
**Почему плохо:** это служебное значение в базовой валюте; система
пересчитывает его сама, и ручная запись расходится с `PRICE` и курсом.
**Как надо:** передавать `PRICE` и `CURRENCY`, а `PRICE_SCALE` оставлять расчету.

### ❌ Несколько базовых типов цен
**Почему плохо:** базовый тип один и используется для пересчета зависимых цен
и округления; второй базовый тип ломает расчет.
**Как надо:** для дополнительных типов указывать `BASE = 'N'`.

### ❌ Цена на родительском товаре с предложениями
**Почему плохо:** покупатель выбирает предложение, и цена родителя
не участвует в расчете.
**Как надо:** хранить цену у конкретного предложения (`PRODUCT_ID = $offerId`).

## Чек-лист

- [ ] Цена записана с существующим `CATALOG_GROUP_ID`?
- [ ] `PRICE_SCALE` не передается как исходная цена?
- [ ] Базовый тип цены один, у остальных `BASE = 'N'`?
- [ ] Цена предложения хранится с `PRODUCT_ID` предложения?
- [ ] `PRICE` и `CURRENCY` переданы явно?

## Связанные разделы

- @docs/modules/catalog/architecture/price-selection.md — выбор цены и права.
- @docs/modules/catalog/settings/price-types.md — создание типов цен.
- @docs/modules/catalog/prices/product-prices.md — работа с ценами.
