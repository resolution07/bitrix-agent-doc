---
title: "Структура файлов модуля"
description: "Структура модуля Bitrix: install, lib, lang, include.php и .settings.php, файл версии version.php, языковые файлы описания и настройка контроллеров."
ai_summary: "Модуль содержит папки install, lib, lang, файлы include.php и .settings.php. version.php задает версию и дату, lang/ru/install/index.php — название и описание через Loc. include.php подключается при Loader::includeModule, .settings.php хранит defaultNamespace контроллеров."
tags: [bitrix, get-started, modules, structure, settings, localization]
---

# Структура файлов модуля

## Описание

Модуль `my.module` устанавливает компонент «Карточка пользователя». В папке модуля размещают описание, версию, языковые файлы и конфигурацию, а в `install/components/` — сам компонент.

## Параметры

- `/install/index.php` — основной файл установки.
- `/install/step.php` — экран результата установки.
- `/install/unstep.php` — экран результата удаления.
- `/install/version.php` — версия модуля.
- `/lib/` — классы модуля с пространством имен.
- `/lang/ru/install/index.php` — языковой файл установки.
- `include.php` — файл подключения модуля.
- `.settings.php` — файл с конфигурацией.

**Файл с версией.** Содержит информацию о версии модуля. Версия не может быть равна нулю.

```php
<?php
$arModuleVersion = [
    'VERSION' => '1.0.0',
    'VERSION_DATE' => '2025-03-04 16:10:25'
];
?>
```

**Файл подключения.** `include.php` подключается при вызове `Loader::includeModule('my.module')`. В нем регистрируют классы и функции, которые должны быть доступны после подключения модуля. Если модулю не нужны собственные классы или функции, файл можно оставить пустым.

**Файл с базовой конфигурацией.** `.settings.php` описывает настройки модуля. В настройках для контроллеров указывают пространство имен.

```php
<?php
return [
    'controllers' => [
        'value' => [
            'defaultNamespace' => '\\My\\Module\\Controller',
        ],
        'readonly' => true,
    ]
];
?>
```

**Языковой файл описания.** `/lang/ru/install/index.php` содержит переводы текстов, которые используются в `/install/index.php`. Языковые файлы повторяют структуру исходных PHP-файлов, поэтому для `/install/index.php` используйте только путь `/lang/<код_языка>/install/index.php`.

```php
<?php
$MESS['MY_MODULE_MODULE_NAME'] = 'Мой модуль';
$MESS['MY_MODULE_MODULE_DESCRIPTION'] = 'Модуль устанавливает компонент Карточка пользователя.';
?>
```

## Пример

Полная структура модуля:

```
/local/modules/my.module/
├── install/
│   ├── components/
│   │   └── my/
│   │       └── user.card/        // Компонент Карточка пользователя
│   │           ├── .description.php
│   │           ├── .parameters.php
│   │           ├── class.php
│   │           ├── templates/
│   │           │   └── .default/
│   │           │       ├── lang/
│   │           │       │   └── ru/
│   │           │       │       └── template.php
│   │           │       ├── script.js
│   │           │       ├── style.css
│   │           │       └── template.php
│   ├── index.php                 // Основной файл установки
│   ├── step.php                  // Экран результата установки
│   ├── unstep.php                // Экран результата удаления
│   └── version.php               // Версия модуля
├── lang/
│   └── ru/
│       └── install/
│           └── index.php         // Языковой файл установки
├── include.php                   // Файл подключения модуля
└── .settings.php                 // Файл с конфигурацией
```

## Антипаттерны

### ❌ Языковой файл по другому пути
**Почему плохо:** если языковой файл расположен не в `/lang/<код_языка>/install/index.php` или коды фраз не совпадают, модуль не получит название и описание.
**Как надо:** повторять структуру исходных PHP-файлов и использовать те же ключи `$MESS`.

### ❌ Версия модуля `0.0.0`
**Почему плохо:** версия не может быть равна нулю, и модуль не установится корректно.
**Как надо:** указывать реальную версию, например `1.0.0`, и дату в `VERSION_DATE`.

## Связанные разделы

- @docs/get-started/modules/installer.md — установщик и копирование файлов.
- @docs/get-started/modules/overview-and-naming.md — идентификаторы модулей.
- @docs/framework/components/component-structure.md — структура компонентов.
