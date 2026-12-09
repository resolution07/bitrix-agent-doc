---
title: "Создание свойств инфоблока через API"
description: "CIBlockProperty::Add для строк, файлов, списков и пользовательских типов, варианты списка через CIBlockPropertyEnum, ограничения VERSION = 2."
ai_summary: "Свойства создают классическим API: CIBlockProperty::Add с обязательным CODE, PROPERTY_TYPE и MULTIPLE. Варианты списка добавляют через CIBlockPropertyEnum::Add с уникальным XML_ID. Для инфоблоков 2.0 методы PropertyTable::add/update/delete не работают."
tags: [bitrix, iblock, properties, ciblockproperty, api]
---

# Создание свойств инфоблока через API

## Описание

Чтобы работать со свойствами, используют методы классического API:
`CIBlockProperty::Add`, `CIBlockProperty::Update`, `CIBlockProperty::Delete`.
Эти методы работают корректно с обеими версиями инфоблоков. ORM-методы
`PropertyTable::add`, `PropertyTable::update`, `PropertyTable::delete` можно
использовать только для инфоблоков 1.0.

Для всех свойств обязательно заполняют параметр `CODE`. Без него ORM не увидит
свойство, и методы `get()`, `set()`, `addTo()` не будут работать.

Порядок добавления свойства: создают экземпляр `CIBlockProperty`, затем
в `Add()` передают `IBLOCK_ID`, `NAME`, `CODE` (латиница в верхнем регистре
без пробелов), `PROPERTY_TYPE` и `MULTIPLE`.

Для свойства типа «Список» сначала вызывают `CIBlockProperty::Add()`
с `'PROPERTY_TYPE' => 'L'`, затем добавляют варианты через
`CIBlockPropertyEnum::Add()`. Уникальные `XML_ID` обязательны, чтобы избежать
дублей.

Пользовательский тип задают двумя параметрами: `PROPERTY_TYPE` определяет тип
поля (строка или список), а `USER_TYPE` — способ редактирования. Настройки
передают в `USER_TYPE_SETTINGS`, например имя таблицы highload-блока
для `directory`.

## Границы

- Покрывает: `CIBlockProperty::Add()` для строк, файлов, списков, привязок и пользовательских типов, варианты через `CIBlockPropertyEnum`.
- Не покрывает: чтение полей свойств и версии хранения значений.
- Поля свойств — `@docs/modules/iblocks/architecture/fields-property.md`; типы — `@docs/modules/iblocks/architecture/property-types.md`; ограничения версий — `@docs/modules/iblocks/storage-versions.md`.

## Как выбрать

- Инфоблок 1.0 — допустим `PropertyTable::add()`; 2.0 — только `CIBlockProperty::Add()`.
- Список — `CIBlockProperty::Add()` с `PROPERTY_TYPE => 'L'`, затем `CIBlockPropertyEnum::Add()`.
- Пользовательский тип — базовый `PROPERTY_TYPE` плюс `USER_TYPE` и настройки.

## Параметры

- `IBLOCK_ID` — идентификатор инфоблока.
- `NAME` — название свойства для интерфейса.
- `CODE` — символьный код, латиница в верхнем регистре.
- `PROPERTY_TYPE` — `S`, `N`, `F`, `L`, `E`, `G`.
- `MULTIPLE` — `Y` для нескольких значений.
- `USER_TYPE`, `USER_TYPE_SETTINGS` — пользовательский тип и настройки.
- `CIBlockPropertyEnum`: `PROPERTY_ID`, `VALUE`, `SORT`, `XML_ID`.

## Пример

```php
// Автор — простая строка
$authorProp = new \CIBlockProperty;

$result = $authorProp->Add([
    'IBLOCK_ID'     => $iblockId,
    'NAME'          => 'Автор',
    'CODE'          => 'AUTHOR',
    'PROPERTY_TYPE' => 'S',       // строка
    'MULTIPLE'      => 'N',       // одно значение
]);

if (!$result)
{
    throw new \Exception($authorProp->getLastError()->getMessage());
}
```

Список с вариантами:

```php
$enum = new \CIBlockPropertyEnum;

$enum->Add([
    'PROPERTY_ID' => $propId,
    'VALUE'       => 'РИА Новости',
    'SORT'        => 10,
    'XML_ID'      => 'ria',         // уникальный код, только латиница
]);
```

## Антипаттерны

### ❌ `PropertyTable::add()` для инфоблока 2.0
**Почему плохо:** для инфоблоков `VERSION = 2` методы `add()`, `update()`
и `delete()` не работают — свойство не создастся.
**Как надо:** `CIBlockProperty::Add()` или административный интерфейс.

### ❌ Свойство без `CODE`
**Почему плохо:** ORM не видит свойство, `get()`, `set()` и `addTo()`
не работают, свойство не попадает в карту класса.
**Как надо:** всегда заполнять `CODE`.

### ❌ Варианты списка без `XML_ID`
**Почему плохо:** при импорте и обмене появляются дубли значений,
связь с внешними системами теряется.
**Как надо:** задавать уникальный `XML_ID` каждому варианту.

## Исключения и legacy

- `PropertyTable::add()`, `update()`, `delete()` допустимы только для инфоблоков 1.0; для 2.0 они не работают и заменяются `CIBlockProperty` или админкой.

## Чек-лист

- [ ] Заполнен ли `CODE` латиницей в верхнем регистре у каждого свойства?
- [ ] Не используется ли `PropertyTable::add()` для инфоблока 2.0?
- [ ] Задан ли уникальный `XML_ID` каждому варианту списка?
- [ ] Переданы ли `USER_TYPE` и `USER_TYPE_SETTINGS` для пользовательского типа?
- [ ] Проверяется ли результат `Add()` через `getLastError()`?

## Связанные разделы

- @docs/modules/iblocks/architecture/fields-property.md — поля свойств.
- @docs/modules/iblocks/architecture/property-types.md — типы свойств.
- @docs/modules/iblocks/storage-versions.md — ограничения версий.
