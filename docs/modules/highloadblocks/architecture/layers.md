---
title: "Слои Highload-блока и метаданные"
description: "Описание блока, идентификатор HLBLOCK_ID, пользовательские поля, таблица записей, HighloadBlockLangTable и HighloadBlockRightsTable."
ai_summary: "Описание блока хранит NAME, TABLE_NAME и ID. Значение HLBLOCK_<ID> связывает блок с реестром UF_*, TABLE_NAME — с таблицей записей, NAME — с именем ORM-класса. Локализация и права вынесены в HighloadBlockLangTable и HighloadBlockRightsTable."
tags: [bitrix, highloadblock, architecture, metadata, lang, rights]
---

# Слои Highload-блока и метаданные

## Описание

Описание блока не содержит сами записи. В описании хранятся имя ORM-объекта
и название таблицы с записями. Каждое пользовательское поле добавляет будущей
записи отдельное свойство и задает его название, тип и настройки.

```text
Описание Highload-блока
├── ID, NAME и TABLE_NAME
├── локализованные названия
├── правила доступа
└── идентификатор пользовательских полей HLBLOCK_<ID>
    └── пользовательские поля UF_*
        └── отдельная таблица записей
            ├── системное поле ID
            ├── одиночные значения
            └── множественные значения и их дополнительное хранилище
```

Связь между слоями строится вокруг поля `ID` описания блока: значение
`HLBLOCK_<ID>` объединяет блок с реестром пользовательских полей, `TABLE_NAME`
связывает описание с таблицей записей, `NAME` определяет имя динамического
ORM-объекта и класса данных, поле `HL_ID` связывает правило доступа с блоком,
а пара `ID` и `LID` связывает локализованное название с блоком и языком.

Класс `HighloadBlockTable` отвечает не только за строку описания. При добавлении,
переименовании таблицы и удалении блока класс синхронизирует метаданные со схемой
хранения. Поэтому не изменяйте описание блока и структуру таблиц прямыми
запросами к базе данных.

## Границы

- Покрывает: описание блока, `HLBLOCK_<ID>`, пользовательские поля, таблицу записей, `HighloadBlockLangTable` и `HighloadBlockRightsTable`.
- Не покрывает: компиляцию ORM и получение локализованных названий.
- Компиляция ORM — `@docs/modules/highloadblocks/architecture/dynamic-entity.md`; локализация — `@docs/modules/highloadblocks/manage/list-and-localize.md`.

## Параметры

- `ID` — автоматически создаваемый идентификатор блока.
- `NAME` — имя ORM-объекта, участвует в имени класса данных.
- `TABLE_NAME` — имя отдельной таблицы записей.
- `FIELDS_COUNT` — вычисляемое количество полей `HLBLOCK_<ID>`.
- `LANG` — ORM-связь с локализованным названием для текущего языка.
- `HighloadBlockLangTable` — `ID`, `LID`, `NAME`.
- `HighloadBlockRightsTable` — `HL_ID`, `TASK_ID`, `ACCESS_CODE`.

## Пример

```php
use Bitrix\Highloadblock\HighloadBlockTable;

$highloadBlock = HighloadBlockTable::getById($highloadBlockId)->fetch();

$entity = HighloadBlockTable::compileEntity($highloadBlock);
$dataClass = $entity->getDataClass();
$tableName = $dataClass::getTableName();
```

## Антипаттерны

### ❌ Прямое изменение таблицы записей
**Почему плохо:** описание блока, карта полей и схема расходятся. Множественные значения теряют синхронизацию, события не срабатывают.
**Как надо:** менять структуру и данные через `HighloadBlockTable` и динамический класс.

### ❌ Ожидание, что права блока применяются к ORM-запросу
**Почему плохо:** правила из `HighloadBlockRightsTable` не применяются автоматически при запросах через класс данных.
**Как надо:** проверять операцию отдельно перед вызовом ORM.

## Чек-лист

- [ ] Структура и метаданные меняются через `HighloadBlockTable`, а не прямыми запросами?
- [ ] Идентификатор полей строится как `HLBLOCK_<ID>` от `ID` описания блока?
- [ ] Правила доступа связаны с блоком через `HL_ID`?
- [ ] Локализованное название хранится в `HighloadBlockLangTable` по `ID` и `LID`?
- [ ] Права из `HighloadBlockRightsTable` не считаются автоматически примененными к ORM-запросу?

## Связанные разделы

- @docs/modules/highloadblocks/architecture/dynamic-entity.md — компиляция ORM.
- @docs/modules/highloadblocks/manage/list-and-localize.md — локализация названий.
- @docs/modules/highloadblocks/events/access.md — правила доступа.
- @docs/modules/highloadblocks/overview.md — модель данных.
