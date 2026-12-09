---
title: "Структура компонента: размещение и описание"
description: "Создание компонента Bitrix: размещение в /local/components/, именование вида my:user.card, файлы .description.php и .parameters.php с полным списком параметров."
ai_summary: "Пользовательские компоненты размещают в /local/components/, имя строят как пространство_имен:имя_компонента, например my:user.card. .description.php задает название и путь в дереве, .parameters.php описывает весь список входных параметров. Каждый исполняемый PHP-файл компонента защищают проверкой B_PROLOG_INCLUDED; языковые файлы lang/**/*.php — исключение. Наследование оформляют только в class.php через CBitrixComponent::includeComponentClass."
tags: [bitrix, get-started, components, structure, parameters, local, inheritance]
---

# Структура компонента: размещение и описание

## Описание

С помощью Bitrix Framework можно создавать свои компоненты, чтобы расширить возможности проекта. В статье описан процесс создания на примере компонента *Карточка пользователя*: он отображает имя, аватар и, при необходимости, email пользователя, а при клике на аватар фотография открывается в новом окне.

Пользовательские компоненты размещают в папке `/local/components/`. Это отделяет их от системных и упрощает обновление системы.

Имена компонентов строят иерархически в формате `идентификатор1.идентификатор2...`. Начинают с общего понятия и заканчивают конкретным назначением компонента. Полное имя включает пространство имен: `пространство_имен:имя_компонента`.

Компонент «Карточка пользователя» можно назвать `my:user.card`. Для этого создайте папки `my` в `/local/components/` и `user.card` в `/local/components/my/`.

## Границы

- Покрывает: размещение в `/local/components/`, именование `my:user.card`, `.description.php`, `.parameters.php`, проверку `B_PROLOG_INCLUDED`.
- Не покрывает: логику класса, шаблон и размещение компонента на странице.
- Смежное — `@docs/get-started/components/class-and-template.md`; `@docs/framework/components/component-inheritance.md`.

## Как выбрать

- Свой компонент — в `/local/components/`; доработка системного — шаблон в `/local/`, а не правка `/bitrix/components/bitrix/`.
- Нужно кеширование компонента — добавить `CACHE_TIME` и `CACHE_GROUPS`; кеш не нужен — параметры не добавляют.

## Параметры

Структура файлов компонента:

```
/local/components/my/user.card/
├── .description.php        // Описание компонента
├── .parameters.php         // Параметры компонента
├── class.php               // Логика компонента
└── templates/
│   └── .default/
│       ├── lang/
│       │   └── ru/
│       │       └── template.php // Локализация шаблона
│       ├── template.php          // Шаблон вывода
│       ├── script.js             // Логика для карточки
│       └── style.css             // Стили карточки
```

Файл `.description.php` содержит массив `$arComponentDescription` с основными характеристиками компонента: названием, описанием и расположением в дереве компонентов.

Файл `.parameters.php` содержит массив `$arComponentParameters`, который описывает входные параметры. Компонент описывает **весь** список параметров самостоятельно: собственные, унаследованные, `CACHE_TIME` и `CACHE_GROUPS`. Общий `parameters_helper.php` из другого компонента не подключают. В примере добавляется группа `USER_CARD` и два параметра: `USER_ID` — текстовое поле для идентификатора пользователя, `SHOW_EMAIL` — чекбокс, который определяет, показывать ли email. Для кеширования добавлены `CACHE_TIME` и `CACHE_GROUPS`.

В начале каждого исполняемого PHP-файла компонента стоит строка `if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true) die();`. Это `class.php`, `.description.php`, `.parameters.php`, `template.php`, `result_modifier.php`, `component_epilog.php`, `section.php` и вспомогательные исполняемые файлы. В языковых файлах `lang/**/*.php` проверку не ставят: это массивы `$MESS`, которые подключает только ядро.

Если компонент наследует другой, родительский класс подключают только в `class.php`:

```php
CBitrixComponent::includeComponentClass('vendor:main.list');
```

В `.parameters.php`, `.description.php`, `template.php` и остальных файлах родительский класс не подключают. Подробнее — в статье `@docs/framework/components/component-inheritance.md`.

## Пример

Описание компонента:

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true) die();

use Bitrix\Main\Localization\Loc;

$arComponentDescription = [
    'NAME' => Loc::getMessage('USER_CARD_NAME'),
    'DESCRIPTION' => Loc::getMessage('USER_CARD_DESCRIPTION'),
    'PATH' => [
        'ID' => 'my',
        'NAME' => Loc::getMessage('USER_CARD_PATH'),
    ],
];
```

Параметры компонента:

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true) die();

use Bitrix\Main\Localization\Loc;

$arComponentParameters = [
    'GROUPS' => [
        'USER_CARD' => [
            'NAME' => Loc::getMessage('USER_CARD_GROUP'),
        ],
    ],
    'PARAMETERS' => [
        'USER_ID' => [
            'NAME' => Loc::getMessage('USER_CARD_USER_ID'),
            'TYPE' => 'STRING',
            'PARENT' => 'USER_CARD',
        ],
        'SHOW_EMAIL' => [
            'NAME' => Loc::getMessage('USER_CARD_SHOW_EMAIL'),
            'TYPE' => 'CHECKBOX',
            'DEFAULT' => 'Y',
            'PARENT' => 'USER_CARD',
        ],
        'CACHE_TIME' => [
            'DEFAULT' => 3600000,
        ],
        'CACHE_GROUPS' => [
            'PARENT' => 'CACHE_SETTINGS',
            'NAME' => Loc::getMessage('USER_CARD_CACHE_GROUPS'),
            'TYPE' => 'CHECKBOX',
            'DEFAULT' => 'Y',
        ],
    ],
];
```

## Антипаттерны

### ❌ Файл компонента без проверки `B_PROLOG_INCLUDED`
```php
// ПЛОХО: файл можно открыть напрямую по URL
$arComponentParameters = [
    'PARAMETERS' => [],
];
```

**Почему плохо:** файл выполнится вне ядра, и служебные данные компонента станут доступны напрямую из браузера.
**Как надо:** добавлять в начало каждого исполняемого PHP-файла компонента строку `if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true) die();`. Языковые файлы `lang/**/*.php` — исключение.

### ❌ Общий `parameters_helper.php` вместо полного списка
```php
// ПЛОХО: дочерний компонент не описывает свои параметры
require __DIR__ . '/../main.list/parameters_helper.php';
```
**Почему плохо:** компонент теряет собственный список параметров и зависит от внутренней структуры другого компонента.
**Как надо:** каждый `.parameters.php` содержит полный список параметров самостоятельно.

### ❌ Наследование через `require_once` класса родителя
```php
// ПЛОХО
require_once __DIR__ . '/../main.list/class.php';
```
**Почему плохо:** ручной путь обходит карту классов компонентов и может привести к повторному объявлению класса.
**Как надо:** подключать родительский класс только в `class.php` через `CBitrixComponent::includeComponentClass('vendor:main.list')`.

## Чек-лист

- [ ] Компонент расположен в `/local/components/`?
- [ ] Каждый `.parameters.php` содержит полный список параметров, включая `CACHE_TIME` и `CACHE_GROUPS`?
- [ ] В начале каждого исполняемого файла есть проверка `B_PROLOG_INCLUDED`?
- [ ] Родительский класс подключается только в `class.php` через `includeComponentClass()`?
- [ ] Языковые файлы `lang/**/*.php` не содержат проверку пролога?

## Связанные разделы

- @docs/framework/components/component-conventions.md — единые правила проектирования компонента.
- @docs/framework/components/component-inheritance.md — наследование компонентов.
- @docs/framework/components/component-language-files.md — языковые файлы компонента.
- @docs/get-started/components/class-and-template.md — класс компонента и шаблон.
- @docs/get-started/components/add-to-page.md — размещение компонента на странице.
- @docs/framework/components/component-structure.md — структура компонентов.
