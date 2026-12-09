---
title: "НДС, единицы измерения и коэффициенты"
description: "VatTable и поля VAT_ID/VAT_INCLUDED, MeasureTable с кодом и обозначением, MeasureRatioTable с шагом продажи и getCurrentRatio."
ai_summary: "НДС хранится в VatTable, товар ссылается на ставку через VAT_ID, а VAT_INCLUDED показывает включение в цену. Единицы измерения лежат в MeasureTable и назначаются полем MEASURE, шаг продажи задает MeasureRatioTable, getCurrentRatio возвращает коэффициент или 1."
tags: [bitrix, catalog, vat, measures, ratio]
---

# НДС, единицы измерения и коэффициенты

## Описание

**НДС** не хранится в строке цены. Ставка хранится в `Bitrix\Catalog\VatTable`,
а в записи товара есть два поля: `VAT_ID` — идентификатор ставки и
`VAT_INCLUDED` — признак того, входит ли НДС в цену. Если `VAT_INCLUDED = 'Y'`,
система считает, что цена уже включает НДС; если `'N'` — добавляет НДС
к цене при расчете.

Поля ставки: `ACTIVE`, `SORT`, `NAME`, `RATE` (процент), `EXCLUDE_VAT`
(системная ставка для исключения НДС, при `Y` поле `RATE` хранится как `NULL`)
и `XML_ID`.

**Единицы измерения** хранит `Bitrix\Catalog\MeasureTable`: `CODE` (код
по классификатору), `MEASURE_TITLE` (полное название), `SYMBOL` (краткое
обозначение), `SYMBOL_INTL`, `SYMBOL_LETTER_INTL` и `IS_DEFAULT`. Товар
ссылается на единицу через поле `MEASURE`.

**Коэффициенты** хранит `Bitrix\Catalog\MeasureRatioTable`: `PRODUCT_ID`,
`RATIO` и `IS_DEFAULT`. Коэффициент задает кратность продажи: `1` — по одной
штуке, `6` — кратно шести, `0.1` — дробное количество. Метод
`getCurrentRatio()` возвращает коэффициент по умолчанию, а если он не найден,
использует `1`.

## Границы

- Покрывает: `VatTable` и поля `VAT_ID`, `VAT_INCLUDED`, `MeasureTable`, `MeasureRatioTable` и метод `getCurrentRatio()`.
- Не покрывает: создание ставок НДС и назначение единиц измерения товару.
- Настройка НДС — `@docs/modules/catalog/settings/vat.md`; единицы — `@docs/modules/catalog/settings/measures.md`.

## Как выбрать

- НДС уже включен в цену — `VAT_INCLUDED = 'Y'`.
- НДС начисляется сверх цены — `VAT_INCLUDED = 'N'`.

## Параметры

- `VatTable`: `ACTIVE`, `NAME`, `RATE`, `SORT`, `EXCLUDE_VAT`.
- `ProductTable::VAT_ID`, `ProductTable::VAT_INCLUDED` — НДС товара.
- `MeasureTable`: `CODE`, `MEASURE_TITLE`, `SYMBOL`, `IS_DEFAULT`.
- `MeasureRatioTable`: `PRODUCT_ID`, `RATIO`, `IS_DEFAULT`.
- `MeasureRatioTable::getCurrentRatio([$productId])` — текущий коэффициент.

## Пример

```php
$result = \Bitrix\Catalog\Model\Vat::add([
    'ACTIVE' => 'Y',
    'NAME'   => 'НДС 10%',
    'RATE'   => 10,
    'SORT'   => 100,
]);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$vatId = $result->getId();
```

```php
$result = \Bitrix\Catalog\MeasureTable::add([
    'MEASURE_TITLE' => 'Упаковка',
    'SYMBOL'        => 'упак',
    'CODE'          => 796,
    'IS_DEFAULT'    => 'N',
]);
```

## Антипаттерны

### ❌ Ставка НДС в свойстве или в тексте цены
**Почему плохо:** расчет налога, счета и печатные формы читают `VatTable`
и `VAT_ID`, поэтому ставка из свойства не применяется.
**Как надо:** создавать ставку в `VatTable` и назначать `VAT_ID` через
`Product::update()`.

### ❌ `CCatalogVat::Add()` в новом коде
**Почему плохо:** классические методы `CCatalogVat::Add()`, `Update()`
и `Delete()` устарели и не дают объект результата с ошибками.
**Как надо:** `\Bitrix\Catalog\Model\Vat::add()`.

### ❌ Игнорирование коэффициента продажи
**Почему плохо:** покупатель сможет заказать 5 штук товара, который продается
кратно 6, и корзина получит некорректное количество.
**Как надо:** задавать `RATIO` в `MeasureRatioTable` и проверять его через
`getCurrentRatio()`.

## Исключения и legacy

- `CCatalogVat::Add()`, `Update()` и `Delete()` устарели; в новом коде используют `\Bitrix\Catalog\Model\Vat`.

## Чек-лист

- [ ] Ставка НДС хранится в `VatTable`, а не в свойстве инфоблока?
- [ ] `VAT_INCLUDED` задан явно, если цена уже с НДС?
- [ ] Единица измерения назначена товару полем `MEASURE`?
- [ ] Для одного `PRODUCT_ID` нет дублей `RATIO`?
- [ ] Коэффициент читается через `getCurrentRatio()` с запасным значением `1`?

## Связанные разделы

- @docs/modules/catalog/settings/vat.md — настройка НДС.
- @docs/modules/catalog/settings/measures.md — единицы и коэффициенты.
- @docs/modules/catalog/architecture/products.md — поля товара.
