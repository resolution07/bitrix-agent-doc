---
title: "Файл .parameters.php: входные параметры компонента"
description: "Назначение .parameters.php, полный список параметров, массив $arComponentParameters, группы GROUPS, стандартные группы Bitrix и запрет общего parameters_helper.php."
ai_summary: ".parameters.php описывает входные параметры компонента для формы настроек в визуальном редакторе. Файл содержит $arComponentParameters с ключами GROUPS и PARAMETERS. Каждый компонент описывает весь список параметров самостоятельно, включая унаследованные, CACHE_TIME и CACHE_GROUPS. Общий parameters_helper.php не подключают."
tags: [bitrix, components, parameters-php, arcomponentparameters, groups, cache]
---

# Файл .parameters.php: входные параметры компонента

## Описание

Файл `.parameters.php` содержит описание входных параметров компонента. Параметры нужны для формы настройки компонента в визуальном редакторе и других инструментах среды Bitrix. Описание параметров не используется при непосредственной работе компонента на странице.

Файл содержит массив `$arComponentParameters` с ключами `GROUPS` и `PARAMETERS`.

Главное правило: **каждый компонент описывает весь список параметров самостоятельно**. Нельзя описывать только часть параметров и подключать общий `parameters_helper.php` из другого компонента.

В начале файла ставят проверку `B_PROLOG_INCLUDED`:

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}
```

`Loc::loadMessages()` в `.parameters.php` не нужен: ядро загружает `lang/<lang>/.parameters.php` автоматически.

## Границы

- Покрывает: `.parameters.php`, массив `$arComponentParameters`, ключи `GROUPS` и `PARAMETERS`, стандартные группы, полный список параметров и `CACHE_TIME`/`CACHE_GROUPS`.
- Не покрывает: описание отдельного параметра и тип `CUSTOM`.
- Смежное — `@docs/framework/components/parameter-definition.md` — параметр; `@docs/framework/components/custom-parameter-type.md` — `CUSTOM`.

## Как выбрать

- Если подходит стандартная группа — использовать `BASE`, `DATA_SOURCE`, `VISUAL` или `CACHE_SETTINGS`.
- Если стандартных групп не хватает — объявить свою группу в `GROUPS` с `NAME` и `SORT`.
- Если нужен нестандартный элемент управления — `TYPE => 'CUSTOM'`.

## Полный список параметров

В `.parameters.php` должны быть перечислены:

- собственные параметры компонента;
- унаследованные параметры дочернего компонента;
- `CACHE_TIME`;
- `CACHE_GROUPS`;
- технические параметры, если они есть.

Для каждого параметра указывают `PARENT`, `NAME`, `TYPE` и `DEFAULT`. Дополнительные ключи `MULTIPLE`, `SIZE`, `VALUES`, `ADDITIONAL_VALUES`, `REFRESH`, `COLS` и `HIDDEN` добавляют, если они применимы.

Внутренний параметр, который нельзя менять в редакторе, описывают с `HIDDEN => 'Y'`.

## Ключ GROUPS

Массив групп параметров компонента. Группы помогают организовать параметры в визуальных средствах Bitrix. Пример группы:

```php
"SETTINGS" => [
    "NAME" => "Настройки",
    "SORT" => 100,
]
```

**Перечень стандартных групп**

| Код | Сортировка | Название | Описание |
| --- | ---------- | -------- | -------- |
| BASE | 100 | Основные параметры | Базовые параметры для работы компонента |
| DATA_SOURCE | 200 | Источник данных | Параметры, указывающие, откуда выбирать данные для компонента |
| VISUAL | 300 | Настройки внешнего вида | Параметры, отвечающие за внешний вид |
| USER_CONSENT | 350 | Согласие пользователя | Настройка параметров на получение согласия пользователя согласно законодательству РФ |
| URL_TEMPLATES | 400 | Шаблоны ссылок | Служебная |
| SEF_MODE | 500 | Управление адресами страниц | Группа для всех параметров, связанных с использованием ЧПУ |
| AJAX_SETTINGS | 550 | Управление режимом AJAX | Все, что касается AJAX |
| CACHE_SETTINGS | 600 | Настройки кеширования | Появляется при указании параметра `CACHE_TIME` |
| ADDITIONAL_SETTINGS | 700 | Дополнительные настройки | Группа появляется, например, при указании параметра `SET_TITLE` |

## Пример

Файл получает список разделов и элементов инфоблока через D7 ORM и описывает полный список параметров компонента:

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

use Bitrix\Iblock\ElementTable;
use Bitrix\Iblock\IblockTable;
use Bitrix\Iblock\SectionTable;
use Bitrix\Main\Loader;
use Bitrix\Main\Localization\Loc;

$sections = [];
$elements = [];

if (Loader::includeModule('iblock'))
{
    $iblock = IblockTable::getList([
        'select' => ['ID'],
        'filter' => [
            '=CODE' => 'HOME_BANNERS',
            '=IBLOCK_TYPE_ID' => 'vendor_ru',
            '=ACTIVE' => 'Y',
        ],
        'limit' => 1,
    ])->fetch();

    if (is_array($iblock))
    {
        $iblockId = (int)$iblock['ID'];

        foreach (SectionTable::getList([
            'select' => ['CODE', 'NAME'],
            'filter' => ['=IBLOCK_ID' => $iblockId, '=ACTIVE' => 'Y'],
            'order' => ['SORT' => 'ASC'],
            'limit' => 500,
        ])->fetchAll() as $section)
        {
            $sections[(string)$section['CODE']] = '[' . $section['CODE'] . '] ' . $section['NAME'];
        }

        foreach (ElementTable::getList([
            'select' => ['CODE', 'NAME'],
            'filter' => ['=IBLOCK_ID' => $iblockId, '=ACTIVE' => 'Y'],
            'order' => ['SORT' => 'ASC'],
            'limit' => 500,
        ])->fetchAll() as $element)
        {
            $elements[(string)$element['CODE']] = '[' . $element['CODE'] . '] ' . $element['NAME'];
        }
    }
}

$arComponentParameters = [
    'GROUPS' => [
        'DATA_SOURCE' => [
            'NAME' => Loc::getMessage('HOME_BANNER_GROUP_DATA_SOURCE'),
            'SORT' => 200,
        ],
    ],
    'PARAMETERS' => [
        'SECTION_CODES' => [
            'PARENT' => 'DATA_SOURCE',
            'NAME' => Loc::getMessage('HOME_BANNER_SECTION_CODES'),
            'TYPE' => 'LIST',
            'MULTIPLE' => 'Y',
            'SIZE' => 8,
            'VALUES' => $sections,
            'ADDITIONAL_VALUES' => 'Y',
        ],
        'ELEMENT_CODES' => [
            'PARENT' => 'DATA_SOURCE',
            'NAME' => Loc::getMessage('HOME_BANNER_ELEMENT_CODES'),
            'TYPE' => 'LIST',
            'MULTIPLE' => 'Y',
            'SIZE' => 8,
            'VALUES' => $elements,
            'ADDITIONAL_VALUES' => 'Y',
        ],
        'ELEMENT_LIMIT' => [
            'PARENT' => 'DATA_SOURCE',
            'NAME' => Loc::getMessage('HOME_BANNER_ELEMENT_LIMIT'),
            'TYPE' => 'STRING',
            'DEFAULT' => '20',
        ],
        'CACHE_TIME' => [
            'DEFAULT' => 3600000,
        ],
        'CACHE_GROUPS' => [
            'PARENT' => 'CACHE_SETTINGS',
            'NAME' => Loc::getMessage('HOME_BANNER_CACHE_GROUPS'),
            'TYPE' => 'CHECKBOX',
            'DEFAULT' => 'Y',
        ],
    ],
];
```

## Антипаттерны

### ❌ Неполный список параметров

**Почему плохо:** параметр работает в `class.php`, но его нельзя настроить в визуальном редакторе. Значение по умолчанию остается скрытым.

**Как надо:** перечислить все параметры компонента, включая унаследованные и кеш.

### ❌ Подключение общего `parameters_helper.php`

```php
require __DIR__ . '/../main.list/parameters_helper.php';
```

**Почему плохо:** дочерний компонент теряет собственный список параметров, зависит от внутренней структуры другого компонента и нарушает правило полного описания.

**Как надо:** перенести полный список параметров в `.parameters.php` дочернего компонента.

### ❌ `Loc::loadMessages(__FILE__)` в `.parameters.php`

**Почему плохо:** ядро уже загрузило `lang/<lang>/.parameters.php`.

**Как надо:** использовать `Loc::getMessage()` напрямую.

### ❌ Жёсткие значения вместо `Loc::getMessage()`

**Почему плохо:** названия параметров и групп не переводятся, компонент нельзя использовать в многоязычном проекте.

**Как надо:** все подписи брать из языковых файлов через `Loc::getMessage()`.

### ❌ Отсутствие `.parameters.php` при использовании в редакторе

**Почему плохо:** параметры в логике продолжат работать, но настроить компонент через визуальный редактор будет нельзя.

**Как надо:** создавать `.parameters.php` для любого компонента, который предполагается вставлять через редактор.

## Чек-лист

- [ ] В файле есть проверка `B_PROLOG_INCLUDED`?
- [ ] Перечислены все параметры, включая унаследованные, `CACHE_TIME` и `CACHE_GROUPS`?
- [ ] Файл не подключает общий `parameters_helper.php`?
- [ ] `Loc::loadMessages()` в `.parameters.php` не вызывается?
- [ ] Подписи параметров и групп берутся через `Loc::getMessage()`?

## Связанные разделы

- @docs/framework/components/parameter-definition.md — описание отдельного параметра и типы `TYPE`.
- @docs/framework/components/custom-parameter-type.md — параметры типа `CUSTOM`.
- @docs/framework/components/description-php.md — описание компонента в дереве редактора.
- @docs/framework/components/component-conventions.md — общие правила компонента.
- @docs/framework/components/component-inheritance.md — полный список параметров дочернего компонента.
- @docs/framework/components/component-language-files.md — языковые файлы компонента.
