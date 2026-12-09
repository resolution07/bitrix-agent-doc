---
title: "Складские документы: создание и проведение"
description: "CCatalogDocs::add для прихода, оприходования, списания, перемещения, возврата и отмены резерва, conductDocument, cancellationDocument и проверка строк."
ai_summary: "Документ создают через CCatalogDocs::add с DOC_TYPE, SITE_ID, RESPONSIBLE_ID и массивом ELEMENT; он остается черновиком до conductDocument. Отмена проведения возвращает остатки через cancellationDocument. Строки проверяют через StoreDocumentElementTable."
tags: [bitrix, catalog, documents, conduct, inventory]
---

# Складские документы: создание и проведение

## Описание

Документ фиксирует основание операции: поступление, списание, перемещение
или другое движение товара. Сценарий состоит из двух шагов: создать документ
как черновик, затем провести его. Только после проведения документ изменит
остатки. Для чтения складов, строк документов и остатков используют
ORM-классы каталога.

Все вызовы `CCatalogDocs::add()` создают черновик и возвращают идентификатор
документа или `false`. Шапка хранит `DOC_TYPE`, `SITE_ID`, `RESPONSIBLE_ID`,
`CONTRACTOR_ID` (для прихода) и `CURRENCY` (если строки содержат закупочную
цену). Строка `ELEMENT` содержит `ELEMENT_ID` (товар или предложение),
`STORE_TO`, `STORE_FROM`, `AMOUNT`, `PURCHASING_PRICE`.

Типы документов: `TYPE_ARRIVAL` — товар поступил на склад,
`TYPE_STORE_ADJUSTMENT` — оприходование без поставщика,
`TYPE_MOVING` — смена склада учета, `TYPE_RETURN` — возврат покупателя,
`TYPE_DEDUCT` — списание, `TYPE_UNDO_RESERVE` — снятие резерва.

`CCatalogDocs::conductDocument($documentId, $responsibleUserId)` применяет
документ к остаткам. Методы проведения и отмены не работают, если складской
учет выключен или магазин работает в режиме внешнего каталога 1С.
`cancellationDocument()` не удаляет документ, а выполняет обратное движение.

## Границы

- Покрывает: `CCatalogDocs::add()`, шапку и строки документа, `conductDocument()`, `cancellationDocument()` и типы `TYPE_*`.
- Не покрывает: полное описание полей документа и прямую запись остатков.
- Поля документа — `@docs/modules/catalog/architecture/store-documents.md`; остатки — `@docs/modules/catalog/inventory/stock-direct.md`.

## Как выбрать

- Товар поступил от поставщика — документ `TYPE_ARRIVAL`.
- Нужно сменить склад учета — документ `TYPE_MOVING`.
- Нужно снять резерв — документ `TYPE_UNDO_RESERVE`.

## Параметры

- `DOC_TYPE` — тип из `StoreDocumentTable::TYPE_*`.
- `SITE_ID`, `RESPONSIBLE_ID`, `CONTRACTOR_ID`, `CURRENCY` — шапка.
- `ELEMENT`: `ELEMENT_ID`, `STORE_FROM`, `STORE_TO`, `AMOUNT`,
  `PURCHASING_PRICE`.
- `conductDocument()`, `cancellationDocument()` — проведение и отмена.

## Пример

```php
$documentId = \CCatalogDocs::add([
    'DOC_TYPE'       => \Bitrix\Catalog\StoreDocumentTable::TYPE_ARRIVAL,
    'SITE_ID'        => 's1',
    'TITLE'          => 'Поступление товара',
    'CURRENCY'       => 'RUB',
    'CONTRACTOR_ID'  => $contractorId, // идентификатор поставщика приходного документа
    'RESPONSIBLE_ID' => $responsibleUserId, // идентификатор ответственного за документ
    'ELEMENT'        => [
        [
            'ELEMENT_ID'       => $productId,
            'STORE_TO'         => $storeId,
            'AMOUNT'           => 10, // количество товара
            'PURCHASING_PRICE' => 900, // закупочная цена
        ],
    ],
]);
```

```php
$conducted = \CCatalogDocs::conductDocument($documentId, $responsibleUserId);

if (!$conducted)
{
    global $APPLICATION;
    $exception = $APPLICATION->GetException();
    $message = $exception ? $exception->GetString() : 'Не удалось провести документ';

    throw new \RuntimeException($message);
}
```

## Антипаттерны

### ❌ Изменение остатков без проведения документа
**Почему плохо:** черновик не влияет на остатки, а прямая правка не сохраняет
историю движения.
**Как надо:** создавать документ и вызывать `conductDocument()`.

### ❌ Удаление проведенного документа
**Почему плохо:** документ уже изменил остатки; удаление нарушает историю
и согласованность склада.
**Как надо:** `cancellationDocument()`, затем при необходимости новый документ.

### ❌ Работа без `RESPONSIBLE_ID`
**Почему плохо:** метод проверяет обязательные поля шапки и вернет `false`,
а документ не создастся.
**Как надо:** передавать ответственного пользователя и использовать его же
при проведении.

## Чек-лист

- [ ] Документ создается как черновик и затем проводится `conductDocument()`?
- [ ] `RESPONSIBLE_ID` передан и при создании, и при проведении?
- [ ] Отмена выполняется через `cancellationDocument()`, а не удалением?
- [ ] Проведение не вызывается при выключенном складском учете?
- [ ] Строки документа проверены после создания?

## Связанные разделы

- @docs/modules/catalog/architecture/store-documents.md — поля и типы.
- @docs/modules/catalog/inventory/stores.md — склады и поставщики.
- @docs/modules/catalog/inventory/stock-direct.md — резерв и партии.
