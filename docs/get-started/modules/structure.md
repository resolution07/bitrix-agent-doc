---
title: "Структура файлов модуля"
description: "Структура модуля Bitrix: install, lib, admin, lang, .settings.php, default_option.php, options.php и prolog.php. Автозагрузка классов без include.php."
ai_summary: "Модуль содержит папки install, lib, admin, lang и файлы .settings.php, default_option.php, options.php, prolog.php. Классы в lib/ загружаются автоматически по namespace; include.php для классов не нужен. version.php задает версию, .settings.php — сервисы и статические настройки, options.php — пользовательские настройки, default_option.php — значения по умолчанию."
tags: [bitrix, get-started, modules, structure, settings, options, namespace]
---

# Структура файлов модуля

## Описание

Модуль `vendor.module` — самостоятельная папка в `/local/modules/`. Внутри размещают установщик, классы, админ-скрипты, языковые файлы и настройки.

`include.php` для классов не создают: `Loader::includeModule()` регистрирует namespace и PSR-4-корень `lib/` автоматически.

## Границы

- Покрывает: файлы модуля — `install`, `lib`, `admin`, `lang`, `.settings.php`, `default_option.php`, `options.php`, `prolog.php`, `version.php`.
- Не покрывает: соглашения проектирования модуля и устройство установщика.
- Настройки модуля — `@docs/modules/architecture/module-settings.md`; установщик — `@docs/get-started/modules/installer.md`.

## Как выбрать

- Настройка не меняется из админки — `.settings.php`; меняется администратором — `options.php` и `Option`.
- Нужен класс — файл в `lib/` по namespace; процедурный API или константы — `include.php`.

## Параметры

- `/install/index.php` — основной файл установки.
- `/install/version.php` — версия модуля.
- `/install/step.php` — экран результата установки.
- `/install/unstep1.php` — вопрос о сохранении ORM-таблиц.
- `/install/unstep2.php` — экран результата удаления.
- `/install/admin/` — готовые обертки для `/bitrix/admin`.
- `/install/themes/` — иконки и стили админки.
- `/install/components/` — компоненты модуля, если есть.
- `/lib/` — классы модуля с namespace.
- `/lib/Config.php` — единая точка чтения параметров.
- `/lib/Agent/` — классы агентов.
- `/admin/` — админ-скрипты и `menu.php`.
- `/lang/<код_языка>/` — языковые файлы.
- `.settings.php` — сервисы и статические настройки.
- `default_option.php` — значения по умолчанию.
- `options.php` — пользовательские настройки.
- `prolog.php` — `ADMIN_MODULE_NAME` для админ-скриптов.

## Пример

```text
/local/modules/vendor.module/
├── admin/
│   ├── menu.php
│   └── module_page.php
├── install/
│   ├── admin/
│   │   └── vendor_module_page.php
│   ├── themes/
│   ├── components/
│   ├── index.php
│   ├── version.php
│   ├── step.php
│   ├── unstep1.php
│   └── unstep2.php
├── lang/
│   └── ru/
│       ├── install/
│       │   ├── index.php
│       │   ├── step.php
│       │   ├── unstep1.php
│       │   └── unstep2.php
│       ├── admin/
│       │   ├── menu.php
│       │   └── module_page.php
│       └── options.php
├── lib/
│   ├── Config.php
│   ├── Agent/
│   │   └── RateAgent.php
│   └── Service/
│       └── SyncService.php
├── .settings.php
├── default_option.php
├── options.php
└── prolog.php
```

**Файл с версией.** Версия хранится только в `install/version.php`.

```php
<?php

$arModuleVersion = [
    'VERSION' => '1.0.0',
    'VERSION_DATE' => '2026-01-01 12:00:00',
];
```

**Файл с базовой конфигурацией.** `.settings.php` содержит сервисы и статические настройки. Пользовательские настройки в нем не хранят.

```php
<?php

return [
    'services' => [
        'value' => [
            Vendor\Module\Service\SyncService::class => [
                'constructor' => static fn() => new Vendor\Module\Service\SyncService(),
            ],
        ],
        'readonly' => true,
    ],
];
```

**Значения по умолчанию.** `default_option.php` задает значения для `Option`.

```php
<?php

$vendor_module_default_option = [
    'AGENT_ENABLED' => 'Y',
];
```

**Языковой файл.** `/lang/ru/install/index.php` содержит переводы для `/install/index.php`.

```php
<?php

$MESS['VENDOR_MODULE_MODULE_NAME'] = 'Мой модуль';
$MESS['VENDOR_MODULE_MODULE_DESCRIPTION'] = 'Описание модуля.';
```

## Антипаттерны

### ❌ `include.php` для классов
**Почему плохо:** namespace уже регистрируется загрузчиком, а ручная карта классов дублирует автозагрузку.

**Как надо:** соблюдать namespace и подключать модуль через `Loader::includeModule()`.

### ❌ Ручной `require` классов из `lib/`
**Почему плохо:** обходит автозагрузку и ломается при переносе файлов.

**Как надо:** обращаться к классам по FQCN после `Loader::includeModule()`.

### ❌ Пользовательские настройки в `.settings.php`
**Почему плохо:** администратор не сможет изменить значение через `options.php`.

**Как надо:** пользовательские настройки — в `Option`, статические — в `.settings.php`.

### ❌ Языковой файл по другому пути
**Почему плохо:** модуль не получит название и описание.

**Как надо:** повторять структуру исходных PHP-файлов внутри `lang/<код_языка>/`.

### ❌ Версия модуля `0.0.0`
**Почему плохо:** версия не может быть равна нулю, модуль не установится корректно.

**Как надо:** указывать реальную версию и дату в `VERSION_DATE`.

## Чек-лист

- [ ] Классы лежат в `lib/` и следуют namespace?
- [ ] Пользовательские настройки не попали в `.settings.php`?
- [ ] Языковой файл повторяет путь исходника в `lang/<код_языка>/`?
- [ ] Версия задана в `install/version.php` и не равна `0.0.0`?

## Связанные разделы

- @docs/modules/architecture/module-conventions.md — общие правила модуля.
- @docs/modules/architecture/module-settings.md — `.settings.php`, `Config`, `options.php`.
- @docs/get-started/modules/installer.md — установщик и копирование файлов.
- @docs/get-started/modules/overview-and-naming.md — идентификаторы модулей.
- @docs/framework/components/component-structure.md — структура компонентов.
