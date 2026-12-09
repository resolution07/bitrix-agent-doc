---
title: "Добавление и изменение товарных позиций"
description: "addToProductRows, updateProductRow и removeFromProductRows: добавление позиции без каталога и с товаром, изменение количества и цены, удаление строки."
ai_summary: "Для точечных изменений используют addToProductRows, updateProductRow и removeFromProductRows. Успех метода означает подготовку данных в памяти, а не запись в CRM. Сохранение выполняет операция фабрики."
tags: [bitrix, crm, product-rows, add, update, remove]
---

# Добавление и изменение товарных позиций

## Описание

Для добавления, точечного изменения и замены набора предусмотрены разные методы. Выберите один подходящий сценарий и затем сохраните элемент. Не запускайте все варианты последовательно как одну инструкцию.

| Метод | Что меняет | Результат |
|---|---|---|
| `addToProductRows($productRow)` | Добавляет новый объект `ProductRow` в коллекцию, сохраняя остальные позиции | `Bitrix\Main\Result` |
| `updateProductRow($rowId, $fields)` | Меняет переданные поля строки с ID `$rowId`, которая уже принадлежит элементу | `Bitrix\Main\Result` |
| `removeFromProductRows($productRow)` | Удаляет из коллекции переданный объект строки | `void` |
| `setProductRowsFromArrays($rows)` | Заменяет набор массивами данных строк с учетом сравнения содержимого позиций | `Bitrix\Main\Result` |
| `setProductRows($rows)` | Заменяет набор массивом объектов `ProductRow` или коллекцией `ProductRowCollection` | `Bitrix\Main\Result` |

Успех метода изменения коллекции означает, что данные подготовлены в памяти. Он не подтверждает запись в CRM или право пользователя на сохранение.

## Границы

- Покрывает: `addToProductRows()`, `updateProductRow()`, `removeFromProductRows()`, `getByPrimary()` и выбор предложения в `PRODUCT_ID`.
- Не покрывает: полную замену набора и расчет цен, скидок и налогов.
- Смежное — `@docs/modules/crm/product-rows/product-rows-replace.md`: полная замена; `@docs/modules/crm/product-rows/product-row-prices.md`: цены.

## Как выбрать

- Если меняется одна строка — `updateProductRow()`; при полном наборе использовать замену.
- Если у товара есть варианты — передавать ID торгового предложения, а не родительского товара.

## Параметры

- `ProductRow::createFromArray($fields)` — новая позиция из массива;
- `addToProductRows($row)` — добавить, сохранив остальные;
- `updateProductRow($rowId, $fields)` — изменить переданные поля существующей строки;
- `removeFromProductRows($row)` — удалить объект строки;
- `getByPrimary($rowId)` — получить строку из коллекции по ID.

Для каталожной позиции передайте в `PRODUCT_ID` ID продаваемого товара. Если у товара есть варианты, выберите ID конкретного торгового предложения: родительский товар и предложение имеют разные ID.

## Пример

Добавьте к сделке позицию «Настройка оборудования» в количестве двух единиц по `150` в валюте сделки. Позиция не связана с каталогом, скидка и налог не заданы.

```php
$productRow = \Bitrix\Crm\ProductRow::createFromArray([
    'PRODUCT_ID' => 0,
    'PRODUCT_NAME' => 'Настройка оборудования',
    'PRICE' => 150.0,
    'QUANTITY' => 2.0,
    'DISCOUNT_TYPE_ID' => \Bitrix\Crm\Discount::PERCENTAGE,
    'DISCOUNT_RATE' => 0.0,
    'TAX_RATE' => null,
    'TAX_INCLUDED' => false,
    'SORT' => 100,
]);

$rowsResult = $item->addToProductRows($productRow);
if (!$rowsResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $rowsResult->getErrorMessages()));
}
```

Изменение количества существующей строки и удаление позиции:

```php
$rowId = 789;
$rowsResult = $item->updateProductRow($rowId, [
    'QUANTITY' => 4.0,
]);
if (!$rowsResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $rowsResult->getErrorMessages()));
}

$productRows = $item->getProductRows();
$productRow = $productRows ? $productRows->getByPrimary($rowId) : null;
if ($productRow === null)
{
    throw new \RuntimeException('Товарная позиция не найдена в элементе');
}

$item->removeFromProductRows($productRow);
```

## Антипаттерны

### ❌ Включение `ID`, `OWNER_ID` и `OWNER_TYPE` в `updateProductRow()`
**Почему плохо:** сценарий меняет условия существующей строки, а не ее принадлежность, и лишние поля могут исказить обработку.
**Как надо:** передавать только изменяемые условия продажи: количество, цену, скидку, налог.

### ❌ Удаление позиции по `PRODUCT_ID`
**Почему плохо:** один товар может быть в нескольких строках, поэтому удалится не та позиция.
**Как надо:** находить строку по `ID` через `getByPrimary()`.

### ❌ Ожидание записи после успеха `addToProductRows()`
**Почему плохо:** метод только подготавливает коллекцию в памяти, и без операции данные не сохранятся.
**Как надо:** запускать `getUpdateOperation($item, $context)->launch()` и проверять `Result`.

## Чек-лист

- [ ] Для изменения строки используется `ID` позиции, а не `PRODUCT_ID`?
- [ ] В `updateProductRow()` не переданы `ID`, `OWNER_ID` и `OWNER_TYPE`?
- [ ] После изменения коллекции запущена операция сохранения?
- [ ] Результат `addToProductRows()` и `updateProductRow()` проверен?
- [ ] Для каталожной позиции выбран ID торгового предложения?

## Связанные разделы

- @docs/modules/crm/product-rows/product-row-prices.md — цены и скидки.
- @docs/modules/crm/product-rows/product-rows-replace.md — полная замена набора.
- @docs/modules/crm/product-rows/product-rows-save-check.md — сохранение и проверка.
