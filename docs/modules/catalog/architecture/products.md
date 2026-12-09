---
title: "Товарные параметры ProductTable"
description: "Все поля ProductTable: количество и учет остатков, доступность, НДС, вес и габариты, регулярные платежи, штрихкоды и константы TYPE_*."
ai_summary: "ProductTable хранит торговую часть элемента: ID совпадает с ID элемента, TYPE задает роль записи, QUANTITY и QUANTITY_TRACE — остаток и учет, CAN_BUY_ZERO, NEGATIVE_AMOUNT_TRACE и AVAILABLE — правила покупки. Константы TYPE_PRODUCT…TYPE_SERVICE задают тип."
tags: [bitrix, catalog, producttable, fields, types]
---

# Товарные параметры ProductTable

## Описание

Класс `Bitrix\Catalog\ProductTable` хранит товарную часть элемента инфоблока:
тип, количество, правила учета остатков, доступность, НДС, вес, габариты
и единицу измерения. Поле `ID` совпадает с `ID` элемента инфоблока.

Значение `D` в полях `QUANTITY_TRACE`, `CAN_BUY_ZERO`, `NEGATIVE_AMOUNT_TRACE`
и `SUBSCRIBE` означает «использовать настройку модуля». Если у товара еще нет
предложений, модуль может использовать тип `TYPE_EMPTY_SKU`; когда предложения
появляются, родитель получает `TYPE_SKU`, а элементы инфоблока предложений —
`TYPE_OFFER`.

## Границы

- Покрывает: поля `ProductTable` — `QUANTITY`, `QUANTITY_TRACE`, `CAN_BUY_ZERO`, `AVAILABLE`, `VAT_ID`, `VAT_INCLUDED`, вес, габариты, `MEASURE`, константы `TYPE_*`.
- Не покрывает: расчет доступности и пересчет торговых предложений.
- Доступность — `@docs/modules/catalog/architecture/availability.md`; предложения — `@docs/modules/catalog/architecture/offers.md`.

## Как выбрать

- Товар без вариантов — `TYPE_PRODUCT`.
- Товар с вариантами — `TYPE_SKU` для родителя и `TYPE_OFFER` для предложений.
- Продается работа или цифровой результат — `TYPE_SERVICE`.

## Параметры

| Поле | Тип данных | Описание |
|---|---|---|
| `ID`* | int | Идентификатор товара. Совпадает с `ID` элемента инфоблока |
| `QUANTITY` | float | Общее количество товара. Значение по умолчанию — `0` |
| `QUANTITY_TRACE` | enum | Управляет учетом количества: `Y` — учитывать остаток, `N` — не учитывать, `D` — брать значение из настроек модуля. По умолчанию `D` |
| `CAN_BUY_ZERO` | enum | Разрешает покупку при нулевом или отрицательном остатке: `Y`, `N`, `D`. По умолчанию `D` |
| `NEGATIVE_AMOUNT_TRACE` | enum | Управляет разрешением отрицательного остатка: `Y`, `N`, `D`. По умолчанию `D` |
| `QUANTITY_RESERVED` | float | Зарезервированное количество товара |
| `TIMESTAMP_X` | datetime | Дата и время последнего изменения товарной записи |
| `PRICE_TYPE` | enum | Тип оплаты: `S` — разовая, `R` — регулярная, `T` — пробный период. По умолчанию `S` |
| `RECUR_SCHEME_LENGTH` | int | Длина периода регулярной оплаты или пробного периода. По умолчанию `0` |
| `RECUR_SCHEME_TYPE` | enum | Единица периода: `H` — час, `D` — день, `W` — неделя, `M` — месяц, `Q` — квартал, `S` — полугодие, `Y` — год. По умолчанию `D` |
| `TRIAL_PRICE_ID` | int | Идентификатор товара для пробного периода |
| `WITHOUT_ORDER` | bool | Товар без оформления заказа: `Y`/`N`. По умолчанию `N` |
| `SELECT_BEST_PRICE` | bool | Выбор лучшей цены: `Y`/`N`. По умолчанию `Y` |
| `SUBSCRIBE` | enum | Подписка на появление: `Y`, `N`, `D`. По умолчанию `D` |
| `AVAILABLE` | bool | Доступность товара для покупки: `Y`/`N` |
| `TYPE` | enum | Тип товарной записи. Константы `ProductTable::TYPE_*` |
| `VAT_ID` | int | Идентификатор ставки НДС |
| `VAT_INCLUDED` | bool | НДС включен в цену: `Y`/`N`. По умолчанию `N` |
| `TMP_ID` | string(40) | Временный идентификатор служебных сценариев импорта |
| `WEIGHT` | float | Вес товара. По умолчанию `0` |
| `BARCODE_MULTI` | bool | Несколько штрихкодов у товара: `Y`/`N`. По умолчанию `N` |
| `WIDTH`, `LENGTH`, `HEIGHT` | float | Габариты товара |
| `MEASURE` | int | Идентификатор единицы измерения из `MeasureTable` |
| `PURCHASING_PRICE` | float | Закупочная цена |
| `PURCHASING_CURRENCY` | string(3) | Валюта закупочной цены |
| `BUNDLE` | bool | Признак комплекта: `Y`/`N` |

Константы типа: `TYPE_PRODUCT` = `1`, `TYPE_SET` = `2`, `TYPE_SKU` = `3`,
`TYPE_OFFER` = `4`, `TYPE_FREE_OFFER` = `5`, `TYPE_EMPTY_SKU` = `6`,
`TYPE_SERVICE` = `7`.

## Пример

```php
$product = \Bitrix\Catalog\ProductTable::getList([
    'select' => ['ID', 'TYPE', 'QUANTITY', 'AVAILABLE', 'MEASURE', 'VAT_ID'],
    'filter' => ['=ID' => $productId],
    'limit' => 1,
])->fetch();
```

## Антипаттерны

### ❌ `ProductTable::update()` вместо модели
**Почему плохо:** прямая запись не вызывает события модуля и может не
пересчитать доступность и связанные данные предложений.
**Как надо:** `\Bitrix\Catalog\Model\Product::update()`.

### ❌ Ручная установка `AVAILABLE`
**Почему плохо:** флаг рассчитывается по `QUANTITY`, `QUANTITY_TRACE`
и `CAN_BUY_ZERO`; ручное значение разойдется с остатком.
**Как надо:** менять остаток и правила учета, доступность оставлять расчету.

## Чек-лист

- [ ] `ID` товарной записи совпадает с `ID` элемента инфоблока?
- [ ] `TYPE` соответствует роли записи: товар, родитель, предложение или услуга?
- [ ] `AVAILABLE` не задается вручную?
- [ ] Значение `D` заменено явным `Y` или `N` там, где нужно фиксированное поведение?
- [ ] НДС задан через `VAT_ID` и `VAT_INCLUDED`, а не текстом в цене?

## Связанные разделы

- @docs/modules/catalog/architecture/availability.md — расчет доступности.
- @docs/modules/catalog/architecture/offers.md — типы предложений.
- @docs/modules/catalog/products/simple-product.md — создание товара.
