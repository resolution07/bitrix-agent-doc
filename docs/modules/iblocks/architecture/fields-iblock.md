---
title: "Поля типов и инфоблоков"
description: "Структура таблиц TypeTable и IblockTable: идентификаторы, привязка к типу, шаблоны URL, RSS, индексация, права и версия хранения."
ai_summary: "TypeTable задает категории инфоблоков и разрешение разделов, IblockTable хранит настройки каждого инфоблока: тип, код, API_CODE, шаблоны URL, RSS, индексацию, права и VERSION. IblockSiteTable связывает инфоблок с сайтами."
tags: [bitrix, iblock, fields, type, iblock]
---

# Поля типов и инфоблоков

## Описание

Данные модуля хранятся в отдельных таблицах, каждой таблице соответствует
ORM-класс. `ID` — числовой ключ сущности: у типа, инфоблока, раздела, элемента
и свойства есть уникальный `ID`, по которому система связывает данные.

Класс `Bitrix\Iblock\TypeTable` работает с таблицей типов инфоблоков. Типы
определяют категории для группировки инфоблоков — например, `news` для новостей
или `catalog` для товаров. Параметры применяются ко всем инфоблокам одного типа.
Поле `SECTIONS` разрешает создавать разделы, `IN_RSS` — публикацию в RSS,
`SORT` задает порядок в списках.

Класс `Bitrix\Iblock\IblockTable` хранит основные настройки каждого инфоблока.
Каждый инфоблок ссылается на тип через `IBLOCK_TYPE_ID`. Помимо названия
и активности, здесь хранятся шаблоны URL (`LIST_PAGE_URL`, `DETAIL_PAGE_URL`,
`SECTION_PAGE_URL`, `CANONICAL_PAGE_URL`), параметры RSS, флаги индексации
поиском (`INDEX_ELEMENT`, `INDEX_SECTION`), поддержка документооборота
и бизнес-процессов, режим прав `RIGHTS_MODE` и схема хранения свойств `VERSION`.

Класс `Bitrix\Iblock\IblockSiteTable` управляет доступностью инфоблоков
на разных сайтах. Один инфоблок может принадлежать нескольким сайтам — для
каждой связи создают отдельную запись.

## Границы

- Покрывает: таблицы `TypeTable`, `IblockTable`, `IblockSiteTable` — идентификаторы, тип, шаблоны URL, RSS, индексация, права, `VERSION`.
- Не покрывает: поля элементов и разделов.
- Создание типов — `@docs/modules/iblocks/api/iblock-types.md`; создание инфоблоков — `@docs/modules/iblocks/api/iblock-create.md`; поле `VERSION` — `@docs/modules/iblocks/storage-versions.md`.

## Как выбрать

- Нужна категория инфоблоков — `TypeTable` и `CIBlockType::Add()`.
- Нужен инфоблок с сайтом и правами — `CIBlock::Add()` с `LID` и `GROUP_ID`.

## Параметры

- `TypeTable`: `ID`, `SECTIONS`, `IN_RSS`, `SORT`, `EDIT_FILE_BEFORE`,
  `EDIT_FILE_AFTER`.
- `IblockTable`: `ID`, `IBLOCK_TYPE_ID`, `CODE`, `API_CODE`, `NAME`, `ACTIVE`,
  `SORT`, `VERSION`, `RIGHTS_MODE`, `INDEX_ELEMENT`, `INDEX_SECTION`.
- `IblockSiteTable`: `IBLOCK_ID`, `SITE_ID`.

## Пример

```php
$iblocks = \Bitrix\Iblock\IblockTable::getList([
    'select' => ['ID', 'NAME', 'CODE', 'API_CODE', 'VERSION'],
    'filter' => ['=IBLOCK_TYPE_ID' => 'catalog', '=ACTIVE' => 'Y'],
    'order' => ['SORT' => 'ASC'],
])->fetchAll();
```

## Антипаттерны

### ❌ `TypeTable::add()` для создания типа с названиями на языках
**Почему плохо:** ORM-метод работает с таблицей `b_iblock_type`, а названия
хранятся в отдельной таблице `b_iblock_type_lang`, поэтому языковые названия
не появятся.
**Как надо:** создавать тип через `CIBlockType::Add()` с массивом `LANG`.

### ❌ Создание инфоблока только через ORM
**Почему плохо:** `IblockTable::add()` добавляет базовую запись, но не привязывает
инфоблок к сайту и не назначает права — инфоблок не отобразится на сайте.
**Как надо:** использовать `CIBlock::Add()` с `LID` и `GROUP_ID`.

## Чек-лист

- [ ] Создается ли тип через `CIBlockType::Add()`, а не `TypeTable::add()`?
- [ ] Связывается ли инфоблок с сайтом через `IblockSiteTable` или `LID`?
- [ ] Заданы ли `INDEX_ELEMENT`, `INDEX_SECTION` и `RIGHTS_MODE` при необходимости?
- [ ] Читается ли `VERSION` перед выбором способа работы со свойствами?

## Связанные разделы

- @docs/modules/iblocks/api/iblock-types.md — создание типов.
- @docs/modules/iblocks/api/iblock-create.md — создание инфоблоков.
- @docs/modules/iblocks/storage-versions.md — поле `VERSION`.
