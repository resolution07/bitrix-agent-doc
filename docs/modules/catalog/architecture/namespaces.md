---
title: "Торговый каталог в ORM: пространства имен"
description: "ORM-классы модуля catalog: товары, цены, типы цен, НДС, единицы измерения, склады, остатки, документы, подписки и дополнительные таблицы."
ai_summary: "Данные каталога доступны через классы Bitrix\\Catalog: ProductTable, PriceTable, GroupTable, VatTable, MeasureTable, StoreTable, StoreProductTable, StoreDocumentTable, SubscribeTable. Карты этих классов статические и не включают свойства инфоблока."
tags: [bitrix, catalog, orm, namespaces, tables]
---

# Торговый каталог в ORM: пространства имен

## Описание

Для работы с данными каталога через ORM используют классы из пространства
имен `Bitrix\Catalog`. Каждый класс соответствует таблице и содержит метод
`getMap()` с описанием полей, типов, связей и правил валидации.

В отличие от инфоблоков, каталог не генерирует отдельные ORM-классы
под каждый товарный инфоблок и не добавляет свойства инфоблока в карту
`ProductTable`: карты каталога статические и описывают фиксированную модель
данных модуля.

Основные классы покрывают товарные параметры, цены и типы цен, НДС, единицы
измерения и коэффициенты, склады, остатки, складские документы и строки
документов, подписки и историю просмотров. Дополнительные классы отвечают
за права, наценки, округление, контрагентов, штрихкоды, партии и файлы
документов.

## Границы

- Покрывает: классы `Bitrix\Catalog` — `ProductTable`, `PriceTable`, `GroupTable`, `VatTable`, `MeasureTable`, `StoreTable`, `StoreProductTable`, `SubscribeTable` и их карты полей.
- Не покрывает: настройки каталога для инфоблока и запись товарных данных.
- Настройки каталога — `@docs/modules/catalog/architecture/catalog-iblock.md`; где хранятся данные — `@docs/modules/catalog/storage-model.md`.

## Как выбрать

- Нужны торговые поля (тип, остаток, НДС) — `ProductTable`.
- Нужны свойства карточки (цвет, бренд) — ORM инфоблоков.

## Параметры

- `CatalogIblockTable` — настройки каталога для инфоблока.
- `ProductTable` — товарные параметры.
- `PriceTable` — цены, `GroupTable` — типы цен.
- `VatTable` — ставки НДС, `MeasureTable` — единицы измерения,
  `MeasureRatioTable` — коэффициенты.
- `StoreTable`, `StoreProductTable` — склады и остатки.
- `StoreDocumentTable`, `StoreDocumentElementTable` — документы и строки.
- `SubscribeTable`, `CatalogViewedProductTable` — подписки и просмотры.
- `GroupAccessTable`, `ExtraTable`, `RoundingTable`, `ContractorTable`,
  `StoreBarcodeTable`, `StoreBatchTable` — дополнительные данные.

## Пример

```php
use Bitrix\Catalog\CatalogIblockTable; // Настройки каталога для инфоблока
use Bitrix\Catalog\ProductTable; // Товарные параметры
use Bitrix\Catalog\PriceTable; // Цены
use Bitrix\Catalog\GroupTable; // Типы цен
use Bitrix\Catalog\VatTable; // Ставки НДС
use Bitrix\Catalog\MeasureTable; // Единицы измерения
use Bitrix\Catalog\MeasureRatioTable; // Коэффициенты единиц измерения
use Bitrix\Catalog\StoreTable; // Склады
use Bitrix\Catalog\StoreProductTable; // Остатки на складах
use Bitrix\Catalog\StoreDocumentTable; // Складские документы
use Bitrix\Catalog\StoreDocumentElementTable; // Строки складских документов
use Bitrix\Catalog\SubscribeTable; // Подписки на появление товара
use Bitrix\Catalog\CatalogViewedProductTable; // История просмотров товаров
```

## Антипаттерны

### ❌ Ожидание свойств инфоблока в карте `ProductTable`
**Почему плохо:** карта каталога статическая; свойства инфоблока в нее
не попадают, и фильтр по `BRAND` вернет неизвестное поле.
**Как надо:** читать свойства через ORM инфоблоков, а торговые данные —
через `ProductTable`.

### ❌ `ProductTable::update()` для записи
**Почему плохо:** прямая запись в таблицу обходит проверки и события модуля,
поэтому доступность и связанные данные могут не пересчитаться.
**Как надо:** `\Bitrix\Catalog\Model\Product::update()`.

## Чек-лист

- [ ] Торговые данные читаются через классы `Bitrix\Catalog\*Table`?
- [ ] Свойства инфоблока не ищутся в карте `ProductTable`?
- [ ] Для записи используется модель, а не `ProductTable::update()`?
- [ ] Модуль `catalog` подключен до обращения к таблицам?

## Связанные разделы

- @docs/modules/catalog/architecture/catalog-iblock.md — настройки каталога.
- @docs/modules/catalog/architecture/products.md — поля товара.
- @docs/modules/catalog/storage-model.md — где хранятся данные.
