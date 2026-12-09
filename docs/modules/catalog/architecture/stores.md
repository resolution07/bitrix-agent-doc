---
title: "Склады, остатки и штрихкоды"
description: "StoreTable, StoreProductTable и StoreBarcodeTable: адрес и тип склада, два уровня остатков, резерв и уникальность штрихкода."
ai_summary: "StoreTable описывает склад: название, адрес, пункт выдачи, отгрузку. StoreProductTable хранит остаток по паре товар-склад с полем QUANTITY_RESERVED, а ProductTable::QUANTITY остается общим остатком. StoreBarcodeTable связывает товар, код и склад."
tags: [bitrix, catalog, stores, stock, barcode]
---

# Склады, остатки и штрихкоды

## Описание

Класс `Bitrix\Catalog\StoreTable` хранит склады. Склад описывает место
хранения или выдачи товара: `TITLE`, `ACTIVE`, обязательный `ADDRESS`,
`DESCRIPTION`, контакты (`PHONE`, `EMAIL`), `SCHEDULE`, координаты `GPS_N`
и `GPS_S`, `SITE_ID`, `CODE`, `SORT`.

Флаги задают роль склада: `ISSUING_CENTER = 'Y'` — пункт выдачи заказов,
`SHIPPING_CENTER = 'Y'` — склад отгрузки, `IS_DEFAULT` — склад по умолчанию.

Остаток на конкретном складе хранит `Bitrix\Catalog\StoreProductTable`:
`STORE_ID`, `PRODUCT_ID`, `AMOUNT`, `QUANTITY_RESERVED`. В каталоге два уровня
остатков: `ProductTable::QUANTITY` — общий остаток товара,
`StoreProductTable::AMOUNT` — остаток на складе. Если складской учет
не используется, достаточно общего остатка; при включенном учете складские
операции должны менять остатки по складам и поддерживать общий остаток
в согласованном состоянии.

Штрихкоды хранит `Bitrix\Catalog\StoreBarcodeTable`: `PRODUCT_ID`, `BARCODE`
(обязателен, уникален, до 100 символов), `STORE_ID`, `ORDER_ID` и служебные
поля. Если у товара `BARCODE_MULTI = 'N'`, один штрихкод относится к товару
как к позиции; при `'Y'` штрихкоды ведутся по предложениям, а количество
штрихкодов в документе должно соответствовать количеству товара в строке.

Состояние складского учета проверяет
`Bitrix\Catalog\Config\State::isUsedInventoryManagement()`.

## Границы

- Покрывает: `StoreTable` с адресом и флагами `ISSUING_CENTER`, `SHIPPING_CENTER`, `IS_DEFAULT`, `StoreProductTable` с `AMOUNT` и `QUANTITY_RESERVED`, `StoreBarcodeTable`.
- Не покрывает: типы складских документов и операции с остатками.
- Документы — `@docs/modules/catalog/architecture/store-documents.md`; остатки — `@docs/modules/catalog/inventory/stock-direct.md`.

## Как выбрать

- Складской учет не используется — достаточно общего остатка `ProductTable::QUANTITY`.
- Складской учет включен — остатки ведут в `StoreProductTable` и документами.

## Параметры

- `StoreTable`: `TITLE`, `ADDRESS`, `ACTIVE`, `ISSUING_CENTER`,
  `SHIPPING_CENTER`, `IS_DEFAULT`, `SITE_ID`.
- `StoreProductTable`: `STORE_ID`, `PRODUCT_ID`, `AMOUNT`,
  `QUANTITY_RESERVED`.
- `StoreBarcodeTable`: `PRODUCT_ID`, `BARCODE`, `STORE_ID`, `ORDER_ID`.

## Пример

```php
$stores = \Bitrix\Catalog\StoreTable::getList([
    'select' => [
        'ID',
        'TITLE',
        'ADDRESS',
        'PHONE',
        'ISSUING_CENTER',
        'SHIPPING_CENTER',
    ],
    'filter' => [
        '=ACTIVE' => 'Y',
    ],
    'order' => [
        'SORT' => 'ASC',
        'ID' => 'ASC',
    ],
])->fetchAll();
```

## Антипаттерны

### ❌ Прямая правка `QUANTITY_RESERVED` при рабочем складском учете
**Почему плохо:** резерв связан с заказом и отгрузкой; ручная запись приводит
к расхождению между складом и заказом.
**Как надо:** снимать резерв документом `TYPE_UNDO_RESERVE`.

### ❌ Штрихкод на родительский товар с предложениями
**Почему плохо:** остаток и партии относятся к предложению, поэтому штрихкод
родителя не найдет продаваемую позицию.
**Как надо:** передавать в `PRODUCT_ID` идентификатор предложения `$offerId`.

### ❌ Один и тот же `BARCODE` для нескольких товаров
**Почему плохо:** поле должно быть уникальным; документы и сканер будут
выбирать неверную позицию.
**Как надо:** генерировать уникальные коды и проверять их перед документом.

## Чек-лист

- [ ] У склада заполнен обязательный `ADDRESS`?
- [ ] Два уровня остатков согласованы: `ProductTable::QUANTITY` и `StoreProductTable::AMOUNT`?
- [ ] `QUANTITY_RESERVED` не меняется прямой записью?
- [ ] `BARCODE` уникален и не длиннее 100 символов?
- [ ] Штрихкод привязан к предложению, если у товара есть варианты?

## Связанные разделы

- @docs/modules/catalog/architecture/store-documents.md — складские документы.
- @docs/modules/catalog/inventory/stores.md — создание складов.
- @docs/modules/catalog/inventory/stock-direct.md — остатки и резервы.
