---
title: "Складские документы и их типы"
description: "StoreDocumentTable и StoreDocumentElementTable: типы прихода, оприходования, перемещения, возврата, списания и отмены резерва, статусы и строки документа."
ai_summary: "Документ фиксирует операцию складского учета: тип в DOC_TYPE, статус в STATUS, отмену в WAS_CANCELLED, строки — в StoreDocumentElementTable с ELEMENT_ID, STORE_FROM, STORE_TO и AMOUNT. Остатки меняются только после проведения документа."
tags: [bitrix, catalog, documents, inventory, store]
---

# Складские документы и их типы

## Описание

Складской учет работает с документами. Документ фиксирует операцию: приход,
оприходование, перемещение, возврат, списание или отмену резерва.

1. Документ создается в `StoreDocumentTable` и получает тип операции в поле
   `DOC_TYPE`.
2. Товары документа добавляются строками через `StoreDocumentElementTable`.
3. В строке указывают товар, количество, склад-источник `STORE_FROM`
   и склад-получатель `STORE_TO`, если они нужны для типа операции.
4. После проведения документа модуль меняет складские остатки и фиксирует
   статус.

Пока документ не проведен, он хранит планируемую операцию. Поле `STATUS`
показывает, проведен ли документ, а `WAS_CANCELLED` — был ли он отменен.
Для фильтрации используют константы `STATUS_CONDUCTED`, `STATUS_DRAFT`
и `STATUS_CANCELLED`.

Шапка документа хранит `TITLE`, `DOC_TYPE`, `DOC_NUMBER`, `SITE_ID`,
`CONTRACTOR_ID`, `RESPONSIBLE_ID`, `CURRENCY`, `STATUS`, `WAS_CANCELLED`,
`DATE_STATUS`, `DATE_DOCUMENT`, `TOTAL`, `COMMENTARY` и даты заказа
и получения товаров.

Строка документа: `DOC_ID`, `ELEMENT_ID`, `STORE_FROM`, `STORE_TO`, `AMOUNT`,
`PURCHASING_PRICE`, `BASE_PRICE`, `BASE_PRICE_EXTRA`,
`BASE_PRICE_EXTRA_RATE`, `COMMENT`.

Типы документов: `TYPE_ARRIVAL` (`A`), `TYPE_STORE_ADJUSTMENT` (`S`),
`TYPE_MOVING` (`M`), `TYPE_RETURN` (`R`), `TYPE_DEDUCT` (`D`),
`TYPE_UNDO_RESERVE` (`U`).

## Границы

- Покрывает: `StoreDocumentTable` и `StoreDocumentElementTable` — типы `TYPE_*`, статусы `STATUS_*`, `WAS_CANCELLED`, поля шапки и строки документа.
- Не покрывает: порядок создания и проведения документа, остатки по складам.
- Создание документа — `@docs/modules/catalog/inventory/documents.md`; склады — `@docs/modules/catalog/architecture/stores.md`.

## Параметры

- `DOC_TYPE` — тип операции из констант `StoreDocumentTable::TYPE_*`.
- `STATUS`, `WAS_CANCELLED` — проведение и отмена.
- `RESPONSIBLE_ID`, `CONTRACTOR_ID`, `CURRENCY` — шапка документа.
- `ELEMENT_ID`, `STORE_FROM`, `STORE_TO`, `AMOUNT` — строка документа.

## Пример

```php
$documentRows = \Bitrix\Catalog\StoreDocumentElementTable::getList([
    'select' => ['DOC_ID', 'ELEMENT_ID', 'STORE_FROM', 'STORE_TO', 'AMOUNT'],
    'filter' => ['=DOC_ID' => $documentId],
])->fetchAll();
```

## Антипаттерны

### ❌ Изменение остатков без документа при рабочем складском учете
**Почему плохо:** система не сохранит движение товара, остатки разойдутся
с историей и заказами.
**Как надо:** создавать и проводить документ через `\CCatalogDocs::add()`
и `conductDocument()`.

### ❌ Правка проведенного документа
**Почему плохо:** проведенный документ уже изменил остатки; правка нарушает
согласованность истории.
**Как надо:** отменить проведение `cancellationDocument()` и создать
корректный документ.

### ❌ Игнорирование ошибок строк `ELEMENT`
**Почему плохо:** ошибка сохранения отдельной строки не меняет результат
`add()`, поэтому документ создастся неполным.
**Как надо:** после создания получать строки через
`StoreDocumentElementTable::getList()` и проверять состав.

## Чек-лист

- [ ] `DOC_TYPE` задан константой `StoreDocumentTable::TYPE_*`?
- [ ] Остатки меняются только после проведения документа?
- [ ] Проведенный документ не правится, а отменяется?
- [ ] Строки после создания проверяются через `StoreDocumentElementTable::getList()`?
- [ ] Для перемещения заполнены `STORE_FROM` и `STORE_TO`?

## Связанные разделы

- @docs/modules/catalog/inventory/documents.md — создание и проведение.
- @docs/modules/catalog/architecture/stores.md — склады и остатки.
- @docs/modules/catalog/inventory/stock-direct.md — начальные остатки.
