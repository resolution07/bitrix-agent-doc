---
title: "Поля свойств и значений списков"
description: "Таблица PropertyTable: тип, множественность, обязательность, привязка LINK_IBLOCK_ID, пользовательский тип; PropertyEnumerationTable для вариантов списка."
ai_summary: "PropertyTable описывает свойства: PROPERTY_TYPE (S, N, F, L, E, G), MULTIPLE, IS_REQUIRED, LINK_IBLOCK_ID, USER_TYPE и настройки. PropertyEnumerationTable хранит варианты списочных свойств с уникальным XML_ID в рамках свойства."
tags: [bitrix, iblock, properties, fields, enumeration]
---

# Поля свойств и значений списков

## Описание

Класс `Bitrix\Iblock\PropertyTable` определяет дополнительные поля для элементов
и разделов. Свойства расширяют базовую структуру — добавляют цвета к товарам,
файлы к документам, теги к статьям. В таблице хранятся тип свойства,
обязательность, множественность и другие параметры.

Базовый тип задает поле `PROPERTY_TYPE`: `S` — строка, `N` — число, `F` — файл,
`L` — список, `E` — привязка к элементам, `G` — привязка к разделам. Для типов
`E` и `G` поле `LINK_IBLOCK_ID` задает инфоблок, к объектам которого идет
привязка. `MULTIPLE = 'Y'` разрешает несколько значений, `IS_REQUIRED` делает
свойство обязательным при сохранении элемента.

Пользовательский тип задают парой полей: `USER_TYPE` определяет логику
обработки и интерфейс ввода (`HTML`, `DateTime`, `directory`, `map_yandex`),
а `USER_TYPE_SETTINGS` хранит его настройки в виде сериализованного массива.

Класс `Bitrix\Iblock\PropertyEnumerationTable` хранит варианты значений для
свойств типа «Список»: например, варианты цвета или статусы заказа. Поле
`XML_ID` должно быть уникальным в рамках одного свойства — это важно
для импорта.

## Границы

- Покрывает: `PropertyTable` — `PROPERTY_TYPE`, `MULTIPLE`, `IS_REQUIRED`, `LINK_IBLOCK_ID`, `USER_TYPE`, и `PropertyEnumerationTable`.
- Не покрывает: ограничения базовых и пользовательских типов, создание свойств.
- Типы свойств — `@docs/modules/iblocks/architecture/property-types.md`; создание — `@docs/modules/iblocks/api/properties.md`; хранение значений — `@docs/modules/iblocks/storage-versions.md`.

## Как выбрать

- Привязка к элементам — тип `E`; к разделам — тип `G` с `LINK_IBLOCK_ID`.
- Несколько значений — `MULTIPLE = 'Y'`; одно — по умолчанию.
- Нужны варианты списка — `PropertyEnumerationTable` с уникальным `XML_ID`.

## Параметры

- `IBLOCK_ID`, `NAME`, `CODE` — принадлежность, название и символьный код.
- `PROPERTY_TYPE` — базовый тип: `S`, `N`, `F`, `L`, `E`, `G`.
- `MULTIPLE`, `IS_REQUIRED`, `SORT`, `ACTIVE` — поведение свойства.
- `LINK_IBLOCK_ID` — инфоблок привязки для типов `E` и `G`.
- `USER_TYPE`, `USER_TYPE_SETTINGS` — пользовательский тип и его настройки.
- `WITH_DESCRIPTION` — описание у каждого значения (типы `S`, `N`, `F`).
- `SEARCHABLE`, `FILTRABLE` — индексация и фильтрация в админке.
- `PropertyEnumerationTable`: `PROPERTY_ID`, `VALUE`, `DEF`, `SORT`, `XML_ID`.

## Пример

```php
$properties = \Bitrix\Iblock\PropertyTable::getList([
    'select' => ['ID', 'NAME', 'CODE', 'PROPERTY_TYPE', 'MULTIPLE', 'LINK_IBLOCK_ID'],
    'filter' => ['=IBLOCK_ID' => 5, '=ACTIVE' => 'Y'],
    'order' => ['SORT' => 'ASC'],
])->fetchAll();
```

Варианты списочного свойства:

```php
$items = \Bitrix\Iblock\PropertyEnumerationTable::getList([
    'select' => ['ID', 'VALUE', 'XML_ID', 'DEF', 'SORT'],
    'filter' => ['=PROPERTY_ID' => $propertyId],
    'order' => ['SORT' => 'ASC'],
])->fetchAll();
```

## Антипаттерны

### ❌ Свойство без заполненного `CODE`
**Почему плохо:** ORM не видит свойство, `get()`, `set()` и `addTo()`
не работают, свойство отсутствует в карте класса.
**Как надо:** заполнять `CODE` латиницей в верхнем регистре без пробелов.

### ❌ Дубли `XML_ID` в вариантах одного списка
**Почему плохо:** импорт и обмен данными начинают путать значения,
появляются дубли вариантов.
**Как надо:** задавать уникальный `XML_ID` каждому варианту списка.

### ❌ Массив в `DEFAULT_VALUE` простого свойства
**Почему плохо:** для простых типов без `USER_TYPE` значение по умолчанию
должно быть скалярным — массив или объект вызывают ошибку.
**Как надо:** хранить скаляр, а множественные значения задавать через
`MULTIPLE = 'Y'`.

## Чек-лист

- [ ] Заполнен ли `CODE` у каждого свойства?
- [ ] Задан ли `LINK_IBLOCK_ID` для типов `E` и `G`?
- [ ] Уникален ли `XML_ID` у вариантов одного списка?
- [ ] Скалярно ли `DEFAULT_VALUE` у простого свойства без `USER_TYPE`?
- [ ] Задан ли `MULTIPLE = 'Y'`, если нужны несколько значений?

## Связанные разделы

- @docs/modules/iblocks/architecture/property-types.md — типы свойств.
- @docs/modules/iblocks/api/properties.md — создание свойств.
- @docs/modules/iblocks/storage-versions.md — хранение значений.
