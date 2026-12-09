---
title: "Highload-блок как справочник информационного блока"
description: "Свойство типа directory, поля UF_XML_ID, UF_NAME, UF_SORT, создание свойства и сохранение значения по внешнему коду."
ai_summary: "Свойство directory хранит UF_XML_ID записи справочника, а настройка TABLE_NAME указывает таблицу блока. UF_XML_ID должен быть уникальным и стабильным. Значение сохраняют через SetPropertyValuesEx, а читают через GetProperty и пакетный запрос справочника."
tags: [bitrix, highloadblock, directory, iblock, property, xmlid]
---

# Highload-блок как справочник информационного блока

## Описание

Свойство информационного блока типа Справочник получает варианты из
Highload-блока. Настройка свойства хранит имя таблицы блока, а значение свойства
элемента — внешний идентификатор `UF_XML_ID`, а не системный `ID` записи.

Поле `UF_XML_ID` обязательно для работы типа `directory`. Остальные служебные
поля расширяют отображение и сортировку: `UF_NAME` — название варианта,
`UF_SORT` — порядок, `UF_FILE` — изображение, `UF_DEF` — вариант по умолчанию,
`UF_DESCRIPTION` — краткое описание.

Задайте уникальные непустые значения `UF_XML_ID` и не меняйте их после
использования в свойствах. Модуль ищет запись по точному совпадению внешнего
идентификатора, но не создает для него уникальное ограничение автоматически.

Для создания свойства подключите модули `highloadblock` и `iblock`. В
`USER_TYPE_SETTINGS.TABLE_NAME` передайте значение `TABLE_NAME` подготовленного
блока. Параметр свойства `MULTIPLE` определяет, сколько значений можно
сохранить: `N` — одиночное, `Y` — множественное. Не используйте настройку
`USER_TYPE_SETTINGS.multiple` вместо параметра свойства.

Передавайте в свойство значение `UF_XML_ID` выбранной записи. Системный `ID`
Highload-блока для этого сценария не подходит.

## Границы

- Покрывает: свойство инфоблока типа `directory`, поля `UF_XML_ID`, `UF_NAME`, `UF_SORT`, настройку `TABLE_NAME` и `MULTIPLE`.
- Не покрывает: связь между Highload-блоками и правила целостности при удалении.
- Смежное — `@docs/modules/highloadblocks/relations/linkage.md`: поле `hlblock`; `@docs/modules/highloadblocks/relations/integrity.md`: целостность и перенос.

## Как выбрать

- Нужен справочник вариантов для свойства инфоблока — свойство `directory` с `TABLE_NAME`.
- Нужна связь записи с записью другого блока — поле типа `hlblock`.
- Нужно несколько значений свойства — `MULTIPLE` со значением `Y`.

## Параметры

- `PROPERTY_TYPE = 'S'`, `USER_TYPE = 'directory'`.
- `USER_TYPE_SETTINGS.TABLE_NAME` — таблица справочника.
- `MULTIPLE` — `N` или `Y`.
- `UF_XML_ID` — стабильный внешний идентификатор.
- `SetPropertyValuesEx($elementId, $iblockId, ['COLOR' => $xmlId])`.
- `CIBlockElement::GetProperty()` — чтение значения.

## Пример

```php
$directoryItem = $directoryDataClass::getRow([
    'select' => ['ID', 'UF_XML_ID'],
    'filter' => ['=UF_XML_ID' => $colorXmlId],
]);

if ($directoryItem === null)
{
    throw new \RuntimeException('Значение справочника не найдено');
}

\CIBlockElement::SetPropertyValuesEx($elementId, $iblockId, [
    'COLOR' => $colorXmlId,
]);
```

## Антипаттерны

### ❌ Сохранение системного `ID` вместо `UF_XML_ID`
**Почему плохо:** свойство `directory` ищет запись по внешнему коду. Системный ID в другом окружении укажет на другую запись.
**Как надо:** сохранять `UF_XML_ID` и обеспечивать его уникальность.

### ❌ Изменение `UF_XML_ID` после привязки
**Почему плохо:** сохраненные значения свойств перестанут находить запись справочника.
**Как надо:** считать внешний код неизменным.

### ❌ Переключение множественности через `USER_TYPE_SETTINGS.multiple`
**Почему плохо:** кратность определяется параметром свойства `MULTIPLE`, настройка в `USER_TYPE_SETTINGS` не заменяет его.
**Как надо:** задавать `MULTIPLE` в описании свойства.

## Исключения и legacy

- Настройку `USER_TYPE_SETTINGS.multiple` не используйте для кратности: ее определяет параметр свойства `MULTIPLE`, иначе значения не сохранятся как ожидается.

## Чек-лист

- [ ] Значение свойства хранится как `UF_XML_ID`, а не как системный `ID`?
- [ ] `UF_XML_ID` уникален, непуст и не менялся после привязки?
- [ ] В `USER_TYPE_SETTINGS.TABLE_NAME` передано имя таблицы нужного блока?
- [ ] Кратность задается параметром свойства `MULTIPLE`?
- [ ] Значение сохраняется через `SetPropertyValuesEx()`?

## Связанные разделы

- @docs/modules/highloadblocks/relations/integrity.md — целостность и перенос.
- @docs/modules/highloadblocks/manage/list-and-localize.md — переименование таблицы.
- @docs/modules/highloadblocks/relations/linkage.md — связь между блоками.
- @docs/modules/iblocks/api/properties.md — свойства инфоблоков.
