---
title: "Получение связанных записей через _REF"
description: "Ссылка UF_CATEGORY_REF для одиночной связи, выборка полей и фильтрация, пакетная загрузка множественных связей."
ai_summary: "Для одиночного поля hlblock модуль добавляет ссылку <КОД>_REF, которая соединяет сохраненный ID с ID целевого блока. Через UF_CATEGORY_REF.UF_NAME выбирают поле и фильтруют записи. Для множественного поля отдельной ссылки нет — идентификаторы собирают и запрашивают пакетом."
tags: [bitrix, highloadblock, relations, ref, select, batch]
---

# Получение связанных записей через _REF

## Описание

Для одиночного поля модуль добавляет в ORM-карту ссылку с именем
`<КОД_ПОЛЯ>_REF`. Для поля `UF_CATEGORY` ссылка называется `UF_CATEGORY_REF`
и соединяет сохраненный идентификатор с полем `ID` целевого блока.

Через путь `UF_CATEGORY_REF.<поле>` можно выбирать поля целевой записи и
фильтровать исходные записи. Добавляйте в `select` только нужные значения:
соединение не требует получать всю запись целевого блока.

Для множественного поля динамический ORM-объект предоставляет массив
`UF_CATEGORIES` и служебное представление `UF_CATEGORIES_SINGLE` для отдельных
значений. Прямой алиас `UF_CATEGORIES_REF` на основной объект не создается.
Если нужно получить связанные записи целиком, сначала соберите идентификаторы
из исходных записей, затем выполните один запрос к целевому блоку.

Пакетный запрос подходит и для проверки большого набора исходных записей:
объедините их идентификаторы, удалите дубли, затем один раз запросите целевой
блок. Массив отсутствующих идентификаторов покажет нарушенные связи.

## Параметры

- `UF_CATEGORY_REF` — ORM-ссылка одиночного поля.
- `UF_CATEGORIES` — массив идентификаторов множественного поля.
- `UF_CATEGORIES_SINGLE` — представление отдельных значений.
- `@ID` — фильтр по набору идентификаторов.
- `array_diff()` — поиск отсутствующих записей.

## Пример

```php
$record = $sourceDataClass::getRow([
    'select' => [
        'ID',
        'UF_NAME',
        'UF_CATEGORY',
        'CATEGORY_NAME' => 'UF_CATEGORY_REF.UF_NAME',
    ],
    'filter' => [
        '=ID' => $recordId,
    ],
]);

if ($record === null)
{
    throw new \RuntimeException('Исходная запись не найдена');
}

if ($record['UF_CATEGORY'] !== null && $record['CATEGORY_NAME'] === null)
{
    throw new \RuntimeException('Связанная категория не найдена');
}
```

```php
$records = $sourceDataClass::getList([
    'select' => [
        'ID',
        'UF_NAME',
        'CATEGORY_NAME' => 'UF_CATEGORY_REF.UF_NAME',
    ],
    'filter' => [
        '=UF_CATEGORY_REF.UF_ACTIVE' => 1,
        '=UF_CATEGORY_REF.UF_CODE' => $categoryCode,
    ],
    'order' => ['ID' => 'ASC'],
])->fetchAll();
```

```php
$record = $sourceDataClass::getById($recordId)->fetch();

if (!$record)
{
    throw new \RuntimeException('Исходная запись не найдена');
}

$categoryIds = array_map('intval', (array)$record['UF_CATEGORIES']);
$categoriesById = [];

if ($categoryIds !== [])
{
    $categories = $targetDataClass::getList([
        'select' => ['ID', 'UF_NAME'],
        'filter' => ['@ID' => $categoryIds],
    ])->fetchAll();

    foreach ($categories as $category)
    {
        $categoriesById[(int)$category['ID']] = $category;
    }
}
```

## Антипаттерны

### ❌ Запрос связанной записи в цикле
**Почему плохо:** число запросов растет вместе с числом исходных записей.
**Как надо:** собрать идентификаторы и загрузить связи одним запросом с `@ID`.

### ❌ Ожидание `UF_CATEGORIES_REF`
**Почему плохо:** прямой алиас для множественного поля на основной объект не создается.
**Как надо:** использовать `UF_CATEGORIES` и отдельную пакетную выборку.

### ❌ `select => ['*']` при соединении
**Почему плохо:** выбираются все поля обеих таблиц, растет объем результата.
**Как надо:** перечислять только нужные поля целевой записи.

## Связанные разделы

- @docs/modules/highloadblocks/relations/linkage.md — настройка поля.
- @docs/modules/highloadblocks/relations/integrity.md — проверка связей.
- @docs/modules/highloadblocks/performance/queries.md — устранение запросов в цикле.
- @docs/orm/querying-data/relations-and-decompose.md — соединения ORM.
