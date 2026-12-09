---
title: "Наследование компонентов Bitrix"
description: "Как наследовать пользовательский компонент: подключение родительского класса через CBitrixComponent::includeComponentClass только в class.php, переопределение параметров и запрет require_once в остальных файлах."
ai_summary: "Наследование компонента оформляют только в class.php. Родительский класс подключают через CBitrixComponent::includeComponentClass('vendor:main.list'), затем объявляют наследника. В шаблоне, result_modifier, component_epilog и .parameters.php родительский класс не подключают. Дочерний .parameters.php содержит полный список параметров и не использует общий parameters_helper.php."
tags: [bitrix, components, inheritance, include-component-class, class-php, parameters]
---

# Наследование компонентов Bitrix

## Описание

Наследование позволяет сделать несколько компонентов на базе одного универсального. Например, базовый `vendor:main.list` читает элементы и разделы инфоблока, а дочерние `vendor:home.banner`, `vendor:home.news` и `vendor:landing.faq` задают собственный тип и код инфоблока, набор свойств и шаблон.

Наследование оформляют **только в `class.php`**. Остальные файлы компонента не подключают родительский класс и не управляют иерархией.

## Границы

- Покрывает: наследование компонента, подключение родителя через `CBitrixComponent::includeComponentClass()`, переопределение параметров и запрет `require_once`.
- Не покрывает: общие правила компонента и работу с `class.php` без наследования.
- Смежное — `@docs/framework/components/class-php.md` — `class.php`; `@docs/framework/components/parameters-php.md` — параметры.

## Как выбрать

- Если несколько компонентов читают один инфоблок с разными настройками — базовый компонент и наследники.
- Если отличий нет — использовать базовый компонент напрямую, без наследника.

## Подключение родительского класса

Используют штатный метод ядра `CBitrixComponent::includeComponentClass()`.

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

CBitrixComponent::includeComponentClass('vendor:main.list');

class HomeBannerComponent extends MainListComponent
{
    private const IBLOCK_TYPE = 'vendor_ru';
    private const IBLOCK_CODE = 'HOME_BANNERS';

    public function onPrepareComponentParams($arParams)
    {
        $defaults = [
            'ELEMENT_PROPERTY_CODES' => ['TITLE', 'SUBTITLE', 'IMAGE_DESKTOP'],
            'SORT_FIELD' => 'SORT',
            'SORT_ORDER' => 'ASC',
            'ELEMENT_LIMIT' => 20,
        ];

        $arParams = array_merge($defaults, is_array($arParams) ? $arParams : []);
        $arParams['IBLOCK_TYPE'] = self::IBLOCK_TYPE;
        $arParams['IBLOCK_CODE'] = self::IBLOCK_CODE;

        return $arParams;
    }
}
```

Метод сам разрешает путь компонента и подключает его `class.php` через `include_once`. Поэтому не нужно строить относительные пути и следить за повторным объявлением класса.

### ❌ `require_once` класса родителя

```php
require_once __DIR__ . '/../main.list/class.php';
```

**Почему плохо:** ручной путь обходит карту классов компонентов, зависит от структуры папок и может привести к повторному объявлению класса.

**Как надо:** `CBitrixComponent::includeComponentClass('vendor:main.list')`.

### ❌ Подключение родительского класса в шаблоне

```php
require_once __DIR__ . '/../../main.list/class.php';
```

**Почему плохо:** шаблон начинает управлять логикой компонента, а иерархия классов становится непредсказуемой.

**Как надо:** шаблон работает только с `$arResult` и `$arParams`. Родительский класс подключается в `class.php`.

## Что переопределяет дочерний компонент

Дочерний компонент задает только отличия:

- тип и код инфоблока;
- набор свойств элементов и разделов;
- сортировку и лимиты;
- дополнительные параметры;
- шаблон и его файлы.

```php
class LandingFaqComponent extends MainListComponent
{
    private const IBLOCK_TYPE = 'vendor_ru';
    private const IBLOCK_CODE = 'FAQ';

    public function onPrepareComponentParams($arParams)
    {
        $defaults = [
            'ELEMENT_PROPERTY_CODES' => ['QUESTION', 'ANSWER'],
            'SORT_FIELD' => 'SORT',
            'SORT_ORDER' => 'ASC',
            'ELEMENT_LIMIT' => 100,
        ];

        $arParams = array_merge($defaults, is_array($arParams) ? $arParams : []);
        $arParams['IBLOCK_TYPE'] = self::IBLOCK_TYPE;
        $arParams['IBLOCK_CODE'] = self::IBLOCK_CODE;

        return $arParams;
    }
}
```

Если родительский компонент уже умеет читать данные, кешировать результат и подключать шаблон, дочернему не нужно дублировать `executeComponent()`.

## Параметры дочернего компонента

Дочерний `.parameters.php` должен содержать **полный список параметров самостоятельно**.

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

use Bitrix\Main\Localization\Loc;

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

### ❌ Подключение общего `parameters_helper.php`

```php
require __DIR__ . '/../main.list/parameters_helper.php';
```

**Почему плохо:** дочерний компонент теряет собственный список параметров, зависит от внутренней структуры другого компонента и нарушает требование «каждый `.parameters.php` описывает все параметры сам».

**Как надо:** перенести полный список параметров в `.parameters.php` дочернего компонента.

## Что нельзя подключать в других файлах

| Файл | Подключение родительского класса | Общий `parameters_helper.php` |
|---|---|---|
| `class.php` | Только через `includeComponentClass()` | Не подключают |
| `.parameters.php` | Запрещено | Запрещено |
| `.description.php` | Запрещено | Запрещено |
| `template.php` | Запрещено | Запрещено |
| `result_modifier.php` | Запрещено | Запрещено |
| `component_epilog.php` | Запрещено | Запрещено |
| `section.php` | Запрещено | Запрещено |

`require` и `include` в `template.php` допустимы только для общих или повторяющихся блоков верстки. Подключать так классы компонентов нельзя.

## Антипаттерны

### ❌ Дочерний компонент копирует логику родителя

**Почему плохо:** дублируются запросы, кеширование и обработка ошибок, компоненты начинают расходиться.

**Как надо:** вынести общую логику в родительский компонент и переопределять только отличия.

### ❌ Родительский класс подключают в нескольких файлах

**Почему плохо:** класс может быть объявлен повторно, а порядок подключения зависит от того, какой файл выполнится первым.

**Как надо:** одно подключение в `class.php`.

### ❌ Дочерний `.parameters.php` не описывает унаследованные параметры

**Почему плохо:** в визуальном редакторе нельзя настроить часть параметров, а значения по умолчанию остаются скрытыми.

**Как надо:** перечислить все параметры, включая унаследованные, `CACHE_TIME` и `CACHE_GROUPS`.

## Чек-лист

- [ ] Родительский класс подключен только в `class.php`?
- [ ] Используется `CBitrixComponent::includeComponentClass()`, а не `require_once`?
- [ ] В шаблоне и остальных файлах нет подключения родительского класса?
- [ ] Дочерний `.parameters.php` содержит полный список параметров?
- [ ] Дочерний `.parameters.php` не подключает `parameters_helper.php`?
- [ ] Наследник переопределяет только отличия и не дублирует `executeComponent()`?

## Связанные разделы

- @docs/framework/components/component-conventions.md — общие правила компонента.
- @docs/framework/components/class-php.md — логика компонента.
- @docs/framework/components/parameters-php.md — полный список параметров.
- @docs/framework/components/component-language-files.md — языковые файлы компонента.
