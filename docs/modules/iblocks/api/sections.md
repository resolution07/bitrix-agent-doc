---
title: "Разделы инфоблока через ORM"
description: "Компиляция сущности разделов, создание и вложенность, выборка и родитель, обновление, пользовательские поля и удаление через CIBlockSection."
ai_summary: "Разделы работают через скомпилированный класс Section{ID}Table, который получают из Model\\Section::compileEntityByIblock. Объект поддерживает createObject, save, delete и UF-поля, но для рекурсивного удаления с очисткой кешей нужно CIBlockSection::Delete."
tags: [bitrix, iblock, sections, orm, compile]
---

# Разделы инфоблока через ORM

## Описание

ORM позволяет работать с разделами как с полноценными объектами: создавать,
читать, обновлять, удалять и использовать пользовательские поля `UF_*`.

Перед операциями компилируют ORM-класс разделов инфоблока один раз
в начале скрипта:

```php
// News — значение поля «Символьный код API» из настроек инфоблока
$sectionNewsClass = \Bitrix\Iblock\Model\Section::compileEntityByIblock('News');
```

В результате получают класс вида `\Bitrix\Iblock\Section{ID}Table`, где `{ID}` —
числовой идентификатор инфоблока, например `\Bitrix\Iblock\Section10Table`.
Этот класс используют для всех операций с разделами.

Для создания раздела вызывают `createObject()` и указывают `setIblockId()`,
`setName()`, `setCode()` и `setActive()`. Вложенность задают через
`setIblockSectionId()` с идентификатором родителя. Для выборки используют
`query()` с `setSelect()`, `where()`, `setOrder()`, `setLimit()`
и `fetchObject()` или `fetchCollection()`.

Чтобы получить родительский раздел, в выборку добавляют связь `PARENT_SECTION`.
Без нее метод `getParentSection()` вернет `null`.

## Границы

- Покрывает: скомпилированный класс `Section{ID}Table`, создание, вложенность, выборку с `PARENT_SECTION`, обновление и удаление разделов.
- Не покрывает: поля разделов и удаление элементов.
- Поля разделов — `@docs/modules/iblocks/architecture/fields-section.md`; ручные операции ORM — `@docs/modules/iblocks/architecture/compatibility.md`; привязка элементов — `@docs/modules/iblocks/api/elements-create.md`.

## Как выбрать

- Нужны `UF_*` или свойства раздела — скомпилированный `Section{ID}Table`.
- Раздел с дочерними разделами или элементами — `CIBlockSection::Delete()`.
- Нужен родитель в выборке — связь `PARENT_SECTION` в `setSelect()`.

## Параметры

- `Section::compileEntityByIblock('News')` — компиляция класса разделов.
- `setIblockId()`, `setName()`, `setCode()`, `setActive()` — поля раздела.
- `setIblockSectionId()` — родительский раздел.
- `PARENT_SECTION` — связь для загрузки родителя.
- `'UF_*'` — загрузка всех пользовательских полей.

## Пример

```php
$section = $sectionNewsClass::createObject()
    ->setIblockId($iblockId)
    ->setName('Мероприятия')
    ->setCode('events')
    ->setActive(true)
    ->save()
;

$eventsSectionId = $section->getId();
```

Выборка с родителем одним запросом:

```php
$exhibitionSection = $sectionNewsClass::query()
    ->setSelect([
        'ID',
        'NAME',
        'PARENT_SECTION', // загружаем родителя
    ])
    ->where('CODE', 'exhibitions')
    ->setLimit(1)
    ->fetchObject()
;
```

## Антипаттерны

### ❌ `SectionTable` вместо скомпилированного класса
**Почему плохо:** `\Bitrix\Iblock\SectionTable` работает только с базовыми
полями, пользовательские поля `UF_*` и свойства в карту не входят.
**Как надо:** компилировать сущность через `Model\Section::compileEntityByIblock()`.

### ❌ `$section->delete()` для раздела с содержимым
**Почему плохо:** метод удаляет только сам раздел: дочерние разделы и элементы
остаются в базе, теряют привязку к дереву и не отображаются на сайте, а записи
остаются в поиске.
**Как надо:** `\CIBlockSection::Delete($sectionId)` — рекурсивное удаление
с обновлением кешей и индексов.

### ❌ Ожидание обновления `UF_*` через статический `update()`
**Почему плохо:** статический метод обновляет только `NAME`, `CODE`, `ACTIVE`,
поэтому пользовательские поля не изменятся.
**Как надо:** получать объект через `query()->fetchObject()` и вызывать `save()`.

## Исключения и legacy

- `$section->delete()` не используйте для раздела с содержимым: дочерние разделы и элементы теряют привязку, записи остаются в поиске; нужен `CIBlockSection::Delete()`.

## Чек-лист

- [ ] Скомпилирована ли сущность через `Model\Section::compileEntityByIblock()`?
- [ ] Добавлена ли связь `PARENT_SECTION`, если нужен родительский раздел?
- [ ] Используется ли `CIBlockSection::Delete()` для раздела с содержимым?
- [ ] Получен ли объект через `query()->fetchObject()` перед изменением `UF_*`?

## Связанные разделы

- @docs/modules/iblocks/architecture/fields-section.md — поля разделов.
- @docs/modules/iblocks/architecture/compatibility.md — ручные операции.
- @docs/modules/iblocks/api/elements-create.md — привязка элементов к разделам.
