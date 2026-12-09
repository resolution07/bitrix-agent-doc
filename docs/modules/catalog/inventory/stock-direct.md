---
title: "Остатки по складам, штрихкоды и партии"
description: "Начальная загрузка через CCatalogStoreProduct, проверка штрихкода, свободный остаток AMOUNT минус QUANTITY_RESERVED, партии StoreBatchTable."
ai_summary: "Прямая запись остатка через CCatalogStoreProduct::Add или UpdateFromForm подходит для начальной загрузки и корректировок. Штрихкод проверяют через StoreBarcodeTable, свободное количество считают как AMOUNT - QUANTITY_RESERVED, партии читают из StoreBatchTable."
tags: [bitrix, catalog, stock, barcode, batches]
---

# Остатки по складам, штрихкоды и партии

## Описание

Способ изменения остатка зависит от режима складского учета. Если учет
выключен, обновляют общий остаток через `\Bitrix\Catalog\Model\Product::update()`.
Для начальной загрузки и служебных операций записывают остаток по складу через
`CCatalogStoreProduct`. Если учет включен и товар движется между складами,
создают и проводят складской документ.

**Прямая запись.** `CCatalogStoreProduct::Add()` принимает `PRODUCT_ID`,
`STORE_ID`, `AMOUNT` и возвращает идентификатор строки остатка или `false`.
Если запись может существовать, используют `UpdateFromForm()`: метод находит
строку по паре `PRODUCT_ID` и `STORE_ID`, обновляет ее или создает новую.
Прямая запись не создает историю движения и не описывает партию поступления.

**Штрихкоды.** Запись в `\Bitrix\Catalog\StoreBarcodeTable` содержит товар,
значение кода и при необходимости склад. Поле `BARCODE` обязательно,
уникально и не длиннее 100 символов. Перед документом проверяют, что код
существует и относится к нужному товару; если `STORE_ID` заполнен, сравнивают
его со складом документа. Штрихкоды строк документа читают через
`StoreDocumentBarcodeTable`.

**Резерв.** Свободное количество в таблице не хранится: его считают как
`AMOUNT - QUANTITY_RESERVED`. Если резерв связан с заказом, не уменьшайте
`QUANTITY_RESERVED` прямой записью — создайте документ `TYPE_UNDO_RESERVE`.

**Партии.** `StoreBatchTable` хранит `ELEMENT_ID`, `STORE_ID`,
`AVAILABLE_AMOUNT`, `PURCHASING_PRICE`, `PURCHASING_CURRENCY`. Связь партий
со строками документов — в `StoreBatchDocumentElementTable`.

## Границы

- Покрывает: прямую запись остатка `CCatalogStoreProduct::Add()` и `UpdateFromForm()`, проверку штрихкода, свободный остаток `AMOUNT - QUANTITY_RESERVED`, `StoreBatchTable`.
- Не покрывает: проведение складских документов и поля складов.
- Документы — `@docs/modules/catalog/inventory/documents.md`; склады — `@docs/modules/catalog/architecture/stores.md`.

## Как выбрать

- Складской учет выключен — общий остаток меняют через `Model\Product::update()`.
- Нужна начальная загрузка или служебная корректировка — прямая запись через `CCatalogStoreProduct`.
- Складской учет включен и товар движется — создают и проводят складской документ.

## Параметры

- `CCatalogStoreProduct::Add()`: `PRODUCT_ID`, `STORE_ID`, `AMOUNT`.
- `CCatalogStoreProduct::UpdateFromForm()` — обновление или создание остатка.
- `StoreProductTable`: `AMOUNT`, `QUANTITY_RESERVED`.
- `StoreBarcodeTable`: `PRODUCT_ID`, `STORE_ID`, `BARCODE`.
- `StoreBatchTable`: `ELEMENT_ID`, `STORE_ID`, `AVAILABLE_AMOUNT`,
  `PURCHASING_PRICE`.

## Пример

```php
$storeProductId = \CCatalogStoreProduct::Add([
    'PRODUCT_ID' => $productId,
    'STORE_ID'   => $storeId,
    'AMOUNT'     => 12,
]);

if (!$storeProductId)
{
    global $APPLICATION;
    $exception = $APPLICATION->GetException();
    $message = $exception ? $exception->GetString() : 'Не удалось записать остаток на складе';

    throw new \RuntimeException($message);
}
```

Свободное количество:

```php
$storeProductRow = \Bitrix\Catalog\StoreProductTable::getList([
    'select' => ['PRODUCT_ID', 'STORE_ID', 'AMOUNT', 'QUANTITY_RESERVED'],
    'filter' => [
        '=PRODUCT_ID' => $productId,
        '=STORE_ID' => $storeId,
    ],
    'limit' => 1,
])->fetch();

$amount = (float)$storeProductRow['AMOUNT'];
$reserved = (float)$storeProductRow['QUANTITY_RESERVED'];
$freeAmount = max(0, $amount - $reserved);
```

## Антипаттерны

### ❌ Прямая запись остатка при рабочем складском учете
**Почему плохо:** нет истории движения и партии, остатки расходятся
с документами и заказами.
**Как надо:** создавать и проводить складской документ.

### ❌ Штрихкод на родительский товар с предложениями
**Почему плохо:** складской остаток и партии относятся к предложению,
поэтому код не найдет продаваемую позицию.
**Как надо:** передавать `PRODUCT_ID` = `$offerId`.

### ❌ Ручное уменьшение `QUANTITY_RESERVED`
**Почему плохо:** резерв связан с заказом и отгрузкой; ручная правка ломает
согласованность.
**Как надо:** документ `TYPE_UNDO_RESERVE`.

## Чек-лист

- [ ] Прямая запись остатка используется только при выключенном складском учете?
- [ ] Свободное количество считается как `AMOUNT - QUANTITY_RESERVED`?
- [ ] `QUANTITY_RESERVED` не уменьшается прямой записью?
- [ ] `BARCODE` уникален и относится к нужному товару?
- [ ] Штрихкод записан на предложение, если у товара есть варианты?

## Связанные разделы

- @docs/modules/catalog/inventory/documents.md — движения товара.
- @docs/modules/catalog/architecture/stores.md — склады и остатки.
- @docs/modules/catalog/prices/availability-stock.md — общий остаток.
