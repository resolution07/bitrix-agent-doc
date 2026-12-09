---
title: "Поля элементов инфоблока"
description: "Таблица полей ElementTable: активность и даты, описания и изображения, коды, счетчик просмотров, поиск, документооборот и привязка к разделам."
ai_summary: "ElementTable хранит общие поля элементов: IBLOCK_ID, ACTIVE, ACTIVE_FROM/TO, NAME, PREVIEW_* и DETAIL_*, CODE, XML_ID, TAGS, SHOW_COUNTER, WF_* и LOCK_STATUS. Привязка к нескольким разделам хранится в SectionElementTable."
tags: [bitrix, iblock, elements, fields, sections]
---

# Поля элементов инфоблока

## Описание

Класс `Bitrix\Iblock\ElementTable` хранит основные данные элементов —
товаров, новостей, статей. Здесь находятся общие для всех типов элементов
поля: названия, описания, изображения, даты и флаги активности. Специфичные
данные система хранит в свойствах.

`IBLOCK_SECTION_ID` указывает один раздел: основной, а если он не выбран —
раздел с минимальным `ID`. Связи «элемент — раздел» хранит
`SectionElementTable`: один элемент может принадлежать нескольким разделам,
каждая связь — отдельная строка. `ADDITIONAL_PROPERTY_ID` копирует значение
свойства типа «Привязка к разделу», `null` означает прямую привязку.

## Границы

- Покрывает: поля `ElementTable` — активность и даты, описания и изображения, `CODE`, `XML_ID`, `SHOW_COUNTER`, `WF_*`, привязку к разделам, `SectionElementTable`.
- Не покрывает: поля разделов и свойства элементов.
- Поля разделов — `@docs/modules/iblocks/architecture/fields-section.md`; свойства — `@docs/modules/iblocks/architecture/fields-property.md`; создание — `@docs/modules/iblocks/api/elements-create.md`.

## Как выбрать

- Элемент в одном основном разделе — `IBLOCK_SECTION_ID`.
- Элемент в нескольких разделах — записи в `SectionElementTable`.
- Фильтр по разделу — связь разделов, а не поле `IBLOCK_SECTION_ID`.

## Параметры

| Поле | Тип данных | Описание |
|---|---|---|
| `ID`* | int | Уникальный числовой идентификатор элемента |
| `TIMESTAMP_X`* | datetime | Дата и время последнего изменения элемента |
| `MODIFIED_BY`* | int | `ID` пользователя, который изменил элемент последним |
| `DATE_CREATE`* | datetime | Дата и время создания элемента |
| `CREATED_BY`* | int | `ID` пользователя, который создал элемент |
| `IBLOCK_ID`* | int | `ID` информационного блока |
| `IBLOCK_SECTION_ID` | int | `ID` раздела: основной или с минимальным `ID`. Пусто — элемент не привязан к разделам |
| `ACTIVE`* | char(1) | Флаг активности: `Y` — активен, `N` — не активен. По умолчанию `Y` |
| `ACTIVE_FROM` | datetime | Дата и время начала активности |
| `ACTIVE_TO` | datetime | Дата и время окончания активности |
| `SORT`* | int | Порядок сортировки в рамках одного раздела. По умолчанию `500` |
| `NAME`* | string(255) | Название элемента |
| `PREVIEW_PICTURE` | int | `ID` изображения анонса в таблице `b_file` |
| `PREVIEW_TEXT` | text | Текст анонса |
| `PREVIEW_TEXT_TYPE`* | char(4) | Формат текста анонса: `text` или `html`. По умолчанию `text` |
| `DETAIL_PICTURE` | int | `ID` детального изображения |
| `DETAIL_TEXT` | text | Детальное описание элемента |
| `DETAIL_TEXT_TYPE`* | char(4) | Формат детального текста: `text` или `html`. По умолчанию `text` |
| `CODE` | string(255) | Символьный код элемента |
| `XML_ID` | string(255) | Внешний код для обмена данными |
| `TAGS` | string(255) | Теги элемента для облака тегов |
| `SHOW_COUNTER` | int | Количество просмотров. Увеличивается при `CIBlockElement::CounterInc()` |
| `SHOW_COUNTER_START` | datetime | Дата первого просмотра. Заполняется при `CIBlockElement::CounterInc()` |
| `SEARCHABLE_CONTENT` | text | Текст для поиска из названия, описаний и свойств, участвующих в поиске |
| `WF_STATUS_ID`* | int | `ID` статуса в документообороте. По умолчанию `1` |
| `WF_COMMENTS` | text | Комментарий администратора документооборота |
| `LOCK_STATUS` | string | Статус блокировки: `red` — заблокирован другим, `green` — доступен, `yellow` — заблокирован текущим пользователем |

`SectionElementTable` содержит `IBLOCK_SECTION_ID`, `IBLOCK_ELEMENT_ID`
и `ADDITIONAL_PROPERTY_ID`.

## Пример

```php
$rows = \Bitrix\Iblock\ElementTable::getList([
    'select' => ['ID', 'NAME', 'CODE', 'ACTIVE_FROM', 'DETAIL_PICTURE'],
    'filter' => ['=IBLOCK_ID' => 5, '=ACTIVE' => 'Y'],
    'order' => ['ACTIVE_FROM' => 'DESC'],
    'limit' => 20,
])->fetchAll();
```

## Антипаттерны

### ❌ Фильтр по разделу только через `IBLOCK_SECTION_ID`
**Почему плохо:** поле хранит один раздел, поэтому элементы, привязанные
к нескольким разделам, будут потеряны в выборке.
**Как надо:** фильтровать по `SectionElementTable` или по связи разделов
в скомпилированной сущности элемента.

### ❌ Ручное заполнение `SEARCHABLE_CONTENT`
**Почему плохо:** поле вычисляется автоматически, ручная запись расходится
с поисковым индексом.
**Как надо:** обновлять поиск через `CIBlockElement::UpdateSearch()`.

### ❌ Свои поля для описаний вместо `PREVIEW_TEXT`/`DETAIL_TEXT`
**Почему плохо:** компоненты и шаблоны читают стандартные поля, поэтому
данные из свойств не попадут в анонс и детальную страницу.
**Как надо:** использовать стандартные поля, а дополнительные тексты хранить
свойствами.

## Чек-лист

- [ ] Фильтруется ли принадлежность к нескольким разделам через `SectionElementTable`?
- [ ] Не заполняется ли `SEARCHABLE_CONTENT` вручную?
- [ ] Используются ли `PREVIEW_TEXT` и `DETAIL_TEXT` вместо своих полей для описаний?
- [ ] Учитывается ли, что `IBLOCK_SECTION_ID` хранит только один раздел?

## Связанные разделы

- @docs/modules/iblocks/architecture/fields-section.md — поля разделов.
- @docs/modules/iblocks/architecture/fields-property.md — свойства элементов.
- @docs/modules/iblocks/api/elements-create.md — создание элементов.
