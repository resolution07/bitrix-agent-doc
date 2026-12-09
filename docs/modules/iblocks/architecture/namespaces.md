---
title: "Инфоблоки в ORM: пространства имен"
description: "Основные ORM-классы модуля iblock: TypeTable, IblockTable, SectionTable, ElementTable, PropertyTable и их назначение в архитектуре D7."
ai_summary: "ORM D7 дает доступ к внутренней структуре инфоблоков через классы Bitrix\\Iblock. TypeTable хранит типы, IblockTable — инфоблоки, SectionTable — разделы, ElementTable — элементы, PropertyTable — свойства. Это базовые классы, не включающие свойства конкретного инфоблока."
tags: [bitrix, iblock, orm, namespaces, d7]
---

# Инфоблоки в ORM: пространства имен

## Описание

Архитектура D7 организует классы по пространствам имен. Для работы
с инфоблоками через ORM используют классы из пространства `Bitrix\Iblock`.

Каждый класс соответствует таблице базы данных и содержит метод `getMap()`
с описанием полей, типов и связей. Эти классы работают с базовыми полями
инфоблоков и не включают свойства конкретного инфоблока: свойства появляются
только в сгенерированных классах вида `Element{ApiCode}Table`.

Классы уровня `ElementTable` и `SectionTable` подходят для выборок по базовым
полям, служебных проверок и задач, где не нужны значения свойств. Для работы
со свойствами конкретного инфоблока компилируют отдельную сущность.

## Границы

- Покрывает: ORM-классы `Bitrix\Iblock` — `TypeTable`, `IblockTable`, `SectionTable`, `ElementTable`, `PropertyTable`, `IblockSiteTable`, `SectionElementTable`.
- Не покрывает: генерируемые классы конкретного инфоблока и их карты.
- Генерируемые классы — `@docs/modules/iblocks/architecture/generated-classes.md`; поля инфоблоков — `@docs/modules/iblocks/architecture/fields-iblock.md`; работа с элементами — `@docs/modules/iblocks/api/elements-create.md`.

## Как выбрать

- Базовые поля и служебные проверки — `ElementTable` или `SectionTable`.
- Свойства конкретного инфоблока — скомпилированная сущность `Element{ApiCode}Table`.

## Параметры

- `Bitrix\Iblock\TypeTable` — типы инфоблоков.
- `Bitrix\Iblock\IblockTable` — инфоблоки.
- `Bitrix\Iblock\SectionTable` — разделы.
- `Bitrix\Iblock\ElementTable` — элементы.
- `Bitrix\Iblock\PropertyTable` — свойства.
- `Bitrix\Iblock\IblockSiteTable` — привязка инфоблоков к сайтам.
- `Bitrix\Iblock\SectionElementTable` — связь элементов с разделами.
- `Bitrix\Iblock\PropertyEnumerationTable` — значения списочных свойств.

## Пример

```php
use Bitrix\Iblock\TypeTable; // Типы инфоблоков
use Bitrix\Iblock\IblockTable; // Инфоблоки
use Bitrix\Iblock\SectionTable; // Разделы
use Bitrix\Iblock\ElementTable; // Элементы
use Bitrix\Iblock\PropertyTable; // Свойства
```

Выборка элементов по базовым полям:

```php
$rows = \Bitrix\Iblock\ElementTable::getList([
    'select' => ['ID', 'NAME', 'CODE'],
    'filter' => ['=IBLOCK_ID' => 5, '=ACTIVE' => 'Y'],
    'limit' => 10,
])->fetchAll();
```

## Антипаттерны

### ❌ `ElementTable` для выборки свойств инфоблока
**Почему плохо:** класс работает только с базовыми полями, свойства
в карту не входят, и фильтр по `BRAND` вернет ошибку неизвестного поля.
**Как надо:** компилировать сущность инфоблока и использовать
`Element{ApiCode}Table`.

### ❌ Смешивание пространств имен классического и D7 API
**Почему плохо:** классы `CIBlock*` и `Bitrix\Iblock\*` относятся к разным
слоям, у них разные форматы параметров и результатов.
**Как надо:** в одном сценарии придерживаться одного слоя и явно указывать
полное имя класса.

## Чек-лист

- [ ] Используется ли `ElementTable`, если нужны только базовые поля?
- [ ] Компилируется ли сущность для выборки по свойствам инфоблока?
- [ ] Не смешаны ли классы `CIBlock*` и `Bitrix\Iblock\*` в одном сценарии?
- [ ] Указано ли полное имя класса или импорт через `use`?

## Связанные разделы

- @docs/modules/iblocks/architecture/generated-classes.md — генерируемые классы.
- @docs/modules/iblocks/architecture/fields-iblock.md — поля инфоблоков.
- @docs/modules/iblocks/api/elements-create.md — работа с элементами.
