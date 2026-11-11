---
title: "Структура компонента: размещение и описание"
description: "Создание компонента Bitrix: размещение в /local/components/, именование вида my:user.card, файлы .description.php и .parameters.php с параметрами."
ai_summary: "Пользовательские компоненты размещают в /local/components/, имя строят как пространство_имен:имя_компонента, например my:user.card. .description.php задает название и путь в дереве, .parameters.php описывает входные параметры. Каждый PHP-файл защищают проверкой B_PROLOG_INCLUDED."
tags: [bitrix, get-started, components, structure, parameters, local]
---

# Структура компонента: размещение и описание

## Описание

С помощью Bitrix Framework можно создавать свои компоненты, чтобы расширить возможности проекта. В статье описан процесс создания на примере компонента *Карточка пользователя*: он отображает имя, аватар и, при необходимости, email пользователя, а при клике на аватар фотография открывается в новом окне.

Пользовательские компоненты размещают в папке `/local/components/`. Это отделяет их от системных и упрощает обновление системы.

Имена компонентов строят иерархически в формате `идентификатор1.идентификатор2...`. Начинают с общего понятия и заканчивают конкретным назначением компонента. Полное имя включает пространство имен: `пространство_имен:имя_компонента`.

Компонент «Карточка пользователя» можно назвать `my:user.card`. Для этого создайте папки `my` в `/local/components/` и `user.card` в `/local/components/my/`.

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

Файл `.parameters.php` содержит массив `$arComponentParameters`, который описывает входные параметры. В примере добавляется группа `USER_CARD` и два параметра: `USER_ID` — текстовое поле для идентификатора пользователя, `SHOW_EMAIL` — чекбокс, который определяет, показывать ли email.

Каждый файл `*.php` содержит строку `if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true) die();`. Это предотвращает прямой вызов файла из браузера.

## Пример

Описание компонента:

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true) die();

$arComponentDescription = [
    'NAME' => 'Карточка пользователя',
    'DESCRIPTION' => 'Выводит небольшую карточку с информацией об указанном пользователе',
    'PATH' => [
        'ID' => 'my',
        'NAME' => 'Мои компоненты',
    ],
];
```

Параметры компонента:

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true) die();

$arComponentParameters = [
    'GROUPS' => [
        'USER_CARD' => [
            'NAME' => 'Параметры карточки пользователя',
        ],
    ],
    'PARAMETERS' => [
        'USER_ID' => [
            'NAME' => 'Идентификатор пользователя',
            'TYPE' => 'STRING',
            'PARENT' => 'USER_CARD',
        ],
        'SHOW_EMAIL' => [
            'NAME' => 'Показывать email',
            'TYPE' => 'CHECKBOX',
            'DEFAULT' => 'Y',
            'PARENT' => 'USER_CARD',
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
**Как надо:** добавлять в каждый `*.php` строку `if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true) die();`.

## Связанные разделы

- @docs/get-started/components/class-and-template.md — класс компонента и шаблон.
- @docs/get-started/components/add-to-page.md — размещение компонента на странице.
- @docs/framework/components/component-structure.md — структура компонентов.
