---
title: "Данные highload-блоков через ORM"
description: "Компиляция ORM-класса highload-блока по TABLE_NAME, получение записи по UF_XML_ID и пакетная выборка справочника без запросов в цикле."
ai_summary: "Highload-блок компилируют через HighloadBlockTable::compileEntity после поиска по TABLE_NAME. Запись свойства-справочника ищут по UF_XML_ID, а для списка элементов собирают уникальные ключи и делают одну выборку через фильтр @UF_XML_ID."
tags: [bitrix, iblock, highload, directory, orm]
---

# Данные highload-блоков через ORM

## Описание

Свойство типа «Справочник» хранит `UF_XML_ID` записи highload-блока. Чтобы
получить название и другие поля записи, сначала находят highload-блок по имени
таблицы, затем компилируют его ORM-класс.

Highload-блок — это отдельная таблица, которую система создает в базе данных
для хранения пользовательской информации: рубрик, брендов, групп товаров.
Настроить блок можно в разделе *Контент > Highload-блоки*.

Компиляция состоит из двух шагов: подключить модуль `highloadblock`, найти
блок с нужным `TABLE_NAME` (он указан в настройке `TABLE_NAME` свойства),
затем вызвать `HighloadBlockTable::compileEntity($highloadBlock)` и получить
класс через `getDataClass()`. Через этот класс вызывают `getList()`.

`UF_XML_ID` связывает значение свойства инфоблока и запись highload-блока;
числовой `ID` записи в этом сценарии не используется.

Если нужно вывести несколько элементов, не запрашивайте highload-блок внутри
цикла: соберите уникальные `UF_XML_ID`, получите все записи одним запросом
и постройте словарь рубрик.

## Границы

- Покрывает: компиляцию highload-блока через `HighloadBlockTable::compileEntity()`, поиск записи по `UF_XML_ID`, пакетную выборку справочника.
- Не покрывает: запись значений свойства-справочника и общее чтение элементов инфоблока.
- Значения свойств — `@docs/modules/iblocks/api/property-values.md`; чтение элементов — `@docs/modules/iblocks/api/fields-read.md`; выборки без N+1 — `@docs/modules/iblocks/performance/selection.md`.

## Как выбрать

- Нужна одна запись справочника — фильтр `=UF_XML_ID`.
- Нужен список значений — собрать уникальные `UF_XML_ID` и один фильтр `@UF_XML_ID`.

## Параметры

- `TABLE_NAME` — имя таблицы highload-блока.
- `compileEntity()` — компиляция ORM-класса блока.
- `getDataClass()` — имя скомпилированного класса.
- `UF_XML_ID` — внешний ключ записи.
- `@UF_XML_ID` — фильтр по массиву значений.

## Пример

```php
\Bitrix\Main\Loader::includeModule('highloadblock');

$highloadBlock =
    \Bitrix\Highloadblock\HighloadBlockTable::getList([
        'select' => ['ID', 'NAME', 'TABLE_NAME'],
        'filter' => ['=TABLE_NAME' => 'b_news_categories'],
        'limit' => 1,
    ])
        ->fetch()
;

if (!$highloadBlock)
{
    throw new \RuntimeException('Highload-блок рубрик не найден');
}

$categoryEntity = \Bitrix\Highloadblock\HighloadBlockTable::compileEntity($highloadBlock);
$categoryDataClass = $categoryEntity->getDataClass();
```

Пакетная выборка для списка:

```php
$categoryXmlIds = array_values(array_unique($categoryXmlIds));

$categories = $categoryDataClass::getList([
    'select' => ['UF_NAME', 'UF_XML_ID'],
    'filter' => ['@UF_XML_ID' => $categoryXmlIds],
]);

while ($category = $categories->fetch())
{
    $categoriesByXmlId[$category['UF_XML_ID']] = $category;
}
```

## Антипаттерны

### ❌ Запрос highload-блока внутри цикла по элементам
**Почему плохо:** для каждого элемента выполняется отдельный запрос,
возникает N+1 и страница каталога замедляется.
**Как надо:** собрать уникальные `UF_XML_ID` и сделать одну выборку
с фильтром `@UF_XML_ID`.

### ❌ Поиск записи по числовому `ID`
**Почему плохо:** свойство хранит `UF_XML_ID`; числовой `ID` не совпадает
с ним и запись не найдется.
**Как надо:** фильтровать по `=UF_XML_ID`.

### ❌ Компиляция highload-блока на каждом запросе
**Почему плохо:** лишняя работа при каждом вызове, дублирование сущностей.
**Как надо:** компилировать один раз и переиспользовать `getDataClass()`.

## Чек-лист

- [ ] Подключен ли модуль `highloadblock` до компиляции?
- [ ] Найден ли блок по `TABLE_NAME` свойства, а не по названию?
- [ ] Сделана ли одна выборка с `@UF_XML_ID` вместо запроса в цикле?
- [ ] Компилируется ли сущность один раз на запрос?

## Связанные разделы

- @docs/modules/iblocks/api/property-values.md — значения справочников.
- @docs/modules/iblocks/api/fields-read.md — чтение элементов.
- @docs/modules/iblocks/performance/selection.md — выборки без N+1.
