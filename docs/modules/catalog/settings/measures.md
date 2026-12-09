---
title: "Единицы измерения и коэффициенты продажи"
description: "Создание единицы через MeasureTable::add, список единиц, единица по умолчанию, назначение MEASURE товару и шаг продажи в MeasureRatioTable."
ai_summary: "Единицу измерения создают через MeasureTable::add с MEASURE_TITLE, SYMBOL, CODE и IS_DEFAULT, назначают товару полем MEASURE. Шаг продажи хранит MeasureRatioTable: при наличии записи обновляют RATIO, иначе создают новую, getCurrentRatio возвращает коэффициент или 1."
tags: [bitrix, catalog, measures, ratio, settings]
---

# Единицы измерения и коэффициенты продажи

## Описание

Единица измерения определяет, в чем продается товар: штуки, килограммы,
литры, метры. Коэффициент продажи задает, кратно какому числу можно заказать
товар: например, упаковка продается кратно 6 штукам.

**Создание единицы.** Используют `\Bitrix\Catalog\MeasureTable::add()`
с полями `MEASURE_TITLE` (название), `SYMBOL` (условное обозначение),
`CODE` (код по международному классификатору, например `796` для упаковки)
и `IS_DEFAULT` (признак единицы по умолчанию). Метод возвращает объект
результата, идентификатор доступен через `$result->getId()`.

**Список единиц** возвращает `MeasureTable::getList()` с `select` и `order`.

**Единица по умолчанию.** Классический метод
`CCatalogMeasure::getDefaultMeasure(true, true)` возвращает единицу
по умолчанию: первый параметр отвечает за использование текущего языка сайта,
второй включает автоматическое создание единицы, если ее нет.

**Назначение товару.** Вызывают `\Bitrix\Catalog\Model\Product::update()`
с полем `MEASURE`.

**Коэффициент.** Хранится в `\Bitrix\Catalog\MeasureRatioTable` и привязан
к товару через `PRODUCT_ID`. Значения: `RATIO = 1` — по одной штуке,
`RATIO = 6` — кратно шести, `RATIO = 0.1` — дробное количество. Перед
созданием проверяют запись по `PRODUCT_ID` с `IS_DEFAULT = 'Y'`: если она есть,
обновляют `RATIO`, иначе создают новую.

## Границы

- Покрывает: `MeasureTable::add()` и `getList()`, единицу по умолчанию `CCatalogMeasure::getDefaultMeasure()`, назначение `MEASURE`, коэффициент в `MeasureRatioTable` и `getCurrentRatio()`.
- Не покрывает: поля НДС и связь единиц с остальными товарными параметрами.
- НДС — `@docs/modules/catalog/settings/vat.md`; поля единиц — `@docs/modules/catalog/architecture/vat-measures.md`.

## Как выбрать

- Коэффициент для товара уже есть — обновляют `RATIO` существующей записи.
- Записи коэффициента нет — создают новую в `MeasureRatioTable`.

## Параметры

- `MeasureTable::add()`: `MEASURE_TITLE`, `SYMBOL`, `CODE`, `IS_DEFAULT`.
- `ProductTable::MEASURE` — единица измерения товара.
- `MeasureRatioTable`: `PRODUCT_ID`, `RATIO`, `IS_DEFAULT`.
- `MeasureRatioTable::getCurrentRatio([$productId])` — текущий коэффициент.
- `CCatalogMeasure::getDefaultMeasure($lang, $create)` — единица по умолчанию.

## Пример

```php
$result = \Bitrix\Catalog\MeasureTable::add([
    'MEASURE_TITLE' => 'Упаковка',
    'SYMBOL'        => 'упак',
    'CODE'          => 796,
    'IS_DEFAULT'    => 'N',
]);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$measureId = (int)$result->getId();
```

```php
$ratios = \Bitrix\Catalog\MeasureRatioTable::getCurrentRatio([$productId]);
$productRatio = $ratios[$productId] ?? 1; // Если коэффициента нет, считаем равным 1
```

## Антипаттерны

### ❌ Дубли коэффициента для товара
**Почему плохо:** у товара появляется несколько записей `RATIO`,
и корзина выбирает шаг продажи непредсказуемо.
**Как надо:** искать запись по `PRODUCT_ID` и `IS_DEFAULT = 'Y'`,
затем обновлять или создавать.

### ❌ `CCatalogMeasure::add()` в новом коде
**Почему плохо:** классический метод устарел; замена — ORM-таблица
с объектом результата.
**Как надо:** `\Bitrix\Catalog\MeasureTable::add()`.

### ❌ Игнорирование `getCurrentRatio()`
**Почему плохо:** при отсутствии коэффициента код может получить `null`
и передать его в расчет количества.
**Как надо:** использовать значение по умолчанию `1`, как возвращает метод.

## Исключения и legacy

- `CCatalogMeasure::add()`, `update()` и `delete()` устарели; замена — `\Bitrix\Catalog\MeasureTable`.

## Чек-лист

- [ ] Единица создана через `MeasureTable::add()`, а не `CCatalogMeasure::add()`?
- [ ] Товару назначен `MEASURE` через `Model\Product::update()`?
- [ ] Запись коэффициента ищется по `PRODUCT_ID` и `IS_DEFAULT = 'Y'`?
- [ ] Для товара нет дублей `RATIO`?
- [ ] При отсутствии коэффициента используется значение `1`?

## Связанные разделы

- @docs/modules/catalog/architecture/vat-measures.md — поля единиц и НДС.
- @docs/modules/catalog/settings/vat.md — настройка НДС.
- @docs/modules/catalog/products/simple-product.md — создание товара.
