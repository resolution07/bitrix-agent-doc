---
title: "Файл .parameters.php: входные параметры компонента"
description: "Назначение .parameters.php, массив $arComponentParameters, группы параметров GROUPS и стандартные группы Bitrix с кодами и сортировкой."
ai_summary: ".parameters.php описывает входные параметры компонента для формы настроек в визуальном редакторе. Содержит $arComponentParameters с ключами GROUPS и PARAMETERS. Группы задают вкладки настроек, для них есть стандартные коды BASE, DATA_SOURCE, VISUAL и другие."
tags: [bitrix, components, parameters-php, arcomponentparameters, groups]
---

# Файл .parameters.php: входные параметры компонента

## Описание

Файл `.parameters.php` содержит описание входных параметров компонента. Параметры необходимы для создания формы ввода свойств компонента в визуальном редакторе и других инструментах среды Bitrix. Описание параметров не используется при непосредственной работе компонента на странице.

Файл содержит массив `$arComponentParameters`, который описывает входные параметры компонента. Он может включать выборку дополнительных данных, например, для формирования выпадающего списка типов информационных блоков.

## Параметры

### Ключ GROUPS

Массив групп параметров компонента. Группы помогают организовать параметры в визуальных средствах Bitrix. Пример группы:

```php
"SETTINGS" => [
  "NAME" => "Настройки",
  "SORT" => 100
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

**Пример.** Файл получает список типов инфоблоков через классический API `CIBlockType`, как системный компонент `bitrix:news.list`:

```php
<?php
use Bitrix\Main\Loader;
use Bitrix\Main\Localization\Loc;

Loader::includeModule("iblock");

$dbIBlockType = CIBlockType::GetList(
    ["sort" => "asc"],
    ["ACTIVE" => "Y"]
);
while ($arIBlockType = $dbIBlockType->Fetch())
{
    if ($arIBlockTypeLang = CIBlockType::GetByIDLang($arIBlockType["ID"], LANGUAGE_ID))
    {
        $arIblockType[$arIBlockType["ID"]] = "[".$arIBlockType["ID"]."] ".$arIBlockTypeLang["NAME"];
    }
}

$arComponentParameters = [
    "GROUPS" => [
        "SETTINGS" => [
            "NAME" => Loc::getMessage("SETTINGS_PHR")
        ],
        "PARAMS" => [
            "NAME" => Loc::getMessage("PARAMS_PHR")
        ],
    ],
    "PARAMETERS" => [
        "IBLOCK_TYPE_ID" => [
            "PARENT" => "SETTINGS",
            "NAME" => Loc::getMessage("INFOBLOCK_TYPE_PHR"),
            "TYPE" => "LIST",
            "ADDITIONAL_VALUES" => "Y",
            "VALUES" => $arIblockType,
            "REFRESH" => "Y"
        ],
        "BASKET_PAGE_TEMPLATE" => [
            "PARENT" => "PARAMS",
            "NAME" => Loc::getMessage("BASKET_LINK_PHR"),
            "TYPE" => "STRING",
            "MULTIPLE" => "N",
            "DEFAULT" => "/personal/basket.php",
            "COLS" => 25
        ],
        "SET_TITLE" => [],
        "CACHE_TIME" => [],
        "VARIABLE_ALIASES" => [
            "IBLOCK_ID" => [
                "NAME" => Loc::getMessage("CATALOG_ID_VARIABLE_PHR"),
            ],
            "SECTION_ID" => [
                "NAME" => Loc::getMessage("SECTION_ID_VARIABLE_PHR"),
            ],
        ],
        "SEF_MODE" => [
            "list" => [
                "NAME" => Loc::getMessage("CATALOG_LIST_PATH_TEMPLATE_PHR"),
                "DEFAULT" => "index.php",
                "VARIABLES" => []
            ],
            "section1" => [
                "NAME" => Loc::getMessage("SECTION_LIST_PATH_TEMPLATE_PHR"),
                "DEFAULT" => "#IBLOCK_ID#",
                "VARIABLES" => ["IBLOCK_ID"]
            ],
            "section2" => [
                "NAME" => Loc::getMessage("SUB_SECTION_LIST_PATH_TEMPLATE_PHR"),
                "DEFAULT" => "#IBLOCK_ID#/#SECTION_ID#",
                "VARIABLES" => ["IBLOCK_ID", "SECTION_ID"]
            ],
        ],
    ]
];
?>
```

## Антипаттерны

### ❌ Жёсткие значения вместо `Loc::getMessage()`
**Почему плохо:** названия параметров и групп не переводятся, компонент нельзя использовать в многоязычном проекте.
**Как надо:** все подписи брать из языковых файлов через `Loc::getMessage()`.

### ❌ Отсутствие `.parameters.php` при использовании в редакторе
**Почему плохо:** параметры в логике продолжат работать, но настроить компонент через визуальный редактор будет нельзя.
**Как надо:** создавать `.parameters.php` для любого компонента, который предполагается вставлять через редактор.

## Связанные разделы

- @docs/framework/components/parameter-definition.md — описание отдельного параметра и типы `TYPE`.
- @docs/framework/components/custom-parameter-type.md — параметры типа `CUSTOM`.
- @docs/framework/components/description-php.md — описание компонента в дереве редактора.
